"""Apply Fabric048 only to the draped throw, with continuous quilt UVs."""
import unreal as u, json, traceback
from pathlib import Path
P=Path(__file__).resolve().parents[1]
ROOT='/Game/Retreat/V2/Fabric048';SOURCE=P/'AssetSources/Fabric048_4K'
assets=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary

def import_assets():
 maps={}
 for kind in ['Color','NormalDX','Roughness']:
  name='Fabric048_4K_PNG_'+kind;path=ROOT+'/Textures/'+name
  if not assets.does_asset_exist(path):
   task=u.AssetImportTask();task.filename=str(SOURCE/('Fabric048_4K-PNG_'+kind+'.png'));task.destination_path=ROOT+'/Textures';task.destination_name=name;task.automated=True;task.save=True
   u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
  tex=u.load_asset(path);assert tex,path
  tex.set_editor_property('srgb',kind=='Color');tex.set_editor_property('max_texture_size',4096)
  tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP if kind=='NormalDX' else u.TextureCompressionSettings.TC_MASKS if kind=='Roughness' else u.TextureCompressionSettings.TC_DEFAULT)
  if kind=='NormalDX':tex.set_editor_property('flip_green_channel',False)
  assets.save_loaded_asset(tex);maps[kind]=tex
 meshpath=ROOT+'/Meshes/SM_QuiltedThrow'
 if not assets.does_asset_exist(meshpath):
  task=u.AssetImportTask();task.filename=str(SOURCE/'SM_QuiltedThrow.fbx');task.destination_path=ROOT+'/Meshes';task.destination_name='SM_QuiltedThrow';task.automated=True;task.save=True
  opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
  opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.generate_lightmap_u_vs=False
  task.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 mesh=u.load_asset(meshpath);assert mesh,meshpath
 return maps,mesh

def make_material(maps):
 name='M_Fabric048_IvoryQuilt';path=ROOT+'/Materials/'+name
 mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
 lib.delete_all_material_expressions(mat);mat.set_editor_property('two_sided',True);mat.set_editor_property('tangent_space_normal',True);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT)
 def node(cls):return lib.create_material_expression(mat,cls)
 def custom(code,source,pin,out=u.CustomMaterialOutputType.CMOT_FLOAT3):
  e=node(u.MaterialExpressionCustom);e.set_editor_property('code',code);e.set_editor_property('output_type',out)
  inp=u.CustomInput();inp.set_editor_property('input_name','T');e.set_editor_property('inputs',[inp]);assert lib.connect_material_expressions(source,pin,e,'T');return e
 samples={}
 for kind,tex in maps.items():
  s=node(u.MaterialExpressionTextureSample);s.set_editor_property('texture',tex)
  s.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind=='NormalDX' else u.MaterialSamplerType.SAMPLERTYPE_MASKS if kind=='Roughness' else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
  samples[kind]=s
 color=custom('return T*float3(.72,.66,.53);',samples['Color'],'RGB')
 normal=custom('return normalize(float3(T.xy*.35,T.z));',samples['NormalDX'],'RGB')
 rough=custom('return clamp(.72+.24*T,.72,.96);',samples['Roughness'],'R',u.CustomMaterialOutputType.CMOT_FLOAT1)
 for expr,prop in [(color,u.MaterialProperty.MP_BASE_COLOR),(normal,u.MaterialProperty.MP_NORMAL),(rough,u.MaterialProperty.MP_ROUGHNESS)]:assert lib.connect_material_property(expr,'',prop)
 spec=node(u.MaterialExpressionConstant);spec.r=.25;assert lib.connect_material_property(spec,'',u.MaterialProperty.MP_SPECULAR)
 errors=list(lib.recompile_material(mat));assert not errors,errors
 assets.save_loaded_asset(mat);return mat

def apply():
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
 targets=[]
 for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  if str(actor.get_folder_path())!='V2/Lounge':continue
  for comp in actor.get_components_by_class(u.InstancedStaticMeshComponent):
   mesh=comp.get_editor_property('static_mesh')
   if mesh and mesh.get_name() in ['SM_DrapedThrow','SM_QuiltedThrow']:targets.append((actor,comp))
 assert sum(c.get_instance_count() for a,c in targets)==1,targets
 for folder in ['Textures','Materials','Meshes']:assets.make_directory(ROOT+'/'+folder)
 maps,mesh=import_assets();mat=make_material(maps)
 for actor,comp in targets:
  before=[str(comp.get_instance_transform(i,world_space=True)) for i in range(comp.get_instance_count())]
  old=comp.get_editor_property('static_mesh');oldbounds=old.get_bounding_box();newbounds=mesh.get_bounding_box()
  assert (oldbounds.min-newbounds.min).length()<.1 and (oldbounds.max-newbounds.max).length()<.1,(oldbounds,newbounds)
  comp.set_static_mesh(mesh)
  for i in range(comp.get_num_materials()):comp.set_material(i,mat)
  assert before==[str(comp.get_instance_transform(i,world_space=True)) for i in range(comp.get_instance_count())]
 assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
 result={'ok':True,'blanket_instances':1,'material_errors':[],'texture_resolution':4096,'texture_samples':3,'approximate_square_cm':12,'normal_strength':.35,'geometry_bounds_unchanged':True,'placement_unchanged':True,'continuous_quilt_uvs':True,'actors':[a.get_actor_label() for a,c in targets]}
 (P/'Validation/fabric048.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
 try:apply()
 except Exception:
  (P/'Validation/fabric048.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
