"""Garden fixtures in metres. Run after terraces and all planting are final."""
from mathutils.bvhtree import BVHTree
# Use the actual structural faces so fixtures cannot hang beyond an edge.
def garden_install():
 from collections import Counter
 def bvh(key):
  b=batches[key]
  return BVHTree.FromPolygons(b.v,b.faces)
 decks={k:bvh(k) for k in ('Rib','Slab','Shade','Banyan')}
 solids=[*decks.values(),bvh('Core'),bvh('Atrium'),bvh('Loggia')]
 m=batches['CrownLight']
 fixtures=[]
 eye=Vector((-.75,.1,1.32))
 def fixture(x,y,z,rise,r,spread,power):
  # Lathed opal diffuser, bronze collar, stem, and a sunken stone plinth.
  # The warm apron is part of the footing. No coplanar decals or view-facing sprites.
  segments=14 if x*x+y*y<110**2 else 9
  def lathe(rows,channel):
   prev=None
   for rad,height,v in rows:
    ring=[]
    for i in range(segments+1):
     u=i/segments;a=tau*u
     ring.append(m.point((x+rad*cos(a),y+rad*sin(a),z+height),(channel+(u*.08 if channel<12 else u),v)))
    if prev:
     for j in range(segments):m.face(prev[j],prev[j+1],ring[j+1],ring[j],smooth=True)
    prev=ring
  def plate(h,rad,mode):
   center=m.point((x,y,z+h),(mode+.5,.5))
   edge=[]
   for i in range(segments):
    a=tau*i/segments
    edge.append(m.point((x+rad*cos(a),y+rad*sin(a),z+h),(mode+.5+.49*cos(a),.5+.49*sin(a))))
   for i in range(segments):m.face(center,edge[i-1],edge[i])
  plate(.052,spread,14)
  lathe([(spread,-.105,0),(spread,.052,.025)],12)
  lathe([(r*.84,.05,.02),(r*.79,.14,.09),(r*.32,.19,.17),
         (r*.22,rise-.96*r,.68),(r*.63,rise-.86*r,.96),(r*.58,rise-.73*r,1.)],12)
  rows=[]
  for i in range(8):
   a=-.97+2.41*i/7
   rows.append((r*cos(a),rise+r*sin(a),(sin(a)+1)*.5))
  lathe(rows,10.03+power*.87)
  plate(rows[-1][1],rows[-1][0],16)
 def put(kind,point,style):
  x,y,z=point
  d=math.hypot(x,y)
  if d>510 or x<-3 or abs(z)>d*1.12:return
  if 177<x<201 and 7<z<44:return
  if any(math.dist((x,y,z),record[1:4])<3.65 for record in fixtures):return
  g=rng_at(x,y,z)
  r=(.184+.123*min(1.,d/250.))*g.uniform(.92,1.16)
  rise=(1.18 if style=='low' else 1.83 if style=='high' else 1.52)*g.uniform(.94,1.1)
  if kind=='fig':rise=2.12;r=.245
  if kind=='walk':rise=1.37;r*=.85
  P=Vector((x,-y,z))
  up=Vector((0,0,1))
  def surface(p):
   for k in ('Rib','Slab','Shade','Banyan') if kind=='fig' else ('Rib','Slab','Shade'):
    hit,n,_,_=decks[k].ray_cast(p+up*.18,-up,.36)
    if hit is not None and abs(n.z)>.98 and abs(hit.z-p.z)<.13:return hit.z,k
   return None,None
  floor,k=surface(P)
  if k is None:return
  P.z=floor
  head=P+up*rise
  if any(mesh.ray_cast(P+up*.14,up,rise+r-.14)[0] is not None for mesh in solids):return
  # A support on a remote, occluded roof contributes nothing from either window.
  sight=(eye-head).normalized()
  if any(mesh.ray_cast(head,sight,(head-eye).length-.4)[0] is not None for mesh in solids):return
  spread=None
  for size in (1.28,.83,.45,.26):
   if kind=='walk' and size>.46:continue
   if all(abs((surface(P+Vector((size*cos(j*pi/4),size*sin(j*pi/4),0)))[0] or -1000)-floor)<.042 for j in range(8)):
    spread=size;break
  if spread is None:return
  fixture(x,y,floor,rise,r,spread,g.random())
  fixtures.append([kind,x,y,floor,rise,r,spread,k])
 # Solitary fig and a second sheltered marker at the return.
 for a in (3.82,2.34,2.81,1.62):put('fig',(60+4.96*cos(a),-10.55+4.96*sin(a),-9.4),'high')
 for x,y,z,r in sites:
  toward=math.atan2(-y,-x)
  g=rng_at(x,y,z)
  n=round(tau*r/2.42)
  # A few balcony corners in front of the screens, between handrail uprights.
  for da in g.choice([(-.91,-.37,.72),(-.66,.19,.58),(-1.13,.5)]):
   a=(round((toward+da)*n/tau)+.5)*tau/n
   put('walk',(x+r*.947*cos(a),y+r*.947*sin(a),z+.29),'low')
  for j,da in enumerate((-.94,-.56,.09,.74,1.04)):
   if j==2 and g.random()<.61:continue
   a=toward+da+g.uniform(-.08,.08)
   radius=r*(.84 if j%2 else .965)
   put('orchard',(x+radius*cos(a),y+radius*sin(a),z+4.62),'high' if j%2==0 else 'normal')
  # Frame the near balcony openings and carry the path to the return.
  if (x,y) in ((36,-33),(54,-23),(28,56),(21,44)):
   for da in (-.82,-.41,.05,.58):
    a=(round((toward+da)*n/tau)+.5)*tau/n
    put('walk',(x+r*.947*cos(a),y+r*.947*sin(a),z+.29),'low')
   for da in (-.72,-.31,.38):
    a=toward+da
    put('orchard',(x+r*.936*cos(a),y+r*.936*sin(a),z+4.62),'high')
 for entry in garden_points:put(*entry)
 (out/'garden_lamps.json').write_text(json.dumps(fixtures,indent=1))
 print('GARDEN LAMPS',len(fixtures),Counter(q[0] for q in fixtures))
garden_install()
