"""Lightweight opaque outer stand, plus infill at grazing window angles."""
from pathlib import Path
import bpy,math,json,random
from mathutils import Vector
from math import pi,sin,cos,tau,sqrt
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Tailor'
scene=bpy.data.scenes.new("Amayadori outer slopes")
bpy.context.window.scene=scene
materials={'Ridge':(.045,.10,.051)}
exec((root/'Tools/shapes.py').read_text(encoding='utf-8-sig'))
room=(root/'Tools/room.py').read_text(encoding='utf-8-sig')
exec(room[room.index('def export('):room.index('plants=[]')])
src=(root/'Tools/wet_meshes.py').read_text()
exec(src[src.index('def ramp('):src.index('# Retain')])
exec(src[src.index('def soil('):src.index('def patch(')])
b=batches['Ridge']
rng=random.Random(7801)
U=rng.uniform
def cedar(x,y,h,r):
 seed=U(0,1)
 base=soil(x,y)-.55
 lean=U(-.014,.014)
 drift=U(-.014,.014)
 def pt(v,rad,a,kind):
  return b.point((x+rad*cos(a)+v*lean,y+rad*sin(a)+v*drift,base+v),(kind+seed*.95,v/h))
 # Bake only the outer silhouette of each tree toward the room. The
 # entire window is under 9 degrees wide from this distance. A folded
 # centre retains depth, independent of view and eye, with no alpha.
 phi=math.atan2(-y,-x-2.30)
 left=phi-pi/2
 right=phi+pi/2
 b.face(pt(0,r,left,0),pt(0,r,right,0),pt(.94*h,r*.34,right,0),pt(.94*h,r*.34,left,0))
 for k in range(3):
  frac=.51+.139*k+U(-.07,.06)
  apex=pt(h*min(1.05,frac+.325),0,0,1)
  spread=(1-.20*k)*min(2.38,h*.15)
  # Same branch samples and placements as the full volume study.
  samples=[(h*(frac+U(-.074,.06)),spread*U(.44,1.15)) for j in range(10)]
  l=pt(samples[0][0],max(samples[0][1],samples[1][1]),left,1)
  c=pt(samples[4][0]+h*.032,spread*.65,phi,1)
  rgt=pt(samples[7][0],max(samples[7][1],samples[9][1]),right,1)
  b.face(l,c,apex)
  b.face(c,rgt,apex)
n=0
for i in range(3610):
 x=U(-27,83)
 y=U(-83,83)
 dist=math.hypot(x,y)
 if dist<28 or (dist<38 and rng.random()>.31):continue
 if sin(.26*x+.17*y)+cos(.31*y-.15*x)>1.13 and rng.random()<.69:continue
 cedar(x,y,U(8,21)+2.1*sin(.34*y+.11*x),U(.11,.45))
 n+=1
# Fill under the rotated, reused stands where their local grade rises
# above the central terrain. Match the exact diameter at each butt.
stems=json.loads((out/'leaders.json').read_text())
joins=0
for sign in (-1,1):
 a=math.radians(sign*74)
 for tree in stems:
  X,Y,z=tree['path'][0]
  x=3.60+X*cos(a)-Y*sin(a)
  y=sign*6.95+X*sin(a)+Y*cos(a)
  ground=soil(x,y)
  if x<.1 or z<ground-.16:continue
  r=tree['radius']
  rings=[]
  for v,rad in ((ground-.44,1.89*r),(z,1.53*r),(z+.24,1.01*r)):
   ring=[b.point((x+rad*cos(j*tau/9),y+rad*sin(j*tau/9),v),(.32,.05)) for j in range(9)]
   if rings:b.connect(rings[-1],ring)
   rings.append(ring)
  joins+=1
stats={}
obj=b.object()[0]
mesh=obj.data
# UV1 drives hue, height and leaf/trunk selection. UV0 must have area
# on every triangle so Unreal can construct a proper tangent frame.
traits=mesh.uv_layers.new(name='TreeTraits',do_init=True)
surface=mesh.uv_layers[0]
for poly in mesh.polygons:
 uv=((0.,0.),(1.,0.),(1.,1.),(0.,1.))
 for i,idx in enumerate(poly.loop_indices):
  traits.data[idx].uv=b.uv[mesh.loops[idx].vertex_index]
  surface.data[idx].uv=uv[i]
mesh.uv_layers.active_index=0
surface.active_render=True
mesh.calc_tangents(uvmap=surface.name)
for tri in mesh.loop_triangles:
 a0,a1,a2=(surface.data[i].uv for i in tri.loops)
 assert abs((a1-a0).cross(a2-a0))>.99
assert all(l.bitangent.length>.99 and l.tangent.length>.99 for l in mesh.loops)
print('RIDGE tangent check',len(mesh.loop_triangles),len(mesh.loops))
mesh.free_tangents()
export(obj,'Ridge')
stats.update(outer=n,joins=joins)
(out/'ridge.json').write_text(json.dumps(stats,indent=2))
print(stats)
