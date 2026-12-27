"""Rest the folded throw on the actual triangulated seat. All distances in metres."""
from mathutils.bvhtree import BVHTree
def drape():
 cloth=batches['Throw']
 x,y,angle,*_=seats[0]
 def world(X,Y,z):
  a,b=rotate(X,Y,angle)
  return Vector((x+a,y+b,z))
 def sofa(p):return Vector((p.x,-p.y,p.z))
 seat=batches['Linen']
 surface=BVHTree.FromPolygons(seat.v,seat.faces)
 n,m=112,64
 def section(i,j):
  t=i/n;v=j/m
  Y=-.676+.438*v+.012*sin(t*8+1.3*v)+.006*cos(17*t+3*v)+.009*t*t
  def ridge(u,w):return math.exp(-((v-u)/w)**2)
  # Loosely folded selvage and three creases of different widths and lengths.
  h=.016*ridge(.069+.03*sin(6*t),.047)+.026*ridge(.33+.074*sin(4*t+1),.061)*(.57+.43*cos(6*t))
  h+=.016*ridge(.66+.06*cos(7*t),.078)*(.7+.3*sin(7*t))+.008*ridge(.91-.1*t,.034)
  h+=.0021*(1+sin(26*v+t*12+1.7*sin(8*v-4*t)))
  seam=.0025*math.exp(-min(j,m-j)**2*.57)
  h+=seam+.003
  if i<=60:
   X=-.197+.53*i/60+.009*(1-i/60)*sin(v*15)
   src=world(X,Y,.588);N=Vector((0,0,1))
  elif i<=90:
   a=pi*.5*(i-60)/30
   N=world(sin(a),0,cos(a))-world(0,0,0)
   src=world(.333,Y,.3975)+N*.32
  else:
   q=(i-90)/22
   N=world(1,0,0)-world(0,0,0)
   src=world(.5468+.005*q+.004*sin(q*pi),Y,.3975-q*(.226+.026*sin(v*5)+.006*cos(v*17)))
   return src+N*(h+.006),N
  collision=surface.ray_cast(sofa(src),-sofa(N),.45)[0]
  assert collision is not None,(i,j)
  clearance=.006*max(0.,(i-70)/20)
  return sofa(collision)+N*(h+clearance),N
 front=[];back=[];lengths=[0.]*(m+1)
 for i in range(n+1):
  r=[];s=[];prev=[]
  for j in range(m+1):
   p,N=section(i,j)
   if i:lengths[j]+=(p-last[j]).length
   prev.append(p)
   uv=(.84*j/m,lengths[j]/.52)
   r.append(cloth.point(p+N*.0056,uv));s.append(cloth.point(p,uv))
   if i and j:
    cloth.face(front[-1][j-1],r[j-1],r[j],front[-1][j],smooth=True)
    cloth.face(back[-1][j-1],back[-1][j],s[j],s[j-1],smooth=True)
  last=prev;front.append(r);back.append(s)
 # Join both layers with a narrow woven binding, using separate UVs for the hem.
 def rim(mesh):return mesh[0]+[row[-1] for row in mesh[1:]]+mesh[-1][-2::-1]+[row[0] for row in mesh[-2:0:-1]]
 for k,(a,b) in enumerate(zip(rim(front),rim(back))):
  row=[cloth.point(sofa(Vector(cloth.v[idx])),(k*.013,v)) for idx,v in [(a,0),(b,.012)]]
  if k:cloth.face(*pr,*row[::-1])
  else:first=row
  pr=row
 cloth.face(*pr,*first[::-1])
 for j in range(2,m,2):
  p=sofa(Vector(cloth.v[front[-1][j]]))
  length=.029+.006*sin(j*2.3)
  for side in (-1,1):
   q=p+Vector((.001,.0017*side,-.008))
   tip=q+Vector((.004*sin(j),.004*side+.003*cos(j),-length))
   tube('Throw',p,q,.0019,.00145,7)
   tube('Throw',q,tip,.00155,.00086,7)
drape()
