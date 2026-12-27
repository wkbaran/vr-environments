"""Blender background pass. Partition the visible canopy without simplifying a single leaf."""
import bpy, numpy as np, json, runpy
from pathlib import Path
assert bpy.app.background
root=Path(__file__).resolve().parents[1]
folder=root/'Art/Canopy'
folder.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'Art/Visible/SM_ViewCanopyShared.fbx'))
obj,=[o for o in bpy.context.selected_objects if o.type=='MESH']
assert np.allclose(obj.matrix_world,np.eye(4),atol=1.e-5)
def field(items,name,width=1,dtype=np.int32):
 a=np.empty((len(items),width),dtype)
 items.foreach_get(name,a.ravel())
 return a.squeeze()
src=obj.data
v=field(src.vertices,'co',3,np.float32)
indices=field(src.loops,'vertex_index')
start=field(src.polygons,'loop_start')
sizes=field(src.polygons,'loop_total')
layers={layer.name:field(layer.data,'uv',2,np.float32) for layer in src.uv_layers}
assert len(layers)==2
centres=np.add.reduceat(v[indices],start,axis=0)/sizes[:,None]
x,y,z=centres.T
# Blender +Y points to the cliff. Bound the rear grove, flank and skyline independently.
# Three compact rear/left groups stay outside typical forward-facing frusta.
# Keep everything else together so nearby branches do not fragment draw calls.
cells=np.select([x< -5,(x<4)&(y>7),(x<16)&(y>15)],[31,32,33],default=34)
island=(x-82)**2+(y+141)**2<729
assert np.all(cells[island]==34)
deform=runpy.run_path(str(root/'Tools/island.py'))['deform']
bpy.ops.object.select_all(action='DESELECT')
manifest=[]
for cell in np.unique(cells):
 mask=cells==cell
 name=f'SM_Grove_{cell:02d}'
 counts=sizes[mask]
 chosen=np.flatnonzero(np.repeat(mask,sizes))
 used,remap=np.unique(indices[chosen],return_inverse=True)
 assert np.array_equal(used[remap.ravel()],indices[chosen])
 mesh=bpy.data.meshes.new(name)
 mesh.vertices.add(len(used))
 mesh.vertices.foreach_set('co',v[used].ravel())
 mesh.loops.add(len(chosen))
 mesh.loops.foreach_set('vertex_index',remap.astype(np.int32).ravel())
 mesh.polygons.add(len(counts))
 mesh.polygons.foreach_set('loop_start',(np.cumsum(counts)-counts).astype(np.int32))
 mesh.polygons.foreach_set('use_smooth',np.ones(len(counts),np.bool_))
 mesh.update(calc_edges=True)
 for label,uv in layers.items():
  layer=mesh.uv_layers.new(name=label,do_init=False)
  layer.data.foreach_set('uv',uv[chosen].ravel())
 mesh.uv_layers.active_index=0
 mesh.uv_layers[0].active_render=True
 assert not mesh.validate() and len(mesh.loop_triangles)==int(sum(counts-2))
 o=bpy.data.objects.new(name,mesh)
 bpy.context.collection.objects.link(o)
 o.select_set(True)
 bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.fbx(filepath=str(folder/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
 pad=np.array([18,50,18])
 delta=np.zeros((1,3))
 if cell==34:
  ov=used[(v[used,0]-82)**2+(v[used,1]+141)**2<729]
  delta=(np.array([deform(src.vertices[int(j)].co) for j in ov])-v[ov])*[100,-100,100]
 manifest.append(dict(name=name,tris=len(mesh.loop_triangles),
  pos=(np.ceil(np.maximum(delta.max(axis=0),0))+pad).tolist(),
  neg=(np.ceil(np.maximum(-delta.min(axis=0),0))+pad).tolist()))
 bpy.data.objects.remove(o,do_unlink=True)
 bpy.data.meshes.remove(mesh)
assert sum(p['tris'] for p in manifest)==len(src.loop_triangles)
(folder/'pieces.json').write_text(json.dumps(manifest,indent=1))
print('Canopy partition',[(p['name'][-2:],p['tris']) for p in manifest],flush=True)
