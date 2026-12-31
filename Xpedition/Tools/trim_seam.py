"""Rebuild the optional piping mesh from the original Xpedition export.
Refresh the existing mesh after a cushion reimport, or create it on first run.
The rug material integrates the four narrow woven lines instead.
"""
import unreal as u
from pathlib import Path
import runpy
project=Path(u.Paths.project_dir())
assert project.name=='Xpedition'
p=runpy.run_path(str(project/'Tools/place.py'))['present']
src_mesh=u.load_asset('/Game/Xpedition/Ship/SM_Seam')
A=u.GeometryScript_AssetUtils
G=u.GeometryScript_MeshSelection
mesh,status=A.copy_mesh_from_static_mesh(src_mesh,u.DynamicMesh(),u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
box=u.Box(min=u.Vector(111.,-187.,1.25),max=u.Vector(116.,187.,1.8))
mesh,selection=G.select_mesh_elements_in_box(mesh,box)
assert status==u.GeometryScriptOutcomePins.SUCCESS
count=selection.get_mesh_selection_info()[1]
assert count==3168 and G.select_mesh_elements_in_box(mesh,box,min_num_triangle_points=1)[1].get_mesh_selection_info()[1]==count
target='/Game/Xpedition/Ship/SM_SeamTrimmed'
refresh=u.EditorAssetLibrary.does_asset_exist(target)
before=mesh.get_triangle_count()
mesh,deleted=u.GeometryScript_MeshEdits.delete_selected_triangles_from_mesh(mesh,selection)
mesh.compact_mesh()
assert before-deleted==mesh.get_triangle_count() and deleted==count
new_mesh=u.load_asset(target) if refresh else u.EditorAssetLibrary.duplicate_asset('/Game/Xpedition/Ship/SM_Seam',target)
mesh,ok=A.copy_mesh_to_static_mesh(mesh,new_mesh,u.GeometryScriptCopyMeshToAssetOptions(),u.GeometryScriptMeshWriteLOD())
assert ok==u.GeometryScriptOutcomePins.SUCCESS and u.EditorAssetLibrary.save_loaded_asset(new_mesh,False)
c=p['XP | Seam'].get_component_by_class(u.StaticMeshComponent)
c.set_static_mesh(new_mesh)
assert c.get_material(0)==u.load_asset('/Game/Xpedition/Surfaces/M_Seam')
[before,mesh.get_triangle_count(),str(c.get_editor_property('static_mesh'))]
