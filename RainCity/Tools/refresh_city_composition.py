"""Refresh ordinary city instances, pyramid sizes and Screen Tower facing.

Use the full V2 builder for changes to other landmarks, terrain or roads.
Rerun city_ground.py after changing footprints to regenerate safe dressing locations.
Keeps existing components, lighting assignments, lounge and effects intact.
"""
import unreal as u,json,sys,traceback
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
import basin_layout

def apply():
    L=basin_layout.load();actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
    all_actors=actors.get_all_level_actors();districts=[d['id'] for d in L['districts']]
    groups=['V2/City/Districts/'+d for d in districts]+['V2/City/Landmarks/obsidian','V2/City/Landmarks/lesser','V2/City/Landmarks/screen','V2/City/Landmarks/core']
    def state(a):
        p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d()
        return (p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z)
    untouched={a.get_path_name():state(a) for a in all_actors if str(a.get_folder_path()) not in groups}
    components={};reports={};lighting={}
    # Preflight every existing kit and material assignment before modifying instances.
    for ident in districts:
        result=json.loads((P/f'Validation/{ident}_architecture.json').read_text());assert result['ok']
        reports[ident]=result
        for actor in all_actors:
            if str(actor.get_folder_path())!='V2/City/Districts/'+ident:continue
            for c in actor.get_components_by_class(u.InstancedStaticMeshComponent):
                family=c.static_mesh.get_name().removeprefix('SM_'+ident.title()+'_')
                components[(ident,family)]=c
                lighting[(ident,family)]=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())]
        assert all((ident,f) in components for f in result['families'])
    factor=L['map']['metres_per_unit']*L['world']['city_scale'];base=L['world']['ground_elevation_m']
    for ident,result in reports.items():
        for family in result['families']:components[(ident,family)].clear_instances()
        entries=[];buildings=[b for b in L['buildings'] if b['district']==ident]
        for i,b in enumerate(buildings):
            family=L.get('rear_skyline_pass',{}).get('family_overrides',{}).get(b['id'],result['families'][i%len(result['families'])]);c=components[(ident,family)]
            x,y,z=basin_layout.world(L,b['x'],b['y']);z+=b.get('base_raise_m',0);dimensions=[b['depth']*factor,b['width']*factor,b['height_m']]
            t=u.Transform(location=u.Vector(x*100,y*100,z*100),rotation=u.Rotator(pitch=0,yaw=b['rotation'],roll=0),scale=u.Vector(*dimensions))
            index=c.add_instance(t,world_space=True)
            entries.append(dict(id=b['id'],family=family,index=index,group='V2/City/Districts/'+ident,position_m=[x,y,z],dimensions_m=dimensions))
        heroes=[e for e in result['instances'] if e['group']!='V2/City/Districts/'+ident]
        result.update(revision=L['revision'],district_buildings=len(buildings),instances=entries+heroes,repositioned_by='Tools/refresh_city_composition.py')
    screen=next(p for p in L['landmarks'] if p['id']=='screen')
    for ident,angle in [('obsidian',8),('lesser',14),('screen',screen.get('rotation_degrees',0)),('core',0)]:
        p=next(p for p in L['landmarks'] if p['id']==ident);group='V2/City/Landmarks/'+ident
        cs=[c for a in all_actors if str(a.get_folder_path())==group for c in a.get_components_by_class(u.InstancedStaticMeshComponent)]
        assert len(cs)==1 and cs[0].get_instance_count()==1
        c=cs[0];c.clear_instances();x,y,z=basin_layout.world(L,p['x'],p['y']);z+=p.get('base_raise_m',0)
        dims=[p.get('depth_m',p['width_m']),p['width_m'],p['height_m']]
        c.add_instance(u.Transform(location=u.Vector(x*100,y*100,z*100),rotation=u.Rotator(pitch=0,yaw=angle,roll=0),scale=u.Vector(*dims)),world_space=True)
        e=next(e for e in reports[ident if ident in ['screen','core'] else 'plaza']['instances'] if e['id']==ident);e.update(position_m=[x,y,z],dimensions_m=dims,index=0,rotation_degrees=angle)
    for key,c in components.items():
        assert lighting[key]==[c.get_material(i).get_path_name() for i in range(c.get_num_materials())]
    assert untouched=={a.get_path_name():state(a) for a in all_actors if str(a.get_folder_path()) not in groups}
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    for ident,result in reports.items():(P/f'Validation/{ident}_architecture.json').write_text(json.dumps(result,indent=2))
    result={'ok':True,'revision':L['revision'],'district_buildings':{d:r['district_buildings'] for d,r in reports.items()},
            'lighting_assignments_preserved':True,'untouched_other_actors':len(untouched),'atmosphere_changed':False}
    (P/'Validation/composition_apply.json').write_text(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    try:apply()
    except Exception:
        (P/'Validation/composition_apply.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
