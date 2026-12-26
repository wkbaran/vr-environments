"""Stepped falls. Branch UVs store strand width and physical time from the lip."""
watergen=random.Random(4512)
wr=watergen.uniform
def cloud_patch(x,y,z,width,height):
 m=batches['Spray']
 m.face(*(m.point((x+.19*i*width,y+i*width,z+j*height),((i+1)*.5,(j+1)*.5)) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]))
# A scalloped basin just above each stone shelf. The narrow end feeds the next drop.
stream=random.Random(13204)
sf=stream.uniform
def spillway(x,y,z,width):
 # One sampled profile drives the curved pool edge, wet rock and all launch points.
 # Leave a broad chute on one side, a shallow fork on the other, and a thin leak.
 g=random.Random(round(531*x+372*y+209*z))
 phase=g.uniform(-pi,pi)
 hand=g.choice((-1,1))
 divide=g.uniform(-.34,.06)
 split=g.uniform(.41,.68)
 breaks=[(-1,.125),(divide,.143),(split,.087),(1,.12)]
 def rim(q):
  a=hand*q
  shoulder=max(math.exp(-((a-c)/r)**2) for c,r in breaks)
  reach=.63+.37*sin(4.7*a+phase)+.21*cos(10*a-phase)+.091*sin(24*a+phase)+.046*cos(49*a)
  dip=.075+.14*(.5+.5*sin(6*a+phase))+.047*cos(15*a)
  return x-reach+.14*shoulder,y+width*.53*q,z+.017-dip*(1-shoulder)
 # Keep the stream seed independent from the scanned stone variants.
 def block(X,Y,Z,r,h):
  # Advance past the original nine profile radii and five rings of nine jitter pairs.
  for _ in range(99):g.random()
  boulder(X,Y,Z+.16*r,2.46*r,2.13*r,min(h,2.99*r),.46)
 for c,r in breaks:
  X,Y,Z=rim(c*hand)
  size=width*.53*r
  block(X+.24*size,Y,Z+size*g.uniform(.48,1.12),size*1.15,g.uniform(2.,4.))
  for j in range(5):
   block(X+g.uniform(-.58,1.9)*size,Y+g.uniform(-.98,.98)*size,Z+g.uniform(-.47,.39)*size,size*g.uniform(.32,.86),g.uniform(1.3,3.5))
 # Broken rock below each divide stays visible between the jets.
 for c,r in breaks:
  X,Y,Z=rim(c*hand)
  for depth in (.41,1.1,1.84):
   size=r*width*g.uniform(.49,.78)
   block(X+g.uniform(-.16,.21),Y+g.uniform(-.28,.28)*size,Z-depth,size,g.uniform(1.5,3.3))
 # Limb widths follow the remaining gaps between stones. Keep the UV strand IDs
 # below the shader's threshold for thin architectural runoff.
 jets=[]
 for (left,lr),(right,rr),count,flow in zip(breaks,breaks[1:],(6,4,2),(1.,.81,.52)):
  lo=left+.72*lr
  hi=right-.72*rr
  lengths=[g.uniform(.38,1.7) for _ in range(count)]
  for weight in lengths:
   span=(hi-left-.72*lr)*weight/sum(lengths)
   jets.append((hand*(lo+.5*span),span,flow))
   lo+=span
 return rim,jets
def plunge(x,y,z,width,level):
 rim,jets=spillway(x,y,z,width)
 b=batches['Pool'];bank=batches['Chasm']
 old=None;prev=None
 for j in range(32):
  t=j/31;X=x+9.5*t
  R=width*(.53+.315*sin(pi*t)**.79)*(.72+.28*cos(max(0,t-.67)*4.))
  row=[];bed=[]
  for k in range(49):
   q=(k-24)/24
   Y=y+q*R*(1.+.054*sin(X*3.4+q)*t+.089*t*sin(8*q+X))
   height=z+.017+.028*sin(pi*t)*sin(k*.73+j*2.1)+.04*t
   edge,_,lip=rim(q)
   U=X+(edge-x)*(1-t)**3
   height+=(lip-z-.017)*max(0.,1-5*t)**2
   row.append(b.point((U,Y,height),(q,t+2*level)))
   bed.append(bank.point((U+.044,Y,height-.096)))
   if j==0:
    foot=bank.point((U+.18+.12*sin(q*18),Y,height-.44-.08*sin(27*q)))
    toe=bank.point((U+1.59,Y,height-2.34-.43*cos(q*11)))
    if k:
     bank.face(bed[-2],bed[-1],foot,last_foot)
     bank.face(last_foot,foot,toe,last_toe)
    last_foot,last_toe=foot,toe
  if old:
   for k in range(48):
    b.face(old[k],row[k],row[k+1],old[k+1],smooth=True)
    bank.face(prev[k],bed[k],bed[k+1],prev[k+1])
  old=row;prev=bed
  if j%2==0:
   for side in [-1,1]:
    h=sf(.1,.69)
    Y=y+side*(R+sf(.15,.41))
    r=sf(.33,.69)
    boulder(X,Y,z+h,1.13+r,2.13*r,1.26+h,.37)
    if j%4==0:crown(X,y+side*(R+.38),z+h,.72,.61)
 return rim,jets
def sheet(x,y,z,width,drop,speed,kind,az=pi,profile=None):
 # The UV vertical coordinate is elapsed ballistic flight time. Splits share a parent jet.
 b=batches['Water']
 duration=(drop/4.905)**.5
 n=12 if kind==0 else 3
 for i in range(n):
  mid=((i+sf(.23,.77))/n-.5)*width
  size=width/n*sf(.23,.72)
  velocity=speed*sf(.79,1.12)
  if profile:
   rim,jets=profile
   center,span,strength=jets[i]
   mid=center*width*.53
   size=span*width*.53
   velocity*=strength
  for j in range(4 if not kind else 2):
   drift=sf(-.24,.24)+.038*mid
   axis=mid+size*sf(-.6,.6)
   w=size*(1.12 if not j else sf(.11,.51))
   v=velocity*sf(.92,1.08)
   if profile:
    axis=mid+.42*(axis-mid)
    w*=.83 if not j else .72
    drift+=.17*sin(i*2.47)*strength
   previous=None
   for k in range(29):
    u=k/28;t=duration*u
    forward=v*t+.08*u*sin(5*t+i)
    cross=axis+drift*t+.12*u*sin(4.3*t+i*2)
    wide=w*(1-.16*sin(3.14*u)+u*u*.92+.093*sin(t*8.1+axis))
    row=[]
    for side in (-1,0,1):
     d=forward+wide*.25*(1-side*side)
     a=cross+side*wide
     seed=i*4+j+kind*56
     if profile:
      # Start on the actual sloping edge, then stretch each ribbon with gravity.
      q=(axis+side*w)/(width*.53)
      U,V,H=rim(q)
      curl=1-math.exp(-t*5.1)
      P=(U-forward+.025*(1-curl)-wide*.17*(1-side*side)*curl,
         V+(a-axis-side*w)*curl,H-.53*t-4.905*t*t)
     else:
      P=(x+d*cos(az)+a*sin(az),y+d*sin(az)-a*cos(az),z-4.905*t*t)
     row.append(b.point(P,(seed*2+.5+side*.49,t)))
    if previous:
     for l in (0,1):b.face(previous[l],previous[l+1],row[l+1],row[l],smooth=True)
    previous=row
def cascade(x,y,z,width,drop,speed,level):
 profile=plunge(x,y,z,width,level)
 sheet(x,y,z,width,drop,speed,0,profile=profile)
 # Keep the existing seeded layout, including the landing points and rock silhouettes.
 for i in range(24):
  for j in range(4):wr(0,1)
 return x-speed*(drop/4.905)**.5,z-drop
for x,y,z,w in [(49,-43,2,5.2),(69,54,8.4,7.9),(17,41,-34,4.8)]:
 # A wooded intake and a natural sill project forward from a jointed cliff face.
 for j in range(13):
  a=tau*j/13
  X=x+4.3*cos(a);Y=y+6.7*sin(a)
  h=z+wr(-.7,3.4) if j not in (5,6,7,8) else z-.67
  foot=wr(2,4);r=wr(1.45,2.48)
  round_column('Chasm',X,Y,-310,foot,308+h,r*.78,10)
  boulder(X,Y,h+.29,r*2.44,2.18*r,4.61,.36)
  crown(X,Y,h+.8,2.7,3.1)
  if j%3==0:orchard(X,Y,h,wr(4,10))
 for j,drop in enumerate([wr(15,23),wr(30,45),91]):
  xx=x-6.8
  round_column('Chasm',x,y,z-21,4.6,20.92,7.1,24)
  for k in [-1,1]:
   X=xx+wr(.51,1.6);Y=y+k*(w*.53+1.4)
   round_column('Chasm',X,Y,z-9,.82,7.71,1.19,8)
   boulder(X,Y,z+1.23,3.88,3.3,3.85,.52)
   boulder(X-1.15,Y+k*.42,z+.31,2.2,2.7,3.69,.44)
   crown(X,Y,z+1,1.86,2.7)
   spill(X-1.67,Y,z+1,wr(2,9),.83)
  # Split wet buttresses give the lip and plunge pool a broken edge.
  outcrop=random.Random(int(254*x+97*y+13*z))
  alt=outcrop.uniform
  for side in (-1,1):
   for k in range(12):
    Y=y+side*(w*.51+alt(.28,3.84))
    X=xx+alt(-1.25,3.9)
    H=z+alt(-drop*.61,1.3)
    R=alt(.47,1.59)
    round_column('Chasm',X,Y,z-drop-5,R*.91,H-z+drop+5-R,R*.79,7)
    boulder(X,Y,H+.17,R*2.37,R*2.16,R*2.63,.59)
    if k%2==0:boulder(X-R*.43,Y,H-R*1.24,R*1.92,R*1.93,R*3.46,.53)
    crown(X,Y,H+.3,R*1.45,alt(.83,2.66))
    if k%2:spill(X-R,Y,H+.51,alt(2,10),alt(.42,1.12))
  hit,z=cascade(xx,y,z+.12,w,drop,wr(1.8,2.85),j)
  x=hit+2.74
  round_column('Chasm',x,y,-310,3.5,310+z,6.81,16)
  for k in range(5):
   cloud_patch(hit-wr(0,3),y+wr(-w/2,w/2),z+wr(0,1.9),wr(3.7,8),wr(2.3,6.1))
  for side in [-1,1]:
   for k in range(3):
    cloud_patch(hit-1.9-k*.62,y+side*w*(.25+.20*k),z+.82+.35*k,2.91+.29*k,2.22+.41*k)
  w*=.81


 # The lowest plunge pool has no further projecting spillway.
 plunge(x-6.8,y,z+.12,w,3)
# Fine overflows start directly under the green roof drip edge. They disperse in the air.
for x,y,z,r in sites:
 if math.hypot(x,y)>99:continue
 for offset in [-.89,-.26,.64]:
  a=math.atan2(-y,-x)+offset+sf(-.16,.16)
  sheet(x+r*1.026*cos(a),y+r*1.026*sin(a),z+3.86,sf(.37,1.46),sf(8,21),sf(.27,.63),1,a)
