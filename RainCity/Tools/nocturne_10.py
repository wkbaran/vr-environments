"""Rain City V2. Original commercial architecture built on the Neon Basin landmarks."""
from nocturne import *
from nocturne_util import Batch,mesh
import basin_night as art
import basin_extension as ext
def build():
 importlib.reload(art)
 b=Batch('AfterHours');L=layout.load();rng=random.Random(7842)
 buildings={a['id']:a for a in L['buildings']}
 sky=texture('Midnight',art.SKY)
 steel=texture('Gunmetal',art.STEEL)
 glass=texture('StripGlass',art.GLASS)
 neon=texture('RibbonLight',art.NEON)
 words=texture('ChannelLetters',art.TYPE)
 scatter=texture('SignMist',art.SPILL,True)
 ads=texture('Hoarding',art.BANNER)
 steam=texture('Cooling',art.VAPOUR,True)
 white=texture('Marker','return float3(4.8,6.95,7.14)*(.45+.72*R);')
 copper=texture('Copper','return float3(.20,.085,.046)*(.52+.48*abs(N.x));')
 beacon=mat('Obstruction')
 for a in actors():
  if lab(a)=='Dusk sky':a.static_mesh_component.set_material(0,sky)
  if lab(a)=='Distance haze':
   a.component.set_editor_property('fog_density',.00085)
   a.component.set_editor_property('fog_inscattering_luminance',u.LinearColor(.188,.255,.492,1))
  if lab(a)=='Stable exposure':
   s=a.settings
   for k,v in [('color_contrast',u.Vector4(1,1,1,1.08)),('color_gamma',u.Vector4(1,1,1,.973)),('bloom_intensity',1.47),('bloom_threshold',1.18)]:
    s.set_editor_property('override_'+k,True);s.set_editor_property(k,v)
   a.settings=s
 def box(p,d,m=steel,angle=0):
  b.put(m.get_name(),p,d,m,(0,0,angle))
 def beam(p,q,w,m=steel):b.beam(m.get_name(),p,q,w,m)
 def card(p,h,w,m,yaw=None):
  x,y,z=p;b.put(m.get_name(),p,(h,w,1),m,(0,90,math.degrees(math.atan2(y,x-200)) if yaw is None else yaw),'Plane')
 def panel(x,y,z,w,h,angle=0):
  co=math.cos(math.radians(angle));si=math.sin(math.radians(angle))
  box((x+co*35,y+si*35,z),(60,w+42,h+50),steel,angle)
  box((x+co*81,y+si*81,z),(133,w-45,h+72),glass,angle)
  card((x-11,y,z),h*2.55,w*1.56,scatter,angle)
  for sign in [-1,1]:
   box((x,y,z+sign*(h*.5+17)),(15,w+28,7),steel,angle)
 b.put('Sky lettering',(0,0,0),(1,1,1),words,mesh=mesh('SM_BasinLetters'))
 for args in [(6410,-4580,1526,447,84,-6),(6690,-2815,1625,365,87),(6554,2200,1690,498,94,3),(6566,2350,1218,113,101,3),(7062,3820,1774,378,92,3),(5994,3350,1150,300,67),(5726,-1382,1047,211,57),(5489,928,1044,242,64),(6263,-150,3102,342,47)]:panel(*args)
 # Truss galleries between pairs of existing towers. Deck, mechanical soffit, windows and braces.
 def link(key1,key2,z,h,lit=True):
  v1,v2=[buildings[key] for key in (key1,key2)]
  p,q=[layout.world(L,v['x'],v['y'])[:2] for v in (v1,v2)]
  length=math.dist(p,q);co,si=[(v-u)/length for u,v in zip(p,q)]
  yaw=math.degrees(math.atan2(si,co))
  def pt(t,w,dz):return (p[0]+co*length*t-si*w,p[1]+si*length*t+co*w,z+dz)
  for dz,w,th,m in [(0,89,h,steel),(.04*h,95,.5*h,glass),(.49*h,108,12,steel),(-.54*h,117,12,steel),(-.37*h,99,5,neon if lit else glass)]:
   box(pt(.5,0,dz),(length,w,th),m,yaw)
  n=max(3,round(length/82))
  for i in range(n):
   s=(-1)**i
   beam(pt(i/n,54,.43*h*s),pt((i+1)/n,54,-.43*h*s),10)
   if i%4==1:box(pt(i/n,55,.49*h),(10,9,7),white,yaw)
 for v in [('west_0124','transition_0121',1180,117),('transition_0121','crim_0066',1436,84),('crim_0066','crim_0102',636,135,False),('core_0013','core_0021',545,63),('core_0047','north_0244',795,100),('north_0244','north_0267',1370,96),('north_0267','north_0285',1020,126,False),('north_0285','north_0315',526,76)]:link(*v)
 # Exterior lift shafts, curtain walls, diagonal members and occupied service levels.
 def frame(x,y,lo,hi,w,n,material=steel):
  for side in (-1,1):
   box((x,y+side*w*.5,(lo+hi)*.5),(59,26,hi-lo),material)
   box((x-32,y+side*w*.5,(lo+hi)*.5),(6,5,hi-lo-49),neon)
  for j in range(n):
   a=lo+(hi-lo)*j/n;d=(hi-lo)/n
   box((x+56,y,a+d*.5),(77,w,d*.95),glass)
   box((x,y,a),(60,w+27,31),material)
   for s in [-1,1]:beam((x-13,y+s*w*.48,a),(x-13,y-s*w*.48,a+d),18,material)
   if j%2==1:box((x-31,y,a),(8,w*.77,8),white)
 frame(6420,-4600,32,1447,362,4)
 frame(7076,3787,123,1686,393,3,copper)
 frame(6506,4627,60,1160,245,3)
 frame(5646,1565,-277,777,152,4)
 # Two frontage renovations. Vertical slats turn corners and leave black pauses in the neon.
 for x,y,top,w,h in [(6666,-2852,1444,298,1206),(6610,2086,1570,207,1566),(5974,3350,1040,172,1141)]:
  box((x+69,y,top-h*.5),(138,w+27,h+50))
  box((x-1,y,top-h*.5),(6,w,h),ads)
  for sign in [-1,1]:
   box((x-6,y+sign*(w/2+14),top-h*.5),(23,13,h+27))
   for j in range(4):
    box((x-19,y+sign*(w/2+14),top-h*(j+.5)/4),(5,5,h*.205),neon)
  card((x-25,y,top-h*.51),h*1.36,w*2.5,scatter)
 for x,y,lo,top,w,count in [(6640,2370,35,1582,232,5),(5715,-1382,-315,966,171,4),(5501,928,-260,948,181,3),(6701,-2602,85,1454,138,3),(6558,4530,145,1210,150,3)]:
  box((x+75,y,(lo+top)/2),(128,w,top-lo))
  for j in range(count):
   v=y+((j+.5)/count-.5)*w
   box((x+12,v,(lo+top)/2),(19,w/count*.77,top-lo-35),glass if j%2 else steel)
   reach=(top-lo)*rng.uniform(.48,.95)
   box((x,v,top-reach/2),(7,6 if j else 11,reach),neon)
   box((x,v,lo+38),(10,w/count*.63,10),white)
 # Cornice lighting, auxiliary floors and steel lattice aerials.
 for key in L['rear_skyline_pass']['complex_ids']:
  a=buildings[key];x,y,z=layout.world(L,a['x'],a['y']);top=z+a.get('base_raise_m',0)+a['height_m']
  w=a['width']*10;d=a['depth']*10;ang=a['rotation']
  box((x,y,top-65),(d*.86,w*.94,91),steel,ang)
  box((x,y,top-57),(d*.87,w*.95,36),glass,ang)
  box((x,y,top-20),(d*.91,w*.99,11),steel,ang)
  box((x,y,top-164),(d*.58,w*.55,196),glass,ang)
  for side in [-1,1]:
   beam((x-d*.25,y+side*w*.22,top-247),(x-d*.39,y+side*w*.404,top-77),26)
   beam((x-d*.406,y+side*w*.374,top-93),(x-d*.406,y+side*w*.19,top-93),6,white)
  for j in [-1,1]:
   box((x-d*.45,y+j*w*.32,top-30),(14,w*.25,7),neon,ang)
  if key in ['west_0124','north_0244','north_0285','transition_0121']:
   dx=x+d*.09;dy=y-w*.15;speed=rng.uniform(298,537)
   box((dx,dy,top+16),(d*.27,w*.28,95))
   for j in [-1,1]:
    beam((dx,dy+j*59,top+25),(dx,dy+j*13,top+speed*.57),10)
    box((dx,dy+j*44,top+85),(18,7,97),neon)
   for j in range(7):
    box((dx,dy,top+65+j*speed*.07),(49,119-j*12,8))
   box((dx,dy,top+speed*.48),(10,11,speed))
   box((dx,dy,top+speed*.99),(13,14,13),beacon)
 # The cable fans land on the two margins of the actual curved viaduct.
 path=ext.line(L)
 for center in [137,166]:
  x,y,z=path[center]
  def shoulder(i,side):
   sx,sy,sz=path[i];theta=math.atan2(path[i+1][0]-path[i-1][0],70)
   return sx+side*21*math.cos(theta),sy-side*21*math.sin(theta),sz+2
  for side in [-1,1]:
   p=shoulder(center,side);q=(x+side*8,y,z+146)
   beam(p,q,7);beam((p[0]-4,p[1]-2,z+7),(q[0]-4,y-2,z+136),1.35,white)
   box((q[0],y,z+148),(4,4,4),beacon)
   for direction in [-1,1]:
    for k in range(2,7):
     anchor=shoulder(center+k*direction,side)
     beam((x+side*9.6,y,z+104+k*6),anchor,1.3,white if k==6 else steel)
     box(anchor,(5,5,6))
  box((x,y,z+124),(32,9,9))
  box((x,y,z+121),(33,10,3),neon)
 # Rooftop exhaust above existing lower city buildings.
 for v in L['buildings']:
  x,y,z=layout.world(L,v['x'],v['y'])
  if not 1650<x<3850 or abs(y)>x*1.09 or v['height_m']<208 or rng.random()>.083:continue
  z+=v['height_m']+v.get('base_raise_m',0)
  box((x,y,z),(15,18,38))
  card((x-5,y,z+90),152,121,steam)
 # Give the middle distance a few distinct stops along the rail corridor.
 for i,key in enumerate(['plaza_0443','plaza_0446','plaza_0470','plaza_0458','plaza_0408','sprawl_0735','sprawl_0786','sprawl_0685','sprawl_0807']):
  v=buildings[key];x,y,z=layout.world(L,v['x'],v['y']);z+=v['height_m']+v.get('base_raise_m',0)
  w=min(v['depth'],v['width'])*9.6
  h=[242,202,301,159,235,115,146,96,108][i]
  # Continue the vertical ribs down the existing street block, blending the crown into its host.
  drop=v['height_m']*.78
  box((x,y,z-drop*.48),(w*.86,w*.84,drop*1.12),glass)
  box((x,y,z-4),(w*1.10,w*1.04,14),steel)
  for s in [-1,1]:
   box((x-w*.454,y+s*w*.355,z-drop*.45),(w*.084,w*.095,drop),steel)
  ink=neon if i%3 else white
  b.put('Drum',(x,y,z+h*.43),(w*.86,w*.86,h*1.14),glass,mesh='Cylinder')
  if i in (0,2,3,7):
   for k in range([3,0,2,4,0,0,0,2,0][i]):
    zz=z+h*(.84-.17*k)
    b.put('Sunshades',(x,y,zz),(w,w,h*.054),steel,mesh='Cylinder')
    b.put('Arcades' if i%3 else 'Louvers',(x,y,zz-7),(w*.97,w*.97,h*.024),ink,mesh='Cylinder')
   box((x,y,z+h*.96),(w*.44,w*.49,h*.12))
   for s in [-1,1]:box((x+w*.08,y+s*w*.41,z+h*.48),(w*.29,w*.17,h*.93))
  else:
   box((x-.17*w,y,z+h*.48),(w*.71,w*.92,h*1.17))
   box((x-.30*w,y,z-drop*.33),(w*.48,w*.75,drop*.71),glass)
   for j in range(4):
    box((x-.535*w,y,z+h*(.14+.245*j)),(5,w*.83,h*.17),glass)
   box((x-.21*w,y,z+h*1.069),(w*.82,w*1.08,6))
   box((x-.56*w,y+w*.29,z+h*.62),(7,w*.068,h*.72),ink)
   box((x-.54*w,y-w*.18,z+h*.93),(8,w*.36,4),ink)
  if i in (0,2,4,5,6):
   box((x,y,z+h*1.14),(3,4,h*.3))
   box((x,y,z+h*1.29),(4,4,5),beacon)
  card((x-w*.53,y*(1-w*.53/x),z+h*.69),h*.91,w*1.83,scatter)
 # Trim the upper third of the original Vesper poster with an illuminated stepped lintel.
 for j in range(3):
  box((6262,-150,3032-55*j),(15,363-55*j,27),steel)
  box((6253,-150,3022-55*j),(6,327-55*j,7),white if j==0 else copper)
 for side in [-1,1]:
  y=-150+side*592
  lintel=762 if side==-1 else 570
  for j in range(5):
   box((6332,y+(j-2)*51,lintel*.5+10),(22,23,lintel-45*abs(j-2)),steel)
   box((6320,y+(j-2)*51,lintel*.53),(8,7,lintel*.84-67*abs(j-2)),neon)
  box((6475,y,lintel*.5),(281,247,lintel),glass)
 for x,y,z in [(6560,-4625,1295),(6830,-2830,1075),(6333,2120,1230),(5700,3325,620),(6970,3670,1365)]:
  card((x-173,y,z),1850,1620,scatter)
 return b.counts()
