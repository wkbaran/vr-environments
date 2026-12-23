"""Sample the imported shoreline in Blender. Retain the knots for future mesh builds."""
from pathlib import Path
import bpy,sys,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
tools=Path(__file__).resolve().parent
sys.path.insert(0,str(tools))
bpy.ops.import_scene.fbx(filepath=str(tools/'SourcesV3/SM_HeadlandHQ.fbx'))
o=bpy.context.selected_objects[0]
assert o.name.startswith('SM_Headland')
# Replicate tideglass_v3.island_offset before sampling exposed surfaces.
from math import sin,cos
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)))
 return t*t*(3-2*t)
def deform(v):
 x,y,z=v.x-82,-v.y-141,v.z+11
 rise=max(0,z)
 swell=1+.07*(1-smooth(.4,3.8,abs(z-1.25)))+.055*sin(.62*y+.33*x)
 X=x*2.27*swell-.19*min(rise,16)+.14*y*1.73*swell
 Y=y*1.73*swell+.43*sin(x*.73+.11*rise)
 shoulder=smooth(1,11,rise)
 h=min(0,z)*1.32+rise*1.18-5.3*smooth(10,22,rise)-1.65*shoulder
 h+=shoulder*(.29*x-.16*y+.44*sin(.78*x+.49*y))
 u=X*.956-Y*.293
 cap=max(1.25,16.9-.036*(u-4)**2+.38*sin(.74*u)+.25*sin(Y))
 h=min(h,cap)-max(0,3-abs(h-cap))**2/12+.13*rise
 return (39+X,-128-Y,h-11)
for vert in o.data.vertices:
 if (vert.co.x-82)**2+(vert.co.y+141)**2<729:vert.co=deform(vert.co)
o.data.update()
bpy.context.view_layer.update()


bvh=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
from shorebreak import profiles
def radius_at(k,a,h):
 x,y,reach,*_=profiles[k]
 d=Vector((math.cos(a),-math.sin(a),0))
 p,n,index,t=bvh.ray_cast(Vector((x,-y,h-11))+d*reach,-d,reach)
 return reach-t if p else None
bands=[]
for k,(x,y,reach,start,end,count) in enumerate(profiles):
 band=[]
 for i in range(81):
  a=math.radians(start+(end-start)*i/80)
  r=radius_at(k,a,.45)
  assert r and .3<r<reach-.01,(k,i,r)
  if k<2:
   d=Vector((math.cos(a),-math.sin(a),0))
   p=bvh.ray_cast(Vector((10,-6,-10.55))+d*4.7,-d,4.7)[0]
   band.append((round(p.x,4),round(-p.y,4)))
  else:band.append((round(x+r*math.cos(a),4),round(y+r*math.sin(a),4)))
 bands.append(band)
 print('Arc',k,'mid',band[40],'largest gap',round(max(math.dist(a,b) for a,b in zip(band,band[1:])),2))
# Select contiguous lips. Reject cliffs with abrupt breaks across the strip or along the drop.
def route(k,angle,width,top,speed):
 columns=[]
 for i in range(13):
  a=math.radians(angle+width*(i/12-.5))
  points=[]
  for l in range(33):
   t=l/32
   h=top-(top+.68)*(.17*t+.83*t*t)
   radius=radius_at(k,a,h)
   if not radius:return
   if not l:start=radius
   free=start+speed*math.sqrt(2*(top+.68)/9.81)*t
   points.append(round(max(radius+.025,free+.014),4))
  columns.append(points)
 return (k,angle,width,top,columns)
routes=[route(*args) for args in [(1,98,10,1.04,.85),(1,113,7,.89,.98),(0,147,11,1.34,1.03),(0,186,8,1.14,.79),(0,201,8,1.0,.90),(0,235,9,.83,1.01)]]
for k,(x,y,reach,start,end,count) in enumerate(profiles[2:],2):
 taken=[]
 for slot in range(count):
  best=None
  for i in range(1,46):
   angle=start+(end-start)*i/46
   r=radius_at(k,math.radians(angle),.45)
   width=min(14,math.degrees(((.38 if k in (2,3,9,12) else .53)+.05*slot+.04*(k%3))/r))
   if any(abs(angle-old)<max(width*1.26,(end-start)*.19) for old in taken):continue
   top=[1.04,.89,1.34,1.14,1.,.83][(k+slot*5)%6]
   if k==10:top=.83
   if k in (2,3,9,12) and slot>1:top=.89
   trial=route(k,angle,width,top,.77+.09*((k+slot)%5))
   if not trial:continue
   cols=trial[-1]
   jump=max(abs(a-b) for col in cols for a,b in zip(col,col[1:]))
   lateral=max(abs(a-b) for c,d in zip(cols,cols[1:]) for a,b in zip(c,d))
   score=jump+1.35*lateral+.31*abs(i/46-(slot+.5)/count)
   if jump>.47 or lateral>.26:continue
   if not best or score<best[0]:best=(score,trial)
  if best:
   taken.append(best[1][1])
   routes.append(best[1])
 print('Outlets',k,[round(a) for a in taken])
 assert taken,k


import shorebreak
shorebreak.routes=routes
shorebreak.bands=bands
print('Measured contact knots',sum(map(len,bands)))
if '--write' in sys.argv:
 file=tools/'shorebreak.py'
 code=file.read_text()
 a=code.index('bands=');b=code.index('\n',a)
 code=code[:a]+'bands='+repr(bands)+code[b:]
 a=code.index('routes=');b=code.index(chr(10),a)
 file.write_text(code[:a]+'routes='+repr(routes)+code[b:])
v=[];f=[];uv=[]
def pt(x,y,z,m,w):
 v.append((x,-y,z));uv.append((m,1-w));return len(v)-1
def face(*ids):f.append(ids[::-1])
shorebreak.mesh(pt,face)
name='SM_SpindriftHQ'
mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
assert not mesh.validate() and min(p.area for p in mesh.polygons)>1e-9
obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
layer=mesh.uv_layers.new()
for l in mesh.loops:layer.data[l.index].uv=uv[l.vertex_index]
mesh.materials.append(bpy.data.materials.new(name))
dest=tools/'SourcesV3' if '--write' in sys.argv else tools.parent/'Saved/Tidal'
bpy.ops.export_scene.fbx(filepath=str(dest/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
print(len(v),len(f))

