"""Blender 5.3, factory startup. Bake cedar interception and a window-side evergreen."""
import bpy, math, json, random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,tau
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Throughfall'
out.mkdir(exist_ok=True)
scene=bpy.data.scenes.new('Throughfall')
bpy.context.window.scene=scene
materials=dict(Drizzle=(.31,.44,.51),Evergreen=(.11,.06,.03))
exec((root/'Tools/shapes.py').read_text())
room=(root/'Tools/room.py').read_text()
exec(room[room.index('def export('):room.index('plants=[]')])
stats={}
def trace(keys):
 verts=[];faces=[]
 for key in keys:
  bpy.ops.object.select_all(action='DESELECT')
  bpy.ops.import_scene.fbx(filepath=str(root/'Saved/Tailor'/('SM_'+key+'.fbx')),use_anim=False)
  ob,=bpy.context.selected_objects
  assert ob.dimensions.x>10
  base=len(verts)
  for v in ob.data.vertices:
   x,y,z=ob.matrix_world@v.co
   verts.append((x,-y,z))
  faces.extend(tuple(i+base for i in f.vertices) for f in ob.data.polygons)
  ob.select_set(False)
 return BVHTree.FromPolygons(verts,faces)
cedars=trace(['Sprays','Canopy'])
bank=trace(['Bog'])
rng=random.Random(19171)
U=rng.uniform
rain=batches['Drizzle']
meta=[]
counts=[0,0]
for i in range(6600):
 x=1.13+10.1*rng.random()**1.45
 y=U(-3.3-x*.88,3.05+x*.86)
 soil=bank.ray_cast((x,y,8),(0,0,-1),12)[0]
 if not soil:continue
 bottom=max(.05,soil.z+.036)
 hit=cedars.ray_cast((x,y,bottom),(0,0,1),21)[0]
 # Leaves intercept most of the direct paths. Sparse holes in masked fans
 # admit some ordinary rain. Shorter falls originate on the lowest surface.
 drip=hit is not None and rng.random()<.83
 high=min(6.4,hit.z) if drip else 6.4
 if high-bottom<.48:continue
 counts[int(drip)]+=1
 top=hit.z if drip else high
 phase=U(.001,.999)
 seed=U(.001,.999)
 # Cross two ribbons. Corner coordinates stay independent of per-path attributes.
 for axis in range(2):
  ids=[]
  for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
   ids.append(rain.point((x+axis*a*.002,y+(1-axis)*a*.002,top+b*.01),
                         (axis*2+(a+1)/2,(b+1)/2)))
   meta.append(((phase,seed),(bottom,top if drip else -top)))
  rain.face(*ids)
# Root below the flat bank. Multiple leaning stems with a lower, spreading side.
sprigs=[]
for i,(x,y,z) in enumerate([(.94,.79,1.58),(1.12,1.24,1.80),(.81,1.66,1.48),(.81,.50,1.25),(1.23,1.02,1.39)]):
 p=Vector((1.02,1.19,.08))
 elbow=p.lerp(Vector((x,y,z)),.53)+Vector((.064,-.05,.08))
 apex=Vector((x,y,z))
 tube('Evergreen',p,elbow,.017,.010,9)
 tube('Evergreen',elbow,apex,.011,.003,8)
 for j in range(8):
  t=j/8
  joint=elbow.lerp(apex,t)
  a=2.4*j+i*1.7
  r=U(.19,.37)*(1.-.68*t)
  tip=joint+Vector((r*cos(a),r*sin(a),U(.048,.175)))
  tube('Evergreen',joint,tip,.006,.0025,7)
  sprigs.append([rng.choice('ABCD'),*[round(v*100,3) for v in tip],U(-180,180),U(1.47,2.05)])
for key,batch in batches.items():
 obj,_=batch.object()
 if key=='Drizzle':
  for k in range(2):
   layer=obj.data.uv_layers.new(name='Path'+str(k))
   for loop in obj.data.loops:
    u,v=meta[loop.vertex_index][k]
    layer.data[loop.index].uv=(u,1-v)
  obj.data.uv_layers.active_index=0
 else:
  obj.data.uv_layers.new(name='Tree')
 export(obj,key)
assert sum(counts)>6000 and min(counts)>250
print('FOREST PATHS',counts,stats)
(out/'paths.json').write_text(json.dumps(dict(direct=counts[0],drips=counts[1],sprigs=sprigs,stats=stats),indent=2))
