"""Rebuild the lounge upholstery, welt, five movable throws and tray capture."""
import runpy
from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not levels.is_in_play_in_editor() and levels.get_current_level().get_path_name().split('.')[0]=='/Game/Xpedition/L_Xpedition'
folder='/Game/Xpedition/Ship'

layout=runpy.run_path(str(root/'Tools/place.py'))
actors=layout['present']
active={'XP | Bolster'+str(n) for n in layout['throws']}
loose={k for k,v in actors.items() if v.actor_has_tag('LoosePillow')}
assert loose==active or loose=={'XP | Bolster'+str(n) for n in range(10)},loose
for name in ('SM_Linen','SM_Seat','SM_Sage','SM_Bolster','SM_Seam'):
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
 mesh.set_editor_property('nanite_settings',data)
 if name=='SM_Bolster':
  sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
  sub.remove_collisions(mesh)
  assert sub.add_simple_collisions(mesh,u.ScriptCollisionShapeType.NDOP26)>=0
  count=sub.get_simple_collision_count(mesh)+sub.get_convex_collision_count(mesh)
  assert count>0,count
  print('CABIN pillow collision',count)
 if oldmat:mesh.set_material(0,oldmat)
 assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)
 print('CABIN fabric',name,old.box_extent.to_tuple(),new.box_extent.to_tuple())
runpy.run_path(str(root/'Tools/trim_seam.py'))
layout['furniture']()
for label in sorted(loose-active):
 a=actors[label]
 assert a.get_component_by_class(u.StaticMeshComponent).get_editor_property('static_mesh').get_name()=='SM_Bolster'
 assert layout['actor'].destroy_actor(a)
assert {a.get_actor_label() for a in layout['actor'].get_all_level_actors() if a.actor_has_tag('LoosePillow')}==active
assert levels.save_current_level()
print('CABIN throws',sorted(active))
runpy.run_path(str(root/'Tools/cabin_probe.py'))
runpy.run_path(str(root/'Tools/cabin_tea.py'),run_name='__main__')
print('CABIN upholstery complete')
