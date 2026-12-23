"""Survey and validate the saved Tideglass world without rendering a viewport."""
from collections import Counter
import json
from pathlib import Path

LEVEL = '/Game/Retreat/Maps/L_Tideglass'
LEVEL_V3 = '/Game/Retreat/Maps/L_Tideglass_V3'
COAST_MESHES = ['Canopy', 'Habitat', 'Glazing', 'Headland', 'SeaFret', 'Spindrift', 'Sound']
PERCH_MESHES = ['Stone','Timber','Metal','Linen','Sage','Seam','Charcoal','Ember','Glow','Flame','Glass','Fern','Ceramic','Tea','Rug','Throw','GutterWater']
AUDIO = {'A_Reef', 'A_Breakers', 'A_EaveEast', 'A_EaveWest', 'A_BasinRain',
         'A_CanopyRain', 'A_RunoffEast', 'A_RunoffWest', 'A_TerraceAir', 'A_BlueFlame'}


def survey(level=LEVEL):
    import unreal as u
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert world and world.get_path_name().split('.')[0] == level, 'Expected Tideglass world not loaded'
    records = []
    for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        record = dict(name=actor.get_actor_label(), folder=str(actor.get_folder_path()),
                      tags=list(map(str, actor.tags)), hidden=actor.get_editor_property('hidden'),
                      xyz=list(actor.get_actor_location().to_tuple()),
                      actor_class=actor.get_class().get_name(), yaw=actor.get_actor_rotation().yaw)
        record['meshes'] = [(c.static_mesh.get_name(), c.is_visible(),
                             c.get_editor_property('hidden_in_game'),
                             c.get_material(0).get_name() if c.get_material(0) else '')
                            for c in actor.get_components_by_class(u.StaticMeshComponent) if c.static_mesh]
        if isinstance(actor, u.AmbientSound):
            c = actor.audio_component
            record['audio'] = [c.sound.get_name() if c.sound else '',
                               c.get_editor_property('volume_multiplier'),
                               c.get_editor_property('auto_activate')]
        records.append(record)
    return records


def validate(records, detail=False):
    sounds = [a['audio'] for a in records if 'audio' in a]
    assert len(sounds) == len(AUDIO) and {a[0] for a in sounds} == AUDIO, 'Unexpected audio actors'
    assert all(volume > 0 and active for _, volume, active in sounds), 'Inactive audio actor'
    assert not any('RainCurtain' in a['tags'] for a in records), 'Rain curtain remains'
    visible = Counter(m[0] for a in records if not a['hidden'] for m in a['meshes'] if m[1] and not m[2])
    assert [visible[m] for m in ['SM_RainDepthLayers','SM_EaveDrips','SM_RainSplashes','SM_RainVolume','SM_Areca']] == [1,1,1,0,2], 'Rain effects or areca count mismatch'
    if detail:
        coast = [a for a in records if 'Coast' in a['tags']]
        assert sorted(a['name'] for a in coast) == sorted(COAST_MESHES + ['Reef', 'Breakers']), 'Unexpected coast actors'
        for name in COAST_MESHES:
            assert visible['SM_'+name] == 1, 'Missing or duplicate visible mesh: '+name
            actor = next(a for a in coast if a['name'] == name)
            assert ['SM_'+name, True, False, 'M_'+name] in [list(m) for m in actor['meshes']], 'Incorrect coast mesh/material: '+name
        assert [a['name'] for a in records if 'SaltSpray' in a['tags']] == ['Spindrift']
    return {'actors': len(records), 'audio_actors': len(sounds), 'detail': detail}


def validate_v3(records):
    sounds = [a['audio'] for a in records if 'audio' in a]
    assert len(sounds)==len(AUDIO) and {a[0] for a in sounds}==AUDIO, 'Unexpected revision 3 audio actors'
    assert all(vol>0 and active for _,vol,active in sounds), 'Inactive audio actor'
    assert not any('RainCurtain' in a['tags'] for a in records), 'Rain curtain remains'
    assert not any(a['folder'].startswith(('V2/Lounge','V2/Platform','V2/SideWalls','V2/Nocturne/Hearth','V2/City')) for a in records), 'Inherited architecture remains'
    visible=Counter(m[0] for a in records if not a['hidden'] for m in a['meshes'] if m[1] and not m[2])
    assert [visible[m] for m in ['SM_RainDepthLayers','SM_EaveDrips','SM_RainSplashes','SM_RainVolume']]==[1,1,1,0], 'Incorrect visual rain effects'
    for name in COAST_MESHES:
        actors=[a for a in records if a['name']==name and 'CoastV3' in a['tags']]
        assert len(actors)==1 and not actors[0]['hidden'], 'Missing or duplicate coast actor '+name
        expected=['SM_'+name+'HQ',True,False,'MI_CoastalSwell' if name=='Sound' else 'M_'+name+'HQ']
        assert expected in [list(m) for m in actors[0]['meshes']], 'Incorrect HQ coast asset '+name
    for name in PERCH_MESHES:
        actors=[a for a in records if a['name']=='Perch '+name and 'PerchV3' in a['tags']]
        assert len(actors)==1 and not actors[0]['hidden'], 'Missing or duplicate perch actor '+name
        expected=['SM_Perch'+name,True,False,'M_Perch'+name]
        assert expected in [list(m) for m in actors[0]['meshes']], 'Incorrect perch asset '+name
    assert [a['name'] for a in records if 'SaltSpray' in a['tags']]==['Spindrift'], 'Incorrect sea spray actors'
    assert visible['SM_PerchBolster']==4,'Missing custom lumbar pillows'
    assert sum('LoosePillow' in a['tags'] for a in records)==4, 'Expected four movable pillows'
    assert sum('GasFlame' in a['tags'] for a in records)==1, 'Missing fireplace light'
    fixtures={'Sideboard lamp','Tea lamp','Coast lantern','Lounge lamp'}
    assert {a['name'] for a in records if a['actor_class']=='PointLight' and 'PerchV3' in a['tags']}==fixtures, 'Incorrect fixture illumination'
    assert not any(a['name'] in ('Soffit wash','Sea-edge fill','Mantel wash') for a in records), 'Old unmotivated fill lights remain'
    start=[a for a in records if a['name']=='Seated start']
    assert len(start)==1 and abs(start[0]['yaw']-18)<.1, 'Default seat is not oblique to the coast'
    assert all(visible[n]==1 for n in ['SM_'+k+'HQ' for k in COAST_MESHES]+['SM_Perch'+k for k in PERCH_MESHES]), 'New geometry not uniquely visible'
    return {'actors':len(records),'audio_actors':len(sounds),'coast_meshes':len(COAST_MESHES),'perch_meshes':len(PERCH_MESHES),'detail':True}


def write_survey(path, records):
    path = Path(path)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(records, indent=1), encoding='utf-8')
    tmp.replace(path)
