from nocturne import *
from nocturne_util import Batch
def build():
 import export_basin_map,refresh_city_composition
 L=layout.load()
 backup=P/'Layout/neon_basin_before_december.json'
 if not backup.exists():backup.write_bytes(layout.LAYOUT.read_bytes())
 changes={'north_0244':('Ribbon',2640),'north_0267':('Paired',2220),'north_0285':('Courtyard',2950),'north_0315':('GardenStack',2090),'core_0049':('Crown',2090),'crim_0102':('StackedClubs',2100),'crim_0066':('BladeHotel',2510),'transition_0121':('Gantry',2670)}
 for key,(family,h) in changes.items():
  L['rear_skyline_pass']['family_overrides'][key]=family;L['building_overrides'][key]['height_m']=h
 L['nocturne']={'crown_variations':list(changes),'details':'rooftop masts, skyline beyond city limits and west trusses'}
 layout.save(L);export_basin_map.export();importlib.reload(refresh_city_composition);refresh_city_composition.apply()
 L=layout.load();rng=random.Random(366);b=Batch('Skyline')
 steel=texture('Gantry','return lerp(float3(.032,.057,.076),float3(.155,.26,.35),saturate(length(P.xy)/1250000))*(.65+.35*abs(N.y));')
 flare=texture('Aviation','return float3(6.5,.26,.07)*(.5+.5*smoothstep(.72,.94,sin(T*1.6+R*27)));')
 trim=texture('Cornice','return lerp(float3(1.4,2.7,3.6),float3(3.1,1.35,.48),step(.52,R))*(.45+.55*R);')
 far=texture('DistantCity','''float r=.6+.4*R;float f=saturate((P.z+100000)/310000);
float2 uv=float2(P.y,P.z)/1250;float2 fp=max(fwidth(uv),.03);
float2 q=abs(frac(uv)-.5);float2 cell=1-smoothstep(.115,.13+fp*.5,q);
float light=step(.923,frac(sin(dot(floor(uv),float2(17.1,71.27)))*43758.1))*cell.x*cell.y;
return (lerp(float3(.25,.41,.51),float3(.11,.21,.31),f)*(.85+.20*r)+light*float3(.45,.48,.42))*lerp(.87,1.0,abs(N.x));''')
 # The outer skyline only starts beyond the northern edge of the map.
 for j in range(2):
  y=-15200
  while y<15400:
   w=rng.uniform(170,660);d=rng.uniform(230,620);x=9300+j*1900+rng.uniform(0,950)
   z=rng.uniform(850,2230)+j*550+370*math.cos(y*.0013)
   b.put('Far silhouettes',(x,y,-1000+z*.5),(d,w,z),far)
   if rng.random()<.73:b.put('Far silhouettes',(x,y,-1000+z*1.035),(d*.72,w*.73,z*.07),far)
   y+=w*rng.uniform(.72,1.3)
 for v in L['buildings']:
  if v['height_m']<1130 or (v['id'] not in changes and rng.random()<.45):continue
  x,y,z=layout.world(L,v['x'],v['y']);h=v['height_m'];z+=h+v.get('base_raise_m',0)
  w=v['width']*10;d=v['depth']*10
  if v['id'] in changes or v['id']=='west_0124':
   for i in range(6):
    dx=rng.uniform(-.15,.15)*d;dy=rng.uniform(-.22,.22)*w;mh=rng.uniform(25,135)
    b.put('Plant rooms',(x+dx,y+dy,z+mh*.29-20),(rng.uniform(.07,.19)*d,rng.uniform(.06,.16)*w,mh),steel)
   for i in range(rng.randint(2,4)):
    dx=rng.uniform(-.14,.14)*d;dy=rng.uniform(-.20,.20)*w;mh=rng.uniform(100,365)
    b.put('Masts',(x+dx,y+dy,z+mh*.46-35),(9,9,mh+70),steel)
    b.put('Beacons',(x+dx,y+dy,z+mh*.96),(11,11,13),flare)
  else:
   mh=rng.uniform(60,210);b.put('Masts',(x,y,z+mh*.4-24),(5,5,mh+55),steel);b.put('Beacons',(x,y,z+mh*.90),(8,8,10),flare)
 for h in L['landmarks']:
  if h['id']!='jelly':continue
  x,y,z=layout.world(L,h['x'],h['y']);w=h['width_m'];height=h['height_m']
  for side in [-1,1]:
   for i in range(5):
    za=z+height*(.115+.146*i);zb=za+height*.146
    for sign in [-1,1]:b.beam('West bracing',(x+sign*.46*w,y+side*.58*w,za),(x-sign*.46*w,y+side*.58*w,zb),14,steel)
  for i in range(3):
   yy=y+(i-1)*w*.27
   b.put('Masts',(x,yy,z+height+75),(8,8,310-55*i),steel)
   b.put('Beacons',(x,yy,z+height+230-27.5*i),(11,11,12),flare)
 for a in actors():
  if lab(a)=='Warm lounge key':point(a,325,(1,.48,.24),440)
  if lab(a)=='Balcony bounce':point(a,285,(.32,.60,1),440)
  if lab(a)=='Warm lamp':point(a,155,(1,.34,.13),285)
 return {'map_revision':L['revision'],'massing':changes,'details':b.counts()}
