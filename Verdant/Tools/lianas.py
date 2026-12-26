"""Climbers rooted on the same ribs, piers and balustrades as the buildings."""
vines=random.Random(519301)
vr=vines.uniform
# Preserve the original near-gallery layout independently of the skyline.
gallery_seed=random.Random(519301)
gallery_seed.getrandbits(32*179930)
gallery_started=False
up_v=Vector((0,0,1))
counts=dict(runners=0,leaves=0,shoots=0)
def leaf_blade(m,p,a,size):
 # Folded blade, pale midrib and a drooping point. UV islands 1-4 select age.
 counts['leaves']+=1
 u=Vector((cos(a),sin(a),0))
 v=Vector((-u.y,u.x,vr(-.41,.41))).normalized()
 w=vr(.245,.41)*size
 tint=vines.choice([1,1,2,2,2,3,3,4])
 sag=vr(.23,.83)
 q=p+u*(size*.35)+up_v*size*(.19-.19*sag)
 tip=p+size*(u*.8+v*vr(-.21,.21)-up_v*sag)
 def pt(loc,x,y):return m.point(loc,(tint+x,y))
 b=pt(p,.5,0);c=pt(q,.5,.39);d=pt(tip,.5,1)
 compact=p.length>145. or size<.22
 for sign in (-1,1):
  side=q+v*sign*w-up_v*.116*size
  if compact:
   edge=pt(side,.5+sign*.45,.36)
   if sign>0:m.face(b,edge,d)
   else:m.face(b,d,edge)
   continue
  left=pt(side-u*.22*size,.5+sign*.341,.135)
  right=pt(side+u*.142*size,.5+sign*.47,.51)
  for tri in [(b,left,c),(c,left,right),(c,right,d)]:
   m.face(*(tri if sign>0 else tri[::-1]))
def trace_vine(path,width,blade,density=1,shoot=False,flex=None):
 # A triangular section with a real UV seam. Do not use a view-facing line.
 m=batches['Liana']
 counts['shoots' if shoot else 'runners']+=1
 pts=[Vector(path[0])]
 for p in path[1:]:
  if (Vector(p)-pts[-1]).length>.012:pts.append(Vector(p))
 if len(pts)<2:return
 # Beyond the near decks a curved surface strip follows the support.
 # The apartment subtends less than 3 degrees at those distances.
 width*=vine_scale(pts[0].z)
 phase=wind_phase(pts[0])
 # Climbers touch a solid surface. Arches between contacts can give a little.
 if flex is None:flex=[1.65*sin(pi*j/(len(pts)-1))**2 for j in range(len(pts))]
 assert len(pts)==len(flex)
 distant=pts[0].length>145.
 old=None;travel=0;seed=vr(0,tau);node=vr(.18,.57)*blade
 for j,p in enumerate(pts):
  t=j/(len(pts)-1)
  axis=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
  across=axis.orthogonal() if not old else across-axis*across.dot(axis)
  if across.length<.001:across=axis.orthogonal()
  across.normalize();normal=axis.cross(across)
  radius=width*(1.-.68*t*t)*(.91+.09*cos(2.27*j))
  step=(p-pts[j-1]).length if j else 0.
  travel+=step
  if distant:
   edge=axis.cross(p).normalized()*radius
   if edge.length<.001:edge=across*radius
   if old and edge.dot(prev_edge)<0:edge=-edge
   prev_edge=edge
   ring=[m.point(p+edge*s,(.5+.41*s,travel)) for s in [-1,1]]
  else:ring=[m.point(p+radius*(cos(tau*k/3)*across+sin(tau*k/3)*normal),(.04+.29*k,travel)) for k in range(4)]
  tag_bend(m,ring[0],flex[j],phase)
  if old:
   for k in range(len(ring)-1):m.face(old[k],old[k+1],ring[k+1],ring[k],smooth=True)
   while node<travel:
    place=p.lerp(pts[j-1],(travel-node)/step)
    scale=blade*vr(.58,1.27)*(1-.38*t**3)
    if vr(0,1)<density*(.69+.29*cos(seed+node*2.3/blade)):
     angle=seed+2.39996*node/blade
     first=len(m.v)
     leaf_blade(m,place,angle,scale)
     if vr(0,1)<.37:leaf_blade(m,place,angle+vr(2.1,3.5),scale*.79)
     f=(travel-node)/step
     tag_bend(m,first,flex[j]*(1-f)+flex[j-1]*f,phase)
    node+=vr(.40,.93)*blade*(1.46 if distant else 1.13)
  old=ring
def curled_tip(start,a,L,width,blade):
 # Only short new shoots leave their support. End with a curl toward the wall.
 side=Vector((-sin(a),cos(a),0));out=Vector((cos(a),sin(a),0))
 p=Vector(start);hand=vines.choice([-1,1])
 trail=[]
 for j in range(11):
  s=j/10
  turn=s**2*4.8
  trail.append(p+L*(out*(.10*sin(s*pi)-.067*s*s)+side*hand*(.073*sin(5*s)+.113*sin(turn))-up_v*(s*.76+.143*(1-cos(turn)))))
 seed=wind_phase(p)
 weights=[min(44.,L*12.)*(j/10)**1.6 for j in range(11)]
 trace_vine(trail,width,blade,.95,True,weights)
 if L>1.23:
  # A daughter catches the stem again, leaving a small open knot.
  arm=[trail[i]+side*(.081*L*sin(pi*(i-2)/6))+out*(.046*L*sin((i-2)*pi/3)) for i in range(2,9)]
  limb(arm,[vine_scale(p.z)*width*f for f in (1.,.83,.68,.71,.81,.72,.54)],4,1,bend=(weights[2:9],seed))
  weighted_fan(weights[5],seed,*arm[3],blade*.81,-blade*1.81,a+.52,3,.1,.02)
def round_climbers(x,y,z,r,paths):
 global gallery_started
 if not gallery_started:
  vines.setstate(gallery_seed.getstate())
  gallery_started=True
 # Walk from rim to shaft along each sun-facing member. Use a moving
 # orthogonal frame on the actual conical segments, including both forks.
 for angle,member in paths:
  if x*cos(angle)+y*sin(angle)>-r*.47 or vr(0,1)<.13:continue
  out=Vector((cos(angle),sin(angle),0))
  side=Vector((-sin(angle),cos(angle),0))
  for j in range(vines.choice([2,2,3,3])):
   sweep=vr(-.29,.29);phase=vr(0,tau)
   laps=vr(.19,.58)*vines.choice([-1,1])
   start=vr(.0,.31) if j else 0.
   end=vr(.42,.96) if j else 1.
   route=[]
   for k in range(4):
    p0,w0=member[k];p1,w1=member[k+1]
    axis=(p1-p0).normalized()
    lateral=(side-side.dot(axis)*axis).normalized()
    outer=axis.cross(lateral)
    if outer.dot(out)<0:outer=-outer
    n=max(5,round((p1-p0).length/.97))
    for i in range(n+1):
     f=i/n;s=(k+f)/4
     if not start<=s<=end:continue
     h=s*4
     q=phase*.61+laps*tau*h+.71*sin(6*h+phase)+sweep*sin(15*h)
     radius=(w0+(w1-w0)*f)*(.955+.063*cos(7*h+phase))+.048
     route.append(p0.lerp(p1,f)+radius*(cos(q)*outer+sin(q)*lateral))
   if len(route)<3:continue
   trace_vine(route,vr(.028,.067),vr(.29,.525),vr(.42,1.01))
   if vr(0,1)<.28:curled_tip(route[vines.randrange(len(route)//2)],angle,vr(.48,1.81),.018,.247)
def rail_climber(x,y,z,r,a,n,L,drift):
 # Follow the roof lip to a mullion, twine down it, then seek the handrail.
 j=round(a*n/tau);b=j*tau/n
 phase=vr(0,tau)
 def at(q,d,h):return Vector((x+d*cos(q),y+d*sin(q),z+h))
 route=[at(a,.967*r,4.61),at(a,1.027*r,4.42)]
 for i in range(1,6):
  t=i/5
  route.append(at(a+(b-a)*t,(1.029-.014*t)*r,4.42-.80*t+.085*sin(6*t)))
 route.extend([at(b,.951*r,3.61),at(b,.88*r,3.64)])
 turns=vr(1.2,2.8)*vines.choice([-1,1])
 for i in range(16):
  t=i/15;q=phase+t*turns*tau+.56*sin(9*t)
  route.append(at(b+.109*cos(q)/r,.88*r+.101*sin(q),3.60-2.26*t))
 if L>4.1:
  route.append(at(b,.98*r,1.36))
  for i in range(1,10):
   t=i/9
   route.append(at(b+(drift+math.copysign(1.4,drift))*t/r,.981*r+.072*sin(12*t),1.33+.094*cos(12*t)))
 elif L<3.1:route=route[:vines.randint(8,16)]
 trace_vine(route,vr(.017,.036),vr(.21,.38),1.14)
 if L>6 and vr(0,1)<.53:curled_tip(route[4],a,vr(.7,2.6),.024,.29)
def pier_climbers(rings,width):
 pier_vines(rings,width)
 # Walk the perimeter of the loft itself, not a cylinder guessed from its base.
 if vr(0,1)<.19:return
 for k in range(vines.randint(2,3)):
  phase=vr(-1.8,1.8)
  end=vr(.33,.98);start=vr(.01,.27) if k else 0
  twist=vr(-1.4,1.4)
  route=[]
  for i in range(47):
   t=i/46
   if t<start or t>end:continue
   h=(1.-t)*(len(rings)-1)
   row=min(int(h),len(rings)-2)
   a=pi+phase+.87*sin(t*11+phase)+twist*t*3.9+.33*sin(21*t+phase)
   index=(a/tau%1)*12
   l=int(index);r=(l+1)%12;f=index-l
   def edge(j):return Vector(rings[j][l]).lerp(Vector(rings[j][r]),f)
   p=edge(row).lerp(edge(row+1),h-row)
   tangent=Vector(rings[row][r])-Vector(rings[row][l])
   route.append(p+tangent.cross(up_v).normalized()*vr(.06,.19))
  trace_vine(route,vr(.064,.103),vr(.75,1.19),.94)
  if vr(0,1)<.22:curled_tip(route[0],math.atan2(-route[0].y,-route[0].x),vr(1.8,3.6),.041,.63)
def parapet(at,a,b,z,w,d,rounding):
 # Shallow swags fall across the outer parapet and disappear back into the soil.
 pts=rect(w,d,min(w,d)*rounding,6)
 for idx in (9,15):
  u,v=pts[idx]
  garden_vine(at(a+u,b+v,z+.32),min(1.74,.043*min(w,d)))
 for i,(u,v) in enumerate(pts):
  if u>0 or vr(0,1)<.49:continue
  u2,v2=pts[(i+1)%len(pts)]
  start=vr(.04,.47)
  end=vr(.61,1.)
  reach=vr(.57,1.94)
  path=[]
  for j in range(13):
   s=j/12
   k=start+(end-start)*s
   scale=.97+.052*min(1.,s*7,(1.-s)*7)
   h=1.1-sin(pi*s)*reach+.09*sin(12*s)
   path.append(Vector(at(a+scale*(u*(1-k)+u2*k),b+scale*(v*(1-k)+v2*k),z+h)))
  trace_vine(path,.053,vr(.52,1.12),1.28)
  if vr(0,1)<.39:curled_tip(path[6],math.atan2(-path[6].y,-path[6].x),vr(1.3,4.5),.035,.68)
