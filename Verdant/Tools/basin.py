"""Valley floor, lower districts and layered escarpments. Metres from the apartment."""
land=random.Random(5622)
lr=land.uniform
def bluff_ring(radius,base,relief,mat,count,roughness):
 b=batches[mat];prior=None
 for j in range(7):
  ring=[]
  for i in range(count):
   a=i*tau/count
   d=radius*(1.+.052*sin(9*a+radius)+.038*cos(13*a)+.018*cos(37*a)+lr(-.008,.008)+j*.033)
   h=base+relief*(.51+.27*cos(6*a+radius)+.16*sin(17*a)+.09*sin(35*a+.6)+lr(-roughness,roughness))
   Z=-470+(h+470)*(j/6)**.58
   ring.append(b.point((d*cos(a),d*sin(a),Z)))
  if prior:b.connect(ring,prior,False)
  prior=ring
# Overlapping ridges at actual distances. Low notches between inhabited plateaux.
for args in [(681,-225,163,'Foothill',253,.065),(1210,-175,245,'Foothill',327,.075),
             (2070,-120,433,'Range',431,.046),(3510,36,601,'Divide',552,.065),
             (4970,120,883,'Divide',684,.048)]:bluff_ring(*args)
round_column('Foothill',0,0,-418,5100,16,n=96)
# The lower city is visible along steep lines of sight from the sill.
for k in range(104):
 a=lr(-1.8,2.75);d=lr(119,653)
 x,y=d*cos(a),d*sin(a)
 z=lr(-257,-118)+.074*d
 r=lr(7,24)
 # The blocks far down the cleft need silhouette and glints, not full floors.
 n=(8,12,6,10,9)[k%5]
 round_column('Core',x,y,-412,r*(1.17+.28*sin(k)**2),412+z,r,n)
 round_column('Slab',x,y,z-.68,r*(1.035+.11*cos(3*k)**2),1.33,n=n)
 round_column('Rib',x,y,z+.65,r*.91,.93,n=n)
 if k%5!=2:
  u=x+r*.34*cos(k);v=y+r*.34*sin(k)
  w=r*(.38+.16*sin(k)**2)
  h=3.74*(1+k%4)
  round_column('Core',u,v,z+1.3,w,h,w*.89,n)
  round_column('Rib',u,v,z+h+1.3,w*1.04,.84,n=n)
  if k%3:arc('Amber' if k%4 else 'Ivory',u,v,z+h-1.85,w*.97,1.52,a+2.54,a+3.81,5)
 for j in range(4):
  t=a+lr(1.97,4.26)
  dz=j*(5.4+3.1*sin(k)**2)
  length=lr(.26,1.12)
  if (j+k)%5:arc('Amber' if k%7 else 'Ivory',x,y,z-dz-4,r*1.06,1.46,t,t+length,5)
  crown(x+.74*r*cos(t),y+.74*r*sin(t),z+3.,lr(2,5),lr(3,7))
  if k%3==1:crown(x+r*.78*cos(t+pi),y+r*.78*sin(t+pi),z+4.,3.2,5.6+2*cos(k))
# Split profiles and satellite towers in three recessive bands.
for layer,(start,end,mat) in enumerate([(827,1170,'Foothill'),(1510,2195,'Range'),(2730,4150,'Divide')]):
 for i in range(49+layer*22):
  t=lr(-1.85,2.87)
  d=lr(start,end);R=d*lr(.009,.032)
  x,y=d*cos(t),d*sin(t)
  H=lr(-.043,.16)*d+42
  for k in range(land.randint(2,5)):
   T=t+2.4*k;rr=R*(.63 if k==0 else lr(.26,.52))
   X=x+R*cos(T)*.72;Y=y+R*sin(T)*.72
   h=max(-165,H-k*lr(14,53))
   round_column(mat,X,Y,-435,rr*1.31,h+435,rr,9)
   if k==0:
    round_column(mat,X,Y,h-4,rr*.59,R+.4,rr*.46,8)
    round_column(mat,X,Y,h+R-5,rr*.10,R*1.61,rr*.042,5)
   for j in range(3):
    z=h-j*R*1.82
    round_column(mat,X,Y,z-2,rr*1.24,3.,rr*1.17,9)
    if layer<2 and lr(0,1)<.43:arc('Ivory',X,Y,z-5,rr*1.058,1.97,t+2.5,t+3.3,3)
# A lower viaduct follows the cleft, practical scale cue far below eye level.
for points in [[(182,23,-97),(238,26,-97),(293,40,-97),(353,79,-97),(408,129,-97)],
               [(354,190,-73),(410,186,-73),(469,165,-73),(488,144,-73)]]:
 for i,(x,y,z) in enumerate(points):
  round_column('Rib',x,y,-407,4.,z+407,2.65,8)
  if not i:continue
  X,Y,_=points[i-1]
  tube('Slab',(X,Y,z),(x,y,z),3.3,3.3,8)
  tube('Rib',(X,Y,z+3),(x,y,z+3),1.35,1.35,6)
  for j in range(7):
   t=j/7
   round_column('Amber',X+(x-X)*t,Y+(y-Y)*t,z+4.1,.39,1.05,n=5)

# Discontinuous green canopy below the towers. Keep pools of darkness between lights.
for i in range(320):
 t=lr(-1.75,2.5);d=lr(141,584);x=d*cos(t);y=d*sin(t)
 z=-188+22*sin(t*9)+18*cos(x*.032)+lr(-18,21)
 R=lr(9,24)
 round_column('Foothill',x,y,-415,R*1.25,z+415,R,9)
 for j in range(10):
  a=j*2.4
  crown(x+R*.79*cos(a),y+R*.79*sin(a),z+3,lr(4,10),lr(6,12))
# Buildings along the bottom of the light well, staggered against the ridgeline.
for x,y,r,h in [(387,80,16,-17),(419,130,18,-31),(247,-42,18,-43),(343,109,13,-39),(522,331,22,15),(404,245,14,-24),(225,-56,13,-9)]:
 court_block(x,y,r,h,{387:3,419:0,247:2,343:1,522:2,404:4,225:0}[x])
