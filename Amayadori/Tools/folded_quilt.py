"""Double the quilt over the actual 153 mm daybed back. All distances in metres."""
from pathlib import Path
import bpy,math,json
from math import pi,sin,cos,sqrt
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Tailor'
out.mkdir(parents=True,exist_ok=True)
scene=bpy.data.scenes.new('Daybed quilt')
bpy.context.window.scene=scene
materials={'FoldedQuilt':(.26,.21,.14),'Linen':(.105,.134,.139)}
exec((root/'Tools/shapes.py').read_text())
room=(root/'Tools/room.py').read_text()
exec(room[room.index('def export('):room.index('plants=[]')])
b=batches['FoldedQuilt']
back=-3.13
top=.770
radius=min(.026,.153*.12)  # shapes.box limits bevel to 12% of depth
flat=.153-2*radius
half=flat/2
# A soft return over each top bevel, with a longer drop behind the seat.
arc=pi/2*radius
N=112
M=104
def axis(s):
 if s<0:return back+.0765,top-radius+s,1.,0.
 if s<arc:
  a=s/radius
  return back+half+radius*cos(a),top-radius+radius*sin(a),cos(a),sin(a)
 if s<arc+flat:return back+half-(s-arc),top,0.,1.
 if s<2*arc+flat:
  a=(s-arc-flat)/radius
  return back-half-radius*sin(a),top-radius+radius*cos(a),-sin(a),cos(a)
 return back-.0765,top-radius-(s-2*arc-flat),-1.,0.
def point(i,j,layer,face):
 u=i/N
 v=j/M
 front=.167-.022*layer+.011*cos(5*u)+.004*sin(17*u+layer)
 rear=.257-.013*layer+.015*sin(5*u+.32)+.004*cos(20*u)
 L=front+rear+flat+2*arc
 # Spend enough rows on each bend to preserve the radius.
 q=v*4
 if q<1:s=(q-1)*front
 elif q<1.5:s=(q-1)*2*arc
 elif q<2.5:s=arc+(q-1.5)*flat
 elif q<3:s=arc+flat+(q-2.5)*2*arc
 else:s=flat+2*arc+(q-3)*rear
 x,z,nx,nz=axis(s)
 drop=max(0.,-s,s-flat-2*arc)
 fall=drop/.26
 y=-.096+(.608-.012*layer)*(u-.5)+.008*layer+.012*(v-.5)+.004*sin(9*v+u)+.002*sin(21*v+8*u)
 w=min(u,1-u)*.608
 hem=min(w,s+front,L-(s+front))
 puff=min(1.,max(0.,(hem-.011)/.008))
 t=(s+front)/L
 # Diamond channels are sculpted. Continuous UVs carry the parallel
 # woven border and the needlework through both rounded corners.
 loft=(abs(sin(pi*(u*7+t*7))*sin(pi*(u*7-t*7))))**.55
 d=(y+.4)/.608
 folds=(.011+.005*sin(17*d+.5)+.004*cos(33*d+3*v)+.002*sin(69*d-4*v))*fall**1.7
 thickness=.009+.0022*cos(5*v+12*u)**2+.0054*loft*puff if layer else .0102+.0012*loft*puff
 bevel=.0029*(1.-min(1.,hem/.006))**2
 offset=.0022+folds+layer*.0121+.0008*cos(12*d+v*4)+(.0016+.0014*sin(30*u+v*8))*fall
 if face:offset+=thickness-bevel
 else:offset+=bevel
 return (x+nx*offset,y,z+nz*offset),(u,t)
shells=[]
for layer in (0,1):
 start=len(b.faces)
 loops=[]
 for face in (0,1):
  rows=[]
  for j in range(M+1):
   row=[b.point(*point(i,j,layer,face)) for i in range(N+1)]
   if j:
    for i in range(N):
     ids=[rows[-1][i],rows[-1][i+1],row[i+1],row[i]]
     b.face(*(ids if face else ids[::-1]),smooth=True)
   rows.append(row)
  loops.append(rows[0]+[r[-1] for r in rows[1:]]+rows[-1][-2::-1]+[r[0] for r in rows[-2:0:-1]])
 # Independent UVs for the thickness of the binding at the perimeter.
 inner,outer=loops
 for j,a in enumerate(inner):
  i=(j+1)%len(inner)
  ids=(a,inner[i],outer[i],outer[j])
  pts=[]
  for idx,tex in zip(ids,[(j*.009,0),((j+1)*.009,0),((j+1)*.009,.011),(j*.009,.011)]):
   x,y,z=b.v[idx]
   pts.append(b.point((x,-y,z),tex))
  b.face(*pts)
 shells.append(BVHTree.FromPolygons(b.v,b.faces[start:]))
print('Between folds',len(shells[0].overlap(shells[1])))
# Validate against the same bevel geometry and seat height as the shell.
layout=json.loads((root/'Planning/layout.json').read_text())
seat=layout['daybed']
box('Linen',back,-.60,.33,.153,1.985,.44,.054,0,.026,2)
box('Linen',-2.74,-.6,.347,.6096,1.9304,seat['top_cm']/100-.347,.058,0,.033,2)
support=batches['Linen']
hits=BVHTree.FromPolygons(b.v,b.faces).overlap(BVHTree.FromPolygons(support.v,support.faces))
print('Quilt vs upholstery',len(hits),'minimum z',min(v[2] for v in b.v))
if hits: print('Overlap bounds',[(min(t),max(t)) for t in zip(*(b.v[idx] for i,_ in hits for idx in b.faces[i]))])
assert not hits and not shells[0].overlap(shells[1])
obj=b.object()[0]
obj.data.calc_tangents()
assert all(l.bitangent.length>.99 for l in obj.data.loops)
obj.data.free_tangents()
stats={}
export(obj,'FoldedQuilt')
print(stats)
