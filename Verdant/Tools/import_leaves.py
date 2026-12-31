"""Refresh the five weighted exterior plant variants and their runoff geometry."""
from pathlib import Path
import unreal as u,runpy
tools=Path(__file__).parent
api=runpy.run_path(str(tools/'import_storm.py'))
for key in ('FernA','FernD','ShrubA','ShrubB','ShrubC','TipRain'):
 mesh=u.load_asset('/Game/Verdant/Meshes/SM_'+key)
 before=mesh.get_bounds().box_extent
 count=mesh.get_static_mesh_description(0).get_triangle_count()
 api['reload']([key])
 mesh=u.load_asset('/Game/Verdant/Meshes/SM_'+key)
 desc=mesh.get_static_mesh_description(0)
 print('VERDANT WEIGHTS',key,desc.get_triangle_count(),mesh.get_bounds().box_extent)
 assert desc.get_triangle_count()==count
 assert key=='TipRain' or (before-mesh.get_bounds().box_extent).length()<.01,key
 uv=4 if key=='TipRain' else 3
 assert any(desc.get_vertex_instance_uv(desc.get_triangle_vertex_instances(u.TriangleID(id_value=i))[0],uv).y>.01 for i in range(0,count,11))
