"""Apply supplied Wood067 maps with physical projection and separate satin/deck finishes."""
import unreal as u,json,sys,traceback
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
ROOT='/Game/Retreat/V2/Wood067';assets=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary

def import_maps():
 maps={}
 for kind in ['Color','NormalDX','Roughness']:
  name='Wood067_4K_PNG_'+kind;path=ROOT+'/Textures/'+name
  if not assets.does_asset_exist(path):
   task=u.AssetImportTask();task.filename=str(P/'AssetSources/Wood067_4K'/('Wood067_4K-PNG_'+kind+'.png'));task.destination_path=ROOT+'/Textures';task.destination_name=name
   task.automated=True;task.save=True;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
  tex=u.load_asset(path);assert tex,path
  tex.set_editor_property('srgb',kind=='Color')
  tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if kind=='NormalDX' else u.TextureCompressionSettings.TC_MASKS if kind=='Roughness' else u.TextureCompressionSettings.TC_DEFAULT)
  if kind=='NormalDX':tex.set_editor_property('flip_green_channel',False)
  tex.set_editor_property('max_texture_size',4096);assets.save_loaded_asset(tex);maps[kind]=tex
 return maps

def make_material(kind,maps,wet=False):
 name='M_Wood067_'+kind;path=ROOT+'/Materials/'+name
 mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
 lib.delete_all_material_expressions(mat);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT);mat.set_editor_property('tangent_space_normal',False)
 def node(cls):return lib.create_material_expression(mat,cls)
 def custom(code,fields,out=u.CustomMaterialOutputType.CMOT_FLOAT3):
  c=node(u.MaterialExpressionCustom);c.set_editor_property('code',code);c.set_editor_property('output_type',out)
  inputs=[]
  for key in fields:
   i=u.CustomInput();i.set_editor_property('input_name',key);inputs.append(i)
  c.set_editor_property('inputs',inputs)
  for key,(source,pin) in fields.items():assert lib.connect_material_expressions(source,pin,c,key)
  return c
 import basin_mood
 offset=[v*100 for v in basin_mood.profile()['terrace_offset_m']]
 pos=node(u.MaterialExpressionWorldPosition);normal=node(u.MaterialExpressionVertexNormalWS)
 fields={'P':(pos,''),'N':(normal,'')}
 origin='float3('+','.join(str(v) for v in offset)+')'
 common='float3 p=(P-'+origin+')/120;float3 s=sign(N);'
 # Signed projections preserve the normal map's tangent orientation on both sides.
 uv_codes=['return float2(p.y*s.x,p.z);','return float2(-p.x*s.y,p.z);','return float2(p.y,-p.x*s.z);' if kind=='Furniture' else 'return float2(p.x,p.y*s.z);']
 uvs=[custom(common+code,fields,u.CustomMaterialOutputType.CMOT_FLOAT2) for code in uv_codes]
 samples={}
 for mapkind,texture in maps.items():
  samples[mapkind]=[]
  for uv in uvs:
   e=node(u.MaterialExpressionTextureSample);e.set_editor_property('texture',texture)
   e.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_NORMAL if mapkind=='NormalDX' else u.MaterialSamplerType.SAMPLERTYPE_MASKS if mapkind=='Roughness' else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
   assert lib.connect_material_expressions(uv,'',e,'UVs');samples[mapkind].append(e)
 weights='float3 w=pow(abs(N),6);w/=max(dot(w,1),.0001);'
 def sample_fields(kind):return {'N':(normal,''),**{k:(v,'RGB') for k,v in zip(['A','B','C'],samples[kind])}}
 color=custom(weights+'return (A*w.x+B*w.y+C*w.z)*1.15;',sample_fields('Color'))
 assert lib.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
 low,span=(.48,.45) if kind=='Deck' else (.26,.46) if kind=='Furniture' else (.36,.48)
 rf=sample_fields('Roughness');roughcode=weights+f'return clamp({low}+{span}*(A.r*w.x+B.r*w.y+C.r*w.z),.25,.9);'
 if wet:
  rf['P']=(pos,'')
  roughcode=weights+'float r=A.r*w.x+B.r*w.y+C.r*w.z;float edge=smoothstep(155,220,P.x-'+str(offset[0])+');float patch=.65+.35*sin(P.y*.08+P.x*.02);return lerp(.48+.40*r,.19+.16*r,edge*patch*saturate(N.z));'
 rough=custom(roughcode,rf,u.CustomMaterialOutputType.CMOT_FLOAT1)
 assert lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
 top='float3(-C.y*s.z,C.x,C.z*s.z)' if kind=='Furniture' else 'float3(C.x,C.y*s.z,C.z*s.z)'
 strength=.16 if kind=='Furniture' else .22
 normal_code=weights+f'''float3 s=sign(N);A=normalize(float3(A.xy*{strength},A.z));B=normalize(float3(B.xy*{strength},B.z));C=normalize(float3(C.xy*{strength},C.z));
float3 nx=float3(A.z*s.x,A.x*s.x,A.y),ny=float3(-B.x*s.y,B.z*s.y,B.y),nz={top};
return normalize(nx*w.x+ny*w.y+nz*w.z);'''
 n=custom(normal_code,sample_fields('NormalDX'));assert lib.connect_material_property(n,'',u.MaterialProperty.MP_NORMAL)
 errors=list(lib.recompile_material(mat));assert not errors,(name,errors);assets.save_loaded_asset(mat);return mat

def apply():
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
 for folder in ['Textures','Materials']:assets.make_directory(ROOT+'/'+folder)
 maps=import_maps();mats={kind:make_material(kind,maps) for kind in ['Furniture','Timber','Deck']}
 actors=u.get_editor_subsystem(u.EditorActorSubsystem)
 # On an existing scene, separate deck/ceiling instances from their shared furniture batch.
 source=next((a for a in actors.get_all_level_actors() if a.get_actor_label()=='Lounge · wood · RoundedJoinery'),None)
 assert source,'Expected lounge wood batch'
 comp=source.get_component_by_class(u.InstancedStaticMeshComponent)
 buckets={'Deck':[],'Timber':[]};remove=[]
 for i in range(comp.get_instance_count()):
  t=comp.get_instance_transform(i,world_space=True);s=t.scale3d
  kind='Deck' if abs(s.x-5.35)<.001 and abs(s.z-.04)<.001 else 'Timber' if abs(s.x-5.10)<.001 and abs(s.z-.14)<.001 else None
  if kind:buckets[kind].append(t);remove.append(i)
 sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);data=u.SubobjectDataBlueprintFunctionLibrary
 for kind,transforms in buckets.items():
  if not transforms:continue
  assert not any(a.get_actor_label()=='Wood067 · '+kind for a in actors.get_all_level_actors()),'Unexpected duplicate wood batch'
  actor=actors.spawn_actor_from_class(u.Actor,u.Vector());actor.set_actor_label('Wood067 · '+kind);actor.set_folder_path('V2/Lounge');actor.tags=list(source.tags)
  parent=sub.k2_gather_subobject_data_for_instance(actor)[0];handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.InstancedStaticMeshComponent));assert data.is_handle_valid(handle),str(reason)
  c=data.get_associated_object(data.get_data(handle));actor.get_editor_property('root_component').set_mobility(u.ComponentMobility.STATIC)
  actor.set_actor_location(source.get_actor_location(),False,False);c.set_static_mesh(comp.static_mesh);c.set_mobility(u.ComponentMobility.STATIC);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(True);c.set_material(0,mats[kind])
  for t in transforms:c.add_instance(t,world_space=True)
 for i in reversed(remove):assert comp.remove_instance(i)
 counts={k:0 for k in mats};slots=0
 for actor in actors.get_all_level_actors():
  if str(actor.get_folder_path()).startswith('V2/City'):continue
  for c in actor.get_components_by_class(u.InstancedStaticMeshComponent):
   for i in range(c.get_num_materials()):
    old=c.get_material(i)
    if not old or not (old.get_name()=='M_WalnutJoinery' or old.get_name().startswith('M_Wood067_')):continue
    label=actor.get_actor_label()
    kind='Deck' if label=='Wood067 · Deck' else 'Timber' if label=='Wood067 · Timber' or str(actor.get_folder_path())=='V2/SideWalls' else 'Furniture'
    c.set_material(i,mats[kind]);counts[kind]+=c.get_instance_count();slots+=1
 assert counts['Deck']==17 and counts['Timber']>=9 and counts['Furniture']>=7,counts
 assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
 result={'ok':True,'instances_by_finish':counts,'material_slots':slots,'material_errors':[],'texture_resolution':4096,'normal_convention':'DirectX; green not inverted','projection':'120 cm repeat, blended world projections','displacement_used':False,'source':'AssetSources/Wood067_4K'}
 (P/'Validation/wood067.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
 try:apply()
 except Exception:
  (P/'Validation/wood067.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
