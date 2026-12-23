"""Re-import FBX files in Blender and verify the actual revision 3 source geometry."""
from pathlib import Path
import bpy, json, math

root=Path(__file__).resolve().parent.parent
source=root/'Tools'/'SourcesV3'
baseline=root/'Tools'/'Sources'
report={}
for file in sorted(source.glob('*.fbx')):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str(file))
 meshes=[o for o in bpy.data.objects if o.type=='MESH']
 assert len(meshes)==1,(file.name,len(meshes))
 obj=meshes[0];mesh=obj.data;mesh.calc_loop_triangles();areas=[t.area for t in mesh.loop_triangles]
 assert mesh.uv_layers and all(math.isfinite(v) for v in obj.dimensions),file.name
 degenerate=sum(a<=1e-12 for a in areas)
 assert not degenerate,(file.name,degenerate,min(areas))
 report[file.stem]={'vertices':len(mesh.vertices),'triangles':len(areas),'zero_area_triangles':degenerate,'dimensions_m':list(obj.dimensions)}
 print('CHECK',file.stem,report[file.stem],flush=True)

for name in ['Headland','Habitat','Glazing','Canopy','Sound','Spindrift','SeaFret']:
 file=baseline/('SM_'+name+'.fbx')
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(file))
 meshes=[o for o in bpy.data.objects if o.type=='MESH'];n=0
 for obj in meshes:obj.data.calc_loop_triangles();n+=len(obj.data.loop_triangles)
 report['SM_'+name+'HQ']['baseline_triangles']=n
 assert report['SM_'+name+'HQ']['triangles']>=n,(name,n,report['SM_'+name+'HQ'])
 print('COMPARISON',name,n,'->',report['SM_'+name+'HQ']['triangles'],flush=True)
out=root/'Saved'/'GeometryChecksV3';out.mkdir(exist_ok=True)
(out/'geometry.json').write_text(json.dumps(report,indent=2))
print('Total triangles',sum(v['triangles'] for v in report.values()),flush=True)
