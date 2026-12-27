"""Run with UnrealEditor-Cmd -run=pythonscript in the standalone Tideglass2 project."""
import unreal as u,sys,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='Tideglass2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
sys.path.insert(0,str(root/'Tools'))
import squall as s
assert Path(s.__file__).resolve().parent==root/'Tools'
level='/Game/Tideglass2/Maps/L_Tideglass2'
W=u.get_editor_subsystem(u.UnrealEditorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
dst='/Game/Tideglass2/Shore'
assert not W.get_game_world() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
assert L.load_level(level) and W.get_editor_world().get_path_name().split('.')[0]==level
assert not any(p.get_path_name().startswith('/Game/') for p in u.EditorLoadingAndSavingUtils.get_dirty_content_packages())
def fetch(name,ext):
 path=dst+'/'+name
 if not E.does_asset_exist(path) or '-RefreshShore' in u.SystemLibrary.get_command_line():
  task=u.AssetImportTask();task.filename=str(root/'Art'/(name+ext));task.destination_path=dst;task.destination_name=name
  task.automated=True;task.save=True;task.replace_existing=True;task.replace_existing_settings=True
  if ext=='.fbx':
   opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False
   opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
   data=opt.static_mesh_import_data;data.combine_meshes=True;data.auto_generate_collision=False;data.generate_lightmap_u_vs=False
   data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
   task.options=opt
  T.import_asset_tasks([task])
 asset=u.load_asset(path);assert asset,name
 return asset
def newmat(key,code):
 name='M_'+key
 mat=u.load_asset(dst+'/'+name) if E.does_asset_exist(dst+'/'+name) else T.create_asset(name,dst,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(mat)
 mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 mat.set_editor_property('two_sided',True)
 def graph(text,prop,y):
  x=M.create_material_expression(mat,u.MaterialExpressionCustom,-370,y)
  x.set_editor_property('code',text);x.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
  fields={'P':'WorldPosition','T':'Time','UV':'TextureCoordinate','SlopeNormal':'PixelNormalWS','V':'CameraVectorWS','Stone':'TextureObject'}
  weather={'Dry':8,'StartDry':9,'SwitchTime':10,'Still':11}
  if key=='WindGarden':
   fields.update(dict.fromkeys(weather,'ScalarParameter'))
  pins=[]
  for k in fields:
   if re.search(r'\b'+k+r'\b',text):
    i=u.CustomInput();i.set_editor_property('input_name',k);pins.append(i)
  x.set_editor_property('inputs',pins)
  for j,i in enumerate(pins):
   k=str(i.get_editor_property('input_name'))
   inp=M.create_material_expression(mat,getattr(u,'MaterialExpression'+fields[k]),-770,y+j*176)
   if k=='Stone':inp.set_editor_property('texture',tex)
   if k in weather:
    inp.set_editor_property('parameter_name','SaltGarden_'+k)
    inp.set_editor_property('use_custom_primitive_data',True)
    inp.set_editor_property('primitive_data_index',weather[k])
   assert M.connect_material_expressions(inp,'',x,k)
  assert M.connect_material_property(x,'',prop)
 graph(code,u.MaterialProperty.MP_EMISSIVE_COLOR,0)
 if key=='WindGarden':graph(s.garden_wpo,u.MaterialProperty.MP_WORLD_POSITION_OFFSET,1200)
 return mat
tex=fetch('T_Littoral','.jpg')
for key,code in s.materials.items():
 if key=='CanopyHQ':continue # apply_botany wires both weather expressions
 u.log('SHORE '+key)
 if key in ('Littoral','WindGarden','Eaves'):
  mesh=fetch('SM_'+key,'.fbx')
  settings=mesh.get_editor_property('nanite_settings');settings.set_editor_property('enabled',False);mesh.set_editor_property('nanite_settings',settings)
  u.log('SHORE bounds '+str(mesh.get_bounds()))
  assert mesh.get_bounds().sphere_radius>1000
  mat=newmat(key,code)
  label='Salt coast | '+key
  existing=[a for a in A.get_all_level_actors() if a.get_actor_label()==label]
  assert len(existing)<=1
  a=existing[0] if existing else A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(20000,0,-15000))
  a.set_actor_label(label);a.set_folder_path('Tideglass 2/Coast')
  c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,mat);c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision')
  assert E.save_loaded_asset(mesh,False)
 else:
  mat=u.load_asset('/Game/TideglassV3/M_'+key)
  x=M.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
  assert isinstance(x,u.MaterialExpressionCustom)
  x.modify();x.set_editor_property('code',code)
  if key=='CloudbankV3':
   import runpy
   runpy.run_path(str(root/'Tools/sky_input.py'))['connect'](u,root,mat,x)
  if key=='HeadlandHQ':
   pins=list(x.get_editor_property('inputs'))
   if 'Fault' not in [str(i.get_editor_property('input_name')) for i in pins]:
    pin=u.CustomInput();pin.set_editor_property('input_name','Fault')
    x.set_editor_property('inputs',pins+[pin])
    texnode=M.create_material_expression(mat,u.MaterialExpressionTextureObject,-810,1580)
    texnode.set_editor_property('texture',fetch('T_Fault','.jpg'))
    assert M.connect_material_expressions(texnode,'',x,'Fault')
  if key=='SpindriftHQ':
   x=M.get_material_property_input_node(mat,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
   x.modify();x.set_editor_property('code',s.spray_wpo)
 errors=list(M.recompile_material(mat))
 assert not errors,(key,errors)
 assert E.save_loaded_asset(mat,False)
assert L.save_current_level()
if E.does_asset_exist('/Game/Tideglass2/Villas/SM_Residences'):
 import runpy
 refresh=['Residences','Skyport','LanternGlass','Buttresses','PerchFerns','PerchVase','Foreshore','TidalShelf','ShelfShared','CanopyShared','Shelf','SpindriftHQ','Banks','Talus','Thrift'] if '-RefreshShore' in u.SystemLibrary.get_command_line() else []
 if refresh:refresh.extend(['Upland','Tendrils','Wool','CoveStone','CoveTimber','CoveMetal','CoveGlow','FireCharcoal','FireEmber'])
 for script in ('apply_villas.py','apply_tides.py','apply_botany.py','apply_roof.py','apply_fire.py','apply_patina.py','apply_upland.py'):
  runpy.run_path(str(root/'Tools'/script),init_globals={'refresh':refresh})
 if (root/'Art/Visible/counts.json').exists():
  runpy.run_path(str(root/'Tools/apply_cape_bake.py'),init_globals={'refresh':['Visible'] if refresh else []})
u.log('SHORE COMPLETE')
