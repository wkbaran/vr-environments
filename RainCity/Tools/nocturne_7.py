"""Night service. Continuous distance UVs on the existing streets and the new viaduct."""
from nocturne import *
from nocturne_util import Batch,mesh
import basin_extension as ext
LANES='''
float s=UV.x*512, side=UV.y-.5, dir=side<0?-1:1;
float lane=abs(side)*2, outer=step(.5,lane);
float speed=lerp(33.4,23.6,outer)+dir*1.71;
float cycle=lerp(93,69,outer);
float x=(s*dir-T*speed*RATE+outer*132+dir*42)/cycle;
float id=floor(x);
float3 dice=frac(sin(id*float3(5.31,12.73,42.18)+dir*3.26+outer*46.1)*15713.87);
float f=(frac(x)-.5+(dice.x-.5)*.49)*cycle;
float y=abs(frac(lane*2)-.5)*2;
float car=step(.19,dice.z);
float truck=step(.82,dice.y);
float len=3.75+truck*3;
float3 wet=float3(.045,.091,.125)*(.83+.17*cos(lane*9));
wet+=float3(.24,.27,.26)*step(.93,y)*max(step(.58,frac(s/14)),step(.47,abs(lane-.5)));
wet+=float3(.28,.142,.043)*pow(saturate(1-abs(frac(s/76)-.5)*2),4)*lane;
float body=(1-smoothstep(len-1,len+1,abs(f)))*(1-smoothstep(.48,.7,y));
wet=lerp(wet,lerp(float3(.008,.013,.02),float3(.17,.22,.26),truck),body*car);
float a=f-len,b=f+len;
float lamp=exp2(-a*a*.31-4*y*y)+.12*exp2(-abs(a-3)*.20-2*y*y);
float tail=exp2(-b*b*.38-3*y*y)+.21*exp2(-abs(b+2)*.29-2*y*y);
float3 front=lerp(float3(3.7,6.5,9),float3(8,6,3.5),step(.83,dice.x));
float3 lamps=(front*lamp+float3(10,.25,.046)*tail)*car*(.5+dice.y);
float d=length(P.xy-float2(20000,0))*.01;
return lerp(float3(.163,.268,.363),wet+lamps*POWER,exp(-d/5200));'''
TRAIN='''
float s=UV.x*512;float y=abs(UV.y-.5)*2;
float t=frac((s-T*39+850)/1680)*1680;
float u=frac(t/34);
float3 rails=float3(.03,.089,.132)+float3(.09,.2,.25)*step(.89,y);
float3 cabin=lerp(float3(.27,.48,.57),float3(.048,.12,.18),step(.065,u)*step(u,.94)*step(y,.4));
cabin+=float3(1.9,5.2,6)*step(.46,y)*step(y,.86)*step(.23,frac(t/5));
cabin+=float3(1.7,.82,.15)*step(.1,u)*step(u,.88)*step(.09,y)*step(y,.23);
float3 surface=lerp(rails,cabin,step(t,204)*step(.018,u));
surface+=float3(8,12,14)*exp(-.062*(t-204)*(t-204))+float3(10,.1,.03)*exp(-.1*t*t);
return surface;'''
def build():
 L=layout.load();b=Batch('Transit')
 for title,name,material in [('Street traffic','RainLanes',texture('NightTraffic',LANES.replace('RATE','.54').replace('POWER','1.14'))),
 ('Viaduct traffic','HighPass',texture('HighwayFlow',LANES.replace('RATE','1.0').replace('POWER','1.3'))),
 ('Rail service','NightTrain',texture('RailExpress',TRAIN))]:
  m=mesh('SM_'+name)
  sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
  cfg=sub.get_lod_build_settings(m,0)
  if not cfg.get_editor_property('use_full_precision_u_vs'):
   cfg.set_editor_property('use_full_precision_u_vs',True);sub.set_lod_build_settings(m,0,cfg);E.save_loaded_asset(m)
  b.put(title,(0,0,0),(1,1,1),material,mesh=m)
 dark=texture('Flyover','''float3 c=float3(.027,.065,.087)*(.69+.31*abs(N.z));
return lerp(c,float3(.15,.27,.37),1-exp(-length(P.xy)*.0000025));''')
 edge=texture('Guard','return float3(.15,.31,.41);')
 glow=texture('Sodium','return float3(5,1.95,.46);')
 path=ext.line(L)
 for i,(p,q) in enumerate(zip(path,path[1:])):
  x,y,z=[(j+k)*.5 for j,k in zip(p,q)]
  a=math.atan2(q[1]-p[1],q[0]-p[0]);r=(0,math.degrees(math.asin((q[2]-p[2])/math.dist(p,q))),math.degrees(a))
  def strip(label,offset,dz,w,h,mt,length=None):
   b.put(label,(x-offset*math.sin(a),y+offset*math.cos(a),z+dz),(length or math.dist(p,q)+2,w,h),mt,r)
  strip('Slab',0,-4.6,44,10,dark)
  strip('Track bed',-15,2,11,6,dark)
  strip('Edge',21,2,1.6,3,edge)
  strip('Median',-10,2,1,3,edge)
  if i%4==0:
   ground=ext.height(L,x,y)-20
   if z-ground>10:
    b.put('Pier',(x,y,(ground+z-9)/2),(12,14,z-9-ground),dark,(0,0,r[2]))
    strip('Corbel',0,-13,34,9,dark,19)
   strip('Lamp post',21,7,1,11,dark,1.2)
   strip('Fixtures',20,13,4,1.5,glow,2.6)
   b.put('Amber mist',(x-19,y,z+13),(56,76,1),mat('StreetScatter'),(0,90,math.degrees(math.atan2(y,x-200))),'Plane')
 # Replace the old fixed markers with travelling lights, keeping rooftop beacons.
 for a in actors():
  if lab(a) in ('Lanterns / Highway lights','Lanterns / Street diffusion'):
   for c in comps(a):c.set_visibility(False);c.set_hidden_in_game(True)
 rng=random.Random(533)
 for h in L['buildings']:
  if h['district'] not in ['sprawl','plaza','circuit','east','screen'] or rng.random()>.41:continue
  x,y,z=layout.world(L,h['x'],h['y'])
  if x<725 or abs(y)>x*1.55:continue
  z+=h['height_m']+6
  b.put('Rooftop beacons',(x,y,z),(3,3,4),mat('RoadLights'))
  if rng.random()<.67:
   r=rng.uniform(57,145);b.put('Rooftop diffusion',(x-5,y,z),(r*.74,r,1),mat('StreetScatter'),(0,90,math.degrees(math.atan2(y,x-200))),'Plane')
 return b.counts()
