import runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py')),init_globals={'refresh':globals().get('refresh',())}).items() if not k.startswith('__')})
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
  pins=[]
  for k in fields:
   if re.search(r'\b'+k+r'\b',text):
    i=u.CustomInput();i.set_editor_property('input_name',k);pins.append(i)
  x.set_editor_property('inputs',pins)
  for j,i in enumerate(pins):
   k=str(i.get_editor_property('input_name'))
   inp=M.create_material_expression(mat,getattr(u,'MaterialExpression'+fields[k]),-770,y+j*176)
   assert M.connect_material_expressions(inp,'',x,k)
  assert M.connect_material_property(x,'',prop)
 graph(code,u.MaterialProperty.MP_EMISSIVE_COLOR,0)
 return mat

sys.path.insert(0,str(root/'Tools'))
try:
 finishes=runpy.run_path(str(root/'Tools/squall.py'))['materials']
 orig=finishes['HabitatHQ']
finally:sys.path.pop(0)
code=orig.split('float3 N=')[0]+(root/'Tools/Villas.usf').read_text()+'\nfloat3 dir=-normalize(V);'+orig.rsplit('float3 dir=-normalize(V);',1)[1]
code=code.replace('.0017+.00105*driftFog','.0013+.00079*driftFog').replace('.0027*smoothstep(55.,175.,D)', '.0056*smoothstep(55.,155.,D)')
# The galleries shade each other. Keep the air above the residences, with
# less sky light scattered into the deep overhang below the inhabited drum.
code=code.replace('return lerp(airColor,col,depth);','''float shelter=smoothstep(138.,170.,p.x)*(1.-smoothstep(81.,82.,p.z));
float indirect=.71+.195*saturate(N.z+.95)+.12*max(0.,N.y);
return lerp(airColor*lerp(1.,indirect,shelter),col,depth);''')
code=code.replace('float shelter=smoothstep',(root/'Tools/TowerAir.usf').read_text()+'\nfloat shelter=smoothstep')
mapping={'Habitat':'Residences','Glazing':'LanternGlass','Cliff galleries':'Skyport','Winter gardens':'PerchVase','Western ferns':'PerchFerns','Salt coast | WindGarden':'Foreshore','Salt coast | Eaves':'Buttresses'}
terrain={'Banks':'Headland','Talus':'Salt coast | Littoral','Thrift':'Salt coast | WindGarden'}
mapping.update({'Coast | '+key:key for key in terrain})
models={}
for label,key in mapping.items():
 model=fetch('SM_'+key,'.fbx')
 assert len(model.get_editor_property('static_materials'))==1,(key,len(model.get_editor_property('static_materials')))
 opt=model.get_editor_property('nanite_settings');opt.set_editor_property('enabled',False);model.set_editor_property('nanite_settings',opt)
 if key in ('Residences','Skyport','PerchVase','Buttresses'):
  sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
  build=sm.get_lod_build_settings(model,0)
  if key in ('Residences','Buttresses'):
   build.use_mikk_t_space=True
   build.use_full_precision_u_vs=True
   build.recompute_tangents=True
   sm.set_lod_build_settings(model,0,build)
  elif build.use_mikk_t_space:
   build.use_mikk_t_space=False
   sm.set_lod_build_settings(model,0,build)
 assert E.save_loaded_asset(model,False)
 models[label]=model
mat=newmat('Villas',code)
runpy.run_path(str(root/'Tools/villa_finish.py'))['install'](u,mat)
assert not list(M.recompile_material(mat))
assert E.save_loaded_asset(mat,False)
# Re-project window spill when the Blender footprints move.
for key in ('Littoral','WindGarden','HeadlandHQ','CanopyHQ','HabitatHQ','WinterGardens'):
 base='/Game/Tideglass2/Shore/' if key in ('Littoral','WindGarden') else '/Game/TideglassV3/'
 surface=u.load_asset(base+'M_'+key)
 x=M.get_material_property_input_node(surface,u.MaterialProperty.MP_EMISSIVE_COLOR)
 if x.get_editor_property('code')!=finishes[key]:
  if 'SurfCornersSampler' in finishes[key]:
   runpy.run_path(str(root/'Tools/sky_input.py'))['connect'](u,root,surface,x,'SurfCorners')
  surface.modify();x.modify();x.set_editor_property('code',finishes[key])
  assert not list(M.recompile_material(surface))
  assert E.save_loaded_asset(surface,False)
with u.ScopedEditorTransaction('Tideglass | replace cliff residences'):
 for label,model in models.items():
  if label not in actors:
   assert label.startswith('Coast | ')
   obj=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(20000,0,-15000))
   obj.set_actor_label(label);obj.set_folder_path('Tideglass 2/Coast')
   actors[label]=obj
  a=actors[label];a.modify();c=a.static_mesh_component;c.modify()
  finish=mat if label in ('Habitat','Cliff galleries','Salt coast | Eaves') else c.get_material(0)
  if mapping[label] in terrain:finish=actors[terrain[mapping[label]]].static_mesh_component.get_material(0)
  c.set_static_mesh(model);c.set_material(0,finish)
  c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
  assert c.static_mesh==model
assert L.save_current_level()
L.editor_invalidate_viewports()
u.log('VILLAS INSTALLED')
