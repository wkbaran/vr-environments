"""Vaulted canopy, called from perch.py. All dimensions are in deck metres."""
def vault(x,y):
 return 3.06+.30*(1-(y/3.12)**2)+.045*sin(x*.65)
def eave(y):
 # Retain the outboard corners over the hanging plants and both side gutters.
 t=min(1,max(0,(abs(y)-.64)/1.74))
 return 2.88-.30*(y/3.12)**2-.56*(1.-t*t*(3.-2.*t))
downlights=[(x,y) for y in (-1.21,1.21) for x in (-2.,-.32,1.38)]
if ceiling:
 (out/'recesses.json').write_text(json.dumps([[x,y,vault(x,y)] for x,y in downlights]))
def axis(lo,hi,locations):
 edges=[lo]+[a+d for a in locations for d in (-.094,.094)]+[hi]
 vals=[]
 for j,(a,b) in enumerate(zip(edges,edges[1:])):
  count=1 if j%2 else math.ceil((b-a)/.15)
  vals.extend(a+(b-a)*i/count for i in range(count))
 return vals+[hi]
xs=axis(-3.52,2.32,[-2.,-.32,1.38])
ys=axis(-3.06,3.06,[-1.21,1.21])
def shell(name,low,high,scale):
 b=batches[name]
 def location(x,y):
  t=max(0,(x-1.55)/.77)
  return (x+t*(eave(y)-2.32)+scale*(2*t-1),y*(1+scale/3.06))
 def surface(x,y,h):
  x,y=location(x,y)
  return b.point((x,y,vault(x,y)+h))
 bottom=[[surface(x,y,low) for y in ys] for x in xs]
 top=[[surface(x,y,high) for y in ys] for x in xs]
 for i in range(len(xs)-1):
  for j in range(len(ys)-1):
   def cell(grid):return [grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]]
   b.face(*cell(top),smooth=True)
   x,y=(xs[i]+xs[i+1])*.5,(ys[j]+ys[j+1])*.5
   if name!='Timber' or not any(abs(x-u)+abs(y-v)<.001 for u,v in downlights):
    b.face(*cell(bottom)[::-1],smooth=True)
    continue
   # A real opening. Bridge each straight edge to a circular eighth-turn pair.
   corners=cell(bottom)
   def ring(batch,r,h):
    pts=[]
    for k in range(40):
     a=tau*k/40-3*pi/4
     X=x+r*cos(a);Y=y+r*sin(a)
     pts.append(batch.point((X,Y,vault(X,Y)+h)))
    return pts
   lip=ring(b,.069,0)
   for k in range(4):
    m=k*10
    for q in range(m,m+10):
     b.face(corners[(k+(q>=m+5))%4],lip[q],lip[(q+1)%40],smooth=True)
    b.face(corners[k],lip[m+5],corners[(k+1)%4],smooth=True)
   # Split the normals at the bore so its vertical wall cannot shade the flat timber.
   b.connect(ring(b,.069,.09),lip,False)
   metal=batches['Metal']
   prev=None
   for radius,z in [(.073,.001),(.073,-.001),(.071,-.003),(.059,-.003),(.057,-.001),(.055,.006),(.044,.019),(.041,.021),(.041,.026)]:
    row=ring(metal,radius,z)
    if prev:metal.connect(row,prev)
    prev=row
   glass=batches['Glow']
   glass.face(*ring(glass,.042,.022)[::-1])
 def rim(grid):
  return [row[0] for row in grid]+grid[-1][1:]+[row[-1] for row in grid[-2::-1]]+grid[0][-2:0:-1]
 b.connect(rim(bottom),rim(top),False)
shell('Timber',0,.124,0)
shell('Stone',.124,.34,.049)
# Close the wall head with a curved fillet tucked behind the timber slats.
for j in range(48):
 y0=-2.50+5*j/48;y1=y0+5/48
 def seam(x,y):return (x,y,vault(x,y)+.016)
 b=batches['Timber']
 def edge(x,y):
  return b.point((x,y,2.985)),b.point(seam(x,y))
 a,h=edge(-3.226,y0);c,k=edge(-3.226,y1)
 d,l=edge(-3.052,y1);e,m=edge(-3.052,y0)
 b.face(e,d,l,m);b.face(c,a,h,k)
 if j==0:b.face(a,e,m,h)
 if j==47:b.face(d,c,k,l)
# Leave two smooth channels for the lamps. Terminate the battens at a shadow reveal.
for i in range(45):
 y=-2.94+i*.133
 if abs(abs(y)-1.21)<.138:continue
 end=eave(y)-.09
 pts=[(-3.41+(end+3.41)*j/32,y) for j in range(33)]
 path_tube('Timber',[(x,y,vault(x,y)-.008) for x,y in pts],.012,10)
for side in (-1,1):
 for x,y,r,z in [(-2.93,side*2.45,.105,3.01),(1.32,side*2.45,.058,3.02)]:
  box('Metal',x,y,z,r*2,r*2,vault(x,y)+.025-z,.018,bevel=.006,n=5)
# Concealed hanging troughs and short links to the canopy.
for x,y in [(1.70,-2.39),(2.23,2.32),(-2.86,2.01),(-2.79,-1.99)]:
 box('Metal',x,y,2.98,.55,.32,.088,.118,bevel=.016,n=7)
 for dx in (-.175,.175):tube('Metal',(x+dx,y,3.05),(x+dx,y,vault(x+dx,y)+.02),.009,n=10)
