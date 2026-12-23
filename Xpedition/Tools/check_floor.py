"""Offline clearance regression for the Xpedition movement plan, in cm. No editor needed."""
from pathlib import Path
from collections import deque
from math import ceil,hypot
import re
src=Path(__file__).resolve().parents[1]/'Plugins/TerraceMotion/Source/TerraceMotion/Private'
plan=(src/'Cabin.inl').read_text()
motion=(src/'TerracePlan.h').read_text()
radius=float(re.search(r'Radius=([.0-9]+)',motion)[1])
def rows(name):
 body=plan.split(name+'[]')[1].split('};')[0]
 return [tuple(map(float,s.split(','))) for s in re.findall(r'\{([^{}]+)\}',body)]
zones=rows('PerchObstacles')
views=rows('PerchViews')
def inside(x,y,z):
 x0,x1,y0,y1,h=z[:5]
 if len(z)>5 and z[5]:
  dx,dy=x+62,y+1252
  x,y=(dx+dy)*.7071067811865475,(dy-dx)*.7071067811865475
 return x0-radius<=x<=x1+radius and y0-radius<=y<=y1+radius
def free(x,y):
 return -680+radius<=x<=312-radius and abs(y)<=1534-radius and not any(inside(x,y,z) for z in zones)
def slide(anchor,delta):
 x,y=anchor
 assert free(x,y)
 n=max(1,ceil(hypot(*delta)/.8))
 u,v=(d/n for d in delta)
 for _ in range(n):
  if free(x+u,y+v):x+=u;y+=v
  else:
   if free(x+u,y):x+=u
   if free(x,y+v):y+=v
 return x,y
assert all(free(ex,ey) for x,y,a,ex,ey in views)
assert free(*views[2][:2])
assert all(not free(x,y) for x,y in [(150,-120),(227,0),(287,310),(-198,412),(-112,-1302),(-12,-1202),(-76,-529),(50,-1450),(0,0),(-148,0),(298,-530),(50,748),(21,-1321),(-469,-529)])
# Trace the connected component of the walkable floor with a 2 cm grid.
valid={(x,y) for x in range(-680,314,2) for y in range(-1534,1535,2) if free(x,y)}
q=deque([(-86,0)])
seen=set(q)
while q:
 x,y=q.popleft()
 for p in [(x+2,y),(x-2,y),(x,y+2),(x,y-2)]:
  if p in valid and p not in seen:seen.add(p);q.append(p)
for x,y in [(-610,-624),(-610,244),(-310,0),(140,-120),(0,576),(-178,-1236),(-300,-1460),(150,-1000),(-260,-530)]:assert (x,y) in seen,(x,y)
for *_,x,y in views:assert (2*round(x/2),2*round(y/2)) in seen,(x,y)
assert len(valid)==len(seen),(len(valid),len(seen))
# Simulate leaning 35 cm past the stop and moving tangentially, then away.
for x,y,dx,dy in [(-87,0,1,0),(-87,0,-1,0),(100,0,1,0),(241,309,1,0),(0,-660,0,-1),(-178,-1236,1,-1),(-202,-480,1,-1),(0,560,0,1),(140,275,0,1),(-510,244,-1,0),(-506,-624,0,1)]:
 a=slide((x,y),(dx*320,dy*320))
 b=slide(a,(dx*35,dy*35))
 c=slide(b,(dy*5-dx*2,dx*5-dy*2))
 assert free(*c) and hypot(c[0]-b[0],c[1]-b[1])>1.8,(a,b,c)
print(len(seen),'connected samples',len(zones),'exclusions',len(views),'exits, lean recovery passed')
