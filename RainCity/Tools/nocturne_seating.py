"""Meter-scale linen shells with a sewn edge, and an areca with individual leaflets."""
import bpy,math,random
from pathlib import Path
from math import sin,cos,exp,pi,sqrt
from mathutils import Vector
out=Path(__file__).parent/'nocturne_sources'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def write(name,verts,faces,split):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
 for label in ['Field','Edge']:m.materials.append(bpy.data.materials.new(label))
 for i,f in enumerate(m.polygons):f.use_smooth=True;f.material_index=int(i>=split)
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
 print(name,len(faces))
def shell(name,kind):
 v=[];f=[];n=46 if kind==2 else 36
 idx={};rng=random.Random(222+kind);r=[.19,.26,.21][kind]
 darts=[[(rng.uniform(-.92,.92),rng.uniform(-.47,.47),rng.uniform(.064,.124),rng.uniform(.20,.57)) for _ in range(9)] for i in range(4)]
 def pos(x,y,z):
  a=Vector((x,y,z));b=Vector(tuple(max(-1+r,min(1-r,t)) for t in a));a=b+(a-b).normalized()*r
  d=(1-x*x)*(1-y*y)
  a.z*=1+[.085,.28,.65][kind]*d
  a.z-=.075*exp(-4*(x*x+y*y))*(1 if not kind else 0)
  a.z+=.024*sin(5*x+3*y)*z+.024*sin(8*y-4*x+2.3*kind)
  if kind==2:
   a.z*=.46+.47*d+.12*min(1-abs(x),1-abs(y))
   a.x*=1-.098*(1-y*y);a.y*=1-.105*(1-x*x)
   a.z+=.19*x*x+.04*y-.07*sin(3*y+2*x)
  for j,(u,w) in enumerate([(x,1-y),(y,1+x),(x,1+y),(y,1-x)]):
   if w>.84:continue
   for t,s,bw,len0 in darts[j]:
    q=(u-t-w*s-.072*w*sin(6*w+4*t))/bw
    if abs(q)>3:continue
    a.z-=z*(1-1.32*q*q)*exp(-q*q-(w/len0)**2)*[.044,.070,.113][kind]
  a.x+=.017*sin(y*5+2*z)+.009*sin(12*y+3*x);a.y+=.025*sin(x*4+y+z)+.012*cos(x*13)
  a.z*=[.94,.85,.8][kind]
  return a*.5
 for axis in range(3):
  for sign in (-1,1):
   grid={}
   for i in range(n+1):
    for j in range(n+1):
     q=[0]*3;q[axis]=n*int(sign>0);q[(axis+1)%3]=i;q[(axis+2)%3]=j;key=tuple(q)
     if key not in idx:idx[key]=len(v);v.append(pos(*(2*t/n-1 for t in q)))
     grid[i,j]=idx[key]
     if i*j:
      face=[grid[i-1,j-1],grid[i,j-1],grid[i,j],grid[i-1,j]]
      f.append(face[::sign])
 split=len(f)
 for h in ([0] if kind==2 else [-.65,.65]):
  loop=[]
  for u,w in [(1,0),(0,1),(-1,0),(0,-1)]:
   for i in range(n):
    t=2*i/n-1;loop.append(pos(u-t*w,w+t*u,h))
  offset=len(v)
  for i,c in enumerate(loop):
   right=(loop[(i+1)%len(loop)]-loop[i-1]).normalized().cross(Vector((0,0,1))).normalized()
   for j in range(6):
    ang=2*pi*j/6;v.append(c+right*.004*cos(ang)+Vector((0,0,.011*sin(ang))))
    k=offset+i*6;l=offset+((i+1)%len(loop))*6
    f.append([k+j,l+j,l+(j+1)%6,k+(j+1)%6])
 # Smooth the high-frequency ridges, preserving the sewn cord.
 neighbors=[set() for _ in range(split+2)]
 for face in f[:split]:
  for i,p in enumerate(face):neighbors[p].update([face[i-1],face[(i+1)%4]])
 for _ in range(5):
  v[:len(neighbors)]=[v[i].lerp(sum((v[k] for k in ids),Vector())/len(ids),.65) for i,ids in enumerate(neighbors)]
 write(name+'Soft',v,f,split)
for i,k in enumerate(['DeepSeat','Bolster','Sateen']):shell('SM_'+k,i)
rng=random.Random(324);v=[];f=[];stems=[]
for i in range(23):
 a=i*2.399+sin(i)*.26;d=Vector((cos(a),sin(a),0));w=Vector((-sin(a),cos(a),0));z=Vector((0,0,1))
 height=rng.uniform(.95,1.66);span=rng.uniform(.37,1.06);droop=span*rng.uniform(.58,1.02)
 def path(t):return d*(.085+span*t**1.48)+z*(height*(1.5*t-.5*t*t)-droop*t**4)+w*(.065*sin(t*5))
 stems.append([path(i/19) for i in range(20)])
 for j in range(19):
  for side in [-1,1]:
   t=.35+.033*j+rng.uniform(-.009,.009);p=path(t);length=(.065+.26*sin(t*pi))*rng.uniform(.85,1.15)
   base=len(v);lateral=d*.75-w*side*.34+z*(.35-t)
   for k in range(6):
    s=k/5;mid=p+(w*side*.84+d*.45+z*(1-t))*length*s-z*length*1.23*s*s
    width=.019*(.04+sin(s*pi*.94)**.6)*(1-.58*t)
    for l in [-1,0,1]:v.append(mid+lateral*width*l+z*(width*.43*(1-abs(l))))
    if k:
     for l in [0,1]:
      b=base+k*3+l;f.append([b-3,b-2,b+1,b])
split=len(f)
for stem in stems:
 for i,p in enumerate(stem):
  k=len(v)
  for j in range(5):
   v.append(p+Vector((cos(j*2*pi/5),sin(j*2*pi/5),0))*(.009-i*.00038))
   if i:f.append([k+j-5,k+(j+1)%5-5,k+(j+1)%5,k+j])
write('SM_Areca',v,f,split)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Terrace.blend'))
