"""Strangler figs, garden trees and trailing root systems. Coordinates in metres."""
growth=dict(trees=0,curtains=0,culled=[])
def rng_at(x,y,z):
 return random.Random(round(x*3917)+round(y*7901)+round(z*12109))

def suppress(keys,fn,*args):
 # Maintain the established random sequences for unrelated plants and fittings.
 keep={k:batches[k] for k in keys}
 try:
  for k in keep:batches[k]=Batch(k)
  fn(*args)
 finally:batches.update(keep)

def grove_tree(x,y,z,H,reach=None):
 growth['trees']+=1
 g=rng_at(x,y,z);f=g.uniform
 base=Vector((x,y,z));up=Vector((0,0,1))
 d=base.length
 close=d<68 and H>7.6
 mid=d<116
 rad=reach or H*f(.385,.617)
 wind=TreeWind(base,H,rad)
 phase=f(0,tau);turn=g.choice([-1,1])
 def polar(a):return Vector((cos(a),sin(a),0))
 def core(t):return base+H*(up*t+polar(phase)*(.087*t+.044*sin(8.4*t))+polar(phase+1.6)*.035*sin(t*6.4))
 def limb_at(pts,width,n=5,steps=1):
  wind.wood(pts,[H*w for w in width],n,steps,.13)
 leaders=[]
 for j in range(3 if mid else 2):
  q=phase+j*2.4
  line=[]
  for i,t in enumerate((-.011,.157,.31,.44,.599,.736,.851)):
   az=q+turn*(t*5.2+.61*sin(t*10+j))
   offset=(.125,.064,.044,.084,.131,.199,.278)[i]*f(.77,1.21)
   line.append(core(t)+polar(az)*(offset*H))
  leaders.append(line)
  limb_at(line,[w*(1-.18*j) for w in (.058,.048,.038,.034,.027,.021,.013)],9 if close else 6 if mid else 4,3 if close else 1)
  if mid:
   butt=base+polar(q)*H*.19
   limb_at([butt-up*.088,butt.lerp(line[1],.44)+up*H*.041,line[1],line[2]],[.011,.032,.024,.012],6,2 if close else 1)
   if close:
    side=[v+polar(q+i*1.39)*H*(.044-.004*i) for i,v in enumerate(line[:6])]
    limb_at(side+[line[-1]],[.019,.022,.013,.017,.009,.01,.005],6,3)
  if j:
   limb_at([leaders[0][1],core(.265)+polar(q)*.047*H,line[3]],[.03,.024,.022],5,2 if close else 1)
 count=13 if close else 9 if mid else 6
 for j in range(count):
  q=phase+j*2.39996
  u=polar(q);v=polar(q+pi/2)
  r=f(.62,1.) if j<count*.74 else f(.14,.55)
  tr=max(leaders,key=lambda p:p[-1].dot(u))
  joint=tr[-1] if j<count//2 else tr[-2]
  end=core(1.02-r*r*.161+f(-.045,.035))+u*(r*rad)
  elbow=joint.lerp(end,.41)+v*f(-.067,.079)*H-up*.066*H
  limb_at([joint,elbow,end],[.016,.013,.004],6 if close else 4,2 if close else 1)
  if close and j in (1,5,8):
   limb_at([elbow,elbow.lerp(tr[3],.47)+v*.051*H-up*.052*H,tr[2]],[.006,.008,.012],5,3)
  for h in range(5 if close else 3):
   a=q+2.4*h
   p=end+polar(a)*f(.09,.15)*H+up*f(-.037,.073)*H
   if mid:
    limb_at([end,p],[.005,.002],4)
   R=rad*f(.24,.41)
   for k in range(4 if close else 3):
    b=a+k*2.4
    wind.spray(p,*(p+polar(b)*R*.17-up*.38*R),R*1.18,R*f(.8,1.51),b,g.choice([0,1,1,2]),R*.36,R*.15)
   if not h%2:wind.spray(p,*p,R*1.09,.46*R,q,1,R,.13*R)

def drape(x,y,z,L,w,fringe=False):
 # A knotted runner with one or two shorter forks. The silhouette thins
 # with distance. Leaf fans remain part of the existing rain-driven batch.
 growth['curtains']+=1
 p=Vector((x,y,z));d=p.length
 g=rng_at(x,y,z);f=g.uniform
 L=min(2.42,L) if fringe else L*f(.58,.98)
 w=min(w,.29*L)
 a=f(0,tau)
 u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0))
 up=Vector((0,0,1))
 near=d<65
 n=8 if near else 5
 twist=f(4.3,8.7)
 bend=f(-1.24,1.24)
 path=[]
 for i in range(n+1):
  t=i/n
  path.append(p+u*w*(.49*sin(t*twist)+bend*t)+v*w*(.35*sin(t*9.7)+t*t*.68)-up*L*(t-.063*t*t*sin(7*t)))
 stems=[path]
 if near or L>4:
  for j in range(2 if near and L>3.5 else 1):
   k=1+j
   fork=[path[k]]
   for i in range(1,5):
    t=i/4
    fork.append(path[k]+(-1)**j*u*w*(.94*sin(t*2.28)+.31*t)+v*w*.47*sin(6*t)-up*L*(.37+.17*j)*t)
   stems.append(fork)
 phase=wind_phase(p)
 radius=min(.139,.084*w)*vine_scale(z)
 limit=min(47.,L*12.)/(1.+2.3*radius)
 for j,stem in enumerate(stems):
  r=radius*(1 if not j else .53)
  root_weight=primary[j] if j else 0.
  weights=[root_weight+limit*(i/(len(stem)-1))**1.74*(.83 if j else 1.) for i in range(len(stem))]
  if not j:primary=weights
  if near:
   limb(stem,[r*(1.-.79*i/(len(stem)-1)) for i in range(len(stem))],5 if not j else 4,1,bend=(weights,phase))
  else:
   # Fixed strip oriented across the apartment sightline, not a billboard.
   m=batches['Banyan'];side=Vector((-y,x,0)).normalized()
   prev=None
   for i,P in enumerate(stem):
    rr=r*(1-.69*i/(len(stem)-1))
    pair=[m.point(P+side*b*rr) for b in (-1,1)]
    tag_bend(m,pair[0],weights[i],phase)
    if prev:m.face(*prev,*pair[::-1])
    prev=pair
  for i,P in enumerate(stem[:-1]):
   if i and g.random()<(.31 if near else .42):continue
   b=a+i*2.4+1.5*j
   R=w*(1.-.61*i/len(stem))*(.71 if j else 1.)
   h=min(2.83*R,(P-stem[-1]).length*1.11)
   weighted_fan(weights[i],phase,*P,R,-h,b,3,f(-.52,.57)*R,.26*R)
   if near and i%2==0:weighted_fan(weights[i],phase,*P,R*.67,-h*.68,b+1.44,1,.48*R,.12*R)

def tree_pass(original):
 def draw(x,y,z,H,span=None):
  args=(x,y,z,H) if span is None else (x,y,z,H,span)
  suppress(('Trunk','Banyan','Crown','Leaf','Lime','Shade'),original,*args)
  grove_tree(x,y,z,H,span)
 return draw
def trim_hidden(fn):
 def emit(x,y,r,top,near):
  # The short return window looks far aft on the positive Y side.
  # Cull only complete blocks behind both apertures, with a lean margin.
  if x>=0 or y>=0:return fn(x,y,r,top,near)
  start={k:(len(b.v),len(b.faces)) for k,b in batches.items()}
  fn(x,y,r,top,near)
  points=[p for k,b in batches.items() for p in b.v[start[k][0]:]]
  if points and max(p[0] for p in points)<-3 and min(p[1] for p in points)>2:
   growth['culled'].append((round(x),round(y)))
   for k,b in batches.items():
    i,j=start[k]
    if hasattr(b,'bend'):
     for idx in range(i,len(b.v)):b.bend.pop(idx,None)
    del b.v[i:];del b.uv[i:];del b.authored_uv[i:]
    del b.faces[j:];del b.smooth[j:]
 return emit
