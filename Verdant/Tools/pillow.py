"""Loose throws. Two woven panels meet at a narrow self-fabric welt.
Dimensions in metres. Keep the original pivot 10.37 cm above a seat.
"""
def loose_pillow(b):
 from math import exp, sin, cos, hypot, dist
 repeat=.208
 nx,ny=64,80
 def sample(i,n):
  return sin(1.32*(2*i/n-1))/sin(1.32)
 def point(u,v,side):
  # Slightly hollow side seams and full corners, eased at the tips.
  x=.197*u*(.969+.051*v*v-.055*(u*v)**8)
  y=.253*v*(.971+.044*u*u-.052*(u*v)**8)
  seam=-.021+.0026*sin(3*u-1.2*v)+.003*sin(4*v+u)+.009*(u*v)**4
  if side>0:
   fill=((1-u*u)*(1-v*v))**.515
   h=.103*fill*(1+.04*u-.05*v-.043*exp(-6*(u*u+v*v)))
  else:
   # Flatten the resting face under the weight of the fill.
   fill=((1-u**6)*(1-v**6))**.65
   h=-.1035*fill
  z=h+seam*(1-fill)+side*.0032*(1-fill)
  # Short pulls, mostly at corners. Leave the middle of each panel quiet.
  for e,t,phase in ((u,v,1.3),(v,u,4.9)):
   d=1-abs(e)
   f=phase+2.8*(e<0)+.6*side
   r=t*(1+.38*d)+.11*d*sin(5*t+f)
   p=23*r+f+1.8*sin(4*r+f)
   gather=(.28+.72*t*t)*(.55+.45*cos(10*t-f))
   z+=side*.0065*gather*(sin(p)-.32*cos(2*p))*exp(-6*d)*(1-exp(-45*d))
  return x,y,z
 # Share the actual edge vertices with the welt. Project the weave from
 # the unsewn patterns instead of changing projection at polygon boundaries.
 def panel(side):
  grid=[]
  for j in range(ny+1):
   row=[]
   v=sample(j,ny)
   for i in range(nx+1):
    u=sample(i,nx)
    uv=((.201*u+.044*u**5)/repeat,(.257*v+.037*v**5)/repeat)
    row.append(b.point(point(u,v,side),uv))
    if i and j:
     face=(grid[-1][i-1],grid[-1][i],row[i],row[i-1])
     b.face(*(face if side>0 else face[::-1]),smooth=True)
   grid.append(row)
  return grid[0][:-1]+[r[-1] for r in grid[:-1]]+grid[-1][:0:-1]+[r[0] for r in grid[:0:-1]]
 lower=panel(-1)
 upper=panel(1)
 def xyz(i):
  x,y,z=b.v[i]
  return (x,-y,z)
 path=[xyz(i) for i in lower]
 normals=[]
 for i in range(len(path)):
  x,y,_=path[i-1]
  X,Y,_=path[(i+1)%len(path)]
  length=hypot(X-x,Y-y)
  normals.append(((Y-y)/length,(x-X)/length))
 # A rolled seam with a recessed stitch line on either side. Use the same
 # material slot as each movable instance, including the dark window throw.
 first=len(b.faces)
 prev=lower
 for radius,height in ((.0006,-.0021),(.002,-.0018),(.003,-.0009),(.0033,0),
                       (.003,.0009),(.002,.0018),(.0006,.0021)):
  row=[]
  for (x,y,z),(dx,dy) in zip(path,normals):
   row.append(b.point((x+dx*radius,y+dy*radius,z+height)))
  b.connect(prev,row)
  prev=row
 b.connect(prev,upper)
 # Cut the welt UV strip once, between the last and first edge.
 b.face_uv={}
 s=0.
 for i,p in enumerate(path):
  end=s+dist(p,path[(i+1)%len(path)])/repeat
  for j in range(8):
   t=j*.0013/repeat
   t1=(j+1)*.0013/repeat
   b.face_uv[first+j*len(path)+i]=((s,t1),(end,t1),(end,t),(s,t))
  s=end
loose_pillow(batches['Pillow'])
