"""Optional editor-only composition check. Run with -VerdantSeatPreview."""
import unreal
if '-verdantseatpreview' in unreal.SystemLibrary.get_command_line().lower():
    def verdant_frame_room(dt):
        subsystem=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        world=subsystem.get_editor_world()
        if world and world.get_name()=='L_Verdant' and not subsystem.get_game_world():
            subsystem.set_level_viewport_camera_info(unreal.Vector(-222,-119,90),unreal.Rotator(pitch=-3,yaw=35,roll=0))
            unreal.unregister_slate_post_tick_callback(verdant_handle)
            unreal.log('Verdant editor view ready '+world.get_path_name())
    verdant_handle=unreal.register_slate_post_tick_callback(verdant_frame_room)
