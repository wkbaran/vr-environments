"""Blender background. Split the planar shelf on existing grid lines so UE can cull each patch."""
from pathlib import Path
import bpy, json, numpy as np
assert bpy.app.background
root=Path(__file__).resolve().parents[1]
folder=root/'Art/Shelf'
folder.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'Art/SM_ShelfShared.fbx'),use_custom_normals=False)
src,=bpy.context.selected_objects
mesh=src.data
v=np.empty((len(mesh.vertices),3),np.float32)
mesh.vertices.foreach_get('co',v.ravel())
x,ix=np.unique(v[:,0],return_inverse=True)
y,iy=np.unique(-v[:,1],return_inverse=True)
order=np.full((len(x),len(y)),-1,np.int32)
order[ix,iy]=np.arange(len(v))
assert order.min()>=0 and order.size==len(v)
ids=np.empty(len(mesh.loops),np.int32)
mesh.loops.foreach_get('vertex_index',ids)
channels={}
for uv in mesh.uv_layers:
 data=np.empty((len(ids),2),np.float32)
 uv.data.foreach_get('uv',data.ravel())
 samples=np.empty((len(v),2),np.float32)
 samples[ids]=data
 assert np.array_equal(samples[ids],data)
 channels[uv.name]=samples
assert len(channels)==2
def select(axis):
 # All original cells through the moving zone. Retain a sparse, flat skirt in the mist.
 return np.flatnonzero((abs(axis)<252.) | (np.arange(len(axis))%6==0) | (axis==axis[0]) | (axis==axis[-1]))
xs,ys=select(x),select(y)
grid=order[np.ix_(xs,ys)]
def parts(axis,cuts):
 indices=[0,*[int(np.argmin(abs(axis-c))) for c in cuts],len(axis)-1]
 return [slice(a,b+1) for a,b in zip(indices,indices[1:])]
xx=parts(x[xs],[-76,-21,-5,10,29,57,123])
yy=parts(y[ys],[-58,-17,-4,9,23,47,109])
bpy.ops.object.select_all(action='DESELECT')
manifest=[]
for i,a in enumerate(xx):
 for j,b in enumerate(yy):
  patch=grid[a,b]
  width,height=patch.shape
  p=patch.ravel()
  name=f'SM_Surf_{i}{j}'
  # Keep the same winding, diagonal and world coordinates on both sides of every seam.
  k=np.arange(p.size).reshape(patch.shape)[1:,1:].ravel()
  faces=np.stack([k,k-1,k-1-height,k-height],axis=-1)
  m=bpy.data.meshes.new(name)
  m.from_pydata(v[p].tolist(),[],faces.tolist())
  m.polygons.foreach_set('use_smooth',np.ones(len(faces),np.bool_))
  for label,values in channels.items():
   layer=m.uv_layers.new(name=label)
   layer.data.foreach_set('uv',values[p[faces.ravel()]].ravel())
  m.update()
  o=bpy.data.objects.new(name,m)
  bpy.context.collection.objects.link(o)
  o.select_set(True)
  bpy.context.view_layer.objects.active=o
  bpy.ops.export_scene.fbx(filepath=str(folder/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
  manifest.append(dict(name=name,verts=int(p.size),tris=2*len(k),xy=[float(t) for t in (x[xs[a][0]],x[xs[a][-1]],y[ys[b][0]],y[ys[b][-1]])]))
  bpy.data.objects.remove(o,do_unlink=True)
  bpy.data.meshes.remove(m)
assert sum(p['tris'] for p in manifest)==2*(len(xs)-1)*(len(ys)-1)
(folder/'tiles.json').write_text(json.dumps(manifest,indent=1))
print('Patches',len(manifest),'vertices',sum(p['verts'] for p in manifest),'triangles',sum(p['tris'] for p in manifest))
