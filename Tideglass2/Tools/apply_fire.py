"""Refresh only the fire bowl and its existing menu-controlled light."""
import runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py')),init_globals={'refresh':globals().get('refresh',())}).items() if not k.startswith('__')})
tools=root/'Tools'
common=(tools/'Original/HabitatHQ_EMISSIVE_COLOR.usf').read_text().split('float D=')[0]
pin_types={'SceneZ':u.MaterialExpressionSceneDepth,'SurfaceZ':u.MaterialExpressionPixelDepth,
 'Eye':u.MaterialExpressionCameraPositionWS,'UV':u.MaterialExpressionTextureCoordinate,
 'P':u.MaterialExpressionWorldPosition,'T':u.MaterialExpressionTime}
specs={'Flame':('Flame',['SceneZ','SurfaceZ','Eye']),'Ember':('Ember',['UV']),'Charcoal':('Char',['UV','P','T'])}
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for name,(file,extra) in specs.items():
 a=actors['Perch '+name]
 c=a.static_mesh_component
 mat=c.get_material(0)
 assert mat.get_name()=='M_Perch'+name
 node=M.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
 code=common+(tools/(file+'.usf')).read_text(encoding='utf-8-sig')
 if node.get_editor_property('code')!=code:
  mat.modify();node.modify()
  pins=list(node.get_editor_property('inputs'))
  new=[k for k in extra if k not in [str(i.get_editor_property('input_name')) for i in pins]]
  for key in new:
   i=u.CustomInput();i.set_editor_property('input_name',key);pins.append(i)
  if new:node.set_editor_property('inputs',pins)
  for j,key in enumerate(new):
   inp=M.create_material_expression(mat,pin_types[key],-1190,780+j*174)
   assert M.connect_material_expressions(inp,'',node,key),key
  node.set_editor_property('code',code)
  if name=='Charcoal':
   # Keep the soil and lamp hardware sharing this batch unchanged.
   base=M.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
   src=base.get_editor_property('code')
   if '// Charred billets' in src:
    src=src.split('// Charred billets')[0]+'float2 q='+src.split('float2 q=')[-1]
   base.modify()
   base.set_editor_property('code',src.replace('float2 q=',"""// Charred billets
if(length(p.xy-float2(.79,1.89))<.51 && p.z>.39){
 float2 grain=p.xy*float2(73.,131.)+p.z*float2(175.,44.);
 float scale=.16+1.34*smoothstep(.36,.81,c.f(grain));
 return float3(.012,.008,.005)*scale;
}
float2 q="""))
  errors=list(M.recompile_material(mat))
  assert not errors,(name,errors)
  assert E.save_loaded_asset(mat,False)
 if name=='Flame':continue
 mesh=fetch('SM_Fire'+name,'.fbx')
 assert sm.get_num_uv_channels(mesh,0)>=1
 build=sm.get_lod_build_settings(mesh,0)
 build.use_mikk_t_space=False
 sm.set_lod_build_settings(mesh,0,build)
 ns=mesh.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False)
 mesh.set_editor_property('nanite_settings',ns)
 assert E.save_loaded_asset(mesh,False)
 a.modify();c.modify();c.set_static_mesh(mesh);c.set_material(0,mat)
a=actors['Firelight']
lamp=a.get_component_by_class(u.PointLightComponent)
a.modify();lamp.modify()
lamp.set_light_color(u.LinearColor(1.,.297,.062,1.))
lamp.set_attenuation_radius(328.)
lamp.set_source_radius(14.)
lamp.set_soft_source_radius(7.)
lamp.set_source_length(19.)
lamp.set_cast_shadows(False)
lamp.set_editor_property('diffuse_scale',1.26)
lamp.set_editor_property('specular_scale',1.21)
lamp.set_intensity(116.)
assert L.save_current_level()
L.editor_invalidate_viewports()
u.log('HEARTH COMPLETE')
