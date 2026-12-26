"""UE 5.9 Python commandlet. Only generate in a clean staging project."""
import unreal as u
import json
from pathlib import Path
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
root=Path(__file__).resolve().parents[1]
assert project==root,project
base='/Game/Verdant/'
out=root/'Saved/Exchange'
scene=json.loads((out/'scene.json').read_text())

E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def asset(file,group,opts=None):
 dst=base+group
 name=dst+'/'+file.stem
 if not E.does_asset_exist(name):
  task=prop(u.AssetImportTask(),filename=str(file),destination_path=dst,automated=True,replace_existing=False,save=True)
  if opts:
   prop(task,options=opts,factory=u.FbxFactory())
  tools.import_asset_tasks([task])
  print('VERDANT IMPORT',name,task.get_editor_property('imported_object_paths')[:3])
 obj=u.load_asset(name)
 assert obj,name
 return obj
atlas=asset(out/'T_CloudForest.tga','Textures')
assert isinstance(atlas,u.Texture2D)
assert E.save_loaded_asset(atlas,False)
# The coating maps are local. Keep the absorbed colour in sRGB, the data linear.
for stem in ('Board_Color','Board_Roughness','Board_NormalDX','Basket_Color','Basket_Roughness','Basket_NormalDX',
             'fern_02_nor_gl','fern_02_rough','shrub_04_nor_gl','Cascade_diff','Cascade_rough','Cascade_nor_gl'):
 path=root/'Saved/Finishes'/('T_'+stem+'.png')
 tex=asset(path,'Textures')
 normal=stem.endswith(('NormalDX','nor_gl'))
 colour=stem.endswith(('Color','_diff'))
 settings=u.TextureCompressionSettings
 prop(tex,srgb=colour,compression_settings=settings.TC_NORMALMAP if normal else settings.TC_BC7 if colour else settings.TC_MASKS,
      flip_green_channel=stem.endswith('nor_gl'),mip_gen_settings=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
 assert E.save_loaded_asset(tex,False)
 print('VERDANT FINISH MAP',stem,tex.get_editor_property('srgb'))
meshes={}
for key in scene['stats']:
 opts=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
 prop(opts.get_editor_property('static_mesh_import_data'),combine_meshes=True,auto_generate_collision=key=='Pillow',generate_lightmap_u_vs=False,build_nanite=False)
 mesh=asset(out/('SM_'+key+'.fbx'),'Meshes',opts)
 assert isinstance(mesh,u.StaticMesh)
 bound=mesh.get_bounds()
 print('VERDANT BOUNDS',key,bound.origin,bound.box_extent)
 meshes[key]=mesh

sms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
p=meshes['Pillow']
if sms and not sms.get_simple_collision_count(p):
 assert sms.add_simple_collisions(p,u.ScriptCollisionShapeType.BOX)>=0
 assert E.save_loaded_asset(p,False)
for bus in ('BasinRain','RunoffWest'):
 snd=asset(out/'Falls'/('A_'+bus+'.wav'),'Audio/Falls')
 assert isinstance(snd,u.SoundWave)
 prop(snd,looping=True)
 assert E.save_loaded_asset(snd,False)
 print('VERDANT FALLS',snd.get_path_name(),snd.get_editor_property('duration'))
import runpy
storm=runpy.run_path(str(root/'Tools/import_storm.py'),run_name='__main__')
storm['asset'](out/'T_Patina.tga','Textures')
print('IMPORTED VERDANT')
