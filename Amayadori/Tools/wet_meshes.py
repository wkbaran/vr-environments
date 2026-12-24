"""Second Amayadori pass. Run after room.py with Blender 5.3 in background."""
from pathlib import Path
import sys
import bpy,json,math,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,tau,sqrt
root=Path(__file__).resolve().parents[1]
out=root/'Saved/WetForest' if '--detail' not in sys.argv else root/'Saved/Detail'
refine='--cedars' in sys.argv
if refine:out=root/'Saved/Tailor'
out.mkdir(parents=True,exist_ok=True)
scene=bpy.data.scenes.new('Amayadori rain study')
layout=json.loads((root/'Planning/layout.json').read_text())
materials=dict(Drape=(.19,.15,.08),Bolsters=(.15,.14,.11),Forest=(.13,.09,.05),
 Sprays=(.03,.09,.05),Bog=(.08,.062,.028),Leaves=(.22,.093,.026),
 Underwood=(.055,.125,.039),Drizzle=(.3,.52,.59),Saplings=(.065,.141,.072))
exec((root/'Tools/shapes.py').read_text(encoding='utf8'))
room=(root/'Tools/room.py').read_text(encoding='utf8')
exec(room[room.index('def B('):room.index('# Interior')])
rng=random.Random(81724)
U=rng.uniform
def mix(a,b,t):return a+(b-a)*t
def ramp(a,b,t):
 f=max(0,min(1,(t-a)/(b-a)))
 return f*f*(3-2*f)
# Retain the other objects from the old combined throw mesh.
oval('Bolsters',-2.84,-1.283,.59,.219,.268,.109,.61,.018)
B('Bolsters',-2.5,2.28,.34,.813,.58,.12,.049,.024)
# Rounded fold over the piping. The offset is measured along the outside normal.
seat=layout['daybed']
zseat=seat['top_cm']/100
front=seat['cushion_xyxy'][2]/100
bed=batches['Drape']
radius=.048
corner=front-.028
N=88
M=115
def surface(t,u):
 wobble=sin(t*6.6+u*3.5)
 across=u+.026*sin(7*u+3*t)+.019*wobble
 y=-.223+.558*u+.026*sin(t*5.3)+.013*sin(u*8-3*t)
 drape=ramp(.46,.82,t)
 ridge=(.53+.47*sin(across*22+1.7*t+.61*sin(across*11+t*3)))**2
 crease=(.5+.5*cos(across*37-3.3*t+sin(across*14)))**3
 ends=.006*(math.exp(-u*90)+math.exp(-(1-u)*90)+math.exp(-(1-t)*110)+math.exp(-t*90))
 lift=.005+ends+(.021+.018*drape)*ridge+.011*crease+.006*(1+sin(t*28+across*6))*(1-drape)
 if t<.55:
  x=mix(-3.014+.017*sin(8*u),corner,t/.55)
  z=zseat+lift
 elif t<.66:
  angle=pi/2*(t-.55)/.11
  x=corner+(radius+lift)*sin(angle)
  z=zseat-radius+(radius+lift)*cos(angle)
 else:
  q=(t-.66)/.34
  x=corner+radius+lift+.015*q*q+.004*q*wobble
  z=zseat-radius-q*(.252+.051*sin(4.2*u+.3)+.012*cos(u*17))
 return Vector((x,y,z))
rows=[]
for j in range(M+1):
 row=[]
 for k in range(N+1):
  t,u=j/M,k/N
  p=surface(t,u)
  row.append(bed.point(p,(u*.558/.186,t*.92/.186)))
 if rows:
  for k in range(N):bed.face(rows[-1][k],row[k],row[k+1],rows[-1][k+1],smooth=True)
 rows.append(row)
# A folded binding on the exposed edges, with 3.6 mm cloth thickness.
edge=rows[0]+[r[-1] for r in rows[1:]]+rows[-1][-2::-1]+[r[0] for r in rows[-2:0:-1]]
back=[]
for idx in edge:
 j,k=divmod(idx,N+1)
 t=j/M
 ang=pi/2*max(0,min(1,(t-.55)/.11))
 p=surface(t,k/N)-Vector((sin(ang),0,cos(ang)))*.0036
 back.append(bed.point(p,(k/N*3+.018,t*4.95+.018)))
bed.connect(edge,back)
# Direct triangle overlap check against the original support, piping and frame.
with bpy.data.libraries.load(str(root/'Saved/Exchange/Amayadori.blend'),link=False) as (src,dst):
 dst.objects=['SM_Linen','SM_Seam','SM_Timber','SM_Ebony']
cloth=BVHTree.FromPolygons(bed.v,bed.faces)
for ob in dst.objects:
 tree=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
 hits=cloth.overlap(tree)
 print('CLOTH',ob.name,len(hits))
 assert not hits
def soil(x,y):
 gain=ramp(2.95,6.5,x)
 return .13+gain*(.2+.19*sin(x*.82+y*.58)+.14*cos(y*1.43-.7*x)+.045*sin(3*x+.7*y)+.042*(x-5))
def patch(k,p,q,r,s):
 b=batches[k]
 b.face(*(b.point(v,uv) for v,uv in zip([p,q,r,s],[(0,0),(1,0),(1,1),(0,1)])))
# Irregular rising ground with a low foreground ledge.
b=batches['Bog']
last=None
# Preserve every near grid point and transition to longer edges beyond the old stand.
outer=[29.25+i*.85 for i in range(70)] if refine else []
ys=[-y for y in reversed(outer)]+[j*.25 for j in range(-115,116)]+outer
for x in [.1+i*.235 for i in range(156)]+(outer[9:] if refine else []):
 row=[b.point((x,y,soil(x,y)),(x*.55,y*.55)) for y in ys]
 if last:
  for j in range(len(row)-1):b.face(last[j],row[j],row[j+1],last[j+1],smooth=True)
 last=row
if refine:
 # Continue the grade behind both wall returns. Leave the room clear.
 for sign in (-1,1):
  pts=[y for y in ys if y*sign>=3]
  for y0,y1 in zip(pts,pts[1:]):
   corners=[(-30,y0),(.1,y0),(.1,y1),(-30,y1)]
   b.face(*(b.point((x,y,.13),(x*.55,y*.55)) for x,y in corners))
trees=[]
traits={'Forest':[], 'Sprays':[]}
leaders=[]
def clear(x,y,r):
 for view in layout['views'].values():
  if 'support' not in view or view.get('support')=='sill':continue  # Preserve the original stand for the new seat
  a,b,h=Vector(view['eye'])/100
  if x<21 and abs(y-(b+(-7.6-b)*(x-a)/(21-a)))<r+.19:return False
 return True
def stem(x,y,r,height,lean,bend,seed):
 z=soil(x,y)-.14
 if refine:
  # Independent of placement RNG. Retain an occasional light-seeking leader.
  unusual=seed<.07*tau
  lean=lean*(.62 if unusual else .127)
  if lean.length>.084:lean=lean.normalized()*.084
  bend=bend*(.38 if unusual else .12)
 def mid(v):return Vector((x,y,z+v))+lean*v+bend*(1-math.exp(-v*.67))
 if refine:leaders.append(dict(radius=r,seed=seed,path=[list(mid(v)) for v in (0,2.5,.56*height,height)]))
 steps=16 if r>.17 else 10
 if refine and x<11:steps=32 if r>.17 else 16
 if refine and x<9:print('STEM',round(x,2),round(y,2),round(r,2),round(seed/tau,3))
 b=batches['Forest']
 last=None
 for v in [0,.19,.4,.81,1.49,2.5,height*.56,height]:
  if v>=height and last is None:break
  row=[]
  for i in range(steps+int(refine)):
   t=i*tau/steps
   R=r*(1-.66*v/height)*(.98+.048*sin(5*t+seed)+.038*cos(3*t+seed)+(.78+.33*sin(4*t+seed))*math.exp(-v*3.4))
   # Continuous unwrap, split on the side facing away from the seats.
   uv=(seed*.82+t*r*.86,seed-.86*v) if refine else None
   row.append(b.point(mid(v)+Vector((R*cos(t),R*sin(t),0)),uv))
  if last and refine:
   for i in range(steps):b.face(last[i],last[i+1],row[i+1],row[i],smooth=True)
  elif last:b.connect(last,row)
  last=row
 for j in range(rng.randint(3,7)):
  t=j*2.399+seed
  v=U(1.72, min(height*.81,7.9))
  p=mid(v)
  arm=Vector((cos(t),sin(t),U(-.29,.28)))*U(.44,2.1)
  q=p+arm
  tube('Forest',p,q,r*.22,.009,7)
  if x>17 and j%2:continue
  for k in range(7):
   sign=(-1)**k
   base=p.lerp(q,.29+.105*k)
   sprig=Vector((-sin(t)*sign,cos(t)*sign,U(-.48,.22)))*U(.19,.5)+arm*.28
   for l in range(6):
    tip=base+sprig*l*.155
    side=Vector((cos(t),sin(t),0))*U(.04,.14)
    pt=tip+sprig*.35+Vector((0,0,-.08))
    if l==0:
     # A tapered spray rooted at the branch. Keep the random sequence stable.
     cross=Vector((-sprig.y,sprig.x,.12*sin(seed+j+k))).normalized()*min(side.length*1.56,sprig.length*.41)
     end=base+sprig*1.15+Vector((0,0,-.095))
     patch('Sprays',base-cross,base+cross,end+cross*.65,end-cross*.65)
 if x<12 and r>.105:
  for j in range(5):
   t=seed+j*1.26
   q=Vector((cos(t),sin(t),0))*r*U(1.6,3.55)+mid(.12)
   q.z=soil(q.x,q.y)-.018
   tube('Forest',mid(.335),q,r*.52,.026,8)
 # A continuous trait per tree and a local damp base, independent of world height.
 for name,data in traits.items():
  verts=batches[name].v
  data.extend((seed/tau, min(1.,max(0.,(v[2]-z-.14)/1.72))) for v in verts[len(data):])
for i in range(660):
 x=U(3.32,33)
 y=U(-1,1)*min(25,1.34*x+2.5)
 r=.036+.39*rng.random()**2.1
 if not clear(x,y,r+.23) or any((x-X)**2+(y-Y)**2<(r+R+.57)**2 for X,Y,R in trees):continue
 if x<10 and len(trees)>5 and sin(x*1.4+y*.56)>.53:continue
 trees.append((x,y,r))
 lean=Vector((U(-.10,.10),U(-.095,.095),0))
 stem(x,y,r,U(6,12)+r*20,lean,Vector((U(-.32,.32),U(-.32,.32),0)),U(0,tau))
 if r>.14 and rng.random()<.18:
  stem(x+.18,y+.17,r*.46,U(6,10),lean+Vector((.09,.14,0)),Vector((.18,.12,0)),U(0,tau))
if refine:
 # The glass exposes the flanks at a shallow angle. Keep detailed boughs
 # here and reserve the opaque outer stand for long distances.
 prior=rng.getstate()
 rng.seed(47681)
 sides=[]
 for sign in (-1,1):
  for _ in range(54):
   x=U(-2.6,4.8)
   y=sign*U(4.95,20.5)
   r=U(.082,.245)
   if any((x-X)**2+(y-Y)**2<(r+R+1.18)**2 for X,Y,R in trees+sides):continue
   sides.append((x,y,r))
   stem(x,y,r,U(8,15),Vector((U(-.08,.08),U(-.08,.08),0)),Vector((.12,.17,0)),U(0,tau))
 print('FLANKS',len(sides))
 rng.setstate(prior)
# Old high-detail foreground branches stay attached to their stems.
for x,y,h in [(.71,1.14,1.28),(1.17,1.55,1.23),(.92,-1.92,1.01),(1.8,-.47,.73),(1.65,-1.64,.59),(.84,.57,.59),(2.37,.28,1.07),(2.33,-2.58,1.51),(2.72,2.05,1.82)]:
 tube('Forest',(x,y,.13),(x,y,h),.025,.009,9)
 for j in range(19):
  th=j*2.4
  z=h*(.29+.037*j)
  reach=.47*(1-j/23)
  p=(x+reach*cos(th),y+reach*sin(th),z+.093)
  tube('Forest',(x,y,z),p,.009,.004,7)
# Folded leaf blades with an off-center ridge. Keep the wet litter low.
def blade(key,p,t,length,width,rise,curl,tone):
 b=batches[key]
 direction=Vector((cos(t),sin(t),0))
 side=Vector((-sin(t),cos(t),0))
 # Encode a stable dye index and blade coordinates in UV0.
 if refine and key in ('Saplings','Underwood'):
  # Drop the tips on the rain-heavy outer sprays. Preserve the existing RNG sequence.
  factor=.69+.22*sin(29*tone+4*p.x)**2
  length*=factor
  width*=factor*.88
  rise=rise*.63-length*(.16+.30*sin(t*9+tone*13))
  curl*=.55
 if key!='Underwood' or p.x<4.5:
  start=b.point(p,(int(16*tone)+.5,0))
  tip=b.point(p+direction*length+Vector((0,0,rise)),(int(16*tone)+.5,1))
  last=None
  for v in (.13,.31,.51,.74,.9):
   arc=sin(v*pi)
   w=width*arc**.78*(1.23-.48*v)
   axis=p+direction*(length*v)+side*(width*.32*arc*sin(19*tone))+Vector((0,0,rise*v))
   row=[]
   for j in (-1,0,1):
    pt=axis+side*(j*w*(1+.095*j*cos(11*v+tone*37)))+Vector((0,0,curl*arc*(1-abs(j)*.93+j*.56*sin(7*v+tone*28))))
    row.append(b.point(pt,(int(16*tone)+.5+.42*j*arc,v)))
   for i in (0,1):
    if last:b.face(last[i],row[i],row[i+1],last[i+1],smooth=True)
    else:b.face(start,row[i],row[i+1],smooth=True)
   last=row
  for i in (0,1):b.face(last[i],tip,last[i+1],smooth=True)
  return
 m=p+direction*length*.46+Vector((0,0,rise*.5))
 end=p+direction*length+Vector((0,0,rise))
 v=[p,m+side*width,m+Vector((0,0,curl)),m-side*width,end]
 ids=[b.point(q,(int(16*tone)+.5+.42*s,h)) for q,(s,h) in zip(v,[(0,0),(-1,.46),(0,.46),(1,.46),(0,1)])]
 for i,j,k in [(0,3,2),(0,2,1),(2,3,4),(2,4,1)]:b.face(ids[i],ids[j],ids[k])
litter_count=0
for i in range(19600):
 x=U(.21,14.4)
 y=U(-1,1)*min(x*1.32+2.6,12)
 if sin(1.71*x+.51*y)+sin(2.87*y-.56*x)<U(-2.91,-.48):continue
 t=U(0,tau)
 l=U(.064,.166)
 z=soil(x,y)
 lift=U(.002,.014)
 rise=soil(x+l*cos(t),y+l*sin(t))-z+U(.001,.014)
 litter_count+=1
 blade('Leaves',Vector((x,y,z+lift)),t,l,l*U(.18,.35),rise,U(.003,.012),rng.random())
# Ground, knee and shoulder height clusters on the same bank.
ferns=[]
for i in range(175):
 x=U(3.3,15)
 y=U(-min(13,x+3),min(13,x+3))
 ferns.append([rng.choice('ABCD'),100*x,100*y,100*(soil(x,y)-.035),U(0,360),U(.8,1.85)])
groves=[(1.8,1.82,1.91),(2.38,-2.84,1.67),(3.42,-1.64,.74),(2.92,.71,1.09)]
for i in range(155):
 x=U(3.35,21.4)
 y=U(-1,1)*min(18,x*1.4+3.6)
 if any((x-X)**2+(y-Y)**2<(r+.21)**2 for X,Y,r in trees):continue
 height=U(.52,2.73) if clear(x,y,.91) else U(.42,.95)
 groves.append((x,y,height))
if refine:
 extra=random.Random(5822).uniform
 for sign in (-1,1):
  for i in range(10):groves.append((extra(.71,3.31),sign*extra(4.1,13.1),extra(.47,1.88)))
for idx,(x,y,h) in enumerate(groves):
 if refine and idx==len(groves)-20:prior=rng.getstate()
 # Guard the warm aperture from the three viewing positions.
 if not clear(x,y,.72):h=min(h,.81)
 p=Vector((x,y,soil(x,y)-.045))
 for i in range(10 if x<10 else 6):
  t=U(0,tau)
  d=U(.08,.82)
  origin=p+Vector((d*cos(t),d*sin(t),h*(1-.4*d)*U(.55,1)))
  tube('Forest',p,origin,.014,.004,5)
  for j in range(5):
   a=t+j*2.39
   arm=Vector((cos(a),sin(a),U(.15,.96)))*U(.21,.52)
   start=origin-Vector((0,0,j*.043))
   for k in range(9):
    q=start+arm*(k*.109)
    scale=U(.11,.239) if x<9 else U(.18,.36)
    blade('Underwood',q,a+(-1)**k*U(.43,1.34),scale,scale*U(.16,.32),U(-.037,.12),.027,rng.random())
if refine:rng.setstate(prior)
# Extra lateral sprays use a separate stream to leave the forest, low growth,
# rain paths and the view down to the distant lantern unchanged.
twig=random.Random(71031)
# Tall accent branches flank the central opening.
for x,y,h in [(1.26,1.72,2.34),(1.69,1.33,1.66),(1.82,-2.74,2.24),(3.61,-3.06,2.48)]:
 p=Vector((x,y,soil(x,y)-.03))
 end=p+Vector((.34,-.2 if y>0 else .32,h))
 tube('Forest',p,end,.024,.005,8)
 for j in range(16):
  a=j*2.39
  stem0=p.lerp(end,.18+.051*j)
  stem1=stem0+Vector((cos(a)*.49,sin(a)*.48,.29))
  tube('Forest',stem0,stem1,.008,.0028,6)
  for k in range(13):
   blade('Saplings',stem0.lerp(stem1,.09+k*.074),a+(-1)**k*U(.51,1.29),U(.103,.207),U(.033,.053),U(.025,.132),.018,rng.random())
  if refine:
   for sign in (-1,1):
    angle=a+sign*twig.uniform(.54,1.18)
    fork=stem0.lerp(stem1,twig.uniform(.34,.72))
    reach=twig.uniform(.18,.40)
    tip=fork+Vector((reach*cos(angle),reach*sin(angle),twig.uniform(-.07,.23)))
    tube('Forest',fork,tip,.0041,.0012,5)
    for m in range(9):
     v=.10+.11*m
     span=twig.uniform(.109,.175)
     blade('Saplings',fork.lerp(tip,v),angle+(-1)**m*twig.uniform(.48,1.31),
       span,span*twig.uniform(.21,.33),twig.uniform(-.03,.10),.017,twig.random())
# Narrow geometry falls independently in world space, outside the eaves.
b=batches['Drizzle']
for i in range(3400):
 x=U(1.12,10.4)
 y=U(-3.6-x*.67,3.4+x*.66)
 z=U(.12,5.62)
 w=U(.0011,.0025)*(1+.082*x)
 length=U(.067,.23)
 phase=(z-.12)/5.5
 verts=[b.point((x,y+u*w,z+v*length),(phase,(v+1)/2)) for u,v in [(-1,-1),(1,-1),(1,0),(-1,0),(-1,1),(1,1)]]
 b.face(*verts[:4]);b.face(verts[3],verts[2],verts[5],verts[4])
stats={}
window=bpy.context.window
window.scene=scene
exec(room[room.index('def export('):room.index('plants=[]')])
for k,b in batches.items():
 if refine and k not in ('Forest','Underwood','Saplings','Bog','Sprays'):continue
 if out.name=='Detail' and k not in traits:continue
 if b.v:
  ob,_=b.object()
  if k in traits:
   data=traits[k]
   data.extend([(.42,.68)]*(len(b.v)-len(data)))
   uv=ob.data.uv_layers.new(name='TreeTraits',do_init=False)
   for loop in ob.data.loops:
    tone,dry=data[loop.vertex_index]
    uv.data[loop.index].uv=(tone,1-dry)
   ob.data.uv_layers.active_index=0
  export(ob,k)
  print(k,stats[k]['triangles'])
(out/'wet.json').write_text(json.dumps(dict(stats=stats,ferns=ferns,stands=len(trees),groups=len(groves),leaves=litter_count)))
if refine:(out/'leaders.json').write_text(json.dumps(leaders))
print('WET EXPORT COMPLETE',len(trees),len(groves))
