"""Build one reusable canopy from the exact emitted trunk centrelines."""
from pathlib import Path
import bpy,math,json,random
from mathutils import Vector
from math import pi,sin,cos,tau,sqrt
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Tailor'
scene=bpy.data.scenes.new("Amayadori canopy")
bpy.context.window.scene=scene
materials={'Canopy':(.045,.10,.051),'Sky':(.062,.14,.185)}
exec((root/'Tools/shapes.py').read_text(encoding='utf-8-sig'))
room=(root/'Tools/room.py').read_text(encoding='utf-8-sig')
exec(room[room.index('def export('):room.index('plants=[]')])
b=batches['Canopy']
stems=json.loads((out/'leaders.json').read_text())
Z=Vector((0,0,1))
for stem in stems:
 path=list(map(Vector,stem['path']))
 top=path[-1]
 height=top.z-path[0].z
 r=stem['radius']
 gen=random.Random(round(stem['seed']*1000000))
 U=gen.uniform
 # Match the actual straight sections of the upper leader, including its lean.
 def where(t):
  alt=path[0].z+height*t
  for p,q in zip(path,path[1:]):
   if alt<=q.z:return p.lerp(q,(alt-p.z)/(q.z-p.z))
  return top
 near=path[0].xy.length<14.
 # Close even the broadest cut end and continue it into a leading shoot.
 ring=[]
 for i in range(9):
  a=tau*i/9
  ring.append(b.point(top+Vector((cos(a),sin(a),0))*(r*.387)-Z*.062,(.25,.1)))
 tip=b.point(top+Z*(.35+r),(.25,.9))
 for i in range(9):b.face(ring[i-1],ring[i],tip,smooth=True)
 b.face(*ring[::-1])
 width=min(2.55,.81+r*5.2)*U(.87,1.22)
 base=max(min(.68,5.45/height),U(.38,.55))
 distance=height*(1-base)
 count=(29 if near else 19)+int(r*21)
 phase=U(0,tau)
 for i in range(count):
  t=i/(count-1)
  frac=base+(1-base)*t
  origin=where(frac)
  theta=phase+i*2.4+U(-.33,.33)
  forward=Vector((cos(theta),sin(theta),0))
  side=Vector((-forward.y,forward.x,0))
  length=width*(1-.81*t**1.65)*U(.75,1.16)
  spread=length*U(.245,.415)
  lift=length*U(-.22,.14)+.54*t**4
  bank=U(-.48,.48)
  hue=1+int(U(0,14))
  def point(s,v):
   axis=origin+forward*(length*v)+Z*(v*lift-.115*length*sin(pi*v))
   wing=spread*(.075+.925*sin(v*pi*.97)**.72)
   p=axis+side*(s*wing)+Z*(wing*(s*bank-.42*abs(s)))
   return b.point(p,(hue+.5+.47*s,v))
  # Smaller lateral sprays overlap the crown lower down and break the
  # broad silhouette into branchlets of differing droop and reach.
  if near and t<.68:
   for sign in (-1,1):
    at=U(.21,.47)
    stem=origin+forward*(length*at)+Z*(at*lift-.115*length*sin(pi*at))
    tip=stem+forward*length*U(.28,.57)+side*spread*sign*U(1.36,1.91)-Z*U(.12,.46)
    axis=tip-stem
    transverse=axis.cross(Z).normalized()*axis.length*.29
    row=None
    for frac2 in (0,.5,1):
     left=stem+axis*frac2-Z*.116*sin(frac2*pi)
     points=[b.point(left+transverse*j*(1 if frac2==.5 else .125),(hue+.5+.47*j,frac2)) for j in (-1,1)]
     if row:b.face(*row,*points[::-1])
     row=points
  last=None
  for v in ((0,.28,.67,1.) if near else (0,.54,1.)):
   row=[point(k,v) for k in (-1,0,1)]
   if last:
    for j in (0,1):b.face(last[j],row[j],row[j+1],last[j+1],smooth=True)
   last=row
stats={}
export(b.object()[0],'Canopy')
# The former three-sided background was open above. Extend the sky
# behind its returns, well clear of the tallest tree on all three stands.
exec(room[room.index('def B('):room.index('def oval(')])
B('Sky',88,0,-8,.2,180,46)
for y in (-88,88):B('Sky',28,y,-8,122,.2,46)
B('Sky',28,0,36.6,122,180,.2)
export(batches['Sky'].object()[0],'Sky')
stats['stems']=len(stems)
(out/'canopy.json').write_text(json.dumps(stats))
print('CANOPY',stats)
