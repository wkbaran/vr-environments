"""Rebuild the public storm, fire and tea materials. Run storm_probe first."""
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
dst='/Game/Tideglass2/Storm/'
import sys
sys.path.insert(0,str(root/'Tools'))
import storm_field,coast_tea
A=u.get_editor_subsystem(u.EditorActorSubsystem)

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
 pins['RainAmount']=expr('ScalarParameter',-1340,660,parameter_name='RainAmount',default_value=1.)
 pins['DrainAge']=expr('ScalarParameter',-1340,820,parameter_name='DrainAge',default_value=-1.)
 if 'Sector' in vertex:pins['Sector']=expr('Constant',-1340,980,r=sector)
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
 code=code.replace('float3 tint=lerp(float3(.46,.68,.81),float3(1.13,.48,.096),fire);','float3 tint=lerp(float3(.46,.68,.81),float3(1.13,.48,.096),fire*Burner);')
 code=code.replace('return glassRain+',"""float3 reflected=reflect(-normalize(V),n);
float wood=pow(saturate(dot(reflected,normalize(float3(79.,189.,68.)-rel))),260.);
float lantern=pow(saturate(dot(reflected,normalize(float3(-28.,30.,66.)-rel))),390.);
return Burner*wood*float3(.115,.034,.006)+LampGain*lantern*float3(.054,.032,.012)+glassRain+""")
 M.delete_all_material_expressions(mat)
 pins=dict(P=expr('WorldPosition',-1100,0),UV=expr('TextureCoordinate',-1100,170),
           V=expr('CameraVectorWS',-1100,340),T=expr('Time',-1100,510))
 for j,name in enumerate(('Burner','LampGain')):
  pins[name]=expr('ScalarParameter',-1100,1400+j*180,parameter_name=name,default_value=1.)
 for i,k in enumerate(('Dry','StartDry','SwitchTime')):
  pins[k]=expr('ScalarParameter',-1100,680+190*i,parameter_name='SaltGarden_'+k,
               use_custom_primitive_data=True,primitive_data_index=8+i)
 link(custom(code,pins,3,0),'EMISSIVE_COLOR')
 link(expr('Constant',-410,500,r=1.),'OPACITY')
def start(key,src):
 global mat
 path=dst+'M_'+key
 mat=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(src.get_path_name().split('.')[0],path)
 assert mat,key
 mat.modify()
def finish():
 errors=list(M.recompile_material(mat))
 assert not errors,errors
 assert E.save_loaded_asset(mat,False)
 return mat
def heat(key):
 start(key, u.load_asset(v3+key))
 n=M.get_material_property_input_node(mat,prop('EMISSIVE_COLOR'))
 n.modify()
 code=n.get_editor_property('code')
 if 'CoalHeat' not in code:
  pins=list(n.get_editor_property('inputs'))
  pins.append(setp(u.CustomInput(),input_name='CoalHeat'))
  n.set_editor_property('inputs',pins)
  send(expr('ScalarParameter',-1200,1740,parameter_name='CoalHeat',default_value=1.),n,'CoalHeat')
  if key=='Ember':
   code=code.replace('return coal+', 'return coal+CoalHeat*(').rstrip().rstrip(';')+');'
  else:
   code=code.replace('float heat=1.-smoothstep(.11,.505,length(q));','float heat=CoalHeat*(1.-smoothstep(.11,.505,length(q)));')
  assert 'CoalHeat' in code
  n.set_editor_property('code',code)
 return finish()
jobs={}
for label,key,vertex,alpha,tint in lib['materials']:
 for sector in ([0,-1,1] if key=='SilverRain' else [0]):
  name=label+{-1:' west',1:' east',0:''}[sector]
  start(key+{-1:'West',1:'East',0:''}[sector],u.load_asset('/Game/Tideglass2/Weather/M_'+key))
  build(storm_field.field(label,vertex),alpha,tint)
  jobs[name]=finish()
start('StormGlass',u.load_asset('/Game/Tideglass2/Weather/M_PerchGlass'))
glass()
jobs['Perch Glass']=finish()
for key in ['Ember','Charcoal']:jobs['Perch '+key]=heat(key)
tea=coast_tea.install()
jobs['Perch Tea']=tea['Tea']
jobs['Perch Ceramic']=tea['Pot']
with u.ScopedEditorTransaction('Tideglass2 | sheltered storm, fire and tray'):
 for label,m in jobs.items():
  if label not in actors:
   assert label in ['Rain depth layers west','Rain depth layers east']
   a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(20000,0,-15000),u.Rotator(yaw=-90 if label.endswith('west') else 90))
   a.set_actor_label(label)
   a.set_editor_property('tags',[u.Name('StormBand')])
   c=a.static_mesh_component
   c.set_static_mesh(actors['Rain depth layers'].static_mesh_component.static_mesh)
   c.set_mobility(u.ComponentMobility.STATIC)
   c.set_collision_profile_name('NoCollision')
   c.set_cast_shadow(False)
  else:
   a=actors[label]; c=a.static_mesh_component
  a.modify();c.modify()
  c.set_material(0,m)
  if label.startswith('Rain depth'):c.set_editor_property('bounds_scale',2.)
  print('STORM ASSIGNED',label,m.get_name())
 assert level.save_current_level()
print('STORM COMPLETE')
