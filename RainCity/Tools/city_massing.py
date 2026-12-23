"""Broader rear skyline, doubled Sprawl and terrace-facing Screen Tower.
Deterministic authoring from the preserved pre-massing layout; no Unreal dependency.
"""
import copy,json,math,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import basin_layout,export_basin_map
from densify_plaza import segment_distance
P=Path(__file__).resolve().parents[1]

def rear(b,L):
    river=L['river']['points'];p=min(zip(river,river[1:]),key=lambda ab:abs((ab[0][0]+ab[1][0])/2-b['x']))
    a,z=p;t=max(0,min(1,(b['x']-a[0])/max(z[0]-a[0],.001)))
    return b['y']<a[1]+t*(z[1]-a[1])-L['river']['width_units']/2

def corners(b,pad=1.2):
    # A small allowance for projecting ledges beyond the normalized footprint.
    w=b['width']*.54+pad;d=b['depth']*.54+pad;a=math.radians(b['rotation']);co=math.cos(a);si=math.sin(a)
    return [(b['x']+x*co-y*si,b['y']+x*si+y*co) for x,y in [(-w,-d),(w,-d),(w,d),(-w,d)]]

def overlaps(a,b):
    if math.hypot(a['x']-b['x'],a['y']-b['y'])>(math.hypot(a['width'],a['depth'])+math.hypot(b['width'],b['depth']))*.55+4:return False
    pa=corners(a);pb=corners(b)
    for poly in [pa,pb]:
        for i in [0,1]:
            dx=poly[i+1][0]-poly[i][0];dy=poly[i+1][1]-poly[i][1]
            qa=[x*(-dy)+y*dx for x,y in pa];qb=[x*(-dy)+y*dx for x,y in pb]
            if max(qa)<min(qb) or max(qb)<min(qa):return False
    return True

def clearance(b,L,margin=1.2):
    factor=L['map']['metres_per_unit']*L['world']['city_scale'];radius=math.hypot(b['width'],b['depth'])*.54
    x=b['x'];y=b['y']
    if y+radius>basin_layout.edge(x)-3:return False
    for route in L['roads']:
        if any(segment_distance(x,y,a,z)<radius+route['width_m']/factor/2+margin for a,z in zip(route['points'],route['points'][1:])):return False
    if any(segment_distance(x,y,a,z)<radius+L['river']['width_units']/2+margin for a,z in zip(L['river']['points'],L['river']['points'][1:])):return False
    for p in L['landmarks']:
        if p['height_m']<=0 or p['id']=='halo':continue
        if p['id'] in ['obsidian','lesser']:
            hero=dict(x=p['x'],y=p['y'],width=p['width_m']/factor,depth=p['width_m']/factor,rotation=8 if p['id']=='obsidian' else 14)
            if overlaps(b,hero):return False
        elif math.hypot(x-p['x'],y-p['y'])<radius+p['width_m']/factor*(1.05 if p['id'] in ['core','window'] else .85)+margin:return False
    return True

def main():
    assert 'coordinate_origin' not in basin_layout.load(),'The terrace/depth pass is newer. Use refresh_city_composition.py or the full V2 builder to preserve it.'
    backup=P/'Layout/neon_basin_before_massing.json'
    if not backup.exists():backup.write_text(json.dumps(basin_layout.load(),indent=2))
    L=json.loads(backup.read_text());before=copy.deepcopy(L);rng=random.Random(20261025)
    old=L['buildings'];far=[b for b in old if rear(b,L)];front=[b for b in old if not rear(b,L)]
    target=round(len(far)*.64);priority=list(far);rng.shuffle(priority)
    focal=set(L.get('building_overrides',{}));priority.sort(key=lambda b:0 if b['id'] in focal else 1)
    keep=[];occupied=list(front);ratios=[]
    for b in priority:
        if len(keep)>=target:break
        for width_factor,depth_factor in [(1.55,1.35),(1.4,1.25),(1.25,1.18)]:
            c=dict(b,width=round(b['width']*width_factor,3),depth=round(b['depth']*depth_factor,3))
            if not clearance(c,L) or any(overlaps(c,o) for o in occupied):continue
            keep.append(c);occupied.append(c);ratios.append(width_factor)
            L.setdefault('building_overrides',{}).setdefault(b['id'],{}).update(width=c['width'],depth=c['depth'])
            break
    assert all(b['id'] in {k['id'] for k in keep} for b in far if b['id'] in focal),'A focal building would be lost'
    assert len(keep)>=len(far)*.45,('Too few safe rear parcels',len(keep))
    kept={b['id'] for b in keep};L['building_removals']=[b['id'] for b in far if b['id'] not in kept]
    L=basin_layout.compile_layout(L);occupied=list(L['buildings'])
    sprawl=[b for b in old if b['district']=='sprawl'];count=len(sprawl)
    polygon=next(d['poly'] for d in L['districts'] if d['id']=='sprawl');candidates=[]
    for iy in range(103,142):
        for ix in range(20,221):
            x=ix*5+rng.uniform(-1.5,1.5);y=iy*5+rng.uniform(-1.5,1.5)
            if basin_layout.pip(x,y,polygon):candidates.append((x,y))
    rng.shuffle(candidates);added=[]
    for x,y in candidates:
        width=rng.uniform(2.8,5.0);depth=rng.uniform(2.8,5.0)
        b=dict(id=f'sprawl_dense_{len(added):04}',district='sprawl',x=round(x,3),y=round(y,3),width=round(width,3),depth=round(depth,3),height_m=round(rng.uniform(40,180),2),rotation=5)
        if not all(basin_layout.pip(px,py,polygon) for px,py in corners(b)):continue
        if any(overlaps(b,o) for o in occupied) or not clearance(b,L):continue
        added.append(b);occupied.append(b)
        if len(added)==count:break
    assert len(added)==count,('Could not safely double Sprawl',len(added),count)
    L['building_additions']+=added
    screen=next(p for p in L['landmarks'] if p['id']=='screen');screen['rotation_degrees']=screen['bearing_degrees']
    L['massing_pass']={'name':'Broad rear skyline and dense Sprawl','rear_keep_fraction':.64,'rear_width_factors':[1.55,1.4,1.25],'seed':20261025,'ground_treatment':'black, with vegetation and scattered light pools'}
    basin_layout.save(L);after=basin_layout.load();assert basin_layout.compile_layout(copy.deepcopy(after))==after
    assert all(not overlaps(a,b) for i,a in enumerate(keep) for b in keep[i+1:])
    export_basin_map.export()
    result={'ok':True,'revision':after['revision'],'rear_before':len(far),'rear_after':len(keep),'removed':len(far)-len(keep),
            'mean_rear_width_multiplier':round(sum(ratios)/len(ratios),3),'sprawl_before':count,'sprawl_after':count+len(added),
            'total':len(after['buildings']),'screen_yaw_degrees':screen['rotation_degrees'],'new_parcels_clear_roads_water_and_buildings':True}
    (P/'Validation/massing_layout.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

if __name__=='__main__':main()
