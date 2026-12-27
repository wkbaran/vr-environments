"""Stage local weather materials before the small, reversible map edit.
In a clean, stopped Tideglass2 editor run with activate=False first. To bind
the compiled materials run again with activate=True. Re-run the first step
after shader edits. The inherited Retreat and V3 materials stay untouched.
"""
import runpy
from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[1]
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
D=u.EditorLoadingAndSavingUtils
assert root.name=='Tideglass2' and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert not editor.get_game_world() and editor.get_editor_world().get_path_name().endswith('/L_Tideglass2.L_Tideglass2')
assert not D.get_dirty_map_packages() and not D.get_dirty_content_packages()
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
M,E=u.MaterialEditingLibrary,u.EditorAssetLibrary
lib=runpy.run_path(str(root/'Tools/coastal_rain.py'))
dst='/Game/Tideglass2/Weather/'
v3='/Game/TideglassV3/M_Perch'
def setp(x,**values):
 for k,v in values.items():x.set_editor_property(k,v)
 return x
def expr(name,x,y,**kw):
 return setp(M.create_material_expression(mat,getattr(u,'MaterialExpression'+name),x,y),**kw)
def send(a,b,k):
 assert M.connect_material_expressions(a,'',b,k),k
def prop(name):
 return getattr(u.MaterialProperty,'MP_'+name)
def link(a,key):
 assert M.connect_material_property(a,'',prop(key)),key
def custom(code,pins,size,y):
 e=expr('Custom',-410,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)),
        inputs=[setp(u.CustomInput(),input_name=name) for name in pins])
 for k,node in pins.items():send(node,e,k)
 return e
def build(vertex,alpha,tint):
 M.delete_all_material_expressions(mat)
 mat.set_editor_property('num_customized_u_vs',2)
 uv=expr('TextureCoordinate',-1250,300)
 pins=dict(P=expr('WorldPosition',-1250,-250,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),
           N=expr('VertexNormalWS',-1250,-50),C=expr('VertexColor',-1250,100),UV=uv,T=expr('Time',-1250,500))
 link(custom(vertex+'\nreturn pos-local;',pins,3,240),'WORLD_POSITION_OFFSET')
 link(custom(vertex+'\nreturn float2(alpha,phase);',pins,2,590),'CUSTOMIZED_U_VS1')
 state=expr('TextureCoordinate',-1020,800,coordinate_index=1)
 link(custom(alpha,dict(UV=uv,State=state),1,0),'OPACITY')
 link(custom(tint,{},3,-250),'EMISSIVE_COLOR')
def glass():
 # Preserve the V3 reflection code, which includes its own milled edge.
 base=M.get_material_property_input_node(u.load_asset(v3+'Glass'),prop('EMISSIVE_COLOR')).get_editor_property('code')
 assert base.count('return float3(.18,.31,.36)')==1
 code=base.replace('return float3(.18,.31,.36)',lib['pane']+'\nreturn glassRain+float3(.18,.31,.36)')
 M.delete_all_material_expressions(mat)
 pins=dict(P=expr('WorldPosition',-1100,0),UV=expr('TextureCoordinate',-1100,170),
           V=expr('CameraVectorWS',-1100,340),T=expr('Time',-1100,510))
 for i,k in enumerate(('Dry','StartDry','SwitchTime')):
  pins[k]=expr('ScalarParameter',-1100,680+190*i,parameter_name='SaltGarden_'+k,
               use_custom_primitive_data=True,primitive_data_index=8+i)
 link(custom(code,pins,3,0),'EMISSIVE_COLOR')
 link(expr('Constant',-410,500,r=1.),'OPACITY')
def gutter():
 base=M.get_material_property_input_node(u.load_asset(v3+'GutterWater'),prop('BASE_COLOR')).get_editor_property('code')
 assert 'float rain=saturate(RainAmount);' in base
 node=M.get_material_property_input_node(mat,prop('BASE_COLOR'))
 node.modify()
 node.set_editor_property('code',base.split('float rain=saturate(RainAmount);')[0]+lib['gutter'])
assets=[]
entries=lib['materials']+[('Perch Glass','PerchGlass',None,None,None),('Perch GutterWater','PerchGutterWater',None,None,None)]
activate=globals().get('activate',False)
for label,key,vertex,alpha,tint in entries:
 actor=actors[label]
 c=actor.static_mesh_component
 old=c.get_material(0)
 assert old.get_name()=='M_'+key
 path=dst+'M_'+key
 if not E.does_asset_exist(path):
  assert not activate
  mat=E.duplicate_asset(old.get_path_name().split('.')[0],path)
 else:mat=u.load_asset(path)
 assert mat and mat.get_path_name().split('.')[0]==path
 if not activate:
  mat.modify()
  if vertex:build(vertex,alpha,tint)
  elif key=='PerchGlass':glass()
  else:gutter()
  errors=list(M.recompile_material(mat))
  assert not errors,(key,errors)
  assert E.save_loaded_asset(mat,False)
 assets.append((actor,c,mat))
if activate:
 with u.ScopedEditorTransaction('Tideglass2 | local rain and canopy runoff'):
  for actor,c,mat in assets:
   actor.modify()
   c.modify()
   c.set_material(0,mat)
   # TerracePanel routes wetness to all SaltFoliage surfaces, including
   # the villas. The glass reads the same CPD but never gets plant WPO.
   if actor.get_actor_label()=='Perch Glass' and not actor.actor_has_tag('SaltFoliage'):
    actor.set_editor_property('tags',list(actor.tags)+[u.Name('SaltFoliage')])
  assert all(c.get_material(0)==m for a,c,m in assets)
  assert level.save_current_level()
level.editor_invalidate_viewports()
