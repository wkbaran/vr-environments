"""Distant folded rock faces, intertidal benches and offshore remnants.
Loaded by slope.py before baking the two sea contours. Dimensions in metres.
"""
g.seed(34652)
# Sample the first exposed rock, including the original headland behind the
# later terraces. Joint families lean in the same direction within each spur.
surface=BVHTree.FromPolygons(bank.v,bank.f)
eye=vector(1.86,.53,1.72)
def exposed(yaw,slope):
 ray=vector(1.,yaw,slope).normalized()
 hits=[tree.ray_cast(eye,ray,278.) for tree in (surface,terrain)]
 return min((h for h in hits if h[0] is not None),key=lambda h:h[3],default=None)
for j in range(108):
 yaw=U(-.055,.326)
 elevation=U(-.033,.395)
 rake=U(-.26,.21)
 span=U(.021,.091)
 size=U(1.9,5.8)
 for k in range(g.randint(3,7)):
  t=U(-.5,.5)*span
  hit=exposed(yaw+rake*t+U(-.007,.007),elevation+t)
  if not hit:continue
  a,normal,face,dist=hit
  if a.x<78. or a.z< -6.65 or a.z>78 or -a.y>.33*a.x or not clear(a.x,-a.y,a.z):continue
  if a.z>50 and -a.y>35:continue
  if normal.dot(eye-a)<0:normal.negate()
  sz=size*U(.5,1.08)
  if a.z<2 and a.x<113:continue
  stone(a-normal*.125*sz,sz,U(.86,1.97),rake+U(-.18,.09),U(-.55,.02))
# Weathered stacks and fingers of ledge. The ring profile is buried below
# both tide levels. Bias the crown inland with a wave-cut notch near the toe.
def skerry(x,y,length,width,height,tilt):
 prev=None
 phase=U(0,tau)
 for j,(dz,scale) in enumerate([(-3.8,1.08),(-1.2,1.04),(-.4,.94),(.05,.89),(.16,.86),(.34,.77),(.61,.67),(.81,.61),(.93,.45),(1.,.16)]):
  z=dz if dz<0 else height*dz
  rise=max(0,dz)
  row=[]
  for k in range(42):
   t=tau*k/42
   tooth=.14*cos(5*t+phase)+.071*sin(9*t+phase)+.042*cos(16*t)+.076*sin(3*t+rise*4.2)
   r=scale*(1+tooth)
   u=length*.5*(cos(t)*r+.19*rise)
   v=width*.5*(sin(t)*r-.34*rise)
   xx=x+u*cos(tilt)-v*sin(tilt);yy=y+u*sin(tilt)+v*cos(tilt)
   joint=n(.82*xx,.77*yy,z*.52)
   zz=-11+z+min(.64,.19*height)*(joint+.4*sin(t*4+phase))
   row.append(bank.add(vector(xx,yy,zz),k/42,j*.1))
   bank.light.append((.42+.25*rise+.15*joint,.21+.13*joint))
  if prev:
   for k in range(42):bank.f.append((prev[k-1],row[k-1],row[k],prev[k]))
  prev=row
 bank.f.append(tuple(reversed(row)))
 for k in range(int(length*1.7)):
  a=U(0,tau)
  sz=U(.14,.37)*min(length,9.)
  pos=vector(x+.43*length*cos(a)*cos(tilt)-.41*width*sin(a)*sin(tilt),
             y+.43*length*cos(a)*sin(tilt)+.41*width*sin(a)*cos(tilt),-11.35+U(-.29,.23))
  stone(pos,sz,U(.49,1.15),U(-.43,.11),tilt+U(-.35,.28))
# A higher isolated outcrop in the gap and lower silhouettes beyond it.
for data in [(91,44.8,10.1,8.3,4.86,.77),(89,47.6,5.7,4.1,2.4,.74),
             (137,54.4,11.1,6.8,3.1,.44),(134,58,6.2,4.2,1.8,.51),
             (148,57.2,6.8,5.1,2.7,.86)]:
 skerry(*data)
# Partly submerged ridges, divided by deep-water slots. The inner end
# of each ties into the wave-cut bank below the small houses.
for x,y,az,sizes in [(54,13.2,.94,[5.7,4.3,2.45,1.55]),
                     (65,15.2,.99,[6.4,5.3,3.5,2.6,1.7]),
                     (78,19.,.86,[7.2,5.,3.7,3.1,2.1,1.5]),
                     (90,26.7,.41,[6.8,4.2,2.7])]:
 for i,size in enumerate(sizes):
  skerry(x,y,size,size*U(.44,.8),size*U(.18,.39),az+U(-.24,.23))
  x+=size*.79*cos(az)+U(-.65,.65)
  y+=size*.79*sin(az)+U(-.46,.46)
 for k in range(8):
  stone(vector(x+U(-4,4),y+U(-3.,4.),-11.31),U(1.2,3.85),U(.38,.81),U(-.43,.12),az)


# A shared dip fractures the outlying beds into reefs. Leave passes of
# several metres between groups so the incoming swell can travel inland.
for x,y,stretch,strike in [(58,27,8,.72),(69,34.4,6,.21),(82,33,6,.61),
                            (61,35,4,.65),(87,44,5,.68),(117,49,5,.18)]:
 for j in range(stretch):
  t=j-stretch*.5
  step=t*1.39
  sz=U(1.9,4.3)*(1.-.72*abs(t)/stretch)
  a=vector(x+cos(strike)*step+U(-.68,.68),y+sin(strike)*step+U(-.61,.61),-11.34+U(-.27,.32))
  stone(a,sz,U(.56,.97),U(-.64,-.29),strike)
  if j%2==0:
   stone(a+vector(.89,-.65,-.22),sz*.68,U(.58,.86),-.46,strike)
# Vertical columns break the crown, and the fractured base leans seaward.
for j in range(17):
 t=tau*j/17
 r=U(2.79,3.42)
 a=vector(91+cos(t)*r,44.8+sin(t)*r,-9.86+.58*cos(t)-.37*sin(t))
 stone(a,U(1.9,2.91),U(1.64,2.23),U(-.34,.03),t+.28)
