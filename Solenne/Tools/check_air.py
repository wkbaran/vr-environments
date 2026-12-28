"""Run on Art/Outlook/Outlook.blend in background Blender."""
import bpy,runpy
from mathutils.bvhtree import BVHTree
from pathlib import Path
r=runpy.run_path(str(Path(__file__).with_name('lanes.py')))
clear=[]
for ob in bpy.data.objects:
 if ob.type!='MESH' or not ob.name.startswith('SM_'):continue
 tree=BVHTree.FromPolygons([(v.co.x,-v.co.y,v.co.z) for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons])
 for i,(title,_,_,radius,rows) in enumerate(r['routes']):
  best=min((tree.find_nearest(pt[:3])[3]-radius,k*.2) for k,pt in r['samples'](i))
  print(ob.name,title,'clearance and time',best)
  clear.append(best[0])
assert len(clear)==8 and min(clear)>2
