"""Shared Neon Basin layout: coordinate conversion and deterministic 2D generation.

No Unreal dependency. Both the map preview and the Unreal builder use the compiled
JSON produced here, including identical building footprints and sampled routes.
"""
import json,math,re,random,hashlib
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
LAYOUT=PROJECT/'Layout'/'neon_basin.json'

def load():return json.loads(LAYOUT.read_text(encoding='utf-8'))
def world(layout,x,y,z=None):
    v=layout.get('coordinate_origin',layout['viewpoint']);factor=layout['map']['metres_per_unit']*layout['world']['city_scale']
    return ((v['y']-y)*factor-2.05,(x-v['x'])*factor,layout['world']['ground_elevation_m'] if z is None else z)
def edge(x):
    e=700+14*math.sin(x/70)+9*math.sin(x/29+1)
    if x<220:e-=(220-x)*1.2
    if x>980:e-=(x-980)*1.2
    return e
def terrain_height(layout,x,y):
    t=max(0,min(1,(y-edge(x))/(layout.get('coordinate_origin',layout['viewpoint'])['y']-edge(x))))
    return layout['world']['ground_elevation_m']*(1-t*t)
def pip(x,y,poly):
    inside=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return inside
def sample_path(d,step=8):
    tokens=re.findall(r'[MLCSA]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?',d)
    i=0;cur=(0,0);control=None;points=[]
    def point():
        nonlocal i
        p=(float(tokens[i]),float(tokens[i+1]));i+=2;return p
    while i<len(tokens):
        cmd=tokens[i];i+=1
        if cmd=='M':cur=point();points.append(cur);control=None;continue
        if cmd=='L':
            end=point();n=max(1,math.ceil(math.dist(cur,end)/step))
            points.extend(tuple(cur[k]+(end[k]-cur[k])*j/n for k in [0,1]) for j in range(1,n+1));control=None
        elif cmd in ['C','S']:
            c1=point() if cmd=='C' else tuple(2*cur[k]-(control or cur)[k] for k in [0,1])
            c2=point();end=point();n=max(2,math.ceil((math.dist(cur,c1)+math.dist(c1,c2)+math.dist(c2,end))/step))
            for j in range(1,n+1):
                t=j/n;s=1-t
                points.append(tuple(s*s*s*cur[k]+3*s*s*t*c1[k]+3*s*t*t*c2[k]+t*t*t*end[k] for k in [0,1]))
            control=c2
        elif cmd=='A':
            rx,ry,rotation,large,sweep=map(float,tokens[i:i+5]);i+=5;end=point()
            assert rx==ry and rotation==0 and abs(math.dist(cur,end)-2*rx)<.001,'Only source map semicircles are supported'
            center=tuple((cur[k]+end[k])/2 for k in [0,1]);a=math.atan2(cur[1]-center[1],cur[0]-center[0]);delta=math.pi*(1 if sweep else -1)
            n=max(2,math.ceil(math.pi*rx/step));points.extend((center[0]+rx*math.cos(a+delta*j/n),center[1]+ry*math.sin(a+delta*j/n)) for j in range(1,n+1));control=None
        else:raise ValueError(cmd)
        cur=end
    return [list(p) for p in points]

def compile_layout(layout):
    rng=random.Random(layout['seed']);roads=layout['roads']
    for road in roads:road['points']=sample_path(road['d'])
    layout['river']['points']=sample_path(layout['river']['d'])
    buckets={};cell=32
    for route in roads+[dict(layout['river'],r=25)]:
        for x,y in route['points']:buckets.setdefault((int(x//cell),int(y//cell)),[]).append((x,y,route['r']))
    def blocked(x,y,pad):
        if y+pad>edge(x)-3:return True
        for i in range(int(x//cell)-2,int(x//cell)+3):
            for j in range(int(y//cell)-2,int(y//cell)+3):
                if any((x-a)**2+(y-b)**2<(radius+pad)**2 for a,b,radius in buckets.get((i,j),[])):return True
        return any((x-p['x'])**2+(y-p['y'])**2<(p.get('exclusion_radius_units',0)+pad)**2 for p in layout['landmarks'] if p.get('exclusion_radius_units',0))
    buildings=[]
    for d in layout['districts']:
        poly=d['poly'];cx=sum(p[0] for p in poly)/len(poly);cy=sum(p[1] for p in poly)/len(poly)
        n=math.ceil(max(max(p[0] for p in poly)-min(p[0] for p in poly),max(p[1] for p in poly)-min(p[1] for p in poly))/d['cell'])+2
        a=math.radians(d['ang']);co=math.cos(a);si=math.sin(a)
        for i in range(-n,n+1):
            for j in range(-n,n+1):
                dx=(i+.5)*d['cell'];dy=(j+.5)*d['cell'];x=cx+dx*co-dy*si;y=cy+dx*si+dy*co
                if not pip(x,y,poly) or rng.random()>d['p']:continue
                h=rng.random()**d['hp'];w=d['cell']*rng.uniform(.5,.88);depth=d['cell']*rng.uniform(.5,.88)
                if blocked(x,y,max(w,depth)*.55):continue
                height=d['height_range_m'][0]+h*(d['height_range_m'][1]-d['height_range_m'][0])
                buildings.append(dict(id=f"{d['id']}_{len(buildings):04}",district=d['id'],x=round(x,3),y=round(y,3),width=round(w,3),depth=round(depth,3),height_m=round(height,2),rotation=d['ang']))
    # Authored infill is appended without consuming the base layout's random stream.
    # This keeps all established districts and their IDs stable.
    known_ids={b['id'] for b in buildings}
    districts={d['id'] for d in layout['districts']}
    for extra in layout.get('building_additions',[]):
        assert extra['id'] not in known_ids,'Duplicate authored building ID'
        assert extra['district'] in districts,'Unknown authored building district'
        assert all(float(extra[k])>0 for k in ['width','depth','height_m'])
        buildings.append(dict(extra));known_ids.add(extra['id'])
    # Authored focal buildings retain deterministic footprints and IDs.
    overrides=layout.get('building_overrides',{})
    known={b['id'] for b in buildings}
    assert set(overrides)<=known,'A building override no longer matches this layout; review its ID before regenerating'
    for b in buildings:
        override=overrides.get(b['id'],{})
        assert set(override)<= {'height_m','width','depth','base_raise_m'},'Unsupported building override'
        for key,value in override.items():
            assert 0<float(value)<(10000 if key in ['height_m','base_raise_m'] else 200),'Invalid authored building dimension'
            b[key]=float(value)
    removals=layout.get('building_removals',[])
    assert len(set(removals))==len(removals) and set(removals)<=known,'Invalid removed building IDs'
    buildings=[b for b in buildings if b['id'] not in set(removals)]
    layout['buildings']=buildings
    v=layout['viewpoint']
    for p in layout['landmarks']:
        p['distance_m']=round(math.hypot(p['x']-v['x'],p['y']-v['y'])*layout['map']['metres_per_unit']*layout['world']['city_scale'],2)
        p['bearing_degrees']=round(math.degrees(math.atan2(p['x']-v['x'],v['y']-p['y'])),3) if p['id']!='terrace' else 0
    layout['world']['opening_degrees']=layout['world'].get('fixed_opening_degrees',2*(max(abs(p['bearing_degrees']) for p in layout['landmarks'])+3))
    layout['revision']=hashlib.sha256(json.dumps({k:v for k,v in layout.items() if k not in ['revision']},sort_keys=True).encode()).hexdigest()[:12]
    return layout

def save(layout):
    LAYOUT.parent.mkdir(exist_ok=True)
    LAYOUT.write_text(json.dumps(compile_layout(layout),indent=2),encoding='utf-8')
if __name__=='__main__':save(load())
