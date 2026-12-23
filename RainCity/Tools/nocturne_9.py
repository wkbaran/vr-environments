"""Luminous landmarks. Distant light shafts and halos are placed in world space."""
from nocturne import *
from nocturne_util import Batch
import landmark_art,basin_mood
def build():
 importlib.reload(landmark_art)
 L=layout.load();b=Batch('Nightfall')
 H={h['id']:h for h in L['landmarks']}
 def locate(k):
  h=H[k];x,y,z=layout.world(L,h['x'],h['y'])
  return x,y,z+h.get('base_raise_m',0),h['width_m'],h['height_m'],h.get('rotation_degrees',{'obsidian':8,'lesser':14}.get(k,0))
 orb=texture('BlueMeridian',landmark_art.ORBIT)
 jelly=texture('Pelagia',landmark_art.MEDUSA)
 ads=texture('SideMarquees',landmark_art.MARQUEE)
 steel=texture('Eaves','''float g=.5+.5*cos(P.z*.0015);
return float3(.062,.118,.169)*(.58+.38*g+.18*abs(N.x));''')
 hot=texture('ArcLamp','return P.y < -400000 ? float3(24,14.7,7.8) : float3(11.2,22.1,26.3);')
 red=texture('Obstruction','return float3(9.6,.27,.061)*(.39+.61*smoothstep(.4,.9,sin(T*1.25+R*4)));')
 windows=texture('SkySuites','''
float2 p=float2((P.x+P.y)*.00072,P.z*.00094);
float2 v=frac(p);
float seed=frac(sin(dot(floor(p),float2(13.71,37.9))+R*16)*5128.3);
float3 c=lerp(float3(.32,2.21,2.6),float3(4.2,2.61,1.19),step(.48,seed));
return float3(.04,.095,.137)+c*step(.22,v.x)*step(.21,v.y)*step(.24,seed);''')
 stripe=texture('Guide','return float3(.28,3.42,4.8);')
 spread=texture('Aureole','''
float2 q=(UV-.5)*2;float d=dot(q,q);
float3 hue=P.y<-400000 ? float3(2.02,.85,.35) : P.y<-240000 ? float3(.91,1.33,2.72) : float3(.43,1.94,2.41);
return hue*pow(saturate(1-d),3.5)*(.38+.48*R);''',True)
 pool=texture('ApronMist','''float2 q=(UV-.5)*2;
return float3(.17,1.35,1.48)*pow(saturate(1-dot(q,q)),2.2)*exp(-3.8*abs(q.x));''',True)
 cone=texture('Downlight','''
float down=1-UV.x;float x=(UV.y-.5)*2;
float width=.071+down*.93;
float glow=exp(-1.9*x*x/(width*width));
float haze=exp(-1.77*down)*pow(saturate(1-down),1.35);
float3 hue=P.y<-400000 ? float3(3.98,1.8,.95) : P.y<-240000 ? float3(1.55,2.2,4.11) : float3(1.45,3.6,4.68);
return hue*glow*haze*(.49+.5*R);''',True)
 facets=texture('ObsidianTile',basin_mood.building_haze()+'''
float big=step(P.y,0);float z=P.z*.01;
float belt=lerp(-223.4,-160.975,big);
float2 p=float2((P.y+P.x*.56)*.01,z);
float2 uv=p/float2(21,18);
float2 cell=frac(uv);
float h=frac(sin(dot(floor(uv),float2(14.57,36.35)))*5632.71);
float3 wall=float3(.019,.056,.083)*face*(.56+.75*h);
float bevel=step(.926,cell.y)+step(.94,cell.x);
wall+=bevel*float3(.009,.023,.035);
float2 rm=frac(p/float2(6.7,8.2));
float lights=step(.65,rm.y)*step(.22,rm.x)*step(.893,h);
float3 band=float3(.034,1.66,1.69)*exp(-abs(z-belt)*.022);
float shaft=pow(saturate(.5+.5*cos(p.x*.19)),5);
band*=.53+shaft*.61;
float3 port=lerp(float3(.29,1.68,2.34),float3(2.9,1.99,.72),step(.967,h))*lights;
return lerp(air,wall+port+band,transmission);''')
 # Each landmark has its own display slot. Keep district batches intact.
 for a in actors():
  g=group(a)
  for key,assign in [('screen',{4:orb}),('jelly',{4:jelly}),('obsidian',{3:facets}),('lesser',{3:facets})]:
   if g=='V2/City/Landmarks/'+key:
    for c in comps(a):
     for i,m in assign.items():c.set_material(i,m)
  if g=='V2/City/Districts/screen':
   for c in comps(a):
    for i,slot in enumerate(c.static_mesh.static_materials):
     if str(slot.material_slot_name)=='Screen_Sign':c.set_material(i,ads)
  if lab(a)=='Stable exposure':
   s=a.settings
   for k,v in [('bloom_intensity',1.32),('bloom_threshold',1.12)]:
    s.set_editor_property('override_'+k,True);s.set_editor_property(k,v)
   a.settings=s
 def card(n,p,h,w,m,angle=None):
  x,y,z=p;b.put(n,p,(h,w,1),m,(0,90,math.degrees(math.atan2(y,x-200)) if angle is None else angle),'Plane')
 def deck(x,y,z,yaw,depth,width,num,drop):
  co=math.cos(math.radians(yaw));si=math.sin(math.radians(yaw))
  def at(u,v,dz):return (x+u*co-v*si,y+u*si+v*co,z+dz)
  def box(n,u,v,dz,d,w,h,m):b.put(n,at(u,v,dz),(d,w,h),m,(0,0,yaw))
  front=-depth*.5
  box('Projecting roof',0,0,20,depth,width,40,steel)
  box('Cornice',0,0,47,depth+16,width+14,9,steel)
  box('Lit floors',front-1,0,26,6,width*.94,18,windows)
  box('Lip',front-4,0,5,6,width*.975,4.8,stripe)
  for i in range(num):
   yy=(i/(num-1)-.5)*width*.87
   box('Lamp housing',front-5,yy,-2,28,34,16,steel)
   box('Flood lens',front-16,yy,-10,11,20,8,hot)
   reach=drop*(.91+.17*math.cos(yy*.13+i*3.78))
   card('Beam',at(front-23,yy,-10-reach/2),reach,drop*.44,cone,yaw)
   card('Lamp haze',at(front-27,yy,-10),120,142,spread)
  for sign in [-1,1]:
   box('Beacon pedestal',front+23,sign*width*.43,68,7,7,36,steel)
   box('Beacon',front+23,sign*width*.43,88,9,9,8,red)
   box('End gallery',0,sign*(width*.5+1),24,depth*.82,4,15,windows)
 for key in ['jelly','screen']:
  x,y,z,w,h,ang=locate(key)
  isJ=key=='jelly'
  deck(x,y,z+h*(.873 if isJ else .883),ang,w*(1.56 if isJ else 1.39),w*(1.79 if isJ else 1.58),5 if isJ else 3,302 if isJ else 208)
  co=math.cos(math.radians(ang));si=math.sin(math.radians(ang))
  def local(u,v,t):return (x+co*u-si*v,y+si*u+co*v,z+h*t)
  for side in [-1,1]:
   off=side*w*(.456 if isJ else .544)
   face=-w*(.56 if isJ else .517)
   b.put('Window piers',local(face,off,.571),(10,21,h*.534),windows,(0,0,ang))
   for i in range(7):
    b.put('Bay dividers',local(face-3,off,.338+i*.078),(16,29,13),steel,(0,0,ang))
   b.put('Relay tower',local(0,w*.24*side,1.009),(8,8,142),steel)
   b.put('Signal',local(0,w*.24*side,1.009+74/h),(9,9,10),red)
  if isJ:card('Display spill',local(-.61*w,0,.665),462,328,spread,ang)
  else:
   for j in range(-2,3):
    b.put('Roof transom',local(-.27*w,j*54,.932),(46,37,23),steel,(0,0,ang))
    b.put('Transom windows',local(-.36*w,j*54,.932),(7,33,12),windows,(0,0,ang))
 x,y,z,w,h,ang=locate('core')
 deck(x,y,z+.954*h,0,551,597,7,492)
 for side,scale in [(1,.75),(-1,.85)]:
  deck(x+45,y+side*.66*w,z+h*.94*scale-51,0,381,303,3,370)
  deck(x+30,y+side*.66*w,z+h*.45*scale-36,0,551,443,4,402)
  for level in [.30,.59]:
   b.put('Bridge glazing',(x-149,y+side*367,z+level*h+34),(12,175,35),windows)
 # The screen head projects beyond the central glass blade. Its floodlights run down the side rails.
 for side in [-1,1]:
  py=y+side*206
  b.put('Header detail',(x-332,py,z+.842*h),(16,31,74),windows)
  b.put('Header light',(x-341,py,z+.832*h),(10,25,10),hot)
  card('Beam',(x-348,py,z+.832*h-215),430,133,cone,0)
  card('Lamp haze',(x-353,py,z+.832*h),146,150,spread)
 for key,f in [('obsidian',.6215),('lesser',.706)]:
  x,y,z,w,h,yaw=locate(key);z+=h*f;size=w*(1-f);r=(0,0,yaw)
  for n,dz,extra,t,m in [('Lower rim',-13,32,10,steel),('Observation deck',0,22,17,windows),('Overhang',13,41,9,steel),('Light reveal',6,39,5,stripe),('Underlight',-8,35,4,hot)]:
   b.put(n,(x,y,z+dz),(size+extra,size+extra,t),m,r)
  for side in range(4):
   angle=math.radians(yaw+side*90);co,si=math.cos(angle),math.sin(angle)
   for j in range(-3,4):
    v=j*(size+23)/7
    b.put('Deck ribs',(x-co*(size/2+13)-si*v,y-si*(size/2+13)+co*v,z),(6,4.5,17),steel,(0,0,yaw+side*90))
  sight=math.atan2(y,x-200);u=(size+49)*.78
  card('Ledge scatter',(x-u*math.cos(sight),y-u*math.sin(sight),z-4),155,(size+61)*2.18,pool)
  card('Ledge scatter',(x-u*math.cos(sight),y-u*math.sin(sight),z-8),58,(size+61)*1.69,pool)
 return b.counts()
