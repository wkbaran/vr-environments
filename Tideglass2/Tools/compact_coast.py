"""Blender background script. Keep both surface meshes, bake a regular ocean tangent chart.
The shaders use world derivatives for lighting. Flat per-face normals were splitting most corners.
"""
import bpy, numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
art=root/'Art'
assert bpy.app.background
for src,key in [(art/'SM_TidalShelf.fbx','ShelfShared'),
                (root.parent/'Tideglass/Tools/SourcesV3/SM_CanopyHQ.fbx','CanopyShared')]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(src),use_custom_normals=False)
 obj,=[o for o in bpy.context.scene.objects if o.type=='MESH']
 m=obj.data
 assert not m.has_custom_normals
 m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=np.bool_))
 m.edges.foreach_set('use_edge_sharp',np.zeros(len(m.edges),dtype=np.bool_))
 if key=='ShelfShared':
  assert len(m.uv_layers)==1
  xyz=np.empty((len(m.vertices),3),np.float32)
  m.vertices.foreach_get('co',xyz.ravel())
  idx=np.empty(len(m.loops),np.int32)
  m.loops.foreach_get('vertex_index',idx)
  # Retain the original distance field in UV1, independent of UV0 tangent generation.
  m.uv_layers[0].name='Planar'
  m.uv_layers.new(name='LowHighMetres',do_init=True)
  chart=(xyz[idx,:2]+512.)/1024.
  m.uv_layers[0].data.foreach_set('uv',chart.ravel())
  m.uv_layers.active_index=0
  m.uv_layers[0].active_render=True
  assert max(m.uv_layers[1].data[i].uv.x for i in range(0,len(idx),1000))>10
 assert len(m.uv_layers)==2
 m.update()
 obj.name=m.name='SM_'+key
 bpy.ops.object.select_all(action='DESELECT')
 obj.select_set(True)
 bpy.context.view_layer.objects.active=obj
 print(key,len(m.vertices),len(m.loop_triangles),list(m.uv_layers.keys()),obj.dimensions,flush=True)
 bpy.ops.export_scene.fbx(filepath=str(art/(obj.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
