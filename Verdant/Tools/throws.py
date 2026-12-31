"""Two woven throws with continuous turned hems. World dimensions in metres."""
def make_throw(bench):
 b=batches['Throw']
 n,m=(68,128) if bench else (112,132)
 width=.431 if bench else .835
 def point(u,v):
  # A few deep folds carry over the shoulder. The smaller gathers trail off.
  if bench:
   y=-2.407+width*u+.009*cos(6*v+1.5*u)+.006*sin(11*v)
   a=15*u+1.5*sin(4*v)+.6*cos(8*u+3*v)
   h=.0037+(.014+.009*sin(5*v+u))*((1+sin(a))*.5)**2
   h+=.036*math.exp(-((u-.65-.13*cos(v*5))/.092)**2)*sin(pi*v)**2
   h+=.005*(.5+.5*cos(38*u-6*v))**2
   d=.966*v
   t=min(pi/2,max(0.,(d-.550)/.08))
   drop=max(0.,d-.550-.08*pi/2)
   z=.447+(.053+h)*cos(t)-drop*(.97+.066*sin(6*u)+.037*cos(11*u))
   x=-.145-min(d,.550)-(.087+h)*sin(t)-.032*drop*sin(10*u+4*v)
  else:
   y=-.582+width*u+.013*sin(4*v+u)+.008*cos(10*u-3*v)
   a=25*u+1.26*sin(7*u+2*v)+.83*cos(10*u-5*v)+.66*sin(7*v+12*u)
   h=.003+(.021+.013*sin(11*u-2*v))*(.5+.5*sin(a))**1.6
   h+=.007*(.5+.5*cos(47*u-4*v+sin(a)))**2
   h+=.019*math.exp(-((u-.67-.14*(v-.8))/.058)**2)
   d=.953*v-.399
   # Top of backrest is 89 cm high. Blend both radii into the flat top.
   arc=.04*pi/2
   along=min(.144,max(0.,d-arc))
   angle=min(pi/2,d/.04) if d<arc else min(pi,pi/2+max(0.,d-arc-.144)/.04)
   angle=max(0.,angle)
   hang=max(0.,d-.144-2*arc)
   h*=1.-.44*math.exp(-((d-.133)/.114)**2)
   x=-2.701+along-(.04+h*(1+.86*hang))*cos(angle)
   z=.855+(.04+h)*sin(angle)+min(0.,d)*(.98+.047*cos(8*u))
   z-=hang*(.911+.112*cos(6*u+.4)+.044*sin(13*u))
  return Vector((x,y,z))
 grid=[[point(i/n,j/m) for i in range(n+1)] for j in range(m+1)]
 # The turned edge and its shallow stitch channel share vertices with the face.
 upper=[];lower=[]
 for j,row in enumerate(grid):
  a=[];c=[]
  for i,p in enumerate(row):
   du=row[min(n,i+1)]-row[max(0,i-1)]
   dv=grid[min(m,j+1)][i]-grid[max(0,j-1)][i]
   normal=du.cross(dv).normalized()
   edge=min(min(i,n-i)*width/n,min(j,m-j)*.96/m)
   loft=.00185+.0013*math.exp(-(edge/.012)**2)-.00068*math.exp(-((edge-.015)/.005)**2)
   uv=(width*2.5*i/n,2.4*j/m)
   a.append(b.point(p+normal*loft,uv))
   c.append(b.point(p-normal*loft,uv))
   if i and j:
    b.face(upper[-1][i-1],upper[-1][i],a[i],a[i-1],smooth=True)
    b.face(lower[-1][i],lower[-1][i-1],c[i-1],c[i],smooth=True)
  upper.append(a);lower.append(c)
 def surround(g):
  return g[0][:-1]+[r[-1] for r in g[:-1]]+g[-1][:0:-1]+[r[0] for r in g[:0:-1]]
 top,back=surround(upper),surround(lower)
 line=surround(grid)
 if not hasattr(b,'face_uv'):b.face_uv={}
 # Round the binding across its thickness. The UV cut never splits the geometry.
 prev=back
 for j in range(1,5):
  ring=top if j==4 else []
  if j<4:
   for i,p in enumerate(line):
    tangent=(line[(i+1)%len(line)]-line[i-1]).normalized()
    x,y,z=b.v[top[i]]
    up=Vector((x,-y,z))-p
    angle=j*pi/4
    ring.append(b.point(p-up*cos(angle)+tangent.cross(up)*(.66*sin(angle))))
  first=len(b.faces)
  b.connect(prev,ring)
  for i in range(len(line)):
   A,C=b.uv[back[i]],b.uv[back[(i+1)%len(line)]]
   dx,dy=C[0]-A[0],C[1]-A[1]
   def side(p,k):return (p[0]+dy*k*.16,p[1]-dx*k*.16)
   b.face_uv[first+i]=(side(A,j),side(C,j),side(C,j-1),side(A,j-1))
  prev=ring
 # Short gathered yarn bundles are part of the same cloth material.
 stream=random.Random(19+bench)
 for k in range(36 if bench else 70):
  u=(k+.5+.14*stream.uniform(-1,1))/(36 if bench else 70)
  origin=point(u,1)
  length=stream.uniform(.021,.035)
  slope=stream.uniform(-.004,.004)
  for sign in (-1,1):
   last=None
   for j,(d,r) in enumerate(((-.09,.00135),(.19,.0016),(.46,.00115),(1.,.00048))):
    centre=origin+Vector((.0015*sin(4*d+13*u),sign*(.00085+.00126*d)+slope*d,-length*d))
    loop=[]
    for h in range(5):
     theta=-tau*h/5
     loop.append(b.point(centre+Vector((r*cos(theta),r*sin(theta),0)),(u+.003*cos(theta),.41+.05*d+.003*sin(theta))))
    if last:
     start=len(b.faces)
     b.connect(last,loop)
     for h in range(5):
      x=u+.003*h;y=.41+.016*j
      b.face_uv[start+h]=((x,y),(x+.003,y),(x+.003,y-.016),(x,y-.016))
    else:b.face(*loop[::-1])
    last=loop
   b.face(*last)
make_throw(False)
make_throw(True)
