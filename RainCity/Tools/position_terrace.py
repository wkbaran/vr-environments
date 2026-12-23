"""Move the complete human-scale seating scene and PlayerStart as one assembly."""
import unreal as u,json,sys,importlib
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
import basin_mood

def apply():
    importlib.reload(basin_mood);cfg=basin_mood.profile()
    if not cfg.get('enabled'):return {'enabled':False}
    offset=[v*100 for v in cfg['terrace_offset_m']];actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
    shifted=[]
    for actor in actors.get_all_level_actors():
        folder=str(actor.get_folder_path());label=actor.get_actor_label()
        target=folder in ['V2/Lounge','V2/Lighting','V2/Plants','V2/Platform','V2/SideWalls','VR']
        target|=label.startswith('Warm lamp') or label=='Balcony bounce'
        target|=folder=='Atmosphere' and not label.startswith('Traffic')
        if not target:continue
        tags=[str(t) for t in actor.tags];stored=next((t for t in tags if t.startswith('TerraceLocal:')),None)
        if stored:local=[float(v) for v in stored.split(':',1)[1].split(',')]
        else:
            p=actor.get_actor_location();local=[p.x,p.y,p.z]
            actor.tags=tags+['TerraceLocal:'+','.join(str(v) for v in local)]
        destination=[a+b for a,b in zip(local,offset)]
        actor.set_actor_location(u.Vector(*destination),False,False)
        p=actor.get_actor_location();assert max(abs(a-b) for a,b in zip([p.x,p.y,p.z],destination))<.05
        shifted.append(label)
    assert 'Seated start' in shifted and len(shifted)>40
    camera=[-205+offset[0],offset[1],135+offset[2]]
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(*camera),u.Rotator(pitch=-6,yaw=0,roll=0))
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    result={'ok':True,'offset_m':cfg['terrace_offset_m'],'actors_moved':len(shifted),'actors':shifted,'seated_camera_cm':camera}
    (P/'Validation/terrace_position.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':apply()
