"""Blender 5.3 background only. Fan of areca fronds with folded, tapered pinnae."""
import bpy, math, random
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi
assert bpy.app.background
out=Path(__file__).resolve().parent/'nocturne_sources'
bpy.ops.wm.read_factory_settings(use_empty=True)
Z=Vector((0,0,1))
def make(seed,name):
 rng=random.Random(seed); U=rng.uniform
 v=[];f=[];uv=[];stalk=[]
 def pt(p,x,y):
  v.append(p);uv.append((x,y));return len(v)-1
 for i in range(21):
  a=2.39996*i+U(-.23,.23)
  d=Vector((cos(a),sin(a),0)); b=Z.cross(d)
  age=(i+.5)/21
  lift=1.65-.43*age+U(-.13,.14)
  reach=(.19+.88*age**.72)*U(.83,1.08)
  bow=U(.45,.74)*age+.03
  turn=U(-.2,.2); twist=U(-.45,.45)
  cluster=Vector((.061*cos(i%4*pi/2),.061*sin(i%4*pi/2),0))
  def spine(t):
   return cluster+d*(reach*t**1.56)+b*(turn*t*t+.028*sin(t*6))+Z*(lift*(1.31*t-.31*t*t)-bow*t**3.6)
  stalk.append([spine(t/30) for t in range(31)])
  start=U(.27,.42)
  for side in [-1,1]:
   n=rng.randint(14,21)
   for j in range(n):
    t=start+(.99-start)*(j+U(.05,.77))/n
    p=spine(t)
    tangent=(spine(t+.002)-spine(t-.002)).normalized()
    outwards=(b*side+Z*(twist*side+.16*sin(j*.66)+.23)).normalized()
    axis=(outwards*U(.73,1.05)+tangent*(.32+.98*t*t)).normalized()
    widthdir=(tangent-axis*tangent.dot(axis)).normalized()
    length=(.073+.258*sin((t-.11)*pi)**.82)*U(.76,1.21)*(1-.26*t**5)
    width=U(.010,.022)*(1-.44*t**3)
    sag=U(.41,.98)*(.64+age*.52)
    kink=U(-.2,.2)
    for k in range(8):
     s=k/7
     mid=p+length*(axis*s-Z*(sag*s**2.35)+widthdir*(kink*s**2))
     w=width*(.02+sin(pi*s**.78)**.72)
     for l in (-1,0,1):
      ix=pt(mid+w*(l*widthdir+Z*(.31*(1-abs(l))+l*.44*sin(4*s+5*t))),.5+.5*l,s)
      if k and l>-1:
       face=[ix-4,ix-3,ix,ix-1]
       f.append(face if side<0 else face[::-1])
 split=len(f)
 for points in stalk:
  for i,p in enumerate(points):
   t=(points[min(i+1,30)]-points[max(i-1,0)]).normalized()
   side=t.cross(Vector((1,0,0))).normalized()
   normal=t.cross(side)
   for j in range(7):
    theta=j*2*pi/6
    k=pt(p+(.001+.010*(1-i/30)**1.5)*(side*cos(theta)+normal*sin(theta)),j/6,i/30)
    if i and j:f.append([k-8,k-7,k,k-1])
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 for label in ('Blade','Stem'):m.materials.append(bpy.data.materials.new(name+label))
 layer=m.uv_layers.new(name='Folds')
 for loop in m.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 for face in m.polygons:face.material_index=int(face.index>=split);face.use_smooth=True
 assert not m.validate()
 obj=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(obj)
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
 bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
 print(name, len(f)*2, tuple(obj.dimensions))
make(3584,'SM_ArecaBay')
make(2817,'SM_ArecaRain')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'RainPalms.blend'))
