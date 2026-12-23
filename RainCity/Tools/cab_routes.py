"""Air taxi timetable, metres and seconds. Local +X is the nose, +Y is starboard."""
from math import atan2,degrees,sqrt,hypot,sin,cos,pi,dist
from bisect import bisect_right
# Each route is a closed cubic spline, with explicit velocity at every waypoint.
# The two routes occupy separate altitude bands when over the basin.
PERIOD=154
PHASE=(33,117)
PADS=((197,-347,-197),(195,347,-132))
def route(i):
 s=1-2*i
 x,y,z=PADS[i]
 h=z+1.57
 return [
 (0, x,y,h,0,0,0),(15,x,y,h,0,0,0),
 (20,x+4,y+s*2,h+6,2,s,1.8),
 (27,230,-s*310,-180+66*i,6,9*s,1+1*i),
 (37,276+i*25,-s*151,-158+40*i,0,18*s,1.1-2*i),
 (44,251+25*i,-s*39,-148.5+15.5*i,-2.2,12*s,.48-1.1*i),
 (47.5,249+26*i,0,-148.1+13.5*i,1.2,11*s,-.35-.75*i),
 (54,292+29*i,s*100,-164+14*i,12,20*s,-3),
 (65,531+48*i,s*313,-220+30*i,29,11*s,-5),
 (78,907+75*i,s*328,-279+61*i,22,-10*s,-2),
 (91,1043+60*i,s*5,-303+78*i,-5,-34*s,0),
 (104,874+48*i,-s*390,-276+94*i,-23,-20*s,3),
 (117,516+36*i,-s*488,-231+82*i,-26,5*s,3),
 (129,281,-s*409,h+9,-12,8*s,1),
 (136,219,-s*363,h+7,-5,3.6*s,-.9),
 (142,x+3,y-s*2,h+3,-1.5,1*s,-1.16),
 (146,x,y,h,0,0,0),(PERIOD,x,y,h,0,0,0)]
def location(i,t):
 t=t%PERIOD;rows=route(i);idx=bisect_right([v[0] for v in rows],t)-1
 a,b=rows[idx:idx+2];span=b[0]-a[0];f=(t-a[0])/span
 return tuple(a[k]+(b[k]-a[k])*f*f*(3-2*f)+span*f*(1-f)*((1-f)*a[k+3]-f*b[k+3]) for k in [1,2,3])
def pose(i,t):
 t=t%PERIOD;s=1-i*2
 p=location(i,t)
 # Turn in place only after landing. Use a filtered tangent on the flying portion.
 a,b=location(i,t-.42),location(i,t+.42)
 vx,vy,vz=[(q-v)/.84 for q,v in zip(b,a)]
 speed=hypot(vx,vy)
 yaw=degrees(atan2(vy,vx))
 if t<15.5 or t>=145.5:
  f=max(0,min(1,(t-3)/9)) if t<15.5 else 0
  yaw=s*(146-119*f*f*(3-2*f))
 elif t<20:
  f=(t-15.5)/4.5
  yaw=s*27+(yaw-s*27)*f*f*(3-2*f)
 pitch=degrees(atan2(vz,max(1,speed)))*.42*min(1,speed/7)
 ax,ay=[(a[k]+b[k]-2*p[k])/(.42*.42) for k in (0,1)]
 bank=degrees(atan2((vx*ay-vy*ax)/max(speed,2),9.81))*.52*min(1,speed/8)
 return (*p,bank,pitch,yaw)
def samples(i,rate=4):
 # Use unwrapped Euler angles so yaw never flips through 360 on a turn.
 last=None
 for k in range(PERIOD*rate+1):
  *xyz,yaw=pose(i,k/rate+PHASE[i])
  if last is not None:yaw=last+(yaw-last+180)%360-180
  last=yaw
  yield k,(*xyz,yaw)
def verify():
 import basin_extension as ext
 L=ext.bl.load()
 stats={}
 for i in range(2):
  data=[v for k,v in samples(i,20)]
  def near(p):return dist(p[:3],(200,0,-148.65))
  st={'nearest_m':min(map(near,data)),'peak_mps':max(dist(a[:3],b[:3])*20 for a,b in zip(data,data[1:])),
  'max_turn_dps':max(abs(a[5]-b[5])*20 for a,b in zip(data,data[1:])),
  'ridge_clearance_m':min(z-ext.height(L,x,y) for x,y,z,*_ in data),
  'other_cab_m':min(dist(p[:3],location(1-i,k/20+PHASE[1-i])) for k,p in enumerate(data))}
  assert st['nearest_m']>46 and st['other_cab_m']>40 and st['ridge_clearance_m']>12
  assert dist(data[0][:5],data[-1][:5])<.001 and abs(sin((data[0][5]-data[-1][5])*pi/360))<.001
  stats[i]=st
 return stats
if __name__=='__main__':print(verify())
