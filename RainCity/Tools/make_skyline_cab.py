"""Run with background Blender. Low-slung electric shuttle, +X forward, in metres."""
import bpy, math
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
slots=['Hull','Coach','Glass','Cabin','Ice','Amber','Stop','Metal','Trim','Sign','Fan','Beacon']
verts=[];faces=[];indices=[];uvs=[]
def face(points,mat,uv=None):
 faces.append(tuple(range(len(verts),len(verts)+len(points))))
 indices.append(slots.index(mat));verts.extend(points)
 if uv is None and mat not in ('Sign','Cabin'):
  v=[Vector(p) for p in points]
  n=(v[1]-v[0]).cross(v[2]-v[0]).normalized()
  a=n.orthogonal().normalized();b=n.cross(a)
  uv=[(p.dot(a),p.dot(b)) for p in v]
 uvs.extend(uv or [(p[0],p[2]) for p in points])
def hull(rows,mat):
 # Rounded shoulders, recessed rocker and roof tumblehome.
 sections=[]
 for x,w,z,h,top in rows:
  pts=[(.0,z),(w*.68,z),(w*.83,z+(h-z)*.065),(w*.955,z+(h-z)*.19),(w*.995,z+(h-z)*.34),(w,z+(h-z)*.61),(w*.983,z+(h-z)*.83),(top+.48*(w-top),z+(h-z)*.955),(top,h),(0,h)]
  sections.append([(x,y,b) for y,b in pts+[(-y,b) for y,b in pts[-2:0:-1]]])
 face(sections[0][::-1],mat);face(sections[-1],mat)
 for a,b in zip(sections,sections[1:]):
  for j in range(len(a)):face([a[j-1],a[j],b[j],b[j-1]],mat)
def box(x,y,z,l,w,h,m):
 a=[(x+i*l/2,y+j*w/2,z-h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 b=[(X,Y,z+h/2) for X,Y,Z in a];face(a[::-1],m);face(b,m)
 for j in range(4):face([a[j-1],a[j],b[j],b[j-1]],m)
def rod(a,b,r,m):
 a=Vector(a);b=Vector(b);axis=(b-a).normalized()
 p=axis.orthogonal().normalized()*r;q=axis.cross(p)
 for j in range(8):
  u,v=[p*cos(i*pi/4)+q*sin(i*pi/4) for i in (j,j+1)]
  face([a+u,a+v,b+v,b+u],m)
def pod(x,y,profile):
 def point(j,r,h):return (x+r*cos(j*pi/28),y+r*sin(j*pi/28),h)
 for (a,z,_),(b,h,mat) in zip(profile,profile[1:]):
  for j in range(56):
   pts=[point(j,a,z),point(j+1,a,z),point(j+1,b,h),point(j,b,h)]
   face(pts,mat,[(u-x,v-y) for u,v,_ in pts])
# Split rear luggage bay, front crush section, inset belly.
hull([(-3.17,.73,-.34,.06,.61),(-2.9,.91,-.47,.18,.73),(-1.7,1,-.63,.18,.82),(1.24,1,-.64,.13,.82),(2.68,.85,-.46,.07,.67),(3.2,.64,-.27,.01,.5)],'Hull')
hull([(-3.21,.75,-.19,.18,.58),(-3.07,.91,-.21,.29,.73),(-2.62,1,-.19,.36,.82),(-1.89,1.078,-.23,.42,.9),(1.07,1.078,-.25,.41,.94),(2.14,1,-.21,.28,.82),(2.91,.91,-.16,.16,.72),(3.21,.73,-.12,.04,.59),(3.26,.58,-.09,-.025,.5)],'Coach')
hull([(-2.66,.805,.32,.405,.69),(-2.2,.91,.32,.64,.78),(-1.66,.988,.32,1.01,.76),(-1.26,1,.32,1.125,.76),(.54,1,.31,1.12,.78),(.98,.98,.31,1.0,.73),(1.94,.84,.24,.434,.71),(2.26,.73,.22,.302,.61)],'Glass')
hull([(-1.87,.74,.91,.952,.61),(-1.46,.825,1.026,1.14,.7),(-.97,.835,1.058,1.195,.66),(.61,.814,1.06,1.16,.7),(1.08,.731,.922,.986,.65)],'Coach')
hull([(-.87,.26,1.15,1.24,.15),(-.76,.27,1.15,1.315,.19),(.32,.27,1.145,1.30,.21),(.46,.22,1.15,1.21,.12)],'Trim')
box(-.19,0,1.318,.93,.43,.027,'Amber')
for s in (-1,1):
 # The faceted window seals pick up the blue rail highlights.
 def side(points,mat,flip=True):
  pts=[(x,s*y,z) for x,y,z in points]
  if s==1 and flip:pts.reverse()
  face(pts,mat)
 side([(-.72,.278,1.193),(.29,.278,1.193),(.29,.278,1.307),(-.72,.278,1.307)],'Sign')
 # Segmented, inset panoramic glazing, pillars and rubber seals.
 for u,v,l,r in [(-1.99,-.69,-1.51,-.73),(-.62,.14,-.63,.10),(.23,1.71,.21,.895)]:
  def panel():
   return [(u,1.028,.453),(v,1.028,.453),(r,1.014,.976),(l,1.014,.976)]
  side(panel(),'Cabin')
  rod((u,s*1.035,.45),(l,s*1.023,.984),.026,'Trim')
  rod((v,s*1.035,.45),(r,s*1.023,.984),.026,'Trim')
  rod((l,s*1.023,.988),(r,s*1.023,.988),.016,'Metal')
 rod((-2.08,s*1.021,.425),(1.77,s*1.021,.425),.028,'Metal')
 rod((.9,s*1.02,.99),(1.86,s*.943,.401),.038,'Coach')
 rod((-1.51,s*1.02,.99),(-2.18,s*.951,.398),.044,'Coach')
 box(-.36,s*1.08,.131,3.01,.021,.165,'Trim')
 for j in range(14):box(-1.28+j*.135,s*1.097,.136+(-1)**j*.031,.127,.016,.058,'Amber')
 for j in [-1.41,-.662,.179,1.025]:
  rod((j,s*1.084,-.176),(j,s*1.084,.316),.009,'Trim')
 for j in [-1.245,.377]:
  box(j,s*1.084,.278,.235,.028,.044,'Trim');box(j,s*1.103,.285,.187,.015,.013,'Metal')
 box(-.181,s*1.034,-.257,2.68,.055,.095,'Hull')
 box(-.181,s*1.069,-.247,2.45,.012,.021,'Ice')
 for j in range(7):
  box(-.99+j*.306,s*.999,-.412,.286,.028,.104,'Metal')
 for j in range(3):box(-.21,s*.999,-.38-.039*j,2.11,.043,.018,'Trim')
 for j in (-1.04,1.02):
  rod((j-.1,s*.58,-.59),(j+.08,s*.75,-.793),.067,'Metal')
  rod((j+.1,s*.58,-.59),(j+.08,s*.75,-.793),.046,'Trim')
 box(-.04,s*.75,-.788,2.74,.134,.093,'Hull')
 box(-.04,s*.75,-.836,2.38,.09,.011,'Metal')
 # Headlamp blades, tail lamps and rear heat exchangers.
 for j in range(3):
  box(3.18,s*(.375+j*.14),.006,.17,.122,.07,'Ice')
  box(-3.202,s*.53,.117-.088*j,.066,.495,.044,'Stop')
  box(-3.159,s*.458,-.214-.04*j,.058,.35,.024,'Metal')
 for j in range(5):
  box(-2.85+j*.085,s*.824,.302+j*.009,.044,.08,.036,'Trim')
 for x in (-2.27,2.11):
  y=s*1.462
  box(x,s*1.016,-.165,1.04,.64,.31,'Hull')
  pod(x,y,[(.485,-.502,''),(.565,-.505,'Ice'),(.633,-.467,'Metal'),(.692,-.38,'Hull'),(.722,-.32,'Metal'),(.727,-.29,'Ice'),(.727,-.112,'Trim'),(.719,-.061,'Metal'),(.694,.061,'Coach'),(.658,.111,'Coach'),(.558,.14,'Coach'),(.493,.123,'Metal'),(.461,.07,'Trim'),(.445,-.09,'Ice'),(.485,-.502,'Hull')])
  pod(x,y,[(.488,-.352,''),(.091,-.352,'Fan'),(.093,.018,'Trim'),(.446,.018,'Fan')])
  pod(x,y,[(.01,-.432,''),(.115,-.422,'Metal'),(.165,-.369,'Hull'),(.165,.027,'Trim'),(.104,.062,'Metal'),(.01,.062,'Hull')])
  for j in range(12):
   a=j*pi/6
   rod((x+.157*cos(a),y+.157*sin(a),-.394),(x+.51*cos(a+.18),y+.51*sin(a+.18),-.472),.012,'Metal')
   rod((x+.13*cos(a),y+.13*sin(a),.038),(x+.496*cos(a-.17),y+.496*sin(a-.17),.092),.013,'Metal')
  for j in range(24):
   a=j*pi/12
   rod((x+.728*cos(a),y+.728*sin(a),-.274),(x+.728*cos(a+.05),y+.728*sin(a+.05),-.109),.014,'Metal')
  for j in [-1,0,1]:
   box(x+j*.117,y+s*(.73-.009*abs(j)),-.183,.076,.027,.071,'Amber')
  d=1 if x>0 else -1
  box(x+d*.719,y,-.148,.038,.357,.082,'Ice' if d>0 else 'Stop')
  box(x,y+s*.584,.139,.12,.076,.043,'Beacon')
for j in range(9):
 box(-1.23+.308*j,0,-.637,.262,1.122,.068,'Trim')
 box(-1.23+.308*j,0,-.676,.052,.994,.018,'Metal')
box(-3.239,0,.101,.03,1.31,.022,'Stop')
box(3.246,0,-.058,.041,1.287,.024,'Ice')
m=bpy.data.meshes.new('SM_SkylineCabV3');m.from_pydata(verts,[],faces);m.update()
for name in slots:m.materials.append(bpy.data.materials.new(name))
for f,i in zip(m.polygons,indices):f.material_index=i
layer=m.uv_layers.new()
for loop in m.loops:
 u,v=uvs[loop.vertex_index];layer.data[loop.index].uv=(u,1-v)
o=bpy.data.objects.new(m.name,m);bpy.context.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
out=Path(__file__).parent/'nocturne_sources'
bpy.ops.export_scene.fbx(filepath=str(out/(o.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
print(o.name,len(m.polygons))
