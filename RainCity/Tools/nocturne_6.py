"""Skylines and terraced neighborhoods outside and below the original city."""
from nocturne import *
from nocturne_util import Batch
from collections import Counter
import basin_extension as ext
def build():
 importlib.reload(ext)
 L=layout.load()
 b=Batch('Outskirts')
 from basin_windows import TENEMENTS
 glass=texture('Tenements',TENEMENTS)
 trim=texture('CanalTrim','''float d=length(P.xy-float2(20000,0))*.01;
float3 neon=lerp(float3(1.1,2.7,3.5),float3(3.6,1.32,.46),step(.44,R));
if(R>.91)neon=float3(4.6,.24,.16);
return lerp(float3(.144,.25,.32),neon*(.49+.51*R),exp(-d/4900));''')
 ground=texture('LowerStreets','''
float2 p=P.xy*.01;float d=length(p-float2(200,0));
float2 b=mul(float2x2(.996,-.087,.087,.996),p);
float2 cell=b/float2(83,113);
float2 edge=abs(frac(cell)-.5);float2 f=abs(frac(b/float2(21,28))-.5);
float3 h=frac(sin(float3(dot(floor(cell),float2(12.13,31.8)),dot(floor(4*cell),float2(53.7,25.32)),dot(floor(b/9),float2(78,12.56))))*17381.43);
float street=1-smoothstep(.43,.49,max(edge.x,edge.y));
float3 pavement=lerp(float3(.045,.095,.125),float3(.10,.148,.17),h.x*h.y);
float3 local=pavement*(.58+street*.57+.21*h.z);
float2 q=abs(frac(b/float2(19,24))-.5);
float lamp=smoothstep(.945,.997,h.z)*(.41+.59*h.x)*pow(saturate(1-length(q)*1.63),2);
float wet=(1-street)*h.x*h.x*.3;
local+=lerp(float3(.38,1.24,1.45),float3(2.5,1.19,.32),step(.31,h.y))*(lamp+wet*.34);
float density=.24+.21*smoothstep(500,4100,d)+.08*sin(p.x*.008+sin(p.y*.015));
return lerp(local,float3(.275,.44,.53),density);''')
 moss=texture('RainForest','''
float2 p=P.xy*.01;float d=length(p-float2(200,0));
float2 uv=p/37;float sum=0,amp=.48;
[unroll]for(int i=0;i<4;i++){
 float2 cell=floor(uv);float2 f=frac(uv);f=f*f*(3-2*f);
 float4 q=frac(sin(dot(cell,float2(17.3,82.4))+float4(0,17.3,82.4,99.7))*29873.6);
 sum+=amp*lerp(lerp(q.x,q.y,f.x),lerp(q.z,q.w,f.x),f.y);
 uv=mul(float2x2(1.77,1.39,-1.39,1.77),uv);amp*=.51;}
float3 land=lerp(float3(.002,.015,.024),float3(.029,.129,.102),sum*sum);
float basin=1-smoothstep(-1000,-788,P.z*.01+36*(sum-.5));
float3 hillside=lerp(land,float3(.18,.32,.402),1-exp(-d/4230));
return lerp(hillside,float3(.111,.202,.259)*(.84+.35*sum),basin*.87);''')
 # Preserve the source floor and place a detailed city surface just above it.
 b.put('Street blocks',(3500,0,-1001.5),(23000,30000,1),ground)
 for a in actors():
  if group(a)=='V2/City/Hillside':
   for c in comps(a):
    if c.static_mesh.get_name()=='SM_BasinHillside':
     # FBX import reflects the authored map Y. Align the ridge with the surveyed streets.
     # Construct anew. Unreal may decompose a previous reflection into X scale + a half turn.
     t=u.Transform(location=u.Vector(),rotation=u.Rotator(),scale=u.Vector(1,-1,1))
     c.update_instance_transform(0,t,world_space=True,mark_render_state_dirty=True)
     c.set_material(0,moss)
    else:c.set_visibility(False);c.set_hidden_in_game(True)
 rng=random.Random(15051);uni=rng.uniform
 blocks=ext.generate(L);hv=mat('Aviation');steel=mat('Gantry')
 for k,x,y,base,d,w,ang,top in blocks:
  h=top-base;r=(0,0,ang)
  def put(name,dx,dy,z,depth,width,height,m):
   co=math.cos(math.radians(ang));si=math.sin(math.radians(ang))
   b.put(name,(x+co*dx-si*dy,y+co*dy+si*dx,z+height/2),(depth,width,height),m,r)
  if k in ['outer','shoulder','horizon']:
   # Stagger setbacks and widths. Leave the upper skyline irregular.
   n=rng.choice([2,3,4]);fs=[0]+[j/n+uni(-.06,.06) for j in range(1,n)]+[1]
   for j in range(n):
    s=1-.129*j
    put('Outlying towers',0,0,base+h*fs[j],d*s,w*s,h*(fs[j+1]-fs[j]),glass)
    if k!='horizon' and rng.random()<.18:put('Mechanical belt',0,0,base+h*fs[j+1]-10,d*s*1.01,w*s*1.01,uni(3,8),trim)
   if rng.random()<.66:
    mh=uni(.031,.137)*h
    put('Crown',0,0,top,d*.32,w*.26,mh*.45,steel)
    put('Rooftop masts',0,0,top,6,6,mh,steel);put('Aerial lamps',0,0,top+mh,10,10,9,hv)
   if k=='shoulder' and rng.random()<.23:
    put('Signal bars',0,-math.copysign(w*.503,y),base+h*.24,d*.19,3,h*.18,trim)
  else:
   rise=uni(.57,.91)
   put('Block bases',0,0,base,d,w,h*rise,glass)
   put('Setbacks',uni(-.1,.1)*d,uni(-.085,.085)*w,base+h*rise,d*uni(.48,.78),w*uni(.59,.79),h*(1-rise),glass)
   if rng.random()<.64:put('Roof plant',0,0,top,d*.32,w*.22,uni(3,9),steel)
   if rng.random()<.24:
    put('Arcade',-d*.498,0,base+h*rise-4,1.5,w*uni(.19,.82),2.6,trim)
   if rng.random()<.13:put('Balcony lights',0,0,top+.2,d*.094,w*.25,1,trim)
 # Local banks sit below the skyline and can be seen between individual buildings.
 fog=mat('Inversion')
 for j in [-1,1]:
  for i in range(5):
   x=uni(600,3100);y=j*(2350+i*1240);z=uni(-520,120)
   b.put('Flank haze',(x,y,z),(uni(920,1910),uni(2640,4920),1),fog,(0,90,math.degrees(math.atan2(y,x-200))),'Plane')
 for x,y,z,h,w in [(850,-410,-692,580,1870),(990,760,-695,500,1630),(1420,-1610,-662,820,2330),(1320,1660,-610,790,2250)]:
  b.put('Flank haze',(x,y,z),(h,w,1),fog,(0,90,math.degrees(math.atan2(y,x-200))),'Plane')
 return dict(revision=L['revision'],types=dict(Counter(v[0] for v in blocks)),instances=b.counts(),nearest_m=min(math.hypot(v[1]-200,v[2])for v in blocks))
