"""Tropical rain trees, buttress roots and curtain figs. All dimensions in metres."""
forest=random.Random(90191)
rf=forest.uniform
def wood(points,radii,n=6):
 # Parallel rings along the limb, continuous through the forks.
 m=batches['Banyan'];old=None
 for i,(point,w) in enumerate(zip(points,radii)):
  tangent=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
  U=tangent.orthogonal().normalized() if not old else (U-tangent*U.dot(tangent)).normalized()
  V=tangent.cross(U)
  ring=[m.point(point+(U*cos(q)+V*sin(q))*w*(1+.087*sin(q*3+i*.6))) for q in [tau*j/n for j in range(n)]]
  if old:m.connect(old,ring,True)
  old=ring
 m.face(*old)
def rain_tree(x,y,z,H,span):
 root=Vector((x,y,z-.14))
 lean=Vector((rf(-.13,.09),rf(-.08,.1),0))
 up=Vector((0,0,1))
 def girth(t):return root+H*(lean*t+Vector((.024*sin(9*t),.02*sin(8*t),t)))
 wood([girth(t) for t in (0,.09,.23,.36,.51,.615)],[H*r for r in (.067,.044,.035,.029,.023,.014)],10)
 for j in range(8):
  a=j*2.4
  out=Vector((cos(a),sin(a),0))
  wood([root+.14*H*out,girth(.082)+.043*H*out,girth(.29)+.021*H*out,girth(.44)],[H*r for r in (.016,.026,.017,.006)],6)
 for j in range(15):
  a=j*2.4;reach=rf(.64,1.01) if j<11 else rf(.15,.54)
  out=Vector((cos(a),sin(a),0));across=up.cross(out)
  start=girth(rf(.31,.58))
  end=girth(.92)+out*span*reach+up*H*(rf(-.039,.034)-.172*reach**2)
  fork=start.lerp(end,.48)-up*H*rf(.035,.114)+across*rf(-.086,.086)*H
  wood([start,start.lerp(fork,.49)+across*.027*H,fork,end],[H*r for r in (.023,.017,.012,.004)],7)
  for k in range(5):
   angle=k*2.4
   tip=end+span*(out*.207*cos(angle)+across*.232*sin(angle))+up*H*rf(.014,.14)
   joint=fork.lerp(end,rf(.22,.82))
   wood([joint,joint.lerp(tip,.7)-up*.044*H,tip],[.0079*H,.0047*H,.0018*H],5)
   # Low islands of foliage with sun-facing shoots and darker undersides.
   R=rf(.134,.23)*span
   for t in range(4):
    az=rf(-.37,.37)+t*2.4
    branch_fan(*(tip+Vector((.36*R*cos(az),.36*R*sin(az),-.455*R))),R*rf(.92,1.41),R*rf(.82,1.48),az,forest.choice([0,1,1,2]),.41*R,.19*R)
   if k%2==0:
    branch_fan(*tip,R*1.12,.31*R,a,1,R,.1*R)
def strangler(x,y,z,r):
 # Trace the flared support in loose bundles. Anchor the spreading roots into the column.
 facing=math.atan2(-y,-x)
 for j in range(13):
  az=facing+rf(-1.39,1.39)
  swirl=rf(-.59,.59)
  for k in range(forest.randint(2,5)):
   phase=rf(0,tau);drift=rf(-.16,.16);w=r*rf(.005,.015)
   points=[];radii=[]
   for i in range(17):
    s=i/16
    t=az+swirl*s+drift*(1-s)+.052*sin(12*s+phase)+.026*cos(23*s+az)
    # Approach the underside of the projecting gallery from the central stem.
    d=r*(.238+.101*s+.666*s**1.87+.031*sin(13*s+phase)*sin(pi*s))
    h=z-r*(2.12*(1-s)**2.55+.162*(1-s))
    P=Vector((x+d*cos(t),y+d*sin(t),h))
    points.append(P);radii.append(w*(.64+.44*s+.21*sin(19*s+phase)))
    if i in (7,10,14) and forest.random()<.27:
     crown(*P,w*3.75,w*6.4)
     if i==14:spill(*P,rf(2.,6.),rf(.23,.58))
   wood(points,[v*.46 for v in radii],5)
 # A few short shoots escape the lip. Preserve the forest sequence.
 for j in range(25):
  a=facing+rf(-1.32,1.32)
  d=r*1.017
  l=rf(2.2,12.8)
  for k in range(forest.randint(1,3)):
   t=a+k*.012
   start=Vector((x+d*cos(t),y+d*sin(t),z+.09))
   if k==0 and j%3==0:
    spill(*start,l*.71,rf(.28,.5),fringe=True)
    curled_tip(start,t,.25*l,.022,.31)
for site in sites:
 if math.hypot(*site[:2])<100:strangler(*site)
_legacy_rain=rain_tree
rain_tree=tree_pass(rain_tree)
for spec in [(57,-18,-14.4,10.9,5.1),(40,-24,-5.41,10.7,6.9),(13,-18,-14.4,8.8,5.1),
             (30,42,10.59,10.5,6.7),(23,34,-19.4,10.8,6.1),(41,51,10.59,7.7,4.3),
             (68,77,-4.4,9.5,6.8),(93,56,-9.4,10.6,6.1),(83,-23,31.6,11.1,6.3)]:
 rain_tree(*spec)

# A smaller offset growing bed lets the solitary tree read against the open gap.
# Offset branches grow out of the first garden's supporting column.
X,Y,H=60.,-10.55,-9.40
fig_rng.seed(8991)
for i in range(16):
 a=tau*i/16
 low=Vector((54+2.4*cos(a),-23+2.4*sin(a),-40.))
 high=Vector((X+5.84*cos(a),Y+5.84*sin(a),H-.41))
 heel=Vector((X+1.77*cos(a+.42),Y+1.77*sin(a+.42),H-6.9))
 if i%2==0: descending(i,low,heel,high)
round_column('Banyan',X,Y,H-1.57,3.7,1.57,6.02,48)
for i in range(30):
 a=tau*i/30
 xx=X+5.83*cos(a);yy=Y+5.83*sin(a)
 crown(xx,yy,H+.29,rf(1.,1.8),rf(1.1,2.15))
 if i%3:spill(xx,yy,H+.57,rf(1.8,8.3),rf(.24,.73))
# Advance the existing forest generator without emitting the old tree.
original={k:batches[k] for k in ("Banyan","Crown")}
try:
 for name in original:batches[name]=Batch(name)
 _legacy_rain(X,Y,H,14.1,7.32)
finally:batches.update(original)
fig_tree()

# Fern glades rooted by ray intersection on the uneven basin north of the falls.
from mathutils.bvhtree import BVHTree
stone=batches['Chasm']
rock_tree=BVHTree.FromPolygons(stone.v,stone.faces)
for j in range(750):
 x=rf(4,72);y=rf(49,106)
 if (x-25)**2+(y-95)**2>45**2 or (x-21)**2+(y-44)**2<16**2:continue
 hit,N,_,_=rock_tree.ray_cast(Vector((x,-y,-17)),Vector((0,0,-1)),18.)
 if hit is None or hit.z>-21 or N.z<.53:continue
 z=hit.z
 R=rf(1.46,3.48)
 high=rf(1.1,3.09)+.66*sin(.46*x+cos(.38*y))
 crown(x,y,z+.31*high,R,high)
 if j%19==0:rain_tree(x,y,z,rf(4,8.7),rf(2.4,4.6))

# The broken face west of the upper falls. Align seams to the cliff instead
# of stacking freestanding boulders. All points below are in Blender metres.
def dress_bank():
 g=random.Random(30113)
 f=g.uniform
 face=Vector((.8,-.6,0))
 across=Vector((.6,.8,0))
 up=Vector((0,0,1))
 def start(t,z):return Vector((60,-45,z))+across*t-12*face
 def strike(t,z):return rock_tree.ray_cast(start(t,z),face,18.)[0]
 m=batches['CascadeRock']
 # Buried, overlapping slivers of the same mossy scans as the cascade.
 # Project their long dimension along the joint and shear the exposed edge.
 for lane,lateral in enumerate((-4.7,-3.04,-1.55,-.35,1.32,2.37)):
  z=f(3.4,7.8)
  while z>-32:
   length=f(4.8,10.3)
   mid=z-length*.5
   t=lateral+.42*sin(mid*.31)+f(-.44,.38)
   z-=length*f(.61,1.12)
   hit=strike(t,mid)
   if hit is None or hit.x<53 or -hit.y>50.3 or hit.x>63:continue
   width=f(1.6,3.65)
   depth=f(1.03,2.25)
   bury=f(.16,.38)*depth
   vertices,triangles=stone_lod(g,1,mid+t)
   R=Euler((f(-.31,.31),f(-.24,.24),f(0,tau))).to_matrix()
   pts=[R@v for v,uv in vertices]
   low=Vector([min(a) for a in zip(*pts)])
   scale=Vector([max(a) for a in zip(*pts)])-low
   base=len(m.v)
   for v,(_,uv) in zip(pts,vertices):
    a,b,c=[((v[j]-low[j])/scale[j]-.5) for j in range(3)]
    h=c*length
    edge=a*width+.117*h+.14*sin(h*1.23+lane)
    P=hit+across*edge+face*(bury+b*depth-.045*h)+up*(h+.31*edge)
    m.point((P.x,-P.y,P.z),(uv[0],1-uv[1]))
   # across cross face points down, reversing the local basis.
   for i,j,k in triangles:m.face(base+i,base+j,base+k,smooth=True)
 # Cluster small folded sprays on the exposed seams. Draw from a local
 # generator to avoid reseeding the canopy and the distant roof gardens.
 shell=BVHTree.FromPolygons(m.v,m.faces,all_triangles=True)
 for i in range(73):
  t=f(-5.3,3.55);z=f(-34,7.)
  if i%4 and sin(.61*z+1.42*t)<-.36:continue
  for j in range(g.randint(2,6)):
   seed=start(t+f(-1.,1.),z+f(-.81,.81))
   hits=[b.ray_cast(seed,face,18.) for b in (shell,rock_tree)]
   loc=min((q for q in hits if q[0] is not None),key=lambda q:q[3],default=None)
   if loc is None:continue
   root=loc[0]
   if root.x<51 or root.x>64 or -root.y>50.35:continue
   size=f(.39,1.23)*(1.24 if j==0 else 1.)
   for k in range(4):
    # Tangent fans project away from the wall and split above the root.
    q=-.94+f(-1.12,1.12)
    a=root+across*f(-.23,.23)-face*.082
    weighted_fan(f(1.,3.5),wind_phase(root),a.x,-a.y,a.z,size*f(.45,1.01),
                 size*f(.48,1.32),q,g.choice((0,1,1,2)),-size*f(.27,1.),-size*.23)
   if j==0 and g.random()<.69:
    length,width=f(2.,7.3),f(.34,.65)
    # Leave the notch above the second pool clear of long trailing stems.
    if not (55<root.x<57 and -root.y>45 and -12<root.z<-8):
     drape(root.x-.09,-root.y-.08,root.z+.1,length,width)
dress_bank()
