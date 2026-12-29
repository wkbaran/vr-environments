"""Fit the local hob selectors and the service light in the saved workshop."""
import unreal as u, json
from pathlib import Path
p=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
S=u.get_editor_subsystem
L=S(u.LevelEditorSubsystem)
F=u.EditorLoadingAndSavingUtils
A=S(u.EditorActorSubsystem)
w=S(u.UnrealEditorSubsystem).get_editor_world()
assert p.name=='Undercroft' and w.get_path_name()=='/Game/Undercroft/Maps/L_Undercroft.L_Undercroft' and not L.is_in_play_in_editor() and not F.get_dirty_map_packages() and not F.get_dirty_content_packages()
actors={a.get_actor_label().replace('Undercroft | ',''):a for a in A.get_all_level_actors()}
assert p==Path(__file__).resolve().parents[1] and not getattr(u,'_vr_capture_busy',False)
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def slotkeys(mesh):
 return [str(s.get_editor_property('material_slot_name')).split('.')[0].split('_')[1] for s in mesh.get_editor_property('static_materials')]
package='/Game/Undercroft/'
E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
editor=None if '-run=pythonscript' in u.SystemLibrary.get_command_line().lower() else S(u.StaticMeshEditorSubsystem)
refresh=globals().get('refresh',False)
def load_part(f,dst,expected):
 path=dst+'/'+f.stem
 if refresh or not E.does_asset_exist(path):
   opts=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
   prop(opts.get_editor_property('static_mesh_import_data'),combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False,remove_degenerates=True)
   t=prop(u.AssetImportTask(),filename=str(f),destination_path=dst,automated=True,replace_existing=refresh,save=True,options=opts,factory=u.FbxFactory())
   tools.import_asset_tasks([t])
   assert t.get_editor_property('imported_object_paths'),path
 mesh=u.load_asset(path)
 assert mesh and set(slotkeys(mesh))==expected,(path,slotkeys(mesh))
 if editor and editor.get_simple_collision_count(mesh):
  mesh.modify()
  editor.remove_collisions(mesh)
  assert E.save_loaded_asset(mesh,False)
 materials=[u.load_asset(package+'Materials/M_'+('Glow' if s=='Warm' else s)) for s in slotkeys(mesh)]
 assert all(materials)
 return mesh,materials
knobs=load_part(p/'Art/Galley/SM_ZoneDials.fbx',package+'Meshes',{'HobBlack','HobRim','BayInk'})
fixture=load_part(p/'Art/Galley/SM_TagLamp.fbx',package+'Meshes',{'Steel','Seal','Metal','Petrol','Warm'})
tag=actors['BayTag 001'].static_mesh_component
light=actors['Panel'].get_component_by_class(u.PointLightComponent)
ink=u.load_asset(package+'Materials/M_BayStencil')
dial=actors['GalleyHandle 001']
assert dial.static_mesh_component.static_mesh.get_name() in ['SM_HobKnobs','SM_ZoneDials']
assert tag.static_mesh.get_name()=='SM_BayTag' and ink and light and not F.get_dirty_content_packages()
def fit(a,part):
 mesh,mats=part
 c=a.static_mesh_component
 a.modify();c.modify()
 c.set_static_mesh(mesh)
 prop(c,override_materials=mats)
 assert c.static_mesh==mesh and c.get_materials()==mats
 print('HOB_FIT',mesh.get_name(),a.get_actor_bounds(False))
with u.ScopedEditorTransaction('Fit electric hob and Bay 17 service light'):
 fit(dial,knobs)
 tag.modify()
 for j in [3,4]:tag.set_material(j,ink)
 origin=u.Vector(-604.,-140.7,202.)
 lamp=actors.get('Bay lamp')
 if lamp is None:
  lamp=A.spawn_actor_from_class(u.StaticMeshActor,origin)
  lamp.set_actor_label('Undercroft | Bay lamp')
  lamp.set_folder_path(actors['BayTag 001'].get_folder_path())
 lamp.modify()
 lamp.set_actor_location_and_rotation(origin,u.Rotator(yaw=180),False,True)
 fit(lamp,fixture)
 lamp.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 actors['Panel'].modify();light.modify()
 actors['Panel'].set_actor_location(origin+u.Vector(-17.1,0,-4.5),False,True)
 prop(light,light_color=u.Color(r=255,g=187,b=121,a=255),source_radius=6.,attenuation_radius=192.,specular_scale=.14)
 light.set_intensity(21.)

assert F.save_map(w,'/Game/Undercroft/Maps/L_Undercroft')
assert not F.get_dirty_content_packages() and not F.get_dirty_map_packages()
print('HOB_FINISH',light.get_editor_property('intensity'),light.get_editor_property('light_color'))
