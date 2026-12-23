import unreal as u
import json
from pathlib import Path
A=u.EditorAssetLibrary
root='/Game/Retreat/Blueprints'
pawn_path=root+'/BP_RetreatPawn'
mode_path=root+'/BP_RetreatGameMode'
bp=u.load_asset(pawn_path) if A.does_asset_exist(pawn_path) else A.duplicate_asset('/Game/XRFramework/Blueprints/BP_XRPawn',pawn_path)
sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
lib=u.SubobjectDataBlueprintFunctionLibrary
changed=[]
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    c=lib.get_object_for_blueprint(lib.get_data(h),bp)
    if isinstance(c,u.CameraComponent):
        c.set_editor_property('relative_location',u.Vector(0,0,130))
        c.set_editor_property('lock_to_hmd',True)
        changed.append(c.get_name())
assert changed, 'Camera component not found'
u.BlueprintEditorLibrary.compile_blueprint(bp)
A.save_loaded_asset(bp)
mode=u.load_asset(mode_path) if A.does_asset_exist(mode_path) else A.duplicate_asset('/Game/XRFramework/Blueprints/BP_XRGameMode',mode_path)
mode_class=A.load_blueprint_class(mode_path)
cdo=u.get_default_object(mode_class)
cdo.set_editor_property('default_pawn_class',A.load_blueprint_class(pawn_path))
u.BlueprintEditorLibrary.compile_blueprint(mode)
A.save_loaded_asset(mode)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode',A.load_blueprint_class(mode_path))
u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(-195,30,135),u.Rotator(pitch=-5,yaw=0,roll=0))
u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
(Path(u.Paths.project_dir())/'Saved'/'pawn_setup.json').write_text(json.dumps({'camera_components':changed,'pawn':pawn_path,'game_mode':mode_path},indent=2))
