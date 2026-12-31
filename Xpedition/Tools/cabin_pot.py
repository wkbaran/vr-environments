"""Reimport the matching porcelain and metal pair after a lid change. Fit the saved window shadow without relighting the cabin."""
from pathlib import Path
import unreal as u
import runpy
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not levels.is_in_play_in_editor() and levels.get_current_level().get_path_name().split('.')[0]=='/Game/Xpedition/L_Xpedition'
folder='/Game/Xpedition/Ship'
for name in ('SM_Metal','SM_Pot'):
 source=root/'Art'/(name+'.fbx')
 mesh=u.load_asset(folder+'/'+name)
 assert mesh and source.exists()
 old=mesh.get_bounds()
 oldmat=mesh.get_material(0)
 data=mesh.get_editor_property('nanite_settings')
 opts=u.FbxImportUI()
 opts.import_mesh=True
 opts.import_materials=False
 opts.import_textures=False
 opts.import_as_skeletal=False
 opts.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
 imp=opts.static_mesh_import_data
 imp.combine_meshes=True
 imp.auto_generate_collision=False
 imp.generate_lightmap_u_vs=False
 imp.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
 task=u.AssetImportTask()
 for k,v in dict(options=opts,filename=source.as_posix(),destination_path=folder,destination_name=name,automated=True,replace_existing=True,replace_existing_settings=True,save=False).items():task.set_editor_property(k,v)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 objects=task.get_objects()
 assert len(objects)==1 and objects[0].get_path_name()==folder+'/'+name+'.'+name,objects
 mesh=objects[0]
 new=mesh.get_bounds()
 assert (new.origin-old.origin).length()<2 and (new.box_extent-old.box_extent).length()<2,(old,new)
 # Avoid a simplified Nanite fallback for the thin, hollow bowls in
 # conventional shadow maps. Keep the ship's other metalwork unchanged.
 if name=='SM_Pot':data.set_editor_property('enabled',False)
 mesh.set_editor_property('nanite_settings',data)
 if oldmat:mesh.set_material(0,oldmat)
 assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
 print('CABIN pot',mesh.get_path_name(),old.box_extent.to_tuple(),new.box_extent.to_tuple())

layout=runpy.run_path(str(root/'Tools/place.py'))
window=layout['present']['XP | Window daylight']
assert (window.get_actor_location()-u.Vector(308,35,246)).length()<.1
light=window.get_component_by_class(u.RectLightComponent)
assert light and light.get_editor_property('cast_shadows')
runpy.run_path(str(root/'Tools/light.py'))['fit_window_shadow'](light)
assert levels.save_current_level()
print('CABIN daylight',light.get_editor_property('shadow_bias'),light.get_editor_property('shadow_slope_bias'))
