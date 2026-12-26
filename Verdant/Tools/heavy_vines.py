"""Mature lianas. All widths are radii in metres and drop is vertical, not arc length."""
heavy_stats=[]
def mature_vine(key,origin,width,anchor,side,facing,g):
 # The ratio controls thickness on a given support. Stronger stems reach lower.
 ratio=g.uniform(.25,1./3.)
 radius=width*ratio
 floors=4.+4.*min(1.,max(0.,.59*(ratio-.25)*12+.41*min(1.,(radius-.065)/.37)))
 drop=3.74*floors
 if 269<origin.x<303 and -19<origin.y<9 and origin.z>-87:return
 up=Vector((0,0,1))
 phase=g.uniform(0,tau);hand=g.choice([-1,1]);d=origin.length
 close=d<129
 n=25 if close else 18
 reach=min(2.12,.47+radius*2.1)
 scale_z=vine_scale(origin.z)
 seed=wind_phase(origin)
 free=10.+17./(1.+3.*radius*scale_z)
 route=[];sizes=[];weights=[]
 for j in range(n+1):
  t=j/n
  seat=anchor(drop*t)
  # Project bends into the horizontal plane so the ends remain on their floors.
  arc=hand*(sin(9*t+phase)+.43*sin(18*t+phase*.6)+.26*cos(31*t))
  gap=.24+.61*sin(t*8.1+phase)**4+.23*cos(t*19.+phase)
  knot=sin(pi*t)*(.58+sin(2.3*t+phase)**2*.64)
  p=seat+side*arc*reach*knot+facing*gap*reach*knot
  p+=side*(.59*reach*hand*t**5*sin(31*t))+facing*(.43*reach*t**4)
  p.z=origin.z-drop*t
  route.append(p)
  # Heavy stems flex mostly beyond their last contact with the building.
  weights.append(free*(.057*knot*max(.0,gap)+t**5))
  sizes.append(scale_z*radius*(1.-.88*t**1.8)*(1.+.12*sin(t*29.)+.063*sin(t*51.)))
 # Localise the random stream so the new growth cannot shift existing crowns.
 state=fig_rng.getstate()
 fig_rng.seed(g.randrange(10000000))
 try:
  limb(route,sizes,8 if close else 6,2 if close else 1,.155,bend=(weights,seed))
  for k in range(3 if close else 2):
   start=[0,n//4,n//2][k];end=min(n,start+g.randint(n//3,n//2)+2)
   branch=[];diam=[]
   for j in range(start,end+1):
    u=(j-start)/(end-start);q=u*6.1+phase+2.4*k
    distance=(2.54*radius*scale_z+.42)*sin(pi*u)**.79
    offset=side*cos(q)+facing*(.43+.64*sin(q))
    branch.append(route[j]+offset*distance)
    diam.append(sizes[j]*(.35+.083*cos(q)))
   fork=[weights[j]+5.*sin(pi*(j-start)/(end-start))**2 for j in range(start,end+1)]
   limb(branch,diam,5 if close else 4,2 if close else 1,bend=(fork,seed))
  # Clumps flare at forks with occasional isolated leaves between them.
  for j in range(1,n):
   if g.random()>.34+.23*sin(j*.81+phase):continue
   base=route[j]+facing*sizes[j]*.76
   scale=min(1.36,(.23+radius*1.66)*g.uniform(.69,1.54))*(1.-.52*j/n)
   az=math.atan2(side.y,side.x)+g.uniform(-.72,.72)
   for k in range(3 if close else 2):
    weighted_fan(weights[j],seed,*base,scale*g.uniform(.7,1.21),-scale*g.uniform(1.15,2.71),az+k*2.21,3 if k!=1 else 1,.37*scale,.19*scale)
 finally:fig_rng.setstate(state)
 heavy_stats.append((key,width,sizes[0],drop,(route[0]-route[-1]).z,origin.z,radius))

def rib_vines(x,y,z,r,trellis):
 # Follow the flared rib from the ledge, easing in toward the column below.
 g=rng_at(x+1.3,y,z)
 for j,(angle,path) in enumerate(trellis):
  if (j%2)!=((j//2+int(x))%2) or x*cos(angle)+y*sin(angle)>-.21*r:continue
  if g.random()<.19:continue
  side=Vector((-sin(angle),cos(angle),0))
  out=Vector((cos(angle),sin(angle),0))
  origin=path[0][0]
  def at(h):
   for (a,u),(b,v) in zip(path,path[1:]):
    if origin.z-h>=b.z:
     t=(origin.z-h-a.z)/(b.z-a.z)
     return a.lerp(b,t)+out*(u*(1-t)+v*t)*(.68+.49*min(1.,h))
   return path[-1][0]+out*path[-1][1]
  mature_vine('rib',origin,path[0][1],at,side,out,g)
def pier_vines(rings,width):
 top=Vector(rings[-1][6])
 g=rng_at(*top)
 if g.random()<.49 or top.z-Vector(rings[0][6]).z<8:return
 out=Vector((-top.x,-top.y,0)).normalized()
 side=Vector((-out.y,out.x,0))
 height=top.z-rings[0][6][2]
 def at(h):
  k=min(1.,h/height)*(len(rings)-1)
  row=min(int(k),len(rings)-2)
  p=Vector(rings[-1-row][6]).lerp(Vector(rings[-2-row][6]),k-row)
  # After the haunch enters the wall, continue against that facade.
  return p+out*width*min(.45,h*.35)
 mature_vine('pier',top,width,at,side,out,g)
def garden_vine(pos,width):
 g=rng_at(*pos)
 p=Vector(pos)
 if p.length>570. or g.random()>.43:return
 out=Vector((-p.x,-p.y,0)).normalized()
 side=Vector((-out.y,out.x,0))
 mature_vine('ledge',p,width,lambda h:p+out*(.55*math.tanh(h)-1.21*min(1.,h/18.)),side,out,g)
