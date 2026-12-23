"""Scenery around the survey. Keep the canonical buildings, street centerlines and Slate River free."""
import sys,math,random
from collections import defaultdict,Counter
from pathlib import Path
import basin_layout as bl
from math import sin,cos,hypot,radians,ceil
def height(L,x,y):
 origin=L['coordinate_origin']
 return bl.terrain_height(L,origin['x']+max(-6000,min(6000,y))*.1,origin['y']-(x+2.05)*.1) if abs(y)<6000 and x<4450 else -1000.
def roads(L):
 for r in L['roads']:
  yield r['id'],r['width_m'],[bl.world(L,a,b,max(r['elevation_m'],bl.terrain_height(L,a,b)+1.8)) for a,b in r['points']]
def line(L):
 # New hillside viaduct in front of the first row of mapped buildings.
 # Follow the ridge contour and tuck both portals into the flanks.
 pts=[]
 for i in range(-154,155):
  y=i*35.;x=1080+99*sin(y*.0026)+50*cos(y*.005+.41)+.000012*y*y
  x-=max(0,abs(y)-3700)*.31
  z=-743+26*sin(y*.0019+.45)+.000005*y*y
  pts.append((x,y,z))
 return pts
def generate(L):
 rng=random.Random(39712);uni=rng.uniform
 grid=defaultdict(list);out=[]
 def cells(x,y,r):
  for i in range(math.floor((x-r)/150),math.floor((x+r)/150)+1):
   for j in range(math.floor((y-r)/150),math.floor((y+r)/150)+1):yield i,j
 def mark(x,y,a,b):
  for ij in cells(x,y,max(a,b)):grid[ij].append((x,y,a,b))
 def clear(x,y,a,b):
  return all(abs(x-u)>=a+s or abs(y-v)>=b+t for ij in cells(x,y,max(a,b)) for u,v,s,t in grid[ij])
 def ext(a,b,yaw):
  u,v=abs(cos(radians(yaw))),abs(sin(radians(yaw)))
  return (a*u+b*v)*.5,(a*v+b*u)*.5
 for b in L['buildings']:
  x,y,_=bl.world(L,b['x'],b['y']);d,w=ext(b['depth']*10,b['width']*10,b['rotation'])
  mark(x,y,d+3,w+3)
 for h in L['landmarks']:
  x,y,_=bl.world(L,h['x'],h['y']);r=h.get('width_m',40)*.66+12
  mark(x,y,r,r)
 river=[bl.world(L,*p) for p in L['river']['points']]
 for ident,w,pts in list(roads(L))+[('viaduct',43,line(L)),('river',460,river)]:
  for a,b in zip(pts,pts[1:]):
   n=max(1,ceil(math.dist(a,b)/22))
   for i in range(n+1):
    x,y=[a[k]+(b[k]-a[k])*i/n for k in [0,1]]
    mark(x,y,w*.52+8,w*.52+8)
 def add(kind,x,y,d,w,yaw,h):
  a,b=ext(d,w,yaw)
  if not clear(x,y,a+3,b+3):return
  z=height(L,x,y);distance=hypot(x-200,y)
  if distance<580:return
  if z>-960:
   # Allow the hill to hide the uphill face but keep a stable, visible roof.
   if h<.42*d:h=.42*d+12
   if distance<1900:h=min(h,(-150-z)-distance*.255)
   if h<22:return
  mark(x,y,a+2,b+2)
  bottom=min([height(L,x+i*a,y+j*b) for i in [-1,1] for j in [-1,1]]+[z])-8
  if abs(y)>5880:bottom=-1015
  out.append((kind,x,y,bottom,d,w,yaw,z+h))
 # Eastern and western continuations, including towers along both shoulders.
 for side in [-1,1]:
  for row in range(8):
   y=side*(5600+row*530+uni(0,230));x=-3800
   while x<9200:
    w=uni(202,427);d=uni(145,442);x+=d*.63+uni(45,145)
    h=uni(570,1720)+sin(x*.002+side)*258+row*65
    add('outer',x,y+uni(-119,119),d,w,uni(-13,13),h)
    x+=d*.51
  for j in range(3):
   for i in range(29):
    x=-4800+i*509+uni(-90,90);y=side*(10200+j*1120+uni(-260,260))
    h=uni(1070,2920)+sin(x*.0017)*350
    out.append(('horizon',x,y,-1070,uni(320,790),uni(370,810),uni(-8,8),h-1000))
  for i in range(950):
   y=side*uni(2650,7400);x=uni(230,5270);d=uni(72,187);w=uni(86,236)
   h=uni(135,730)*(.65+.35*sin(y*.004+side))+.075*abs(y)
   if y*side<3800:h*=.46
   if x<1700:h*=.62
   add('shoulder',x,y,d,w,uni(-9,9),h)
 # Stepped neighborhoods below the lookout, medium-height infill and smaller shops.
 for count,lo,hi,dx,dy in [(3600,54,108,4700,4850),(7400,26,60,3730,3740)]:
  for i in range(count):
   x=uni(430,dx);y=uni(-dy,dy)
   cell=math.floor(x/360)*35+math.floor(y/530)
   yaw=6*sin(cell*3.33)+3
   d,w=uni(lo,hi),uni(lo,hi)*uni(.79,1.34)
   h=uni(.48,1.84)*min(d,w)*(.91+.30*cos(cell*6.96))
   if x<1580:h*=1.39
   if x>3150:h*=.65
   add('steps' if x<1600 else 'infill',x,y,d,w,yaw,h)
 return out
if __name__=='__main__':
 L=bl.load();out=generate(L)
 print(Counter(p[0] for p in out),min(hypot(p[1]-200,p[2]) for p in out))
 print([(round(y),round(x),round(z-height(L,x,y)))for x,y,z in line(L)[::10]])
