"""Bowl fill. Loaded by perch.py, in local deck metres."""
R=random.Random(82312)
U=R.uniform
# Break the regular packing with a second bed of smaller, hotter fragments.
b=batches['Ember']
for layer,count in enumerate([235,425]):
 for j in range(count):
  a=j*2.39996+U(-.047,.047)+layer
  r=(.449 if not layer else .476)*sqrt((j+.5)/count)
  x=fx+r*cos(a);y=fy+r*sin(a)
  size=U(.023,.056) if not layer else U(.011,.027)
  stretch=U(.52,1.05)
  az=U(0,tau)
  h=U(.394,.401)+.014*(1-r/.48)+(.012 if layer else 0)
  seed=U(.01,.99)
  power=U(.3,1.17) if not layer else U(.54,1.45)
  plan=[]
  for k in range(9):
   t=tau*(k+U(-.23,.23))/9
   d=U(.78,1.12)
   u,v=d*cos(t),stretch*d*sin(t)
   plan.append((cos(az)*u-sin(az)*v,sin(az)*u+cos(az)*v,U(.68,1.09)))
  for m,(scale,dz) in enumerate([(.78,-.35),(1,.31),(.79,.69),(.35,.95)]):
   row=[b.point((x+size*dx*scale,y+size*dy*scale,h+size*dz*high),(power+.009*dx*scale,seed+.009*dy*scale)) for dx,dy,high in plan]
   if m:b.connect(last,row,False)
   last=row
  b.face(*row)
# Split sections resting across each other. A ragged end cut gets its own grain map.
b=batches['Charcoal']
for i,(ax,ay,az,bx,by,bz,radius) in enumerate([
 (-.352,-.085,.465,.314,-.137,.475,.052),
 (-.306,.116,.473,.31,.142,.469,.048),
 (-.22,-.249,.529,.093,.25,.552,.047),
 (.174,-.223,.526,.124,.263,.546,.044),
 (-.24,.225,.445,-.007,.295,.447,.031)]):
 A=Vector((fx+ax,fy+ay,az));B=Vector((fx+bx,fy+by,bz))
 axis=(B-A).normalized();u=axis.cross(Vector((0,0,1))).normalized();v=axis.cross(u)
 N=48
 grooves=[U(.92,1.06)*(.79 if j%9==2 else 1.) for j in range(N)]
 for m in range(23):
  t=m/22;row=[];cap=[]
  for j in range(N):
   d=tau*j/N
   r=radius*grooves[j]*U(.953,1.04)*(1-.12*t)
   x=r*cos(d);y=max(-.68*radius,min(.825*radius,r*sin(d)))
   tip=U(-.014,.014) if m in (0,22) else 0.
   q=A.lerp(B,t)+u*x+v*y+axis*tip
   row.append(b.point(q,(t,j/N+i*2)))
   if m in (0,22):cap.append(b.point(q,(3+x/radius*.45,.5+y/radius*.45)))
  row.append(b.point(Vector((b.v[row[0]][0],-b.v[row[0]][1],b.v[row[0]][2])),(t,1+i*2)))
  if m:
   for j in range(N):b.face(last[j],last[j+1],row[j+1],row[j])
  if cap:
   center=b.point(A.lerp(B,t),(3,.5))
   for j in range(N):
    pair=[cap[j-1],cap[j]]
    b.face(center,*(pair if m else pair[::-1]))
  last=row
