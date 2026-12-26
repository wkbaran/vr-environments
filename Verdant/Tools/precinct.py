"""Asymmetric cliff residences. Local X faces away from the apartment.
Only external rings are shared. Floor heights, deep reveals and paired fins are real."""
def residence(x,y,scale,height,kind):
 g=random.Random(405+x)
 f=g.uniform
 theta=math.atan2(y,x)
 def at(a,b,z):
  # Building sections share the same changes of width and rake. The upper
  # service floors sit plumb, then the lower apartments spread into the cliff.
  depth=max(0.,min(1.,(height-z-12)/197))
  q=depth*depth*(3-2*depth)
  b=b*(.86+.33*q)+(q-1)*(6,-5,3)[kind]+(1,-1,1)[kind]*2.7*sin(pi*depth)
  a=a*(.94+.17*q)
  return (x+scale*(a*cos(theta)-b*sin(theta)),y+scale*(a*sin(theta)+b*cos(theta)),z)
 def band(mat,a,b,z,w,d,h,taper=1.0,fillet=.19,glass=False):
  m=batches[mat]
  pts=rect(w,d,min(w,d)*fillet,4)
  levels=[z]+[k for k in range(int(height)-212,int(height),32) if z+.1<k<z+h-.1]+[z+h] if h>17 else [z,z+h]
  for Z in levels:
   t=taper+(1-taper)*(Z-z)/h
   row=[];s=0
   for i,(A,B0) in enumerate(pts+[pts[0]]):
    if i:s+=math.hypot(A-pts[i-1][0],B0-pts[i-1][1])*scale/3.45
    row.append(m.point(at(a+A*t,b+B0*t,Z),(s+abs(b)*.37,Z/3.74)))
   if Z>z:
    for i in range(len(pts)):m.face(prev[i],prev[i+1],row[i+1],row[i],smooth=True)
   elif not glass:m.face(*reversed(row[:-1]))
   prev=row
  if not glass:m.face(*row[:-1])
 # Dedicated UV ranges for the different light fittings in one opaque batch.
 def lamp(a,b,z,r,h,channel=0):
  m=batches['CrownLight']
  for v,k in [(0,.76),(.18,1),(.84,1),(1,.78)]:
   ring=[m.point(at(a+r*k*cos(tau*i/10),b+r*k*sin(tau*i/10),z+h*v),(channel+.5,v)) for i in range(10)]
   if v:m.connect(prev,ring)
   else:m.face(*reversed(ring))
   prev=ring
  m.face(*prev)
 def mast(a,b,roof,h,light):
  def q(z):return at(a,b,roof+z)
  for lo,hi,r,s in ((-.04,.16,1.15,.81),(.16,.55,.54,.33),(.55,.87,.30,.22),(.87,1,.18,.15)):
   tube('Slab',q(lo*h),q(hi*h),r,s,10)
   tube('Rib',q(hi*h-.33),q(hi*h+.08),r*1.3,n=10)
  for side,t in ((-1,.39),(1,.59)):
   z=roof+t*h
   tube('Slab',at(a,b,z),at(a,b+side*1.05,z),.12,n=6)
   tube('Rib',at(a,b+side*1.05,z-.68),at(a,b+side*1.05,z+1.45),.21,n=8)
  if light:
   tube('Rib',q(h-.46),q(h),.32,.57,10)
   lamp(a,b,roof+h,.55,.87)
   tube('Rib',q(h+.87),q(h+1.01),.42,.21,10)
 def pier(start,end,width,lit=False):
  # A curved branching haunch, broad at its landing, cinched in the throat.
  x0,y0,z0=start
  x1,y1,z1=end
  steps=11;walls=[]
  for i in range(steps+1):
   t=i/steps
   rise=t*t*(.32+.68*t)
   r=width*(1.06-.34*sin(pi*t)+.62*t**6)
   row=[]
   for j in range(12):
    a=tau*j/12
    row.append(at(x0+(x1-x0)*rise+r*cos(a),y0+(y1-y0)*rise+.72*r*sin(a),z0+(z1-z0)*t))
   walls.append(row)
   if i:
    for j in range(12):
     front=lit and 4<=j<8
     m=batches['CrownLight' if front else 'Rib']
     def vertex(line,k,v):return m.point(line[k%12],(2+(k-4)/4 if front else k/12,v*(z1-z0)/19))
     m.face(vertex(prev,j,(i-1)/steps),vertex(prev,j+1,(i-1)/steps),
            vertex(row,j+1,t),vertex(row,j,t),smooth=True)
   else:batches['Rib'].face(*(batches['Rib'].point(p) for p in reversed(row)))
   prev=row
  pier_climbers(walls,width)
  m=batches["Rib"]
  m.face(*(m.point(p) for p in row))
  if lit:
   a=x0-1.06*width
   tube('Rib',at(a+.42,y0,z0),at(a-.65,y0,z0),.46,.39,8)
   lamp(a-.48,y0,z0+.25,.58,.5,4)
 def flute(a,b,rx,ry,base,top,lean):
  # Tapered banks of service ducts with a rounded, lobed cross section.
  m=batches['Rib']
  for i in range(10):
   t=i/9
   z=base+(top-base)*t
   ring=[]
   for j in range(24):
    q=tau*j/24
    k=(1+.114*cos(6*q+.5))*(1.31-.39*t-.19*t**8)
    ring.append(m.point(at(a+rx*k*cos(q),b+lean*(1-t)**2+ry*k*sin(q),z)))
   if i:m.connect(prev,ring)
   else:m.face(*reversed(ring))
   prev=ring
  m.face(*ring)
 def belvedere(a,b,z,w,d):
  parapet(at,a,b,z,w,d,.38)
  # Shaded panoramic room, deep soffit, divided glass, planted parapet.
  band('Rib',a,b,z-6.5,w-2,d-2,2.1,.72,.38)
  band('Slab',a,b,z-4.4,w,d,.62,.96,.38)
  band('Atrium',a,b,z-3.78,w-2,d-2,3.44,1,.38,True)
  band('Slab',a,b,z-.34,w+.65,d+.65,.5,1,.38)
  band('Rib',a,b,z+.16,w,d,.87,1,.38)
  pts=rect(w-1.45,d-1.45,min(w-2,d-2)*.38,7)
  for j,(u,v) in enumerate(pts):
   tube('Rib',at(a+u,b+v,z-3.88),at(a+u,b+v,z-.31),.18,n=6)
   if u<0 and j%5 in (1,2):
    U,V=pts[(j+1)%len(pts)]
    tube('Amber',at(a+u,b+v,z-.77),at(a+U,b+V,z-.77),.15,n=6)
   if j%3:
    crown(*at(a+u,b+v,z+1.34),1.93,2.4+sin(j))
    if j%4==1:spill(*at(a+u,b+v,z+.91),4+2*cos(j),.68)
  # A narrow lit ceiling reveal under each overhang and a few occupied bays.
  # Subdivide the long straight spans before positioning windows and mullions.
  m=batches['CrownLight']
  grove=random.Random(round(z*41+b*29))
  for i,(u,v) in enumerate(pts):
   U,V=pts[(i+1)%len(pts)]
   count=max(1,round(math.hypot(U-u,V-v)/2.65))
   def edge(t,dz,inset=1):
    return at(a+inset*(u+t*(U-u)),b+inset*(v+t*(V-v)),z+dz)
   for k in range(count):
    if k:tube('Rib',edge(k/count,-3.85),edge(k/count,-.32),.13,n=6)
    if grove.random()<.31 and (u<0 or abs(v)>d*.35):
     l,r=(k+.09)/count,(k+.89)/count
     m.face(*(m.point(edge(t,h,.992),(6+ix,iy)) for t,h,ix,iy in [
      (l,-3.33,0,0),(r,-3.33,1,0),(r,-1.04,1,1),(l,-1.04,0,1)]))
   if i%6 in (1,2,3) and u<0:
    m.face(*(m.point(edge(t,h,1.01),(8.5,iy)) for t,h,iy in [
     (0,-.67,0),(1,-.67,0),(1,-.44,1),(0,-.44,1)]))
   if i in (9,15,22):
    lamp(a+u,b+v,z-4.93,.51,.58,4)
    tube('Rib',at(a+u,b+v,z-4.4),at(a+u,b+v,z-3.95),.64,n=8)
  for u,v in ((-.43,-.18),(-.38,.14),(-.21,-.05),(-.11,.055)):
   garden_points.append(('pavilion',at(a+w*u,b+d*v,z+1.03),'normal' if u<-.25 else 'low'))
  # Set back a shaded skylight and plant in clusters around the walking route.
  band('Rib',a+.13*w,b,z+.86,.39*w,.46*d,.82,.94,.32)
  band('Atrium',a+.13*w,b,z+1.68,.37*w,.44*d,1.9,1,.34,True)
  band('Slab',a+.13*w,b,z+3.58,.41*w,.49*d,.38,.95,.32)
  for k in range(40):
   t=tau*k/40
   dx,dy=grove.uniform(.26,.43)*cos(t),grove.uniform(.30,.43)*sin(t)
   if dx<0 and abs(dy)<.066:continue
   crown(*at(a+dx*w,b+dy*d,z+1.93),grove.uniform(1.5,3.37),grove.uniform(2.5,5.5))
   if k%4==1:
    spill(*at(a+.48*w*cos(t),b+.48*d*sin(t),z+.84),grove.uniform(2.2,6.),.78)
  for j in range(3):
   orchard(*at(a+(-.14-j*.067)*w,b+(.31-j*.29)*d,z+.88),6+2*sin(j+b))
 def garden(a,b,z,w,d,trees=True):
  parapet(at,a,b,z,w,d,.33)
  band('Rib',a,b,z-3.36,w,d,3.04,.71,.33)
  band('Slab',a,b,z-.32,w+.24,d+.24,.55,1.,.33)
  band('Rib',a,b,z+.23,w-.51,d-.51,.71,1.,.33)
  for i,t in enumerate((-.43,-.24,.04,.32)):
   garden_points.append(('path',at(a+w*t,b-.13*t*w+(-1)**i*1.05,z+.94),'high' if i==0 else 'normal'))
  for t in (-.28,.23):
   garden_points.append(('path',at(a-.425*w,b+t*d,z+.94),'normal'))
  # Interrupted paths and planted courts. Stop tall growth at the facade.
  grove=random.Random(round(500*z+a*36+b))
  for j in range(round(w*d/33)):
   xx=grove.uniform(-.43,.43)*w
   yy=grove.uniform(-.41,.41)*d
   if abs(yy+.13*xx)<1.4:continue
   pt=at(a+xx,b+yy,z+1.7)
   crown(*pt,grove.uniform(2.4,4.7),grove.uniform(3.8,7.9))
   if j%11==2:
    X,Y,Z=pt
    tube('Trunk',(X,Y,Z-1),(X,Y,Z+5),.31,.16,5)
    for k in range(4):crown(X+2*cos(1.57*k),Y+2*sin(1.57*k),Z+6,3.38,3.85)
  # Glazed gallery below the leading edge, divided by vertical mullions.
  for j in range(9):
   if grove.random()<.36:continue
   u=-.28+j*.067
   X,Y,Z=at(a-w*.47,b+u*d,z-1.53)
   tube('Amber',(X,Y,Z),at(a-w*.47,b+(u+.055)*d,z-1.53),.33,.33,5)
  for k,(xx,yy) in enumerate(rect(w*.97,d*.97,min(w,d)*.29,6)):
   pt=at(a+xx,b+yy,z+.88)
   crown(*pt,f(1.25,2.55),f(1.4,3.76))
   if k%3==0:spill(*pt,f(1.9,10),f(.38,.97))
   if trees and k%8==2:orchard(*pt,f(4.,8.5))
 def shaft(a,b,w,d,top,base,fillet=.16):
  band('Atrium',a,b,base,w,d,top-base,1.0,fillet,True)
  band('Rib',a,b,top-.22,w+.86,d+.86,1.17,1.,fillet)
  # Fins terminate in the floor band. A corner bay occasionally runs
  # to the next setback, never from the roof to the floor of the gorge.
  for j in range(8):f(.17,3.4) # preserve balcony and garden layout
  upper=top
  index=round(a+2*b)
  level=top-3.74*g.randint(4,9)
  while level>base+6:
   band('Rib',a,b,level-1.13,w+1.27,d+1.3,1.13,1.,fillet)
   if g.random()<.47:band('Slab',a,b,level+.34,w+.65,d+.65,.38,1.,fillet)
   if upper>-178 and upper-level<34:
    side=1 if index%2 else -1
    if index%3:
     band('Rib',a-.493*w,b+side*.19*d,level-.18,.79,1.16,upper-level-.54,.85,.26)
    if index%4==0:
     band('Slab',a-.08*w,b+side*.491*d,level-.22,.19*w,.72,upper-level-.46,.88,.29)
   upper=level
   index+=1
   level-=3.74*g.randint(4,12)
 # Backbones have an almost sheer flank which reads through the garden shelves.
 if kind==0:
  wings=[(0,-7,32,32,0),(-10,-15,22,12,4),(5,9,31,19,8),(-6,24,32,24,20),
    (-2,-26,32,16,38),(-7,-36,26,14,44),(-23,4,25,20,30),(4,38,38,16,48),
    (-20,29,23,21,52),(-16,-37,51,29,61),(0,46,46,29,62)]
 elif kind==1:
  wings=[(0,0,29,29,0),(-6,12,17,13,6),(6,-13,27,13,13),(-8,-14,20,15,28),
         (-10,23,23,19,39),(4,-26,29,17,56)]
 else:
  wings=[(0,8,30,25,0),(4,-6,27,15,3),(-14,4,14,17,12),(-5,-19,24,21,16),
         (3,24,22,16,31),(-20,-13,16,32,37),(-10,34,34,16,49)]
 for i,(a,b,w,d,step) in enumerate(wings):
  top=height-3.74*step
  shaft(a,b,w,d,top,-345,.24 if i%2 else .33)
  if i==0:
   # Offset machinery, ventilation slots and two different mast heights.
   sign=1 if kind==1 else -1
   for j,(dx,dy,W,D,H) in enumerate([(1,0,24,21,4.3),(-2,sign*3,15,12,8.4),(3,-sign*4,9,6,6.3)]):
    band('Rib',a+dx,b+dy,height+.5,W,D,H,1.15,.31)
    band('Slab',a+dx,b+dy,height+H+.52,W+.6,D+.6,.41,1,.31)
    for k in range(3):
     band('Rib',a+dx-W*.48,b+dy,height+H-1.65+k*.68,1.54,D*.67,.28)
   mast(-2,b+sign*4,height+9.12,(28,36,23)[kind],True)
   mast(3,b-sign*4,height+7,(19,15,21)[kind],kind==0)
   # A recessed observation floor under the crown and narrow service catwalks.
   for level,ext in [(height-2,1.66),(height-5.8,1.1)]:
    band('Rib',a,b,level,w+ext,d+ext,.57,.96,.33)
    band('Slab',a,b,level+.56,w+ext+.26,d+ext+.26,.2,1,.33)
   for j in (-1,1):
    for k in range(3):
     A,B0=a-w*.49,b+j*(d*.28-1.19*k)
     band('Slab',A,B0,height-14-k*2,.49,.53,16.5+k*2,.95,.32)
   for j in range(6):
    # Maintain the local random sequence used for the original balconies.
    A,B0,H,R=f(-6,6),f(-6,6),f(8,37),f(.32,.81)
    tube('Slab',at(A,b+B0,height+3),at(A,b+B0,height+5+.39*H),R*.72,.12,7)
   for j in (-1,1):
    flute(-w*.47,b+j*d*.30,2.45,2.19,height-23,height+3.76+j*2,j*2)
   pier((-w*.51,b-2,height-28),(-w*.49,b-2,height+.6),1.98,True)
  elif i>=3:
   garden(a,b,top+1.,w+5,d+5,i%2==1)
   # A particular run of apartment floors opens onto planted ledges.
   side=1 if b>0 else -1
   for j in range(1,5 if i==3 else 3):
    zz=top-3.74*(j*2+1)
    Y=b+side*(d*.41+1.7*sin(j*.98))
    band('Rib',a-2,Y,zz-1.14,w+5,d*.68,1.1,.85,.32)
    for k in range(5):
     X0=a+f(-.38,.38)*w
     pt=at(X0,Y+side*.29*d,zz+.42)
     crown(*pt,1.56,1.82)
     if k==1:spill(*pt,4.2,.77)
    if j==1:
     for t in [-.31,.29]:
      tube('Rib',at(a+t*w,b+side*.39*d,zz-13),at(a+t*w,Y+side*.25*d,zz-.74),1.5,.88,6)
 if not kind:
  # A single sloping buttress feeds the offset lower neighbourhood.
  # A cantilevered gallery passes in front of the main shaft.
  garden(-11,18,height-74,39,47)
  for j in range(3):
   z=height-88-j*13.09
   band('Slab',-8,25,z,36,31,1.15,.88,.33)
   for i in range(6):
    crown(*at(-24,19+2.6*i,z+1.7),1.88,2.83)
   for t in (17,31):
    tube('Rib',at(-21,t,z-9),at(-25,t,z),.57,1.02,6)
  for a,b,z,w,d in [(-16,4,-119,58,108),(0,0,-165,87,142),(-31,18,-198,51,120)]:
   shaft(a,b,w,d,z,-391,.18)
   garden(a,b,z+1,w+6,d+8,False)
 # New gardens consume only their own random sequences. Keep the original
 # forest and the neighbouring towers identical on every rebuild.
 state=(plants.getstate(),architecture.getstate())
 plants.seed(6200+x);architecture.seed(7250+x)
 try:
  H=height
  for j,(a,b,w,d,step) in enumerate(wings[1:6]):
   roof=H-3.74*step
   side=1 if b>0 else -1
   flute(a-.46*w,b+side*d*.21,1.82+.31*(j%3),2.21,roof-14-j*1.56,roof+1.37,-side*1.3)
   if j in (0,2,4):
    for n in (-1,1):
     v=b+d*.15*n
     pier((a-.49*w,v,roof-14-n*2),(a-.52*w,v+n*2.4,roof+.36),1.74,n==1 and j==2)
  # A split shoulder. The wide high garden faces the chasm, the smaller
  # inhabited landing opens on the other side at a different elevation.
  if not kind:
   decks=[(-12,43,H-69,36,39,-14,33),(-15,-43,H-133,33,32,-12,-30),
          (-30,12,H-108,24,36,-29,9),(-8,57,H-199,41,38,-9,42)]
  elif kind==1:
   decks=[(-10,-26,H-87,28,26,-5,-16),(-16,29,H-140,23,26,-14,26)]
  else:
   decks=[(-8,33,H-110,28,32,-4,29),(-14,-24,H-59,24,24,-11,-17)]
  for j,(a,b,z,w,d,X,Y) in enumerate(decks):
   side=1 if b>Y else -1
   belvedere(a,b,z,w,d)
   # Flared knees grow out of the adjoining occupied wing and split
   # under the floor. Their upper ends are buried in the solid soffit.
   for v in (-1,0,1):
    pier((X+v*1.29,Y-side*abs(v),z-18.6-2*cos(j+v)),
         (a+v*.23*w,b+side*(.23-.042*abs(v))*d,z-5.05),
         1.83 if v==0 else 1.23,v==0 and j<2)
   # Two short marker lights at the garden overlook.
   for v in (-.23,.22):
    a0=a-w*.44
    b0=b+v*d
    tube('Rib',at(a0,b0,z),at(a0,b0,z+1.38),.31,n=8)
    lamp(a0,b0,z+1.38,.32,.36,4)
  if kind==0:
   # Four stepped winter gardens. The inhabited volume behind the
   # terraces grows from the podium into the western shoulder.
   for j in range(4):
    z=H-156-j*19
    Y=-30.4-j*.48
    front=-28.7-j*1.64
    base=z-19 if j<3 else H-229
    band('Atrium',(front-10)*.5,Y,base,-10-front,14.6+j*.52,z-base,1.,.32,True)
    band('Rib',(front-10)*.5,Y,z-.87,-9-front,15.6+j*.52,1.24,1.,.32)
    band('Slab',(front-10)*.5,Y,z+.37,-9-front,15.6+j*.52,.22,1.,.32)
    band('Rib',-31.6,Y,z,14+j*1.6,13+j*.48,.88,.88,.31)
    band('Slab',-31.6,Y,z+.88,14.4+j*1.6,13.4+j*.48,.22,1,.31)
    for v in (-1,1):
     pier((front+2.08,Y+v*1.86,z-10.8),(front-6.2,Y+v*4.5,z+.37),1.28)
    # A fine lip at the edge keeps each garden readable from below.
    band('Rib',-37.42-j*.8,Y,z+1.08,1.67,9.34+j*.6,.48,1.,.39)
    for k in range(6):
     crown(*at(-37-j*.78,Y-4.65+k*1.86,z+1.48),1.19,1.86)
   belvedere(-18,38,H-81,26,34)
   belvedere(-23,-39,H-151,31,28)
 finally:
  plants.setstate(state[0]);architecture.setstate(state[1])
