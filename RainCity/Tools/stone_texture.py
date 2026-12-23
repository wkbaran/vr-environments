"""Terrazzo003 stone finishes with one projection per surface and three texture samples."""
import unreal as u,json,sys,traceback
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
ROOT='/Game/Retreat/V2/Terrazzo003';assets=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary

def import_maps():
 maps={}
 for kind in ['Color','NormalDX','Roughness']:
  name='Terrazzo003_4K_PNG_'+kind;path=ROOT+'/Textures/'+name
  if not assets.does_asset_exist(path):
   t=u.AssetImportTask();t.filename=str(P/'AssetSources/Terrazzo003_4K'/('Terrazzo003_4K-PNG_'+kind+'.png'));t.destination_path=ROOT+'/Textures';t.destination_name=name
   t.automated=True;t.save=True;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
  tex=u.load_asset(path);assert tex,path
  tex.set_editor_property('srgb',kind=='Color');tex.set_editor_property('max_texture_size',4096)
  tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if kind=='NormalDX' else u.TextureCompressionSettings.TC_MASKS if kind=='Roughness' else u.TextureCompressionSettings.TC_DEFAULT)
  if kind=='NormalDX':tex.set_editor_property('flip_green_channel',False)
  assets.save_loaded_asset(tex);maps[kind]=tex
 return maps

def make_material(kind,maps,wet=False):
 name='M_Terrazzo003_'+kind;path=ROOT+'/Materials/'+name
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
 fields={'P':(pos,''),'N':(normal,'')}
 common='float3 p=(P-'+origin+')/80;float3 s=sign(N);float3 a=abs(N);'
 if kind=='Planter':
  # Derive the angle from the cylinder's radial normal, avoiding the shared ISM bounds centre.
  uvcode=common+'if(a.z>.6)return float2(p.x,p.y*s.z);return float2((atan2(N.y,N.x)/6.2831853+.5)*2,p.z*80/66);'
 else:uvcode=common+'if(a.z>=max(a.x,a.y))return float2(p.x,p.y*s.z);if(a.x>=a.y)return float2(p.y*s.x,p.z);return float2(-p.x*s.y,p.z);'
 uv=custom(uvcode,fields,u.CustomMaterialOutputType.CMOT_FLOAT2);samples={}
 for mapkind,tex in maps.items():
  e=node(u.MaterialExpressionTextureSample);e.set_editor_property('texture',tex)
  e.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_NORMAL if mapkind=='NormalDX' else u.MaterialSamplerType.SAMPLERTYPE_MASKS if mapkind=='Roughness' else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
  assert lib.connect_material_expressions(uv,'',e,'UVs');samples[mapkind]=e
 color=custom('return lerp(float3(.045,.05,.055),C,.70);',{'C':(samples['Color'],'RGB')})
 assert lib.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
 lo,span=(.24,.36) if kind=='Exposed' else (.44,.40)
 roughcode=f'return clamp({lo}+{span}*R,.24,.88);'
 roughfields={'R':(samples['Roughness'],'R')}
 if wet:
  roughfields.update({'P':(pos,''),'N':(normal,'')})
  roughcode='float pool=smoothstep(.30,.75,.5+.25*sin(P.x*.019+sin(P.y*.013))+.25*sin(P.y*.027));return lerp(.40+.30*R,.17+.10*R,pool*saturate(N.z));'
 rough=custom(roughcode,roughfields,u.CustomMaterialOutputType.CMOT_FLOAT1)
 assert lib.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
 nfields={'N':(normal,''),'T':(samples['NormalDX'],'RGB')}
 common='T=normalize(float3(T.xy*.15,T.z));float3 s=sign(N),a=abs(N);'
 if kind=='Planter':
  code=common+'if(a.z>.6)return normalize(float3(T.x,T.y*s.z,T.z*s.z));float3 radial=normalize(float3(N.xy,0));float3 tangent=float3(-radial.y,radial.x,0);return normalize(radial*T.z+tangent*T.x+float3(0,0,T.y));'
 else:code=common+'if(a.z>=max(a.x,a.y))return normalize(float3(T.x,T.y*s.z,T.z*s.z));if(a.x>=a.y)return normalize(float3(T.z*s.x,T.x*s.x,T.y));return normalize(float3(-T.x*s.y,T.z*s.y,T.y));'
 if wet:
  time=node(u.MaterialExpressionTime);nfields.update({'P':(pos,''),'Time':(time,'')})
  code='float2 q=frac(P.xy/26)-.5;float d=length(q);float phase=frac(Time*.8+frac(sin(dot(floor(P.xy/26),float2(12.9,78.2)))*43758.5));float ring=exp(-pow((d-phase*.65)/.045,2))*(1-phase)*.025;T.xy+=normalize(q+.0001)*ring*saturate(N.z);'+code
 n=custom(code,nfields);assert lib.connect_material_property(n,'',u.MaterialProperty.MP_NORMAL)
 errors=list(lib.recompile_material(mat));assert not errors,(name,errors);assets.save_loaded_asset(mat);return mat

def apply():
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
 for folder in ['Textures','Materials']:assets.make_directory(ROOT+'/'+folder)
 maps=import_maps();mats={k:make_material(k,maps) for k in ['Sheltered','Exposed','Planter']}
 counts={k:0 for k in mats};changes=[]
 for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  folder=str(a.get_folder_path())
  if folder not in ['V2/Lounge','V2/Platform','V2/Plants']:continue
  for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
   used=False
   for i in range(c.get_num_materials()):
    old=c.get_material(i)
    if not old or not (old.get_name()=='M_CharcoalStone' or old.get_name().startswith('M_Terrazzo003_')):continue
    kind='Planter' if folder=='V2/Plants' else 'Exposed' if folder=='V2/Platform' else 'Sheltered'
    c.set_material(i,mats[kind]);used=True
   if used:counts[kind]+=c.get_instance_count();changes.append(a.get_actor_label())
 assert counts=={'Sheltered':3,'Exposed':1,'Planter':4},counts
 assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
 result={'ok':True,'instances':counts,'actors':changes,'texture_resolution':4096,'repeat_cm':80,'normal_strength':.15,'color_contrast':.70,'texture_samples_per_material':3,'material_errors':[],'geometry_changed':False}
 (P/'Validation/terrazzo003.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
 try:apply()
 except Exception:
  (P/'Validation/terrazzo003.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
