# A reimport can regenerate a hull on an entire room. Only the native supports
# should collide with the loose pillows. These three meshes are dressing.
import unreal as u
from pathlib import Path
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
def counts(mesh):
 geom=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
 return tuple(len(geom.get_editor_property(n)) for n in ('convex_elems','box_elems','sphere_elems','sphyl_elems'))
for key in ('HighBay','TraceBench','DispatchSlips'):
 asset=u.load_asset('/Game/Undercroft/Meshes/SM_'+key)
 before=counts(asset)
 if any(before):
  body=asset.get_editor_property('body_setup')
  asset.modify()
  geom=body.get_editor_property('agg_geom')
  for n in ('convex_elems','box_elems','sphere_elems','sphyl_elems'):
   geom.set_editor_property(n,[])
  body.set_editor_property('agg_geom',geom)
  assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
 print('REFIT_COLLISION',key,before,counts(asset))
 assert not any(counts(asset))
