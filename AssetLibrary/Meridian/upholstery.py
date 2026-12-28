"""Seat cushions with a welt set into the seam. The flat crown and full envelope
are the support dimensions in layout.py. Compress only the edge of the cloth."""
def upholstery(x,y,w,d,h):
 b=batches['Linen']
 perimeter=[]
 # Include samples along the straight runs for puckering near the welt.
 radius=.064
 for k in range(4):
  angle=k*pi/2
  cx=(w/2-radius)*(1 if k in (0,3) else -1)
  cy=(d/2-radius)*(1 if k<2 else -1)
  for j in range(10):
   a=angle+pi*j/20
   perimeter.append((cx+radius*cos(a),cy+radius*sin(a),cos(a),sin(a)))
  a=angle+pi/2
  span=(w if k%2==0 else d)-2*radius
  n=2*math.ceil(span/.024)
  for j in range(n):
   perimeter.append((cx+radius*cos(a)-span*j/n*sin(a),cy+radius*sin(a)+span*j/n*cos(a),cos(a),sin(a)))
 def pt(i,z,cut):
  px,py,nx,ny=perimeter[i]
  s=px*1.02+py+.14*x
  t=math.exp(-abs(z-.43)*48) if .307<z<h-.003 else 0.
  roll=.56+.24*sin(17*s)+.19*cos(36*s)
  crease=(.5+.5*sin(107*s+19*z+2*sin(s*24)))**5
  # Ease the cover into the piping and vary the tension near the rounded ends.
  limit=min(1.,max(0.,(h-.003-z)/.032))
  pull=(.5+.5*cos(68*s+8*sin(s*8)+27*(z-.43)))**7
  inward=cut+t*(.0014+.0054*roll*crease)+limit*pull*.0021*math.exp(-abs(z-.43)*16)
  dz=t*(.0015*sin(s*18)+.0011*cos(s*8))
  return (x+px-nx*inward,y+py-ny*inward,z+dz)
 # Eliminate FBX slivers from the nearly collinear perimeter samples.
 # The underside is flat. Use a regular grid for the very shallow crown.
 def crown(row):
  X,Y=w/2-radius,d/2-radius
  nx,ny=(2*math.ceil(a/.012) for a in (X,Y))
  assert len(row)==40+2*(nx+ny)
  grid=[]
  for j in range(ny+1):
   v=2*j/ny-1
   line=[]
   for i in range(nx+1):
    u=2*i/nx-1
    z=h-.0016*(u**4+v**4-u**4*v**4)
    line.append(b.point((x+X*u,y+Y*v,z)))
    if i and j:b.face(grid[-1][i-1],grid[-1][i],line[i],line[i-1],smooth=True)
   grid.append(line)
  sides=[grid[-1][::-1],[r[0] for r in reversed(grid)],grid[0],[r[-1] for r in grid]]
  ring=row+[row[0]]
  t=0
  for side in sides:
   for i in range(10):
    b.face(ring[t],ring[t+1],side[0],smooth=True)
    t+=1
   for a,c in zip(side,side[1:]):
    b.face(ring[t],ring[t+1],c,a,smooth=True)
    t+=1
  assert t==len(row)
 def cap(row,z):
  centre=b.point((x,y,z))
  for i,start in enumerate(row):b.face(centre,start,row[(i+1)%len(row)])
 last=None
 for z,cut in [(.307,.027),(.31,.016),(.318,.006),(.329,.0015),(.353,0),(.39,0),(.419,.001),(.427,.0037),(.43,.005),(.433,.0037),(.447,.0004),(.456,0),(h-.022,.003),(h-.012,.008),(h-.006,.018),(h-.0035,.031),(h-.0019,.047)]:
  row=[b.point(pt(i,z,cut)) for i in range(len(perimeter))]
  if last:b.connect(last,row)
  else:cap(row[::-1],z)
  last=row
 crown(last)
 # A continuous sewn cord follows each pucker instead of an intersecting solid.
 b=batches['Twill'];last=None
 for i,(_,_,nx,ny) in enumerate(perimeter):
  px,py,pz=pt(i,.43,.0013)
  ring=[b.point((px+.0023*nx*cos(a),py+.0023*ny*cos(a),pz+.0023*sin(a))) for a in [j*tau/8 for j in range(8)]]
  if last:b.connect(ring,last)
  else:first=ring
  last=ring
 b.connect(first,last)


 # Short, recessed lengths of flax saddle stitch return around the corners.
 for i in range(0,len(perimeter),1):
  if perimeter[i][2]<.65:continue
  j=(i+1)%len(perimeter)
  A=Vector(pt(i,.438,-.00028));D=Vector(pt(j,.438,-.00028))-A
  for q in [0,.5]:
   tube('Thread',A+q*D,A+(q+.30)*D,.00038,n=4)
