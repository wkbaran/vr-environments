"""Refresh vaulted roof, recessed lights and the coastal air in a stopped editor."""
import runpy,json
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py')),init_globals={'refresh':globals().get('refresh',())}).items() if not k.startswith('__')})
sys.path.insert(0,str(root/'Tools'))
try:finishes=runpy.run_path(str(root/'Tools/squall.py'))['materials']
finally:sys.path.pop(0)
recesses=json.loads((root/'Art/recesses.json').read_text())
assert len(recesses)==6
def update(mat,code):
 x=M.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
 assert isinstance(x,u.MaterialExpressionCustom),mat.get_name()
 if x.get_editor_property('code')==code:return
 if 'SurfCornersSampler' in code:
  runpy.run_path(str(root/'Tools/sky_input.py'))['connect'](u,root,mat,x,'SurfCorners')
 mat.modify();x.modify();x.set_editor_property('code',code)
 assert not list(M.recompile_material(mat)),mat.get_name()
 assert E.save_loaded_asset(mat,False)
for key in ('SeaFretHQ','HeadlandGalleries','WinterGardens','CanopyHQ','HeadlandHQ','HabitatHQ','WindGarden','Littoral','Eaves'):
 path=('/Game/Tideglass2/Shore/' if key in ('Littoral','WindGarden','Eaves') else '/Game/TideglassV3/')+'M_'+key
 if E.does_asset_exist(path):update(u.load_asset(path),finishes[key])
# A frosted aperture uses the same warm white as the lamps. Keep their weave below.
glow=actors['Perch Glow'].static_mesh_component.get_material(0)
old=M.get_material_property_input_node(glow,u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code')
assert 'float weave=' in old
update(glow,old.split('// Opal inserts')[0].split('float weave=')[0]+"""// Opal inserts
if(p.z>3.05)return float3(10.2,4.16,1.35);
float weave="""+old.split('float weave=')[1])
# Faint reflected amber on the reveal, fading over the neighbouring wood.
wood=actors['Perch Timber'].static_mesh_component.get_material(0)
node=M.get_material_property_input_node(wood,u.MaterialProperty.MP_BASE_COLOR)
prior=node.get_editor_property('code')
base=prior.split('// Canopy bounce')[0].split('return ao*dye;')[0]
assert 'return ao*dye;' in prior
bounce='// Canopy bounce\nif(pos.z>3.){\n float d2=1.;\n'
for x,y,z in recesses:
 bounce+=f' d2=min(d2,dot(q-float2({x},{y}),q-float2({x},{y})));\n'
bounce+=' dye+=float3(.32,.102,.018)*exp2(-64.*d2);\n}\nreturn ao*dye;'
if prior!=base+bounce:
 wood.modify();node.modify();node.set_editor_property('code',base+bounce)
 assert not list(M.recompile_material(wood))
 assert E.save_loaded_asset(wood,False)
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
changes=[]
for item in ('Stone','Timber','Glow','Metal'):
 mesh=fetch('SM_Cove'+item,'.fbx')
 assert sm.get_num_uv_channels(mesh,0)>=(1 if item=='Glow' else 2)
 ns=mesh.get_editor_property('nanite_settings');ns.set_editor_property('enabled',False)
 mesh.set_editor_property('nanite_settings',ns)
 build=sm.get_lod_build_settings(mesh,0)
 build.use_mikk_t_space=False
 sm.set_lod_build_settings(mesh,0,build)
 assert E.save_loaded_asset(mesh,False)
 a=actors['Perch '+item]
 changes.append((a,a.static_mesh_component,mesh))
with u.ScopedEditorTransaction('Tideglass | recessed canopy lighting'):
 for a,c,mesh in changes:
  mat=c.get_material(0)
  a.modify();c.modify()
  c.set_static_mesh(mesh);c.set_material(0,mat)
 for i,(x,y,z) in enumerate(recesses):
  label='Canopy | Downlight %02d'%(i+1)
  loc=u.Vector(20000+x*100,y*100,-15000+z*100-2.5)
  rot=u.Rotator(pitch=-90,yaw=0,roll=0)
  a=actors.get(label)
  if not a:
   a=A.spawn_actor_from_class(u.SpotLight,loc,rot)
   a.set_actor_label(label);a.set_folder_path('Tideglass 2/Canopy')
  a.modify();light=a.get_component_by_class(u.SpotLightComponent)
  if not a.actor_has_tag('PerchDownlight'):a.set_editor_property('tags',list(a.tags)+[u.Name('PerchDownlight')])
  light.modify();light.set_mobility(u.ComponentMobility.MOVABLE)
  a.set_actor_location_and_rotation(loc,rot,False,True)
  light.set_editor_property('intensity_units',u.LightUnits.LUMENS)
  light.set_cast_shadows(False)
  light.set_use_temperature(True);light.set_temperature(2800.)
  light.set_outer_cone_angle(34.);light.set_inner_cone_angle(15.)
  light.set_attenuation_radius(428.);light.set_source_radius(4.2)
  light.set_intensity(68. if i%3!=2 else 85.)
 assert L.save_current_level()
L.editor_invalidate_viewports()
u.log('SOFFIT COMPLETE')
