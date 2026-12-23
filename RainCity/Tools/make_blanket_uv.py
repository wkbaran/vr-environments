"""Copy the original throw with continuous quilt UVs; run in background Blender."""
import bpy, json, math
from pathlib import Path
P=Path(__file__).resolve().parents[1]
out=P/'AssetSources/Fabric048_4K';out.mkdir(exist_ok=True,parents=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(P/'Tools/v2_sources/SM_DrapedThrow.fbx'))
obj=next(o for o in bpy.context.scene.objects if o.type=='MESH')
# Existing source uses metre coordinates; actor scales X/Y/Z by .85/.70/.65.
assert 1.39 < max(v.co.x for v in obj.data.vertices)-min(v.co.x for v in obj.data.vertices) < 1.42
uv=obj.data.uv_layers.active
for face in obj.data.polygons:
 for idx in face.loop_indices:
  p=obj.data.vertices[obj.data.loops[idx].vertex_index].co
  # Compensate for the length of the hanging portion without changing its geometry.
  x=(p.x+.7)*85+max(0,p.x-.36)*(math.hypot(85,1.3*65)-85)
  uv.data[idx].uv=(x/96,(p.y+.5)*70/96)
obj.name='SM_QuiltedThrow'
bpy.ops.export_scene.fbx(filepath=str(out/'SM_QuiltedThrow.fbx'),use_selection=True,object_types={'MESH'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
(out/'mesh_report.json').write_text(json.dumps({'original_mesh':'Tools/v2_sources/SM_DrapedThrow.fbx','polygons':len(obj.data.polygons),'vertices':len(obj.data.vertices),'geometry_changed':False,'uv_changed':True,'texture_repeat_cm':96,'approximate_quilt_square_cm':12},indent=2))
