"""Cliff galleries and the offshore observatory. Metres, local to the deck."""
from math import sin,cos,pi,atan2,copysign
from pathlib import Path
def build(path):
    v=[]; idx=[]; uv=[]
    def face(points,kind):
        start=len(v)//3
        for x,y,z in points:
            v.extend((round(x*100,3),round(-y*100,3),round(z*100,3)))
            idx.append(start);start+=1
            uv.extend((kind,0))
        idx[-1]=-start
    def deck(x,y,z,a,b,h,r,k,bevel=.07,n=14,angle=0):
        # rounded rectangular plan, chamfered upper and lower returns
        r=min(a,b,r);d=min(bevel,h*.39,r*.76)
        last=None
        profile=[(z+d-d*cos(t*pi/8),d-d*sin(t*pi/8)) for t in range(5)] if n>5 else [(z,d),(z+d,0)]
        for zz,inset in profile+[(2*z+h-Z,D) for Z,D in reversed(profile)]:
            ring=[]
            for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
                for j in range(n+1):
                    t=(i+j/n)*pi/2
                    xx=sx*(a-r)+(r-inset)*cos(t);yy=sy*(b-r)+(r-inset)*sin(t)
                    ring.append((x+xx*cos(angle)-yy*sin(angle),y+yy*cos(angle)+xx*sin(angle),zz))
            if last:
                for i in range(len(ring)):
                    if ring[i-1]!=ring[i]:face([last[i-1],last[i],ring[i],ring[i-1]],k)
            else:face(ring[::-1],k)
            last=ring
        face(last,k)
    def drum(x,y,z,a,b,h,k,d=.14):
        deck(x,y,z,a,b,h,min(a,b)-.05,k,d,38)
    # A flared service keel and a stepped weather lip.
    for z,a,b,h,k in [(17.6,19,16,2.4,2),(19.8,24,20,1.55,1),(21.3,29,24,1.3,2),(22.5,34,29,1.25,1),(23.7,37,31,.46,2),(24.14,38,32,1.48,1),(25.6,37.6,31.7,.27,5)]:
        drum(150,22,z,a,b,h,k)
    for i in range(32):
        t=i*pi/16
        deck(150+26*cos(t),22+22*sin(t),21.1,8.6,.35,2.2,.28,2,.1,3,t)
    # Parameterize the long glazed walls by distance around each rounded plan.
    # Each suite covers several panes. UVs wrap at the back on a suite boundary.
    serial=0
    def storey(x,y,z,a,b,h,k):
        nonlocal serial
        serial+=1
        r=b-.05
        e=a-r
        length=2*pi*r+4*e
        suites=round(length/(6.7 if k==3 else 5.45))
        def arc(X,Y):
            dx=X-x;dy=Y-y
            if abs(dx)<=e:return (pi*r*.5+e-dx) if dy>=0 else -(pi*r*.5+e-dx)
            alpha=atan2(dy,dx-copysign(e,dx))
            return r*alpha+(copysign(2*e,dy) if dx<0 else 0)
        first=len(idx)
        drum(x,y,z,a,b,h,k)
        for i in range(first,len(idx)):
            u=arc(v[3*i]*.01,-v[3*i+1]*.01)/length
            if i>first and idx[i-1]>=0:u+=round(last-u)
            last=u
            uv[2*i+1]=u*suites+serial*.271
        drum(x,y,z+h-.45,a+.75,b+.75,.57,1)
        drum(x,y,z+.02,a+.32,b+.32,.36,2)
        drum(x,y,z+h-.57,a+.43,b+.43,.135,2,.045)
        drum(x,y,z+h-.46,a+.72,b+.72,.082,7,.025)
        # Curved end bays carry paired projecting jambs and occasional sun screens.
        def point(s):
            t=(s+length/2)%length-length/2
            side=copysign(1,t)
            w=abs(t)-pi*r*.5
            if 0<w<2*e:return x+e-w,y+side*r,side*pi/2
            az=side*(abs(t)-(2*e if w>=2*e else 0))/r
            return x+copysign(e,cos(az))+r*cos(az),y+r*sin(az),az
        for j in range(suites):
            s=(j-serial*.271)*length/suites
            X,Y,t=point(s)
            if cos(t)>.45:continue
            style=(17*j+11*serial)%13
            if k==3 or style in (1,4,8):
                deck(X,Y,z+.29,.28,.115 if style<9 else .21,h-.82,.05,2,.025,3,t)
                if style<6:
                    deck(X+.28*cos(t),Y+.28*sin(t),z+.34,.052,.082,h-.95,.03,7,.012,3,t)
            if k==3 and style in (0,3,7):
                for l in range(5 if style==3 else 3):
                    X,Y,t=point(s+.47+.38*l)
                    deck(X+.14*cos(t),Y+.14*sin(t),z+.36,.265,.051,h-.93,.035,7,.016,3,t+.52)
            if k==4 and style in (2,6,9):
                X,Y,t=point(s+length/suites*.5)
                deck(X+.07*cos(t),Y+.07*sin(t),z+.98,.21,1.98,.16,.074,2,.035,3,t)
                deck(X+.25*cos(t),Y+.25*sin(t),z+.99,.045,1.37,.048,.02,8,.01,3,t)
    for i,(x,y,a,b) in enumerate([(150,22,37,31),(151,21,34,29),(149,20,32,27),(151,17,30,25),(151,16,26,23),(153,14,23,20)]):
        storey(x,y,25.8+i*3.85,a,b,3.85,3 if i in (0,3,5) else 4)
    for x,y,r,count in [(145,19,12,4),(155,34,7,2),(143,1,8,2),(162,13,8,3)]:
        for j in range(count):storey(x,y,48.9+j*3.24,r,r*.92,3.24,4 if j%2 else 3)
        drum(x,y,48.9+count*3.24,r-.6,r*.91-.5,1.5,1,.48)
    for i in range(3):
        drum(145+i*2,18,62,.19,.19,6-i*1.3,2,.03)
        drum(145+i*2,18,68-i*1.3,.19,.19,.32,5,.04)
    # Attach details to the actual vertical bay frames in coast.py. No extra rooms.
    from random import Random
    rng=Random(353)
    def trim(x,y,z,a,b,az,width,h,depth,variant):
        from math import copysign
        cx=x+(a-.66)*copysign(abs(cos(az))**.56,cos(az))
        cy=y+(b-.66)*copysign(abs(sin(az))**.56,sin(az))
        def at(u,d):return cx+sin(az)*u+cos(az)*d,cy-cos(az)*u+sin(az)*d
        def bar(u,d,Z,w,l,H,k,r=.035):
            X,Y=at(u,d)
            deck(X,Y,Z,w/2,l/2,H,r,k,min(r*.48,H*.34),5,az-pi/2)
        floor=z+1.82-h/2
        top=floor+h
        # Cantilevered drip edge with a dark shadow line and concealed lighting.
        bar(0,depth-.21,top-.135,width-.61,1.04,.168,1,.31)
        bar(0,depth+.17,top-.165,width-.94,.16,.044,2)
        bar(-width*.14,depth+.144,top-.18,width*.41,.044,.016,5,.016)
        bar(0,depth-.14,floor+.02,width-.92,.79,.16,2,.21)
        bar(0,depth-.05,floor+.14,width-1.08,.59,.159,1,.15)
        # Slender bronze brise soleil over only one end of selected windows.
        if variant:
            for j in range(6 if variant==1 else 4):
                u=variant*(width*.5-.58-j*.165)
                X,Y=at(u,depth+.09)
                deck(X,Y,floor+.26,.036,.147,h-.395,.031,7,.014,4,az-pi/2+.44)
        for i in range(round(width*9)):
            u=rng.uniform(-.5,.5)*(width-1.41)
            height=rng.uniform(.12,.47)*(.78+.35*cos(u*2.35))
            d=depth+rng.uniform(-.12,.18)
            for j in range(6):
                t=rng.random()*2*pi
                L=height*rng.uniform(.65,1.3)
                drape=1.82 if i%9==0 else rng.uniform(.55,1.21)
                for m in range(6):
                    q=m/5
                    w=.034*(1-.97*q)
                    X,Y=at(u+cos(t)*q*L,d+sin(t)*q*L)
                    Z=floor+.28+L*q*(1.58-drape*q)
                    strip=[(X+w*side*sin(t+az),Y-w*side*cos(t+az),Z) for side in [-1,1]]
                    if m:face(prev+strip[::-1],6)
                    prev=strip
    trim(17,-12.3,-1.9,5.4,4.6,2.48,6.3,3.22,1.93,-1)
    trim(17.8,-13.2,1.96,5.5,4.55,1.72,6.9,3.42,1.66,0)
    trim(28,-12.6,6,6.6,5.4,2.19,7.5,3.22,2.55,1)
    trim(38,-5.7,-4.3,5,4.4,2.81,5.6,3.22,1.64,0)
    # Support the winter gardens over the existing roof decks.
    deck(26.8,-7.08,9.98,3.83,2.65,.56,1.10,2,.11)
    deck(17.8,-7.46,5.53,4.11,.35,.19,.22,6,.06)
    # Service hatches, radial cooling fins and navigation lights below the glazing.
    for j in range(58):
        t=.82+j*.058
        X,Y=150+38*cos(t),22+32*sin(t)
        if j%13 in (0,1,2,3):
            deck(X,Y,24.19,1.06,.14,1.26,.11,7,.065,4,t)
        if j%9==4:
            deck(X,Y,24.38,.83,1.32,.85,.25,2,.09,6,t)
            for n in range(3):
                deck(X+.84*cos(t),Y+.84*sin(t),24.49+.21*n,.044,.86,.061,.03,5 if n==1 else 7,.015,3,t)
    import struct,json
    points=[];tex=[];tri=[];start=0
    for i,k in enumerate(idx):
        x,y,z=v[i*3:i*3+3]
        points.extend((x/100,z/100,-y/100))
        tex.extend((uv[i*2]+.001*(i%2),uv[i*2+1]+.001*((i//2)%2)))
        if k<0:
            for j in range(start+1,i):tri.extend((start,j+1,j))
            start=i+1
    data=bytearray()
    views=[];access=[]
    for ar,fmt,dim,ty in [(points,'f',3,'VEC3'),(tex,'f',2,'VEC2'),(tri,'I',1,'SCALAR')]:
        views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(ar)*4))
        access.append(dict(bufferView=len(access),componentType=5126 if fmt=='f' else 5125,count=len(ar)//dim,type=ty,min=[min(ar[j::dim]) for j in range(dim)],max=[max(ar[j::dim]) for j in range(dim)]))
        data.extend(struct.pack('<'+str(len(ar))+fmt,*ar))
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=path.stem)],meshes=[dict(name=path.stem,primitives=[dict(attributes=dict(POSITION=0,TEXCOORD_0=1),indices=2)])],buffers=[dict(byteLength=len(data))],bufferViews=views,accessors=access)
    js=json.dumps(doc).encode()
    js+=b' '*(-len(js)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(data)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN')+data)
def finish(b):
    # Match the existing world space shader, including the coastal depth term.
    code=b.s.common+"""
float3 N=normalize(cross(ddy(p),ddx(p)));N*=sign(dot(N,V));
int kind=int(UV.x+.5);
float2 wall=float2(abs(N.x)>.72?p.y:p.x,p.z);
float2 st=abs(N.z)>.65?p.xy:wall;
float salt=c.f(st*float2(6.,.83));
float2 panel=st*float2(.57,1.24);
float2 edge=abs(frac(panel)-.5);
float groove=smoothstep(.46,.495,max(edge.x,edge.y));
float3 hull=lerp(float3(.42,.52,.56),float3(.71,.77,.75),salt);
hull*=.94+.06*c.h(floor(panel))-.14*groove;
float3 col=hull;
float sunlight=saturate(dot(N,normalize(float3(-.92,.39,.41))));
float3 lit=float3(.32,.54,.72)*(.45+.48*N.z)+float3(.53,.41,.28)*sunlight;
if(kind==2)col*=.13;
if(kind==6)col=float3(.032,.095,.048)*(.65+.55*salt);
if(kind==7)col=float3(.38,.18,.068);
col*=lit;
if(kind==5)col=float3(5.,1.92,.52);
if(kind==8)col=float3(1.65,.68,.21);
if(p.x>100.){
 // Large salt streaks, oxide at panel joints and soft occlusion under the lips.
 float zRel=p.z-25.8;
 float height=p.z>=48.9?3.24:3.85;
 float level=floor((p.z>=48.9?p.z-48.9:zRel)/height+.0001);
 float zLocal=(p.z>=48.9?p.z-48.9:zRel)-level*height;
 float2 radial=p.xy-float2(150.,22.);
 float run=atan2(radial.y,-radial.x)*length(radial);
 float rain=c.f(float2(run*1.9,p.z*.24));
 float plate=c.h(floor(float2(run/3.1,p.z*1.2)));
 float seamDist=abs(frac(run/3.1+.5)-.5)*3.1;
 float joint=1.-smoothstep(.035,.085+.44*fwidth(run),seamDist);
 float recess=1.-smoothstep(.03,.22,seamDist);
 if(kind==1||kind==2||kind==7){
    col*=lerp(float3(.75,.84,.89),float3(1.28,1.08,.91),plate);
    col*=.79+.39*rain;
    col*=1.-.46*joint-.19*recess;
    col*=.58+.42*saturate(.65+.42*N.z);
    if(p.z<25.8){
       float vents=1.-smoothstep(.235,.31,abs(p.z-24.93));
       float slot=smoothstep(.21,.28,abs(frac(run*.144)-.5));
       col*=1.-.78*vents*slot;
       col+=float3(.036,.056,.075)*saturate(-N.z);
    }
 }
 if(kind==5&&p.z<26.)col*=.035+.59*smoothstep(.32,.77,c.h(float2(floor(run*.31),7.)));
 if((kind==3||kind==4)&&abs(N.z)<.62){
    float bay=UV.y;
    float2 id=float2(floor(bay),level+(p.z>=48.9?9.:0.));
    float occupied=c.h(id+8.2);
    float temp=c.h(id+17.1);
    float decor=c.h(id+23.8);
    float group=c.h(float2(floor(bay*.34),id.y+37.));
    float active=smoothstep(.38,.55,occupied*.69+group*.31+(level==0.?.09:0.));
    float u=frac(bay);
    float v=saturate((zLocal-.36)/(height-.93));
    float panes=kind==3?4.:3.;
    float pane=frac(u*panes);
    float aa=clamp(fwidth(bay),.002,.06);
    float edgeX=min(u,1.-u);
    float jamb=smoothstep(.012,.032+aa,edgeX);
    float bars=smoothstep(.018,.065+aa*panes,min(pane,1.-pane)); 
    float glassMask=jamb*(.27+.73*bars);
    float3 R=reflect(-V,N);
    float3 skyReflect=lerp(float3(.011,.026,.046),float3(.22,.39,.52),
        saturate(.29+R.z*.65+.19*c.n(R.xy*6.)+.19*temp));
    float3 tint=lerp(float3(1.32,.33,.09),float3(1.17,.87,.49),smoothstep(.12,.86,temp));
    if(temp>.86)tint=float3(.54,.82,.98);
    // Recessed back wall, asymmetric pools of light and a hanging fixture.
    float x=u+.115*dot(normalize(V.xy),float2(-N.y,N.x));
    float offset=.2+.6*decor;
    float dx=x-offset;
    float cone=exp2(-dx*dx*(8.+23.*v)-2.3*abs(v-.49));
    float pendant=(1.-smoothstep(.023,.075+aa,abs(dx)))*(1.-smoothstep(.024,.088,abs(v-.72)));
    float cabinets=1.-smoothstep(.17,.23,x);
    float shelf=1.-smoothstep(.07,.17,abs(frac(4.1*v)-.5));
    float silhouette=smoothstep(.39,.52,x)*(1.-smoothstep(.3,.36,v))*
        (1.-smoothstep(.12,.18,abs(x-.68)));
    float blind=c.h(id+floor(u*panes)*float2(0.,.31)+31.);
    float shade=smoothstep(.0,.07,v-(1.12-.89*blind))*step(.54,blind);
    float folds=.77+.23*cos(46.*u)*(1.-smoothstep(.018,.055,aa));
    float radiance=(.12+.29*v+2.35*cone+6.*pendant)*(.39+1.63*decor);
    radiance*=1.-cabinets*(.41+.45*shelf);
    radiance*=1.-.89*silhouette;
    radiance=lerp(radiance,(.23+.39*temp)*folds,shade);
    float3 glass=skyReflect*(.38+.62*v)+tint*radiance*(.012+active);
    glass*=.55+.45*smoothstep(.0,.15,min(v,1.-v));
    float aperture=1.;
    if(kind==4){
       float2 d=abs(float2((u-.5)*5.45,zLocal-height*.48))-float2(1.57,.23+.14*decor);
       float sdf=length(max(d,0.))-.32;
       aperture=1.-smoothstep(-.052,.04,sdf);
       col*=.17+.83*smoothstep(.05,.21,sdf);
       col*=.69+.5*rain;
    }
    col=lerp(col,lerp(float3(.015,.026,.032),glass,glassMask),aperture);
 }
}
"""+'float3 dir=-normalize(V);'+b.coast['Habitat'][0].rsplit('float3 dir=-normalize(V);',1)[1]
    return b.make_material('M_HeadlandGalleries',code,unlit=True,two_sided=True)

def use_standard_mesh(mesh):
    import unreal as u
    settings=mesh.get_editor_property('nanite_settings')
    if settings.get_editor_property('enabled'):
        settings.set_editor_property('enabled',False)
        mesh.set_editor_property('nanite_settings',settings)
        assert not mesh.get_editor_property('nanite_settings').get_editor_property('enabled')
        assert u.EditorAssetLibrary.save_loaded_asset(mesh,False)

def install(b):
    import unreal as u
    name='SM_HeadlandGalleries'
    path=b.SOURCE/(name+'.glb')
    build(path)
    task=u.AssetImportTask()
    task.filename=str(path); task.destination_path=b.ASSET;task.automated=True
    task.replace_existing=True;task.save=True
    b.T.import_asset_tasks([task])
    mesh=next(o for o in task.get_objects() if isinstance(o,u.StaticMesh))
    use_standard_mesh(mesh)
    bounds=mesh.get_bounds()
    origin=bounds.origin
    (b.REVIEW/'GalleryBounds.txt').write_text(str(bounds))
    mat=finish(b)
    assert not list(b.M.recompile_material(mat))
    assert b.E.save_loaded_asset(mat,False)
    actors=[a for a in b.A.get_all_level_actors() if a.get_actor_label()=='Cliff galleries']
    a=actors[0] if actors else b.A.spawn_actor_from_object(mesh,b.ORIGIN)
    a.set_actor_label('Cliff galleries')
    a.set_actor_location(b.ORIGIN,False,False)
    a.set_actor_scale3d(u.Vector(1,-1 if origin.y<0 else 1,1))
    c=a.static_mesh_component
    c.set_static_mesh(mesh)
    c.set_material(0,mat)
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    c.set_cast_shadow(False)
    b.A.clear_actor_selection_set()

