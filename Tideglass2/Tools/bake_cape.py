"""Background Blender bake. Run build_cape_mask.cmd first. Never edits the source scene."""
import bpy, numpy as np, json, subprocess, runpy
from pathlib import Path
assert bpy.app.background
root=Path(__file__).resolve().parents[1]
art=root/'Art'
out=art/'Visible'
out.mkdir(exist_ok=True)
work=root/'Saved/CapeBake'
deform=runpy.run_path(str(root/'Tools/island.py'))['deform']
rocks={'Banks','Upland','HeadlandHQ'}
plants={'Foreshore','CanopyShared','Thrift'}
names=['Skyport','HeadlandHQ','Banks','Upland','Residences','Buttresses','Foreshore','Thrift','CanopyShared']
def get(arr,field,n,dtype=np.float32):
 data=np.empty((len(arr),n),dtype)
 arr.foreach_get(field,data.ravel())
 return data
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def posed(key,m,v):
 q=v.copy()
 q[:,1]*=-1
 if key in rocks or key=='CanopyShared':
  x,y,z=q.T
  island=(x-82)**2+(y-141)**2<729
  if key in rocks:
   inland=smooth(43,66,x)*(1-smooth(97,111,x))*smooth(34,46,-y)
   h=np.maximum(0,z-64-1.43*np.sin(x*.44)-.74*np.sin(y*.84))
   z-=inland*h*h/(h+6)+36*smooth(204,231,np.hypot(x,y))
  for i in np.flatnonzero(island):
   xx,yy,zz=deform(m.vertices[int(i)].co)
   q[i]=(xx,-yy,zz)
 return q
def load(key):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(art/('SM_'+key+'.fbx')))
 objs=sorted((o for o in bpy.context.selected_objects if o.type=='MESH'),key=lambda o:o.name)
 assert objs and all(np.allclose(o.matrix_world,np.eye(4),atol=1.e-5) for o in objs),key
 return objs
def triangles(m):
 m.calc_loop_triangles()
 return get(m.loop_triangles,'vertices',3,np.int32),get(m.loop_triangles,'polygon_index',1,np.int32).ravel()
def classify(key,m,v,t,faces):
 block=np.empty((len(t),10),np.float32)
 block[:,:9]=posed(key,m,v)[t].reshape(-1,9)
 block[:,9]=2 if key in plants else 1
 if key in ('Residences','Buttresses'):
  # Never use foliage or glazing as a blocker.
  u=get(m.uv_layers[0].data,'uv',2)
  start=get(m.polygons,'loop_start',1,np.int32).ravel()
  kind=np.rint(u[start[faces],0])
  block[:,9]=np.where((kind==8)|(kind==9),2,1)
 return block
records=[]
with (work/'faces.bin').open('wb') as f:
 for key in names:
  for obj in load(key):
   m=obj.data
   v=get(m.vertices,'co',3)
   t,faces=triangles(m)
   block=classify(key,m,v,t,faces)
   # Moving plants can never hide other faces in the depth buffer.
   block.tofile(f)
   records.append((key,obj.name,len(t)))
  print('Source',key,sum(n for k,o,n in records if k==key),flush=True)
subprocess.run([str(work/'cape_visibility.exe')],cwd=work,check=True)
visible=np.fromfile(work/'visible.bin',dtype=np.uint8)
assert visible.size==sum(n for k,o,n in records)
def subset(key,obj,mask,faces):
 m=obj.data
 chosen=np.zeros(len(m.polygons),np.bool_)
 chosen[faces[mask]]=True
 counts=get(m.polygons,'loop_total',1,np.int32).ravel()
 corners=np.repeat(chosen,counts)
 vi=get(m.loops,'vertex_index',1,np.int32).ravel()[corners]
 used,remap=np.unique(vi,return_inverse=True)
 v=get(m.vertices,'co',3)[used]
 layers={layer.name:get(layer.data,'uv',2)[corners] for layer in m.uv_layers}
 if key=='Skyport':
  # Facade shading derives its own face normals. Share vertices only across identical bay codes.
  signature=np.column_stack([v[remap],*layers.values()])
  _,first,remap=np.unique(signature,axis=0,return_index=True,return_inverse=True)
  remap=remap.ravel()
  v=signature[first,:3].copy()
 mesh=bpy.data.meshes.new(obj.name+'_Baked')
 mesh.vertices.add(len(v))
 mesh.vertices.foreach_set('co',v.ravel())
 mesh.loops.add(len(remap))
 mesh.loops.foreach_set('vertex_index',remap.astype(np.int32))
 mesh.polygons.add(int(chosen.sum()))
 mesh.polygons.foreach_set('loop_start',(np.cumsum(counts[chosen])-counts[chosen]).astype(np.int32))
 mesh.polygons.foreach_set('use_smooth',np.ones(int(chosen.sum()),np.bool_))
 mesh.update(calc_edges=True)
 for label,uv in layers.items():
  layer=mesh.uv_layers.new(name=label,do_init=False)
  layer.data.foreach_set('uv',uv.ravel())
 mesh.uv_layers.active_index=0
 mesh.uv_layers[0].active_render=True
 if key not in ('Skyport','CanopyShared'):
  n=get(m.corner_normals,'vector',3)[corners]
  mesh.normals_split_custom_set(n)
 assert not mesh.validate(),key
 obj.data=mesh
 return len(mesh.loop_triangles)
at=0
stats={}
for key in names:
 before=after=0
 for obj in load(key):
  t,faces=triangles(obj.data)
  assert records.pop(0)==(key,obj.name,len(t))
  mask=visible[at:at+len(t)]!=0
  at+=len(t)
  before+=len(t)
  if not mask.any():bpy.data.objects.remove(obj,do_unlink=True)
  else:after+=subset(key,obj,mask,faces)
 print('Baked',key,before,after,flush=True)
 assert 0<after<=before
 stats[key]=[before,after]
 bpy.ops.export_scene.fbx(filepath=str(out/('SM_View'+key+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
assert at==len(visible)
(out/'counts.json').write_text(json.dumps(stats,indent=2))
