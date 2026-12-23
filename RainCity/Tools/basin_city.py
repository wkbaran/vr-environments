"""Build the city from Layout/neon_basin.json; all dimensions below are metres."""
import math,random,importlib
import unreal as u
import basin_layout,basin_materials

def build(shape,m,meshes,material,report):
    importlib.reload(basin_layout);importlib.reload(basin_materials)
    L=basin_layout.load();world=lambda x,y,z=None:basin_layout.world(L,x,y,z)
    base=L['world']['ground_elevation_m'];factor=L['map']['metres_per_unit']*L['world']['city_scale']
    holo=basin_materials.setup(m,meshes,material,report)
    meshes['BasinHillside']=u.load_asset('/Game/Retreat/V2/Meshes/SM_BasinHillside');assert meshes['BasinHillside']
    def put(label,pos,size,mat='pan_city',mesh='Cube',rot=(0,0,0),group='Ground'):
        shape(label,((pos[0]*100-50000)/20,pos[1]*5,(pos[2]*100+64000)/20),tuple(v*5 for v in size),mat,mesh,rot,'V2/City/'+group)
    def beam(label,a,b,width=2,mat='pan_cyan',group='Roads'):
        d=[b[i]-a[i] for i in range(3)];length=math.sqrt(sum(v*v for v in d))
        if length<.01:return
        yaw=math.degrees(math.atan2(d[1],d[0]));pitch=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
        put(label,tuple((a[i]+b[i])/2 for i in range(3)),(length,width,width),mat,rot=(0,pitch,yaw),group=group)
    def ring(label,c,r,mat='pan_cyan',vertical=False,group='Landmarks'):
        pts=[(c[0]+(0 if vertical else r*math.cos(a)),c[1]+r*math.cos(a) if vertical else c[1]+r*math.sin(a),c[2]+r*math.sin(a) if vertical else c[2]) for a in [i*math.tau/40 for i in range(41)]]
        for a,b in zip(pts,pts[1:]):beam(label,a,b,max(2,r*.025),mat,group)
    def panel(label,xy,z,width,height,mat,group):
        x,y=xy;yaw=math.degrees(math.atan2(y,x+2.05))
        put(label,(x,y,z),(1,width,height),mat,'HoloPanel',(0,0,yaw),group)
    # Surface haze is shared with the city, so skyline silhouettes fade continuously.
    put('Basin floor',(5000,0,base-20),(22000,20000,35),'pan_roof')
    put('Jungle hillside',(0,0,0),(1,1,1),'pan_green','BasinHillside',group='Hillside')
    rng=random.Random(L['seed'])
    for i in range(180):
        x=rng.uniform(80,1120);y=rng.uniform(basin_layout.edge(x)+5,880)
        p=world(x,y,basin_layout.terrain_height(L,x,y))
        if math.hypot(p[0]+2.05,p[1])<180:continue
        w=rng.uniform(25,65);put('Forest canopy',(p[0],p[1],p[2]+w*.25),(w,w,w*.65),'pan_green','Sphere',group='Hillside')
    for b in L['buildings']:
        h=b['height_m'];x,y,_=world(b['x'],b['y']);w=b['width']*factor;d=b['depth']*factor
        group='Districts/'+b['district'];rot=(0,0,b['rotation'])
        put(b['id'],(x,y,base+h/2),(d,w,h),rot=rot,group=group)
        put('Roof',(x,y,base+h+2),(d*1.02,w*1.02,4),'pan_roof',rot=rot,group=group)
        if rng.random()<.27:put('Roof garden',(x,y,base+h+5),(d*.65,w*.65,3),'pan_green',rot=rot,group=group)
        if rng.random()<.16:
            mat='pan_amber' if b['district'] in ['crim','sprawl','west'] else 'pan_cyan'
            put('Roof light',(x-d*.51,y,base+h*.8),(2,w*.45,5),mat,rot=rot,group=group)
    # Geometry follows the same sampled routes used by the map and traffic shader.
    routes=[dict(L['river'],id='river',cls='water',width_m=L['river']['width_units']*factor)]+L['roads']
    for r in routes:
        kind=r['cls'];group='Water' if kind=='water' else 'Routes/'+r['id']
        points=[]
        for x,y in r['points']:
            z=r['elevation_m'] if kind=='water' else max(r['elevation_m'],basin_layout.terrain_height(L,x,y)+1.8)
            points.append(world(x,y,z))
        for i,(a,b) in enumerate(zip(points,points[1:])):
            delta=[b[k]-a[k] for k in range(3)];length=math.dist(a,b);mid=tuple((a[k]+b[k])/2 for k in range(3))
            yaw=math.degrees(math.atan2(delta[1],delta[0]));pitch=math.degrees(math.atan2(delta[2],math.hypot(*delta[:2])))
            put(r['id'],mid,(length+1,r['width_m'],1 if kind=='water' else 3),'water' if kind=='water' else 'pan_roof',rot=(0,pitch,yaw),group=group)
            if kind in ['hwy','bridge','mono','neon']:
                light='pan_amber' if kind in ['hwy','neon'] else 'pan_cyan'
                if kind=='mono' or i%3==0:beam('Route lights',(a[0],a[1],a[2]+2),(b[0],b[1],b[2]+2),1.2,light,group)
            if kind in ['bridge','mono'] and i%5==0:
                h=max(1,mid[2]-base);put('Elevated pier',(mid[0],mid[1],base+h/2),(8,8,h),'pan_roof',group=group)
        if kind=='mono':
            for f in [0,.24,.47,.72,1]:
                p=points[round(f*(len(points)-1))];put('Monorail station',(p[0],p[1],p[2]+8),(80,28,16),'pan_glass',group=group)
    # Original animated symbols inspired by the map's landmark descriptions.
    m['holo_jelly']=holo('M_BasinJellyfish',r'''
float2 p=(UV-.5)*2;float aa=max(length(fwidth(p)),.012);
float dome=abs(length(float2(p.x/.68,(p.y+.3)/.5))-1);
float v=(1-smoothstep(.016,.016+aa,dome))*step(p.y,-.26);
v+=(1-smoothstep(.015,.015+aa,abs(p.y+.26)))*step(abs(p.x),.68);
for(int i=0;i<7;i++){float x=(i-3)*.17+.06*sin(p.y*6+T*.45+i);v+=(1-smoothstep(.01,.01+aa,abs(p.x-x)))*step(-.25,p.y)*step(p.y,.8-.06*abs(i-3));}
return float3(.3,1.3,2.9)*v;
''')
    m['holo_grid']=holo('M_BasinCircuitGrid',r'''
float2 p=(UV-.5)*2;float aa=max(length(fwidth(p)),.008);
float2 q=abs(frac((p+.12*sin(p.yx*4))*5)-.5);
float lines=(1-smoothstep(.025,.025+aa*5,min(q.x,q.y)))*.3;
float heart=abs(length(float2(p.x,p.y*.8))-.72);
float rim=1-smoothstep(.012,.012+aa,heart);
float mask=saturate((1-max(abs(p.x),abs(p.y)))*8);
return float3(.1,1.2,2.8)*(lines+rim)*mask*(.85+.15*sin(T*.4));
''')
    landmarks=[]
    for p in L['landmarks']:
        ident=p['id'];x,y,_=world(p['x'],p['y']);h=p['height_m'];w=p['width_m'];g='Landmarks/'+ident
        landmarks.append(dict(id=ident,name=p['name'],world_m=[x,y,base],distance_m=p['distance_m'],bearing_degrees=p['bearing_degrees'],height_m=h))
        if ident in ['terrace','crimson','skybridge']:continue
        if ident in ['obsidian','lesser']:
            angle=8 if ident=='obsidian' else 14
            put(p['name'],(x,y,base+h/2),(w,w,h),'pan_glass','Pyramid',(0,0,angle),g)
            a=math.radians(angle)
            for sx,sy in [(-1,-1),(-1,1),(1,-1),(1,1)]:
                dx=sx*w/2;dy=sy*w/2
                beam('Pyramid illuminated edge',(x+dx*math.cos(a)-dy*math.sin(a),y+dx*math.sin(a)+dy*math.cos(a),base),(x,y,base+h),2.5,'pan_cyan',g)
            for f in [.26,.62,.85]:
                width=w*(1-f)
                put('Pyramid band',(x,y,base+h*f),(width+3,width+3,5),'pan_cyan',rot=(0,0,angle),group=g)
        elif ident=='core':
            for offset,mult in [(-.6,.76),(0,1),(.6,.86)]:
                put('Core tower',(x,y+offset*w,base+h*mult/2),(w,w*.62,h*mult),'pan_city','TaperedTower',group=g)
                beam('Core seam',(x-w*.51,y+offset*w,base+h*.25),(x-w*.51,y+offset*w,base+h*mult),3,'pan_cyan',g)
            panel('Core display',(x-w*.53,y),base+h*.60,w*.45,h*.55,'holo_banner',g)
            put('Core antenna',(x,y,base+h+130),(12,12,260),'pan_cyan',group=g)
        elif ident=='halo':
            put('Halo support',(x,y,base+h*.35),(95,95,h*.70),'pan_city',group=g)
            ring('Halo crown',(x,y,base+h),w,'pan_amber',True,g)
            ring('Halo inner crown',(x,y,base+h),w*.8,'pan_cyan',True,g)
        elif ident=='fountain':
            for radius in [w*.4,w*.6]:ring('Fountain pool',(x,y,base+8),radius,'pan_cyan',False,g)
            for j in range(17):
                a=j*math.tau/17;r=w*.35
                put('Fountain jet',(x+r*math.cos(a),y+r*math.sin(a),base+h*.5),(3,3,h*(.8+.2*math.sin(j))),'pan_cyan',group=g)
        elif ident in ['jelly','screen','adspire']:
            put(p['name'],(x,y,base+h/2),(w,w*1.2,h),'pan_city',group=g)
            put('Overhanging crown',(x,y,base+h),(w*1.5,w*1.7,35),'pan_roof',group=g)
            display='holo_jelly' if ident=='jelly' else 'holo_globe' if ident=='screen' else 'holo_banner'
            panel('Tower display',(x-w*.54,y),base+h*.62,w*.92,h*.52,display,g)
            for side in [-1,1]:beam('Crown light',(x-w*.76,y+side*w*.65,base+h-12),(x-w*.76,y+side*w*.25,base+h-12),4,'pan_cyan',g)
        elif ident=='grid':
            panel('Circuit heart',(x,y),base+h,w,h,'holo_grid',g)
            for j in range(7):
                beam('Circuit plaza',(x-w*.4,y+(j-3)*w*.12,base+4),(x+w*.4,y+(j-3)*w*.12,base+4),2,'pan_cyan',g)
        elif ident=='window':
            for offset,mult in [(-.7,.75),(0,1),(.7,.85)]:
                put('Window tower',(x,y+offset*w,base+h*mult/2),(w,w*.6,h*mult),'pan_city',group=g)
                put('Warm crown',(x,y+offset*w,base+h*mult),(w,w*.6,8),'pan_amber',group=g)
    report['neon_basin']={'revision':L['revision'],'source':'Layout/neon_basin.json','districts':len(L['districts']),'buildings':len(L['buildings']),'roads':len(L['roads']),'landmarks':landmarks,'city_scale':L['world']['city_scale'],'metres_per_map_unit':factor,'ground_elevation_m':base,'opening_degrees':L['world']['opening_degrees']}
