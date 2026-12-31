"""Run as UE Python commandlet with the editor closed after export_rain.py."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
u.AssetRegistryHelpers.get_asset_registry().search_all_assets(True)
def script(name):return runpy.run_path(str(root/'Tools'/(name+'.py')))
script('import_storm')['reload'](['Drizzle'])
mesh=u.load_asset('/Game/Verdant/Meshes/SM_Drizzle')
assert mesh.get_static_mesh_description(0).get_triangle_count()==55776
desc=mesh.get_static_mesh_description(0)
assert any(desc.get_vertex_instance_uv(desc.get_triangle_vertex_instances(u.TriangleID(id_value=i))[0],1).x>0 for i in range(0,55776,1024))
for k in ('ValleyRain','PaneRain'):print('VERDANT WEATHER',script('monsoon')['edit'](k))

runpy.run_path(str(root/'Tools/ravine_light.py'),run_name='__main__')
runpy.run_path(str(root/'Tools/gust_response.py'),run_name='__main__')
