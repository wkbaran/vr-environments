"""Coastal joint sets, cascades and static exposure bake. Units are metres."""
from math import sin,cos,tau,pi
from random import Random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

def basalt(pt,face,bridge,coast,ground):
 r=Random(7823);u=r.uniform
 def column(x,y,z,h,w,b,angle,dip):
  n=r.randint(5,8);angles=[angle+(i+u(-.25,.25))*tau/n for i in range(n)]
  edges=[(w*cos(a)*u(.76,1.1),b*sin(a)*u(.81,1.09),u(-.12,.12)) for a in angles]
  for t,radius in ((-1,1.23),(-.38,1.04),(-.12,1),(-.038,.93),(0,.76)):
   loop=[]
   for dx,dy,dz in edges:
    q=radius*u(.96,1.035)
    loop.append(pt(x+dx*q+t*h*dip,y+dy*q+t*h*.066,z+h*t+.29*dx-.21*dy+w*dz,13,u(.62,.96)))
   if t>-1:bridge(prev,loop)
   prev=loop
  face(*loop)
 for i in range(270):
  x=u(4,104);s=u(-.75,9);z=ground(x,max(.02,s))+u(-.6,1.2)
  w=u(.38,1.7)

  for j in range(r.randint(2,5)):
   column(x+j*w*.63,coast(x)-s+u(-.28,.28),z+j*.21+u(-.4,.37),u(3,8),w,w*.8,.38,.19)
 for x,y,h,w in [(10,6,3,2),(25,1,4.4,3),(43,16,4.4,4),(70,11,4,4),(-8,9,3,3)]:
  for j in range(38):
   a=u(0,tau);t=u(.32,1.23)
   column(x+w*t*cos(a),y+w*t*sin(a),-11+h*(1.18-.87*t)+u(-.53,.64),h+2,u(.29,.95),u(.38,1),.4,.22)
 # Broken ridgeline beyond the sound, leaving a broad gap around the offshore stack.
 for i in range(108):
  a=.23+i*.0041;d=267+14*sin(a*62)+u(-7,7)
  z=-13+(sin(i*pi/108)**.64)*(12+6*sin(i*.14)+2.4*sin(i*.51)+u(-2,2))
  column(cos(a)*d,sin(a)*d,z,32,u(3,8),u(3,7),a,.31)

class Bake:
 def __init__(self):
  self.trees=[]
 def project(self,mesh,name,v,f):
  if name not in ('SM_HeadlandHQ','SM_HabitatHQ','SM_CanopyHQ'):return
  # Cache exposure on a short grid so adjacent leaflets share the same sky occlusion.
  self.trees.append(BVHTree.FromPolygons(v,f))
  step=.16 if 'Canopy' in name else .085 if 'Habitat' in name else .15
  coords=np.asarray(v,dtype=np.float32)
  cells,inv=np.unique(np.floor(coords/step).astype(np.int32),axis=0,return_inverse=True)
  inv=inv.reshape(-1)
  print('Sky visibility',name,len(cells),flush=True)
  rays=[Vector((cos(i*2.39996),sin(i*2.39996),.21+.195*i)).normalized() for i in range(9)]
  key=Vector((.46,-.76,.47)).normalized()
  sun=[(key+Vector((.083*cos(a),.062*sin(a),.07*sin(a)))).normalized() for a in (0,2.1,4.2)]
  casts=[tree.ray_cast for tree in self.trees]
  def hit(origin,d,radius):
   start=origin+d*(step*1.38)
   for cast in casts:
    if cast(start,d,radius)[0] is not None:return 1
   return 0
  vis=np.empty((len(cells),2),dtype=np.float32)
  for i,p in enumerate((cells+.5)*step):
   o=Vector(p)
   vis[i]=(1-sum(hit(o,d,8) for d in rays)/9,sum(hit(o,d,42) for d in sun)/3)
  idx=np.empty(len(mesh.loops),dtype=np.int32)
  mesh.loops.foreach_get('vertex_index',idx)
  mesh.uv_layers.new(name='Exposure').data.foreach_set('uv',vis[inv[idx]].ravel())
  mesh.uv_layers.active_index=0
  print('Exposure complete',name,vis.mean(axis=0),flush=True)
