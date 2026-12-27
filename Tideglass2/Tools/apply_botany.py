"""Apply the targeted plant and throw pass in a stopped, clean Tideglass2 editor."""
import runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py')),init_globals={'refresh':globals().get('refresh',())}).items() if not k.startswith('__')})
sys.path.insert(0,str(root/'Tools'))
try:s=runpy.run_path(str(root/'Tools/squall.py'))
finally:sys.path.pop(0)
r=s['botany']
sub={'Perch Fern':'Tendrils','Perch Throw':'Wool'}
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
assets={}
for label,name in sub.items():
 mesh=fetch('SM_'+name,'.fbx')
 count=sm.get_num_uv_channels(mesh,0)
 assert count>=(3 if label=='Perch Fern' else 2),(name,count)
 ns=mesh.get_editor_property('nanite_settings')
 ns.set_editor_property('enabled',False)
 mesh.set_editor_property('nanite_settings',ns)
 assert E.save_loaded_asset(mesh,False)
 assets[label]=mesh
controls={'Dry':8,'StartDry':9,'SwitchTime':10,'Still':11}
types={'Bend':'TextureCoordinate','Blade':'TextureCoordinate','UV':'TextureCoordinate','Stem':'TextureCoordinate','P':'WorldPosition','N':'PixelNormalWS','V':'CameraVectorWS','T':'Time'}
def graph(mat,key,code):
 prop=getattr(u.MaterialProperty,'MP_'+key)
 node=M.get_material_property_input_node(mat,prop)
 if not isinstance(node,u.MaterialExpressionCustom):
  node=M.create_material_expression(mat,u.MaterialExpressionCustom,-500,1780)
 node.modify()
 pins=list(node.get_editor_property('inputs'))
 fields=[str(pin.get_editor_property('input_name')) for pin in pins]
 extra=[]
 for name in list(types)+list(controls):
  if name=='N' and mat.get_name()=='M_Villas':continue
  if name in fields or not re.search(r'\b'+name+r'\b',code):continue
  pin=u.CustomInput();pin.set_editor_property('input_name',name)
  pins.append(pin);extra.append(name)
 node.set_editor_property('inputs',pins)
 node.set_editor_property('code',code)
 node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
 for j,name in enumerate(extra):
  kind=types.get(name,'ScalarParameter')
  inp=M.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),-1350,750+179*j)
  if name=='Bend':inp.set_editor_property('coordinate_index',1)
  if name in ('Blade','Stem'):inp.set_editor_property('coordinate_index',2)
  if name in controls:
   inp.set_editor_property('parameter_name','SaltGarden_'+name)
   inp.set_editor_property('use_custom_primitive_data',True)
   inp.set_editor_property('primitive_data_index',controls[name])
  assert M.connect_material_expressions(inp,'',node,name),name
 if 'SurfCornersSampler' in code:
  runpy.run_path(str(root/'Tools/sky_input.py'))['connect'](u,root,mat,node,'SurfCorners')
 assert M.connect_material_property(node,'',prop)
def apply(label,program):
 mat=actors[label].static_mesh_component.get_material(0)
 mat.modify()
 for key,code in program.items():graph(mat,key,code)
 errors=list(M.recompile_material(mat))
 assert not errors,(label,errors)
 assert E.save_loaded_asset(mat,False)
 u.log('Rain garden saved '+mat.get_name())
apply('Perch Fern',dict(BASE_COLOR=r['fern'](s['noise']),WORLD_POSITION_OFFSET=r['perch'],EMISSIVE_COLOR=r['emission'],ROUGHNESS=r['rough']))
apply('Canopy',dict(EMISSIVE_COLOR=s['materials']['CanopyHQ'],WORLD_POSITION_OFFSET=r['canopy']))
apply('Salt coast | WindGarden',dict(EMISSIVE_COLOR=s['materials']['WindGarden'],WORLD_POSITION_OFFSET=r['garden']))
villaMat=actors['Habitat'].static_mesh_component.get_material(0)
assert villaMat.get_name()=='M_Villas'
runpy.run_path(str(root/'Tools/villa_finish.py'))['install'](u,villaMat)
villaSource=M.get_material_property_input_node(villaMat,u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code')
prefix=villaSource.split('float3 N=')[0]
tail=villaSource.rsplit('float3 dir=-normalize(V);',1)[1]
villaSource=prefix+(root/'Tools/Villas.usf').read_text()+'\nfloat3 dir=-normalize(V);'+tail
apply('Habitat',dict(EMISSIVE_COLOR=s['gardens']['villa'](villaSource,r['wet']),WORLD_POSITION_OFFSET=r['villa_motion']))
apply('Perch Throw',dict(BASE_COLOR="""
float3 yarn=lerp(Base,TexColor*float3(.69,.51,.365),.67);
float edge=abs(UV.x-.42);
float trim=step(.391,edge)*step(edge,.422);
float pick=sin(1200.*UV.y)*sin(1321.*UV.x);
float aa=1.-smoothstep(.0009,.0032,max(fwidth(UV.x),fwidth(UV.y)));
return yarn*(ShadeUV.x>.01?.23+.77*ShadeUV.x:1.)*(1.+.054*aa*pick)*lerp(float3(1,1,1),float3(.57,.51,.47),trim);
"""))
apply('Perch Linen',dict(BASE_COLOR="""
float3 dye=lerp(Base,TexColor*float3(.74,.18,.057),.79)*float3(1.21,1.44,1.46);
float3 p=(P-float3(19805.,5.,-15000.))*.01;
float2 xy=float2(dot(p.xy,float2(.951057,.309017)),dot(p.xy,float2(-.309017,.951057)));
float t=saturate((xy.x+.197)*.76)+saturate(.529-p.z)*1.53;
float v=(xy.y+.676)/.438;
float width=abs(xy.y+.457-.012*sin(t*8.+1.3*v)-.006*cos(17.*t+3.*v)-.009*t*t);
float cover=(1.-smoothstep(.21,.244,width))*smoothstep(-.216,-.18,xy.x)*(1.-smoothstep(.554,.58,p.z));
return dye*max(.58,ShadeUV.x>.01?.16+.84*ShadeUV.x:1.)*(1.-.49*cover);
"""))
with u.ScopedEditorTransaction('Tideglass | plant weather and fitted throw'):
 for label in ('Perch Fern','Canopy','Salt coast | WindGarden','Coast | Thrift','Habitat','Salt coast | Eaves','Perch Throw'):
  a=actors[label];c=a.static_mesh_component
  a.modify();c.modify()
  if label in ('Habitat','Salt coast | Eaves'):
   assert sm.get_num_uv_channels(c.static_mesh,0)>=3
   c.set_editor_property('bounds_scale',1.04)
  if label in assets:
   mat=c.get_material(0)
   c.set_static_mesh(assets[label]);c.set_material(0,mat)
   c.set_collision_profile_name('NoCollision')
  if label!='Perch Throw' and 'SaltFoliage' not in list(map(str,a.tags)):
   a.set_editor_property('tags',list(a.tags)+[u.Name('SaltFoliage')])
 assert L.save_current_level()
L.editor_invalidate_viewports()
u.log('RAIN GARDEN INSTALLED')
