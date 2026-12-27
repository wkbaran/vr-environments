"""Blender background build of the upper basalt spurs. Metres, game Y faces out to sea."""
import bpy, math, random
from pathlib import Path
from mathutils import noise, Vector
from math import cos, sin, exp, pi
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
art=Path(__file__).resolve().parents[1]/'Art'
noise.seed_set(1481)
g=random.Random(129)
def n(x,y,z):return noise.noise(Vector((x,y,z)),noise_basis='PERLIN_NEW')
def sm(a,b,v):
 t=max(0.,min(1.,(v-a)/(b-a)))
 return t*t*(3.-2.*t)
def height(y,controls):
 for i,((a,h),(b,k)) in enumerate(zip(controls,controls[1:])):
  if y<=b:
   t=(y-a)/(b-a)
   c=controls[max(0,i-1)];d=controls[min(i+2,len(controls)-1)]
   return h+(k-h)*t*t*(3-2*t)+(b-a)*t*(1-t)*((1-t)*(k-c[1])/(b-c[0])-t*(d[1]-h)/(d[0]-a))
 return controls[-1][1]
verts=[];faces=[];uv=[];light=[]
def point(x,y,z,u,v,exposure):
 verts.append((x,-y,z));uv.append((u,1-v));light.append((exposure,.83-.13*exposure))
 return len(verts)-1
# Round the shoulders back inland, recess damp clefts and cant individual columns.
def spur(x0,controls,foot,lean,phase):
 start,end=controls[0][0],controls[-1][0]
 ny=round((end-start)*2.05);nz=72
 for j in range(ny+1):
  row=[]
  s=(j+g.uniform(-.19,.19) if 0<j<ny else j)/ny
  base=start+(end-start)*s
  blend=sm(0,.18,s)*sm(0,.18,1-s)
  ztop=height(base,controls)+blend*(2.1*n(.27*base,phase,3)+.82*n(1.03*base,.8,phase)+.48*n(1.97*base,phase,.2))
  for i in range(nz+1):
   t=(i+g.uniform(-.19,.19) if 0<i<nz else i)/nz
   z=foot+(ztop-foot)*t
   y=base+lean*(ztop-z)+1.03*n(base*.09,z*.11,phase)+.66*n(base*.18,z*.28,phase)
   # Mixed joint spacing with a common dip. Recesses open into the face.
   q=y+.16*z+.78*n(y*.119,z*.11,phase)
   joint=n(q*.29,z*.048,phase+7)+.26*n(.91*q,z*.18,phase)
   block=n(.095*y,z*.064,phase+2)
   split=sm(.15,.52,joint)
   strata=n(y*.135,(z+.27*y)*.42,phase)
   bend=5.4*sm(.84,1.,t)+14.*(1.-sm(0.,.33,t))+17.*(1.-blend)
   x=x0+bend+blend*(3.4*block+1.23*joint+.78*split+1.03*strata+.92*n(.38*y,z*.24,phase)+.20*n(y*1.82,z*.94,phase))
   z+=blend*(.86*block+.49*joint+.21*strata)
   sky=.56+.14*t+.12*strata-.27*split
   row.append(point(x,y,z,base*.09,t*3.,sky))
   if i and j:faces.append((prev[i-1],row[i-1],row[i],prev[i]))
  prev=row
# The two hidden ends of each return dive inside existing rock.
spur(89,[(-57,45),(-47,65),(-41,73),(-36,75),(-31,71),(-27,69),(-21,66),(-17,58),(-11,40)],30,-.10,1.45)
spur(113,[(-47,50),(-36,74),(-30,78),(-23,82),(-17,83),(-14,81),(-10,80),(-5,70),(-1,48)],31,-.057,4.73)
spur(147,[(-35,60),(-26,87),(-17,98),(-10,106),(-4,104),(2,103),(7,99),(12,98),(16,91),(19,80),(21,63),(24,49)],37,.059,9.15)
mesh=bpy.data.meshes.new('SM_Upland')
mesh.from_pydata(verts,[],faces);mesh.update()
assert not mesh.validate()
for key,arr in [('Surface',uv),('Exposure',light)]:
 layer=mesh.uv_layers.new(name=key)
 for loop in mesh.loops:layer.data[loop.index].uv=arr[loop.vertex_index]
mesh.uv_layers.active_index=0
for f in mesh.polygons:f.use_smooth=True
obj=bpy.data.objects.new(mesh.name,mesh)
bpy.context.collection.objects.link(obj)
obj.select_set(True);bpy.context.view_layer.objects.active=obj
bpy.ops.export_scene.fbx(filepath=str(art/'SM_Upland.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
print('Upland',len(verts),len(faces),min(p[2] for p in verts))
