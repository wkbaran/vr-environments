"""Add repeatable perimeter blocks around the pyramids, retaining all base buildings."""
import copy,json,math,random,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import basin_layout,export_basin_map
P=Path(__file__).resolve().parents[1]

def segment_distance(x,y,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/max(dx*dx+dy*dy,1e-9)))
    return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)

def generate(L):
    factor=L['map']['metres_per_unit']*L['world']['city_scale']
    polygon=next(d['poly'] for d in L['districts'] if d['id']=='plaza')
    originals=[b for b in L['buildings'] if not b['id'].startswith('plaza_infill_')]
    occupied=[(b['x'],b['y'],math.hypot(b['width'],b['depth'])/2) for b in originals]
    routes=[(r['points'],r['width_m']/factor/2) for r in L['roads']]
    routes.append((L['river']['points'],L['river']['width_units']/2))
    pyramids=[(next(p for p in L['landmarks'] if p['id']==ident),angle) for ident,angle in [('obsidian',8),('lesser',14)]]
    extras=[];clearances=[];rng=random.Random(20261023)
    for hero,angle in pyramids:
        a=math.radians(-angle);co=math.cos(a);si=math.sin(a)
        half=hero['width_m']/factor/2
        for row in range(3):
            extent=half+9+row*12
            count=max(4,round(extent*2/12))
            for side in range(4):
                for j in range(count):
                    tangent=-extent+(j+.5)*extent*2/count
                    dx,dy=[(-extent,tangent),(tangent,extent),(extent,-tangent),(-tangent,-extent)][side]
                    x=hero['x']+dx*co-dy*si;y=hero['y']+dx*si+dy*co
                    w=rng.uniform(5.2,7.6);d=rng.uniform(5.0,7.4);radius=math.hypot(w,d)/2
                    if not all(basin_layout.pip(x+sx*radius,y+sy*radius,polygon) for sx,sy in [(-1,-1),(-1,1),(1,-1),(1,1)]):continue
                    if any(math.hypot(x-ox,y-oy)<radius+rr+1.5 for ox,oy,rr in occupied):continue
                    if any(segment_distance(x,y,p,q)<radius+width+2 for pts,width in routes for p,q in zip(pts,pts[1:])):continue
                    safe=True;nearest=1e9
                    for pyramid,rot in pyramids:
                        r=math.radians(-rot);px=x-pyramid['x'];py=y-pyramid['y']
                        qx=abs(px*math.cos(r)+py*math.sin(r));qy=abs(-px*math.sin(r)+py*math.cos(r))
                        hw=pyramid['width_m']/factor/2
                        clearance=math.hypot(max(0,qx-hw),max(0,qy-hw))-radius
                        nearest=min(nearest,clearance*factor)
                        if clearance<3:safe=False
                    if not safe:continue
                    b=dict(id=f"plaza_infill_{hero['id']}_{row}_{side}_{j:02}",district='plaza',x=round(x,3),y=round(y,3),width=round(w,3),depth=round(d,3),height_m=round(rng.uniform(90,175)+row*20,2),rotation=angle)
                    extras.append(b);occupied.append((x,y,radius));clearances.append(nearest)
    return extras,clearances

if __name__=='__main__':
    L=basin_layout.load();before=copy.deepcopy(L)
    backup=P/'Layout/neon_basin_before_plaza_density.json'
    if not backup.exists():backup.write_text(json.dumps(L,indent=2))
    extras,clearances=generate(L)
    assert len(extras)>=60,('Too few infill buildings',len(extras))
    L['building_additions']=[b for b in L.get('building_additions',[]) if not b['id'].startswith('plaza_infill_')]+extras
    basin_layout.save(L);after=basin_layout.load()
    previous={b['id']:b for b in before['buildings'] if not b['id'].startswith('plaza_infill_')}
    now={b['id']:b for b in after['buildings']}
    assert all(now[k]==v for k,v in previous.items()),'An established building changed'
    assert basin_layout.compile_layout(copy.deepcopy(after))==after
    export_basin_map.export()
    result=dict(ok=True,revision=after['revision'],added=len(extras),plaza_total=sum(b['district']=='plaza' for b in after['buildings']),city_total=len(after['buildings']),unchanged_existing=len(previous),minimum_pyramid_clearance_m=round(min(clearances),1),source='Tools/densify_plaza.py')
    (P/'Validation/plaza_density_layout.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
