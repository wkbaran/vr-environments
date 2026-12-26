"""Lived-in gallery fronts. All lengths in metres. Run after valley.py so the
additional planting cannot change any of the shared landscape random streams."""
def panel(key,pt,w,d,h,a=0):
 # Outward radial normal is local X. Origin at base centre.
 m=batches[key]
 row=None
 for z in (0,h):
  top=[m.point((pt[0]+u*d*cos(a)-v*w*sin(a),pt[1]+u*d*sin(a)+v*w*cos(a),pt[2]+z))
       for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
  if row:
   m.connect(row,top,False)
   m.face(*top)
  else:m.face(*top[::-1])
  row=top

def inhabit(x,y,z,r):
 g=random.Random(x*713+317*y+z)
 f=g.uniform
 n=round(tau*r/2.42)
 for j in range(n):
  a=(j+.5)*tau/n
  # Detail the inhabited arc facing the windows.
  if (x*cos(a)+y*sin(a)+r)>3.:continue
  def pt(v,d,h):
   return (x+(r*.856+d)*cos(a)-v*sin(a),y+(r*.856+d)*sin(a)+v*cos(a),z+h)
  def fit(v,d,h,w,t,H,material='Loggia'):
   panel(material,pt(v,d,h),w,t,H,a)
  # Sliding screen, threshold, occasional timber privacy fins.
  fit(0,.061,.43,2.03,.14,.16)
  if g.random()<.43:
   side=g.choice((-1,1))
   for k in range(g.randint(2,5)):
    fit(side*(.932-k*.16),.126,.54,.092,.159,2.93)
  if j%5==0:fit(-.96,.45,.42,.12,.79,3.12)
  # Small pools of light, simple seating silhouettes, raised pots.
  if g.random()<.28:
   dz=f(2.34,2.88)
   v=f(-.63,.63)
   tube('Loggia',pt(v,.49,dz),pt(v,.49,3.66),.023,n=4)
   tube('Lantern',pt(v,.49,dz-.19),pt(v,.49,dz),.18,.12,8)
   fit(v,.62,.43,1.32,.48,.14)
   fit(v,.48,.57,1.32,.15,.33)
   for side in (-1,1):fit(v+side*.56,.60,.31,.11,.39,.13)
  if g.random()<.39:
   v=f(-.66,.66)
   tube('Loggia',pt(v,.75,.35),pt(v,.75,.94),.20,.31,7)
   crown(*pt(v,.75,1.17),.44,f(.71,1.51))
  if j%4==1:
   # Narrow amber light concealed below the lip, interrupted at the risers.
   arc('Lantern',x,y,z+.002,r*1.015,.065,a-.71*tau/n,a+.71*tau/n,4)
  if sin(5*a+y)+.63*sin(2*a+x)<.31:continue
  # The roof planting follows the mullions into the railing.
  for k in range(g.randint(2,4)):
   t=a+f(-.041,.041)
   X=x+r*1.029*cos(t);Y=y+r*1.029*sin(t)
   L=f(1.8,7.3) if k else f(6.,13.7)
   crown(X,Y,z+4.35,.74,1.34)
   drift=f(-.47,.47)
   if not k or (k==1 and j%3==1):rail_climber(x,y,z,r,t,n,L,drift)
   for l in range(6):
    width=f(.24,.58);q=t+1.57+f(-.52,.52)
    if not l:branch_fan(X,Y,z+4.52,width,-min(1.71,L*.35),q,3,.13,.06)
 # Moss and lianas run down select joints along the load-bearing arches.
 for j in range(12):
  a=j*tau/12
  if x*cos(a)+y*sin(a)>-r or g.random()<.43:continue
  sign=g.choice((-1,1))
  for k in range(13):
   s=k/12
   t=a+sign*.181*(1.-s*.45)+.18*(s*.45)**2
   # Interpolate the same breakpoints as the angled underside ribs.
   dz=-.67*s
   rr=(.997-.333*min(1.,s*.67/.32)-.231*max(0.,(s*.67-.32)/.35))
   P=(x+r*(rr+.029)*cos(t),y+r*(rr+.029)*sin(t),z+r*dz)
   crown(*P,f(.39,.81),f(.45,1.19))
   if k in (3,9):spill(*P,f(1.8,5.1),.32)

for site in sites:inhabit(*site)

def promenade(x,y,scale,height):
 # Projecting garden rooms and lift shaft against the exposed left shoulder.
 g=random.Random(171)
 a=math.atan2(y,x)
 def at(u,v,z):
  return (x+scale*(u*cos(a)-v*sin(a)),y+scale*(u*sin(a)+v*cos(a)),z)
 def fit(u,v,z,w,d,h,mat='Loggia'):
  panel(mat,at(u,v,z),w*scale,d*scale,h,a)
 for side,front,levels in [(3.,-35.5,(6,14,24,32)),(-11.7,-21.,(17,30)),(28.,-31.5,(8,16,25))]:
  for floor in levels:
   z=height-3.74*(floor+30 if side==3. else floor+4 if side<0 else floor+52)
   # A group of three inhabited bays, backed by the facade and braced below.
   # Shorten bays beside the lift. The innermost planter ends before its guides.
   ratio=.51 if side<0 else 1.
   fit(front-.81,side,z-1.1,14.9*ratio,4.82,1.1)
   fit(front-.76,side,z+3.32,14.5*ratio,4.57,.45)
   fit(front-3.09,side,z,14.4*ratio,.31,.83)
   for shift in (-6.9,-2.3,2.3,6.9):
    fit(front-2.56,side+shift*ratio,z,.34,.4,3.43)
    tube('Loggia',at(front+.25,side+shift*ratio,z-4.42),at(front-2.46,side+shift*ratio,z-.84),.44,.27,5)
   for k in (-1,0,1):
    v=side+4.6*k*ratio
    if g.random()<.53:fit(front-.61,v,z+.65,3.96*ratio,.23,2.38,'Lantern')
    if g.random()<.6:
     crown(*at(front-3.24,v,z+1.47),2.25*ratio,2.28)
     spill(*at(front-3.51,v,z+1.31),g.uniform(3.,10.),.86*ratio)
 # A car on two guides, both anchored to the same shaft, clear of the ledges.
 # Centre of travel falls between floors 8 and 48 below the second crown.
 rail=-18.7
 fit(-22.12,rail,-78,4.69,3.51,170)
 for s in (-1,1):
  fit(-24.11,rail+s*1.86,-78,.45,.57,170)
 # The stationary guides terminate at a service plinth below the pit.
 # The rear landing beams embed in the wing, clear of the travelling car.
 fit(-19.85,rail,-79.,6.18,10.12,1.6)
 fit(-21.82,rail,91.41,5.58,5.98,1.36)
 for z in (-67.4,-11.3,44.8,82.2):
  fit(-19.46,rail,z-2.52,5.52,8.24,.98)
  fit(-24.12,rail,z-1.4,3.11,.74,.56)
  fit(-24.53,rail,z-1.15,2.95,.18,.27,'Lantern')
 fit(-26.67,rail,-2.06,4.54,3.31,4.12,'Lift')
 # Pairs of shoes on the car engage the rails and clear every landing fascia.
 for side in (-1.,1.):
  for z in (-1.87,1.51):
   fit(-24.68,rail+side*1.86,z,.57,.92,.37,'Lift')
promenade(318,15,1.,126)
