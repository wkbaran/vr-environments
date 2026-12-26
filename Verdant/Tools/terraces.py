"""Layered garden galleries with branching ribs, glazed bands, railings and roof orchards."""
architecture=random.Random(4913)
ar=architecture.uniform
def ribbon(mat,x,y,z,r,r2,dz,n=72):
 b=batches[mat]; row=None
 for j in range(n+1):
  t=tau*j/n
  pair=[b.point((x+v*cos(t),y+v*sin(t),z+u*dz),(j/n,u)) for u,v in enumerate((r,r2))]
  if row:b.face(row[0],pair[0],pair[1],row[1])
  row=pair
sites=[]
def deck(x,y,z,r):
 sites.append((x,y,z,r))
 for a,b,h,d in [(.29,.36,-1.08*r,.56*r),(.36,.58,-.52*r,.28*r),(.58,.87,-.24*r,.17*r),(.87,1.013,-.07*r,.07*r)]:
  ribbon('Slab',x,y,z+h,r*a,r*b,d)
 for radius,h,d,mat in [(1.014,-.10,.34,'Rib'),(.992,.24,.12,'Slab'),(.967,.36,.10,'Rib'),(.851,.40,3.26,'Core'),(1.015,3.64,.16,'Slab'),(1.026,3.80,.27,'Rib'),(1.017,4.07,.39,'Slab'),(.99,4.46,.21,'Rib')]:
  if mat=='Core':round_column(mat,x,y,z+h,r*radius,d,n=64)
  else:ribbon(mat,x,y,z+h,r*radius,r*radius,d)
 ribbon('Slab',x,y,z+.4,r*.84,r*.992,-.16)
 ribbon('Slab',x,y,z+3.64,r*.84,r*1.015,0)
 round_column('Shade',x,y,z+4.39,r*1.01,.23,n=64)
 for hh in [1.23,1.36]:ribbon('Slab',x,y,z+hh,r*.981,r*.981,.042)
 n=round(tau*r/2.42)
 for j in range(n):
  a=tau*j/n;t=tau/n
  if j%4==0:lit=ar(0,1)<.71
  if lit or ar(0,1)>.77:
   arc('Suite',x,y,z+.57,r*.856,ar(2.26,2.81),a+.008,a+t-.008,3)
  if j%6 in (0,1,2):
   arc('Beacon',x,y,z+3.52,r*.948,.046,a,a+t-.002,3)
  for rr,w,high in [(.88,.067,3.65),(.98,.03,1.39)]:
   X=x+rr*r*cos(a);Y=y+rr*r*sin(a)
   tube('Rib',(X,Y,z+.22),(X,Y,z+high),w,n=5)
  if j%4==0:
   tube('Slab',(x+r*.95*cos(a),y+r*.95*sin(a),z+.23),(x+r*.99*cos(a+.04),y+r*.99*sin(a+.04),z+3.68),.107,.17,6)
  if ar(0,1)<.42:
   crown(x+r*.944*cos(a),y+r*.944*sin(a),z+.73,.88,1.12)
  if ar(0,1)<.13:
   arc('Beacon',x,y,z-.43,r*.973,.091,a,a+t*.45,2)
 trellis=[]
 # Paired flaring roots carry each ring into the column.
 for j in range(12):
  theta=tau*j/12
  for hand in (-1,1):
   low=None;member=[]
   for frac,rr,hh,width in [(0,.26,-1.99,.037),(.26,.315,-1.24,.024),(.55,.433,-.67,.019),(.8,.664,-.32,.023),(1,.997,0,.034)]:
    t=theta+.181*hand*frac+.18*(1-frac)**2
    high=(x+r*rr*cos(t),y+r*rr*sin(t),z+hh*r)
    if low:tube('Rib',low,high,R,width*r,7)
    member.append((Vector(high),width*r))
    low=high;R=width*r
   trellis.append((t,list(reversed(member))))
 round_climbers(x,y,z,r,trellis)
 rib_vines(x,y,z,r,trellis)
 # Clusters of trees separated by patches of low understory.
 for j in range(62):
  a=j*tau/62
  X=x+r*.938*cos(a);Y=y+r*.938*sin(a)
  crown(X,Y,z+5.08,ar(1.4,2.6),ar(1.8,3.8))
  if j%6==1:
   height=ar(5.8,13.5)
   # A low secondary canopy lets the occasional mature rain tree stand clear.
   orchard(X,Y,z+4.5,height*(.53+.30*abs(sin(a*5+x))) if x*x+y*y<10000 else height)
  if sin(3*a+x)+sin(8*a+y)>.18:
   for k in range(3):
    t=a+ar(-.05,.05)
    # Short roof fringe. Preserve the canopy random stream for trees elsewhere.
    length=ar(2,15);spread=ar(.28,.70)
    spill(x+r*1.022*cos(t),y+r*1.022*sin(t),z+4.89,length,spread,fringe=True)
def orchard(x,y,z,H):
 p=Vector((x,y,z));q=p+Vector((ar(-.12,.12)*H,ar(-.14,.14)*H,H*.48))
 tube('Trunk',p,q,H*.049,H*.025,9)
 for k in range(8):
  a=k*2.4;d=ar(.11,.41)*H
  end=q+Vector((d*cos(a),d*sin(a),H*(.57-.71*d/H)))
  fork=q.lerp(end,.47)-Vector((0,0,.055*H))
  tube('Trunk',q,fork,H*.022,H*.014,6)
  tube('Trunk',fork,end,H*.014,H*.006,5)
  for j in range(4):
   b=a+j*1.57
   tip=end+Vector((H*.114*cos(b),H*.114*sin(b),H*ar(-.05,.066)))
   tube('Trunk',end,tip,H*.006,.018,4)
   crown(*tip,H*ar(.14,.24),H*ar(.18,.31))
orchard=tree_pass(orchard)
def crown_line(x,y,r,top):
 # Upper service cores, antenna cages and a stepped garden shoulder.
 for i in range(4):
  R=r*(.56-.097*i)
  round_column('Rib',x,y,top-2+i*6.2,R,6.6,R*.98,16)
  for j in range(9):
   a=tau*j/9
   if ar(0,1)>.55:arc('Suite',x,y,top+i*6.2,R*1.014,1.47,a,a+.30,3)
 for j in range(6):
  a=j*2.40
  X=x+.20*r*cos(a);Y=y+.20*r*sin(a)
  tube('Slab',(X,Y,top+15),(X,Y,top+ar(29,55)),.34,.085,5)
 for j in range(5):
  a=3.22+ar(-.98,.98);R=r*ar(.22,.44)
  X=x+.67*r*cos(a);Y=y+.67*r*sin(a)
  H=top-17-j*31+ar(-15,8)
  round_column('Core',X,Y,-230,R*1.08,H+230,R,14)
  for k in range(5):
   z=H-4*k
   ribbon('Slab',X,Y,z,R*1.12,R*1.12,.64,24)
   if k in (1,3):arc('Suite',X,Y,z+1.1,R*1.034,1.4,2.77,3.34,9)
  for k in range(19):
   t=k*tau/19
   crown(X+R*.92*cos(t),Y+R*.92*sin(t),H+1.6,ar(1.2,4.1),ar(3.2,6.1))
