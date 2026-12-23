"""Drainage garden below the viewing rail, hillside galleries and pockets of low cloud."""
from nocturne import *
from nocturne_util import Batch,mesh
import basin_extension as ext
def catchment():
 return texture('Catchment','''
float2 pos=P.xy-float2(20365,0);
float2 p=pos/15;
float ripple=0;
[unroll]for(int i=0;i<2;i++){
 float2 g=floor(p);float2 st=frac(p)-.5;
 float h=frac(sin(dot(g,float2(29.5,58.31)))*14231.32);
 float t=frac(T*(.52+h*.3)+h*72);
 float r=length(st+(float2(frac(h*8),frac(h*19))-.5)*.29);
 ripple+=sin(49*r-24*t)*exp(-75*(r-.41*t)*(r-.41*t))*(1-t)*(1-smoothstep(.27,.44,r));
 p=p*1.71+7.3;
}
ripple*=RainAmount;
float a=P.y*.048+RainAmount*(sin(.88*P.x+T*.47)*.086+sin(P.x*.28+T)*.15)+ripple*.82;
float n=sin(a*6.24+sin(1.85*a))+sin(a*.89);
float3 glow=lerp(float3(.046,.195,.298),float3(.416,.161,.048),smoothstep(.25,.92,cos(a*1.69)));
float edge=saturate((32-abs(pos.x))*.23);
return (float3(.021,.052,.073)+glow*(.28+.74*pow(saturate(.48+.25*n),4)+.16*ripple))*edge;''',scalars={'RainAmount':1.0})

def build():
 b=Batch('Rain garden');L=layout.load();rng=random.Random(9145);uni=rng.uniform
 # The hill is above the lower city at the lateral limits. Cut galleries into that slope.
 glass=mat('Tenements');metal=mat('Gantry');glow=mat('CanalTrim')
 for side in [-1,1]:
  for j in range(10):
   y=side*(650+230*j+uni(-40,40));x=uni(105,332)
   if side>0 and y<1260:continue
   for k in range(rng.randint(2,4)):
    xx=x+k*49;yy=y+uni(-34,34)
    roof=ext.height(L,xx,yy)+uni(18,74)
    if roof>-80:roof=-80
    w=uni(67,146)
    b.put('Gallery',(xx,yy,roof-90),(78,w,180),glass)
    b.put('Eaves',(xx,yy,roof-2),(83,w+5,4),metal)
    b.put('Belt',(xx+39.3,yy,roof-9),(1,w*.72,1.4),glow)
    b.put('Upper rooms',(xx,yy,roof+6),(40,w*.65,12),glass)
    if k==1:b.put('Courtyard',(xx+43,yy,roof-7),(65,71,1),mat('StreetScatter'),(0,90,side*77),'Plane')
 # Retaining buildings along the uphill approach, with the street kept clear above them.
 from basin_windows import HILLSIDESUITES
 home=texture('HillsideSuites',HILLSIDESUITES)
 for side in (-1,1):
  for j in range(9):
   y=side*(347+74*j)
   x=uni(118,197) if side<0 else uni(125,186)
   if side>0 and j>=7:continue
   z=ext.height(L,x,y)
   top=min(-86,z+uni(22,62))
   b.put('Hillside apartments',(x,y,top-89),(72,68,178),home)
   for k in range(5):
    b.put('Balcony slabs',(x+6,y-side*34,top-4-14*k),(60,5,1.26),metal)
    b.put('Fin',(x-18+12*k,y-side*34,top-37),(1.3,4,74),metal)
   b.put('Lobby strip',(x+11,y-side*36.6,top-17),(27,.5,.62),glow)
   b.put('Sky garden',(x+11,y-side*36.9,top-17),(36,55,1),mat('StreetScatter'),(0,90,side*89),'Plane')
   b.put('Roof terraces',(x,y,top),(76,72,3.4),metal)
   b.put('Sunrooms',(x-10,y,top+6),(38,57,12),home)
   b.put('Verandas',(x+36,y,top-6),(1,32,1),glow)
 # Skirt the projected road shoulders on the steepest section of the approach.
 approach=next(path for name,w,path in ext.roads(L) if name=='terrace')
 for p,q in zip(approach[:23],approach[1:24]):
  x,y,z=[(a+b)*.5 for a,b in zip(p,q)]
  dx,dy,dz=[a-b for a,b in zip(q,p)]
  angle=math.degrees(math.atan2(dy,dx));pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy)))
  b.put('Retaining wall',(x,y,z-20),(math.dist(p,q)+48,32,40*math.cos(math.radians(pitch))),metal,(0,pitch,angle))
  for sign in [-1,1]:
   a=math.atan2(dy,dx)
   b.put('Approach edge',(x-sign*16*math.sin(a),y+sign*16*math.cos(a),z+5),(math.dist(p,q)+4,1,7),metal,(0,pitch,angle))
 mist=texture('MistStream','''
float2 q=2*UV-1;float2 p=P.xy*.000041;
float waves=.6+.2*sin(p.x*2+p.y*3+T*.09)+.15*sin(13*q.x+4*sin(7*q.y-T*.032)+R*8);
float mask=pow(saturate(1-dot(q,q)),2);
return lerp(float3(.067,.174,.235),float3(.151,.219,.266),R)*mask*waves;''',True)
 for x,y,z,h,w in [(830,-50,-737,315,1540),(640,-700,-572,338,800),(823,690,-586,388,1170),(1360,315,-806,315,1430),(1740,-712,-820,230,1460),(595,-1490,-426,603,1200),(655,1660,-396,480,1260)]:
  b.put('Passing drizzle',(x,y,z),(h,w,1),mist,(0,70,math.degrees(math.atan2(y,x-200))),'Plane')
 # Rainwater catches the skyline in a long shallow trough, below the existing terrace.
 water=catchment()
 rim=mat('Oxide');trim=mat('GoldLeaf')
 slit=texture('Recess','return float3(3.8,1.43,.38);')
 def put(name,xyz,dims,m,angle=0,shape='Cube'):
  b.put(name,xyz,dims,m,(0,0,angle),shape,cm=True)
 put('Trough',(365,0,-99),(68,1376,1.7),rim)
 put('Surface',(365,0,-97.93),(64,1370,1),water,0,'Plane')
 for x in [331,399,448]:put('Lips',(x,0,-97),(2.4,1381,6.1),rim)
 for x in [332,398]:put('Inlay',(x,0,-93.9),(.44,1375,.23),trim)
 for y in [-590,-239,239,590]:
  for i in range(-8,9):put('Grate',(365,y+i*2.7,-95),(65,1.2,2.1),rim)
 for y in [-645,-330,-177,177,330,645]:
  put('Lamp shoe',(409,y,-92),(11,23,16),rim)
  put('Lamp louvre',(403.3,y,-90),(1,17,3),slit)
  put('Lamp hood',(408,y,-84),(15,25,2.4),rim)
 palm=mesh('SM_Areca')
 for side in [-1,1]:
  put('Planter',(424,side*396,-88),(40,564,24),rim)
  for i in range(6):
   s=uni(24,48)
   put('Ferns',(424,side*(130+i*89+uni(-10,10)),-78),(s,s,s*uni(.78,1.25)),[mat('Areca'),mat('Petiole')],uni(-180,180),palm)
 for y in [-329,0,329]:
  a=A.spawn_actor_from_class(u.PointLight,u.Vector(20328,y,-15034));a.set_actor_label('Reflected city fill');a.tags=['RainCityV2','Nocturne'];a.set_folder_path('V2/Nocturne/Rain garden')
  c=a.point_light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_cast_shadows(False);c.set_editor_property('source_radius',32)
  point(a,139,(.27,.61,1),265)
 for y in [-177,177]:
  a=A.spawn_actor_from_class(u.PointLight,u.Vector(20398,y,-15084));a.set_actor_label('Garden marker');a.tags=['RainCityV2','Nocturne'];a.set_folder_path('V2/Nocturne/Rain garden')
  c=a.point_light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_cast_shadows(False);c.set_editor_property('source_radius',7)
  point(a,38,(1,.37,.103),94)
 return b.counts()
