"""Install shared-vertex surf and canopy after compact_coast.py. Stopped editor only."""
import runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py')),init_globals={'refresh':globals().get('refresh',())}).items() if not k.startswith('__')})
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
pairs={}
for label,key in [('Sound','ShelfShared'),('Canopy','CanopyShared')]:
 old=actors[label].static_mesh_component.static_mesh
 if label=='Canopy' and old.get_name().startswith('SM_Grove_'):continue
 if old.get_name()=='SM_ViewCanopyShared':old=u.load_asset('/Game/TideglassV3/SM_CanopyHQ')
 if label=='Sound' and old.get_name()=='SM_Surf_33':
  # The map now stores only the center tile on Sound. Compare the intermediate
  # untiled surface to its original full-size reference during a rebuild.
  old=u.load_asset(dst+'/SM_TidalShelf')
 mesh=fetch('SM_'+key,'.fbx')
 opt=mesh.get_editor_property('nanite_settings')
 if opt.get_editor_property('enabled'):
  opt.set_editor_property('enabled',False)
  mesh.set_editor_property('nanite_settings',opt)
 build=sm.get_lod_build_settings(mesh,0)
 if build.use_mikk_t_space or build.build_reversed_index_buffer or (label=='Sound' and not build.use_full_precision_u_vs):
  build.use_mikk_t_space=False
  build.build_reversed_index_buffer=False
  build.use_full_precision_u_vs=label=='Sound'
  sm.set_lod_build_settings(mesh,0,build)
 assert E.save_loaded_asset(mesh,False)
 stats=(label,sm.get_number_verts(mesh,0),mesh.get_num_triangles(0),sm.get_num_uv_channels(mesh,0),str(mesh.get_bounds()),str(old.get_bounds()))
 u.log('TG shared '+str(stats))
 assert sm.get_num_uv_channels(mesh,0)==2 and mesh.get_num_triangles(0)==old.get_num_triangles(0),stats
 for field in ('origin','box_extent'):
  assert (getattr(mesh.get_bounds(),field)-getattr(old.get_bounds(),field)).length()<1,stats
 assert sm.get_number_verts(mesh,0)<(1100000 if label=='Sound' else 3000000),stats
 pairs[label]=mesh
if not globals().get('prepare_only',False):
 mat=u.load_asset('/Game/TideglassV3/M_SoundHQ')
 coords=[]
 for prop in (u.MaterialProperty.MP_EMISSIVE_COLOR,u.MaterialProperty.MP_WORLD_POSITION_OFFSET):
  node=M.get_material_property_input_node(mat,prop)
  idx=[str(p.get_editor_property('input_name')) for p in node.get_editor_property('inputs')].index('UV')
  coord=M.get_inputs_for_material_expression(mat,node)[idx]
  assert isinstance(coord,u.MaterialExpressionTextureCoordinate)
  coords.append(coord)
 if any(c.get_editor_property('coordinate_index')!=1 for c in coords):
  mat.modify()
  for c in coords:
   c.modify()
   c.set_editor_property('coordinate_index',1)
  assert not list(M.recompile_material(mat))
  assert E.save_loaded_asset(mat,False)
 for label,mesh in pairs.items():
  actor=actors[label]
  comp=actor.static_mesh_component
  if comp.static_mesh!=mesh:
   mi=comp.get_material(0)
   actor.modify()
   comp.modify()
   assert comp.set_static_mesh(mesh)
   comp.set_material(0,mi)
 assert L.save_current_level()
 L.editor_invalidate_viewports()
 u.log('TG shared surfaces installed')
