"""Fabric026 for upholstery only. Preserve the original palette and source images."""
import unreal as u,json,sys,traceback
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
ROOT='/Game/Retreat/V2/Fabric026';assets=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary
PALETTE={'Garnet':(.92,.07,.105),'Rust':(.95,.31,.12),'Teal':(.055,.32,.32)}

def import_maps():
 maps={}
 for kind in ['Color','NormalDX','Roughness']:
  name='Fabric026_8K_PNG_'+kind;path=ROOT+'/Textures/'+name
  if not assets.does_asset_exist(path):
   t=u.AssetImportTask();t.filename=str(P/'AssetSources/Fabric026_8K'/('Fabric026_8K-PNG_'+kind+'.png'));t.destination_path=ROOT+'/Textures';t.destination_name=name
   t.automated=True;t.save=True;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
  tex=u.load_asset(path);assert tex,path
  tex.set_editor_property('srgb',kind=='Color');tex.set_editor_property('max_texture_size',4096)
  tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if kind=='NormalDX' else u.TextureCompressionSettings.TC_MASKS if kind=='Roughness' else u.TextureCompressionSettings.TC_DEFAULT)
  if kind=='NormalDX':tex.set_editor_property('flip_green_channel',False)
  assets.save_loaded_asset(tex);maps[kind]=tex
 return maps

def make_material(kind,maps,loose=False):
 name='M_Fabric026_'+kind;path=ROOT+'/Materials/'+name
 mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
 lib.delete_all_material_expressions(mat);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT);mat.set_editor_property('tangent_space_normal',False)
 def node(cls):return lib.create_material_expression(mat,cls)
 def custom(code,fields,out=u.CustomMaterialOutputType.CMOT_FLOAT3):
  e=node(u.MaterialExpressionCustom);e.set_editor_property('code',code);e.set_editor_property('output_type',out)
  inputs=[]
  for key in fields:
   i=u.CustomInput();i.set_editor_property('input_name',key);inputs.append(i)
  e.set_editor_property('inputs',inputs)
  for key,(source,pin) in fields.items():assert lib.connect_material_expressions(source,pin,e,key)
  return e
 import basin_mood
 origin='float3('+','.join(str(v*100) for v in basin_mood.profile()['terrace_offset_m'])+')'
 pos=node(u.MaterialExpressionWorldPosition);normal=node(u.MaterialExpressionVertexNormalWS)
 if loose:
  # Project the weave in the moving shell's own frame.
  def transform(src,cls,source,dest):
   t=node(cls);t.set_editor_property('transform_source_type',source);t.set_editor_property('transform_type',dest)
   assert lib.connect_material_expressions(src,'',t,'');return t
  pt=u.MaterialPositionTransformSource;vs=u.MaterialVectorCoordTransformSource;vt=u.MaterialVectorCoordTransform
  pos=transform(pos,u.MaterialExpressionTransformPosition,pt.TRANSFORMPOSSOURCE_WORLD,pt.TRANSFORMPOSSOURCE_LOCAL)
  normal=transform(normal,u.MaterialExpressionTransform,vs.TRANSFORMSOURCE_WORLD,vt.TRANSFORM_LOCAL)
 fields={'P':(pos,''),'N':(normal,'')}
 common='float3 p=(P-'+origin+')/30;float3 s=sign(N);'
 if loose:common='float3 p=P*float3(.52,.50,.25)/30;float3 s=sign(N);'
 uvs=[custom(common+code,fields,u.CustomMaterialOutputType.CMOT_FLOAT2) for code in ['return float2(p.y*s.x,p.z);','return float2(-p.x*s.y,p.z);','return float2(p.x,p.y*s.z);']]
 samples={}
 for mapkind,tex in maps.items():
  samples[mapkind]=[]
  for uv in uvs:
   s=node(u.MaterialExpressionTextureSample);s.set_editor_property('texture',tex)
   s.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_NORMAL if mapkind=='NormalDX' else u.MaterialSamplerType.SAMPLERTYPE_MASKS if mapkind=='Roughness' else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
   assert lib.connect_material_expressions(uv,'',s,'UVs');samples[mapkind].append(s)
 weights='float3 w=pow(abs(N),6);w/=max(dot(w,1),.0001);'
 def sample_fields(kind):return {'N':(normal,''),**{k:(v,'RGB') for k,v in zip(['A','B','C'],samples[kind])}}
 tint='float3('+','.join(str(v) for v in PALETTE[kind])+')'
 # Red-channel luminance retains the source weave without contaminating teal/rust.
 color=custom(weights+'float tone=clamp((A.r*w.x+B.r*w.y+C.r*w.z)*1.55,.015,.75);return lerp(.32,tone,.55)*'+tint+';',sample_fields('Color'))
 assert lib.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
 rough=custom(weights+'return clamp(.65+.30*(A.r*w.x+B.r*w.y+C.r*w.z),.65,.98);',sample_fields('Roughness'),u.CustomMaterialOutputType.CMOT_FLOAT1)
 assert lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
 code=weights+'''float3 s=sign(N);A=normalize(float3(A.xy*.10,A.z));B=normalize(float3(B.xy*.10,B.z));C=normalize(float3(C.xy*.10,C.z));
float3 nx=float3(A.z*s.x,A.x*s.x,A.y),ny=float3(-B.x*s.y,B.z*s.y,B.y),nz=float3(C.x,C.y*s.z,C.z*s.z);
return normalize(nx*w.x+ny*w.y+nz*w.z);'''
 n=custom(code,sample_fields('NormalDX'))
 if loose:n=transform(n,u.MaterialExpressionTransform,vs.TRANSFORMSOURCE_LOCAL,vt.TRANSFORM_WORLD)
 assert lib.connect_material_property(n,'',u.MaterialProperty.MP_NORMAL)
 spec=node(u.MaterialExpressionConstant);spec.r=.25;assert lib.connect_material_property(spec,'',u.MaterialProperty.MP_SPECULAR)
 errors=list(lib.recompile_material(mat));assert not errors,(name,errors);assets.save_loaded_asset(mat);return mat

def apply():
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
 for folder in ['Textures','Materials']:assets.make_directory(ROOT+'/'+folder)
 maps=import_maps();mats={k:make_material(k,maps) for k in PALETTE}
 previous={'M_GarnetUpholstery':'Garnet','M_RustCushions':'Rust','M_TealCushions':'Teal',**{'M_Fabric026_'+k:k for k in PALETTE}}
 counts={k:0 for k in PALETTE};changed=[]
 for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  if str(actor.get_folder_path())!='V2/Lounge':continue
  for c in actor.get_components_by_class(u.InstancedStaticMeshComponent):
   mesh=c.static_mesh
   if not mesh:continue
   allowed=mesh.get_name() in ['SM_TailoredCushion','SM_PlumpPillow']
   # Upholstered sofa bases share rounded joinery geometry with unrelated props.
   allowed|=mesh.get_name()=='SM_RoundedJoinery' and actor.get_actor_label()=='Lounge · red · RoundedJoinery'
   if not allowed:continue
   kinds=set()
   for i in range(c.get_num_materials()):
    old=c.get_material(i);key=previous.get(old.get_name()) if old else None
    if key:c.set_material(i,mats[key]);kinds.add(key)
   for key in kinds:counts[key]+=c.get_instance_count()
   if kinds:changed.append(actor.get_actor_label())
 assert counts['Garnet']==27 and counts['Rust']==3 and counts['Teal']==3,counts
 assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
 result={'ok':True,'upholstery_instances':counts,'actors':changed,'material_errors':[],'source_resolution':8192,'runtime_texture_limit':4096,'physical_repeat_cm':30,'normal_strength':.10,'blanket_rug_books_unchanged':True}
 (P/'Validation/fabric026.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
 try:apply()
 except Exception:
  (P/'Validation/fabric026.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
