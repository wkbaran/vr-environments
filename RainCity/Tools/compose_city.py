"""Author skyline proportions and mixed district edges in the shared layout.

Pure Python: retains the base generator's random stream and established IDs.
Additional parcels respect actual road widths, water, buildings and landmarks.
"""
import copy,json,math,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import basin_layout,export_basin_map
from densify_plaza import segment_distance
P=Path(__file__).resolve().parents[1]
RANGES={'core':[900,2400],'north':[700,2200],'west':[650,1850],
        'crim':[550,1500],'east':[400,1250],'screen':[350,1000],
        'plaza':[120,550],'circuit':[100,450],'sprawl':[30,300]}
PYRAMIDS={'obsidian':(1350,550),'lesser':(1100,405)}

def poly_distance(x,y,poly):
    return 0 if basin_layout.pip(x,y,poly) else min(segment_distance(x,y,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))

def generate(L):
    rng=random.Random(20261024);factor=L['map']['metres_per_unit']*L['world']['city_scale']
    districts=L['districts'];occupied=[(b['x'],b['y'],math.hypot(b['width'],b['depth'])*.55) for b in L['buildings']]
    routes=[(r['points'],r['width_m']/factor/2) for r in L['roads']]
    water=L['river']['points'];river_half=L['river']['width_units']/2
    landmarks=[p for p in L['landmarks'] if p['height_m']>0 and p['id']!='halo']
    candidates=[]
    for iy in range(6,58):
        for ix in range(1,100):
            x=ix*12+rng.uniform(-3,3);y=iy*12+rng.uniform(-3,3)
            nearest=sorted([(poly_distance(x,y,d['poly']),i,d) for i,d in enumerate(districts)],key=lambda v:(v[0],v[1]))[:2]
            edge_distance=min(segment_distance(x,y,a,b) for a,b in zip(nearest[0][2]['poly'],nearest[0][2]['poly'][1:]+nearest[0][2]['poly'][:1]))
            near_pyramid=any(math.hypot(x-p['x'],y-p['y'])<90 for p in landmarks if p['id'] in PYRAMIDS)
            # Inside narrow district borders, across their gaps, and at pyramid bases.
            if nearest[0][0]>26 or not (nearest[1][0]<70 or edge_distance<22 or near_pyramid):continue
            candidates.append((x,y,nearest))
    rng.shuffle(candidates);extras=[];checks=[]
    for x,y,nearest in candidates:
        back=max(0,min(1,(520-y)/250))
        w=rng.uniform(6.0,9.0)+back*3;depth=rng.uniform(6.0,9.5)+back*3
        radius=math.hypot(w,depth)*.55
        if y+radius>basin_layout.edge(x)-5:continue
        clearance=min(math.hypot(x-ox,y-oy)-radius-rr for ox,oy,rr in occupied)
        if clearance<2:continue
        road_clearance=min(segment_distance(x,y,a,b)-radius-half for pts,half in routes for a,b in zip(pts,pts[1:]))
        if road_clearance<2.5:continue
        water_clearance=min(segment_distance(x,y,a,b)-radius-river_half for a,b in zip(water,water[1:]))
        if water_clearance<3:continue
        hero_clearance=1e9
        for p in landmarks:
            dx=x-p['x'];dy=y-p['y']
            if p['id'] in PYRAMIDS:
                ang=math.radians({'obsidian':8,'lesser':14}[p['id']])
                qx=abs(dx*math.cos(ang)+dy*math.sin(ang));qy=abs(-dx*math.sin(ang)+dy*math.cos(ang))
                half=p['width_m']/factor/2
                gap=math.hypot(max(0,qx-half),max(0,qy-half))-radius
            else:
                # Broad reserve accounts for projecting roofs, tower wings and rings.
                reserve=p['width_m']/factor*(1.05 if p['id'] in ['core','window'] else .85)
                gap=math.hypot(dx,dy)-reserve-radius
            hero_clearance=min(hero_clearance,gap)
        if hero_clearance<4:continue
        weights=[math.exp(-a[0]/24) for a in nearest];mix=weights[1]/sum(weights)
        district=nearest[1 if rng.random()<mix else 0][2]
        low=sum(v[2]['height_range_m'][0]*wt for v,wt in zip(nearest,weights))/sum(weights)
        high=sum(v[2]['height_range_m'][1]*wt for v,wt in zip(nearest,weights))/sum(weights)
        height=low+(high-low)*rng.random()**1.15
        # Buildings in front of the pyramids remain subordinate to their silhouette.
        if 210<x<805 and y>400:height=min(height,480)
        pair=[n[2]['id'] for n in nearest]
        item=dict(id=f'transition_{len(extras):04}',district=district['id'],x=round(x,3),y=round(y,3),
                  width=round(w,3),depth=round(depth,3),height_m=round(height,2),rotation=district['ang'],transition_between=pair)
        extras.append(item);occupied.append((x,y,radius));checks.append([clearance,road_clearance,water_clearance,hero_clearance])
    return extras,checks

def main():
    L=basin_layout.load();backup=P/'Layout/neon_basin_before_composition.json'
    assert 'massing_pass' not in L,'This composition stage is superseded by city_massing.py; use the latest authoring stage.'
    if not backup.exists():backup.write_text(json.dumps(L,indent=2),encoding='utf-8')
    original=json.loads(backup.read_text());original_base={b['id']:b for b in original['buildings']}
    for district in L['districts']:district['height_range_m']=RANGES[district['id']]
    for p in L['landmarks']:
        if p['id'] in PYRAMIDS:p['height_m'],p['width_m']=PYRAMIDS[p['id']]
    # Keep exclusion radii unchanged: altering them would change generated IDs.
    L['building_additions']=[b for b in L.get('building_additions',[]) if not b['id'].startswith('transition_')]
    L=basin_layout.compile_layout(L)
    extras,clearances=generate(L)
    assert len(extras)>=120,('Too little connecting infill',len(extras))
    L['building_additions']+=extras
    L['composition_pass']={'name':'Connected skyline v1','height_ranges_m':RANGES,'transition_seed':20261024,
                           'pyramid_dimensions_m':PYRAMIDS,'atmosphere_changed':False}
    basin_layout.save(L);after=basin_layout.load();now={b['id']:b for b in after['buildings']}
    for ident,b in original_base.items():
        assert ident in now
        assert all(now[ident][k]==b[k] for k in ['x','y','width','depth','district','rotation']),ident
    assert basin_layout.compile_layout(copy.deepcopy(after))==after
    assert after['world']==original['world'] and after['roads']==original['roads'] and after['river']==original['river']
    export_basin_map.export()
    counts={d['id']:sum(b['district']==d['id'] for b in extras) for d in L['districts']}
    result={'ok':True,'revision':after['revision'],'existing_footprints_preserved':len(original_base),'added':len(extras),
            'additions_by_architecture':counts,'total':len(after['buildings']),
            'minimum_clearance_m':dict(zip(['buildings','roads','water','landmarks'],[round(min(v[i] for v in clearances)*10,1) for i in range(4)])),
            'pyramid_dimensions_m':PYRAMIDS,'height_ranges_m':RANGES,'atmosphere_changed':False}
    (P/'Validation/composition_layout.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
