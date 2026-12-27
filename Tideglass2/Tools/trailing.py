"""Cascading heart leaves with anchored leaders and independent secondary stems."""
def foliage():
 rng=random.Random(14237);U=rng.uniform
 b=batches['Fern']
 # UV2 is travel (cm) and the common phase of an entire stem.
 b.bend=[(0.,0.)]*len(b.v)
 def weight(k,h,phase):b.bend.extend([(h,phase)]*(len(b.v)-k))
 def branch(a,c,r,bendA,bendB,phase):
  k=len(b.v);tube('Fern',a,c,r,r*.91,6)
  for i in range(12):
   b.uv[k+i]=(.01+i%6*.15,1.-.82*(i//6));b.authored_uv[k+i]=True
   b.bend.append((bendA if i<6 else bendB,phase))
 def shoot(o,total,az,radius,phase,reach,start=0.,secondary=False):
  d=Vector((cos(az),sin(az),0));s=Vector((-sin(az),cos(az),0));up=Vector((0,0,1))
  amp=U(.018,.066)
  def at(t):return o+d*(radius*(1-(1-t)**3)+amp*sin(7*t))+s*(amp*(cos(t*6)-1)+.044*t)-up*(total*t)
  def bend(t):return start+reach*t**1.74
  n=int(total*17)+4
  for j in range(n):branch(at(j/n),at((j+1)/n),.0031-.00162*j/n,bend(j/n),bend((j+1)/n),phase)
  count=max(4,int(total*12.3))
  for i in range(1,count+1):
   t=i/count;theta=az+2.4*i+U(-.44,.44)
   f=Vector((cos(theta),sin(theta),0));w=Vector((-sin(theta),cos(theta),0))
   L=U(.094,.175)*(1.14-.53*t)*(.68 if secondary else 1.)
   rise=U(.13,.54);twist=U(-.64,.64)
   P=at(t);a=P+L*(.26*f+.06*up)
   branch(P,a,.0017,bend(t),bend(t),phase)
   def leaf(q,v):
    width=.375*sin(q*pi)**.71*(1.5-.94*q)*(1.+.036*sin(15*q+v))
    ridge=.055*sin(pi*q)*(1.-abs(v)**.56)
    pt=a+L*(f*(q-.12*abs(v)*sin(q*pi)**.53)+w*(width*v+.067*q*q)+up*(.13*sin(pi*q)-rise*q-.35*q*q+width*v*twist+ridge-.14*width*v*v))
    k=b.point(pt,(2+.87*q,.5+.48*v));weight(k,bend(t),phase);return k
   rootId=leaf(0.,0.)
   for j in range(1,11):
    row=[leaf(j/11,v) for v in (-1,-.72,-.36,-.09,0,.09,.36,.72,1)]
    for k in range(8):
     if j==1:b.face(rootId,row[k],row[k+1],smooth=True)
     else:b.face(prev[k],row[k],row[k+1],prev[k+1],smooth=True)
    prev=row
   tip=leaf(1.,0.)
   for k in range(8):b.face(prev[k],tip,prev[k+1],smooth=True)
   if not secondary and i==int(count*.46) and total>.69:
    shoot(P,total*U(.21,.41),theta+.63,.139,phase,reach*.32,bend(t),True)
 for sx,sy in [(1.70,-2.39),(2.23,2.32),(-2.86,2.01),(-2.79,-1.99)]:
  for j in range(16):
   a=2.4*j;rad=U(.09,.28)
   o=Vector((sx+rad*cos(a),sy+.55*rad*sin(a),2.989))
   total=U(.31,.94) if j%4 else U(1.02,1.32)
   shoot(o,total,a,U(.041,.172),U(0,1),total**1.22*(4.84 if sx>0 else 1.72))
 # Distinct, gently pointed beads. Their centres use the same displacement as the leaf tip.
 tips=[]
 for k,(x,ny,z) in enumerate(b.v):
  u0,v0=b.uv[k]
  if x<1.2 or z>2.34 or z<.32 or abs(u0-2.87)>.001 and abs(u0-4.87)>.001:continue
  if z<1.45 and x<2.02:continue
  p=Vector((x,-ny,z))
  if all((q-p).length>.168 for q in tips):tips.append(p)
  else:continue
  h,phase=b.bend[k]
  idx=[]
  for j,d in enumerate([(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)]):
   i=b.point(p+Vector(d)*.0022,(8+j,(.53 if z>1.5 else .23)+(.06 if j>=4 else 0.)))
   weight(i,h,phase);idx.append(i)
  for j in range(4):
   b.face(idx[(j-1)%4],idx[j],idx[4],smooth=True)
   b.face(idx[j],idx[(j-1)%4],idx[5],smooth=True)
 print('Beads at leaf tips',len(tips),flush=True)
foliage()
