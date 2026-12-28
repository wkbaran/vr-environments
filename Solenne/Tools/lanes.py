"""Solenne aerial routes. World metres, seconds, +X forward. Independent departure clocks."""
from math import atan2,degrees,dist,hypot,sin,pi
from bisect import bisect_right
from pathlib import Path
import json
# Each junction records the crossing time and ground velocity. Heights ease between fixes.
# The taxi is just below the perch. The high route is a distant express.
routes=[
('Saffron','Cab',5.,4.1,[
 (0,54,9,-8,2,12),(9,76,139,-4,3,11),(12,102,165,-2,13,0),(16,142,123,-1,1,-13),
 (24,131,2,-5,-2,-17),(30,130,-91,-7,0,-10),(34,104,-108,-8,-11,0),
 (39,61,-102,-11,-4,11),(46,49,-36,-10,0,15),(49,54,9,-8,2,12)]),
('Claret','Liner',10.,6.2,[
 (0,144,4,19,-2,-14),(8,128,-100,22,-1,-11),(14,100,-153,24,-8,0),(20,68,-112,21,-1,12),
 (30,74,28,15,2,13),(40,85,147,13,4,8),(44,120,163,16,9,0),(49,151,120,20,0,-13),(57,144,4,19,-2,-14)]),
('Parcel','Swift',-5.,3.2,[
 (0,72,28,-30,0,-19),(7,68,-101,-34,-1,-13),(11,53,-135,-36,-8,0),(15,33,-90,-38,-1,16),
 (22,45,55,-32,3,19),(27,48,125,-26,1,12),(30,66,149,-25,10,0),(33,81,120,-26,-1,-14),(38,72,28,-30,0,-19)]),
('Pearl','Pearl',-16.,4.1,[
 (0,165,19,48,0,17),(6,160,122,55,-1,16),(10,143,164,58,-10,0),(14,112,124,54,-2,-16),
 (21,100,30,45,0,-13),(27,103,-30,51,3,-7),(31,128,-46,62,9,0),(35,153,-30,62,4,8),(41,165,19,48,0,17)])]
# Seven residential floors below the first traffic pass.
drop=7*3.94
routes=[(name,mesh,phase,r,[(t,x,y,z-drop,vx,vy) for t,x,y,z,vx,vy in points]) for name,mesh,phase,r,points in routes]
def at(i,t):
 _,_,start,_,rows=routes[i]
 t=(t-start)%rows[-1][0]
 j=bisect_right([v[0] for v in rows],t)-1
 a,b=rows[j:j+2];span=b[0]-a[0];q=(t-a[0])/span
 p=[a[k]+(b[k]-a[k])*q*q*(3-2*q) for k in (1,2,3)]
 for k in range(2):p[k]+=span*q*(1-q)*((1-q)*a[k+4]-q*b[k+4])
 return tuple(p)
def velocity(i,t):
 return tuple((a-b)*2.5 for a,b in zip(at(i,t+.2),at(i,t-.2)))
def pose(i,t):
 x,y,z=at(i,t)
 vx,vy,vz=velocity(i,t)
 a=velocity(i,t-.68);b=velocity(i,t+.68)
 tilt=degrees(atan2(a[0]*b[1]-a[1]*b[0],a[0]*b[0]+a[1]*b[1]))
 bank=max(-19.,min(19.,tilt*hypot(vx,vy)*.057))
 return x,y,z,bank,degrees(atan2(vz,hypot(vx,vy)))*.48,degrees(atan2(vy,vx))
def samples(i,rate=5):
 last=None
 for k in range(rate*routes[i][4][-1][0]+1):
  *xyz,h=pose(i,k/rate)
  if last is not None:h+=360*round((last-h)/360)
  last=h
  yield k,(*xyz,h)
def snapshot(actors):
 """Record legacy architecture bounds from the loaded Solenne editor map."""
 import unreal as u
 obs={}
 for a in actors.get_all_level_actors():
  if not isinstance(a,u.StaticMeshActor) or not a.static_mesh_component.is_visible():continue
  label=a.get_actor_label().removeprefix('Solenne | ')
  o,b=a.get_actor_bounds(False)
  if o.x+b.x>1500 and o.x-b.x<26000 and abs(o.y)-b.y<27000 and o.z+b.z>-12000 and o.z-b.z<14000:
   obs[label]=[round(i/100.,2) for i in (o.x-b.x,o.x+b.x,o.y-b.y,o.y+b.y,o.z-b.z,o.z+b.z)]
 assert 'Boulevard' in obs and 'Marquee' in obs and 'Rotunda 002' in obs
 (Path(__file__).resolve().parents[1]/'Saved/sky_obstacles.json').write_text(json.dumps(obs,indent=1))
 return len(obs)
def check():
 obs=json.loads((Path(__file__).resolve().parents[1]/'Saved/sky_obstacles.json').read_text())
 # Instance hosts include empty pivots. Use tight envelopes around the installed modules.
 obs={k:v for k,v in obs.items() if k not in ('Marquee','Boulevard') and not k.startswith(('Fab ','Backdrop','CrossRain','Squall','Flight '))}
 obs['bays']=[81,113,-85,-52,-65,5];obs['terrace']=[147,176,-32,-6,-49,-29]
 specs=json.loads((Path(__file__).resolve().parents[1]/'Art/Airway/fleet.json').read_text())['meshes']
 result=[]
 for i,(title,model,start,r,rows) in enumerate(routes):
  assert specs[model][1]<r
  seq=list(samples(i));pts=[v[:3] for k,v in seq]
  assert dist(seq[0][1][:5],seq[-1][1][:5])<.0001 and abs(sin((seq[-1][1][5]-seq[0][1][5])*pi/360))<.0001
  speeds=[dist(a,b)*5 for a,b in zip(pts,pts[1:])]
  assert max(speeds)<26 and min(speeds)>4 and max(abs(a[1][5]-b[1][5]) for a,b in zip(seq,seq[1:]))<15
  clearance=min((hypot(max(l-x,x-h,0),max(b-y,y-f,0),max(d-z,z-u,0))-r,k) for x,y,z in pts for k,(l,h,b,f,d,u) in obs.items())
  print(title,'min/max m/s',round(min(speeds),1),round(max(speeds),1),'clearance',clearance,'nearest',round(min(hypot(*p) for p in pts),2))
  result.append(clearance[0])
 for i in range(4):
  for j in range(i):
   a=list(samples(i));b=list(samples(j))
   sep=min(dist(x[:3],y[:3]) for _,x in a for _,y in b)-routes[i][3]-routes[j][3]
   print('Independent lanes',i,j,round(sep,2))
   result.append(sep)
 assert min(result)>2
if __name__=='__main__':check()
