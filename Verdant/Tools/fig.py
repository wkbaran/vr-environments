"""A single old fig over the narrow garden on Verdant's left bank."""
fig_rng=random.Random(8991)
def limb(nodes,thick,sides=8,steps=4,ridge=.12,bend=None):
 # Catmull-Rom with a transported frame. Lobes spiral slowly around each limb.
 points=list(map(Vector,nodes))
 m=batches['Banyan'];last=None
 phase=fig_rng.uniform(0,tau)
 for i in range(len(points)-1):
  a,b,c,d=points[max(0,i-1)],points[i],points[i+1],points[min(len(points)-1,i+2)]
  for k in range(steps+1):
   if i and not k:continue
   t=k/steps
   B=2*a-5*b+4*c-d;C=3*(b-c)+d-a
   p=b+.5*t*(c-a+t*(B+t*C))
   tangent=(c-a+t*(2*B+t*3*C)).normalized()
   U=(U-tangent*U.dot(tangent)).normalized() if last else tangent.orthogonal().normalized()
   V=tangent.cross(U)
   r=thick[i]*(1-t)+thick[i+1]*t
   s=i+t
   ring=[]
   for j in range(sides):
    q=tau*j/sides
    w=r*(1+ridge*(sin(3*q+s*1.32+phase)+.49*cos(5*q-s)+.4*cos(4*s+q)))
    ring.append(m.point(p+w*(cos(q)*U+.87*sin(q)*V)))
   if bend:
    weights,seed=bend
    tag_bend(m,ring[0],weights[i]*(1-t)+weights[i+1]*t,seed)
   if last:m.connect(last,ring,True)
   else:m.face(*reversed(ring))
   last=ring
 m.face(*last)
def descending(i,low,heel,high):
 # Large roots join the lower column. Daughter roots wander between their knees.
 f=fig_rng.uniform
 a=tau*i/16
 u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0))
 levels=[low]
 for t in [.14,.28,.39,.58,.77,.91]:
  levels.append(low.lerp(heel,t)+u*f(-.65,.52)+v*(1.07*sin(t*9+a)+f(-.32,.32)))
 levels.extend([heel,heel.lerp(high,.5)+Vector((0,0,1.45))+v*f(-1.,1.),high])
 limb(levels,[.47,.37,.5,.39,.46,.56,.46,.58,.48,.59,.68],11)
 for sign in [-1,1]:
  side=[p+v*sign*(.74+.48*sin(j*1.8+a))+u*.26*cos(j*2.3+a) for j,p in enumerate(levels)]
  side[0]=low;side[-1]=high
  limb(side,[.09,.14,.11,.21,.12,.19,.13,.17,.22,.2,.14],6,3)
  if i in (4,6,8,10):
   for j in (4,7,9):
    p=side[j]
    branch_fan(*p,.64,-1.82,a+1.2,3,.16,.1)
def fig_tree():
 f=fig_rng.uniform
 base=Vector((X,Y,H))
 up=Vector((0,0,1))
 def pos(t):return base+Vector(t)
 def radial(a):return Vector((cos(a),sin(a),0))
 wind=TreeWind(base,13.25,7.27)
 limb=wind.wood
 # Braided leaders follow distinct paths through the middle of the crown.
 tracks=[
 [(-.48,-1.31,-.22),(-.55,-.44,1.47),(-.27,-.96,3.16),(.22,-.51,4.68),(.29,.49,6.17),(.12,1.84,7.8),(-.74,2.63,9.69),(-1.7,4.7,11.55)],
 [(.54,.26,-.25),(-.04,.84,1.4),(-.42,.92,2.84),(-.51,.12,4.54),(-.86,-1.54,5.91),(-.23,-2.14,7.95),(.21,-2.01,9.22),(.02,-3.82,11.78)],
 [(1.58,-.34,-.24),(.82,-.97,1.92),(.73,-.03,3.22),(.38,.64,4.9),(1.22,.71,6.21),(1.51,-.35,7.8),(2.64,-1.21,9.53),(3.66,-1.64,11.83)],
 [(-2.1,.89,-.25),(-1.4,1.35,1.7),(-1.11,1.31,2.82),(-1.31,1.66,4.23),(-1.98,2.,6.2),(-2.9,1.46,8.27),(-3.86,1.18,9.61),(-5.,1.92,11.36)]]
 trunks=[[pos(t) for t in track] for track in tracks]
 for j,tr in enumerate(trunks):
  limb(tr,[v*[1,.85,.69,.5][j] for v in (1.04,.71,.61,.64,.47,.35,.25,.11)],14,5,.16)
  for k in range(3):
   rib=[p+radial(j*1.9+k*2.09+sin(i*1.43+k)*1.28)*r for i,(p,r) in enumerate(zip(tr,[.95,.57,.5,.43,.37,.22,.16]))]
   rib[0]=base+radial(j*1.57+k*.82)*f(3.2,5.7)-up*.12
   rib[-1]=tr[6]
   limb(rib,[.36,.38,.23,.28,.15,.09,.035],7)
  # A buttress breaks into two toes at the edge of the planted ledge.
  for k in range(2):
   a=j*1.57+k*.75+.2
   w=radial(a);t=radial(a+pi/2)
   toe=base+5.84*w
   limb([tr[2],tr[1]+w*.37,base+2.66*w+t*.72+up*.76,base+4.6*w+up*.12,toe-up*.42],
        [.29,.48,.46,.24,.116],9)
 # Lateral limbs rise in elbows, then spread under a low dome.
 for j in range(20):
  a=j*2.399963
  w=radial(a);t=radial(a+pi/2)
  reach=f(5.4,7.27) if j<13 else f(1.54,4.49)
  tr=max(trunks,key=lambda p:p[6].dot(w))
  start=tr[fig_rng.choice([4,5,6])]
  end=base+w*reach+up*(13.25-.042*reach**2+f(-.39,.56))
  bend=start.lerp(end,.43)+t*f(-1.03,.94)-up*f(.22,1.18)
  elbow=bend.lerp(end,.52)+w*.16+t*f(-.48,.62)+up*.33
  limb([start,start.lerp(bend,.5)+t*.26,bend,elbow,end],[.26,.21,.17,.122,.045],8)
  for k in range(6):
   q=2.4*k
   tip=end+w*(1.02*cos(q))+t*(1.52*sin(q))+up*f(-.11,.85)
   joint=bend if k%2 else elbow
   limb([joint,joint.lerp(tip,.54)+t*f(-.52,.57)-up*.29,tip],[.106,.077,.023],5,2)
   R=f(1.09,1.94)
   for h in range(6):
    az=q+h*2.4
    wind.spray(tip,*(tip+radial(az)*R*.34-up*R*.39),R*f(.89,1.29),R*f(.89,1.31),az,fig_rng.choice([0,1,1,2]),.43*R,.18*R)
   if not k%3:
    wind.spray(tip,*tip,1.33*R,.39*R,a,1,R,.13*R)
  if j%3==1:
   # Only a few loose tips. Most of the descending roots graft into the trunk.
   mid=elbow.lerp(tr[2],.42)+t*.67-up*.8
   limb([elbow,elbow.lerp(mid,.55)-up*.72,mid,mid.lerp(tr[2],.63)+t*.47,tr[2]],[.053,.089,.069,.118,.145],6,4)
  if j<13 and j%2:
   for k in range(2):
    p=end+t*f(-.84,.84)
    wind.spray(end,*p,f(.32,.58),-f(1.31,2.97),a+1.51,3,.17,.13)
