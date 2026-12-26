"""Check the full ferry corridor in Blender after exporting atrium.py."""
from pathlib import Path
import bpy,numpy as np
p=Path(__file__).resolve().parents[1]
with bpy.data.libraries.load(str(p/'Art/Verdant.blend')) as (src,dst):dst.scenes=['Verdant']
ship=next(o for o in dst.scenes[0].objects if o.name.startswith('SM_Shuttle'))
assert ship.dimensions.y<46 and ship.dimensions.x<21 and ship.dimensions.z<18
# Sweep the measured extremities, including the 3.15 m vertical heave.
for v in ship.data.vertices:
 x,y,z=v.co
 assert 177<189+x<201 and abs(y)<23 and 10+3.15<23+z<43-3.15
print('FERRY ENVELOPE',tuple(round(x,3) for x in ship.dimensions))
hits=[]
for o in dst.scenes[0].objects:
 if o.name[3:].split('.')[0] in ('Sky','Mist','Shuttle','Spray','Drizzle'):continue
 m=o.data
 pts=np.empty(len(m.vertices)*3,dtype='f')
 m.vertices.foreach_get('co',pts)
 pts=pts.reshape(-1,3)*[1,-1,1]
 if not (pts[:,0]>130).any():continue
 m.calc_loop_triangles()
 idx=np.empty(len(m.loop_triangles)*3,dtype='i')
 m.loop_triangles.foreach_get('vertices',idx)
 tris=pts[idx.reshape(-1,3)]
 margin=.85 if o.name.split('.')[0] in ('SM_Crown','SM_Banyan','SM_Liana') else 0.
 hi,lo=tris.max(axis=1)+margin,tris.min(axis=1)-margin
 # Bound the entire swept hull, with margin for bobbing and vanes.
 b=(hi[:,0]>177)&(lo[:,0]<201)&(hi[:,2]>10)&(lo[:,2]<43)&(lo[:,1]<753)&(hi[:,1]>-753)
 if b.any():hits.append((o.name,int(b.sum())))
assert not hits,hits
print('PASS: clear transit and approaches')
