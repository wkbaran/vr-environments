"""Run in a fresh background Blender process after exporting atrium.py.
Check the entire lift trip in shaft coordinates, including both guide shoes.
"""
import bpy, math
import numpy as np
from pathlib import Path

root=Path(__file__).resolve().parents[1]
with bpy.data.libraries.load(str(root/'Art/Verdant.blend')) as (src,dst):
 dst.scenes=['Verdant']
scene=dst.scenes[0]
a=math.atan2(15.,318.)
c,s=math.cos(a),math.sin(a)
def local(obj):
 pts=np.empty(len(obj.data.vertices)*3,dtype='f')
 obj.data.vertices.foreach_get('co',pts)
 return (pts.reshape(-1,3)-[318,-15,0])@np.array([[c,-s,0],[-s,-c,0],[0,0,1]])

# The first panel in promenade is the car body, followed by four shoes.
# Project each box through the full shader offset without sampling time.
car=local(next(o for o in scene.objects if o.name.startswith('SM_Lift')))
assert car.shape==(40,3)
boxes=[]
for group in car.reshape(-1,8,3):
 low=group.min(axis=0)-[.01,.01,67.41]
 high=group.max(axis=0)+[.01,.01,82.21]
 boxes.append((low,high))

def intersects(tris,low,high):
 # Separating axes of a triangle and an axis-aligned box.
 mask=((tris.min(axis=1)<high)&(tris.max(axis=1)>low)).all(axis=1)
 t=tris[mask]-(high+low)*.5
 if not len(t):return 0
 r=(high-low)*.5
 edge=t-np.roll(t,1,axis=1)
 def overlap(n):
  interval=(t*n[:,None,:]).sum(axis=2)
  d=abs(n)@r
  return (interval.min(axis=1)<d)&(interval.max(axis=1)>-d)
 keep=overlap(np.cross(edge[:,0],edge[:,1]))
 for d in np.eye(3):
  for e in range(3):keep &=overlap(np.cross(edge[:,e],d))
 return int(keep.sum())

hits=[]
for o in scene.objects:
 if o.name.startswith(('SM_Lift','SM_Drizzle')):continue
 pts=local(o)
 m=o.data
 m.calc_loop_triangles()
 idx=np.empty(len(m.loop_triangles)*3,dtype='i')
 m.loop_triangles.foreach_get('vertices',idx)
 tris=pts[idx.reshape(-1,3)]
 amplitudes=None
 if o.name.split('.')[0] in ('SM_Crown','SM_Banyan','SM_Liana'):
  layer=m.uv_layers['VineBend'].data
  uv=np.empty(len(layer)*2,dtype='f')
  layer.foreach_get('uv',uv)
  assert 0.<=uv[::2].min() and uv[::2].max()<=45.
  indices=np.empty(len(m.loop_triangles)*3,dtype='i')
  m.loop_triangles.foreach_get('loops',indices)
  amplitudes=uv[::2][indices.reshape(-1,3)].max(axis=1)*.01
 # Cull triangles once for all five tests.
 nearby=((tris.min(axis=1)<[-23.,-15.,86.])&(tris.max(axis=1)>[-30.,-22.,-71.])).all(axis=1)
 tris=tris[nearby]
 if amplitudes is not None:amplitudes=amplitudes[nearby]
 for i,(low,high) in enumerate(boxes):
  test=tris
  if i and o.name.startswith('SM_Loggia'):
   # Only the two vertical guide rails should engage the shoes.
   test=tris[np.ptp(tris[:,:,2],axis=1)<169.]
  # cm amplitude is bounded separately along/across wind and vertically.
  # Include the car yaw and independent fan flutter.
  if amplitudes is not None:
   flutter=np.array([.105,.30,.032]) if o.name.startswith('SM_Crown') else np.array([.01,.026,.02])
   n=0
   for limit in np.unique(amplitudes):
    margin=flutter+np.array([.425,1.02,.047])*limit
    n+=intersects(test[amplitudes==limit],low-margin,high+margin)
  else:n=intersects(test,low,high)
  if n:hits.append((o.name,i,n))
assert not hits,hits
print('PASS: lift body and four shoes, -67.4 to 82.2 metres')
