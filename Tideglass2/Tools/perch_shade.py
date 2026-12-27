"""Short-range contact occlusion for fixed parts of the lounge."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from math import sin,cos
import numpy as np
def prepare(batches):
 verts=[];faces=[]
 for key,b in batches.items():
  if key in ('Bolster','Glass','Flame','Glow','GutterWater','Ember'):continue
  off=len(verts);verts.extend(b.v);faces.extend([tuple(i+off for i in f) for f in b.faces])
 return BVHTree.FromPolygons(verts,faces)
def bake(tree,mesh,batch):
 if batch.name not in ('Timber','Stone','Sage','Linen','Rug','Throw','Seam','Ceramic','Fern','Metal'):return
 dirs=[Vector((cos(i*2.4),sin(i*2.4),.19+.14*i)).normalized() for i in range(13)]
 cache={};data=[]
 for xyz in batch.v:
  key=tuple(round(a*85) for a in xyz)
  if key not in cache:
   pt=Vector(xyz);total=0
   for ray in dirs:
    d=tree.ray_cast(pt+ray*.008,ray,.54)[3]
    if d is not None:total+=(1-d/.54)**1.4
   cache[key]=1-.77*total/len(dirs)
  data.append((cache[key],0))
 idx=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',idx)
 mesh.uv_layers.new(name='Ambient').data.foreach_set('uv',np.array(data,dtype=np.float32)[idx].ravel())
 mesh.uv_layers.active_index=0
 print('Contact bake',batch.name,len(cache),flush=True)
