"""Frame the existing main couch in the current editor viewport without moving anything."""
import unreal as u
w = u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert w.get_editor_world().get_path_name().split('.')[0] == '/Game/Tideglass2/Maps/L_Tideglass2'
assert not w.get_game_world()
w.set_level_viewport_camera_info(u.Vector(19817, 11, -14865), u.Rotator(pitch=-5, yaw=18, roll=0))
u.EditorLevelLibrary.editor_set_game_view(True)
u.log("Tideglass2 seated editor viewport " + str(w.get_level_viewport_camera_info()))
