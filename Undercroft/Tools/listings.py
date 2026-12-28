"""Render the workshop kit as photographs for the in-world classifieds."""
from pathlib import Path
import bpy,json
from mathutils import Vector
p=Path(__file__).resolve().parents[1]
out=p/'Art/Letterpress/Stock'
out.mkdir(exist_ok=True)
src=p/'Art/Exchange'
colors=json.loads((src/'kit.json').read_text())['palette']
s=bpy.context.scene
for obj in list(s.objects): bpy.data.objects.remove(obj,do_unlink=True)
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=True
s.render.resolution_x=650
s.render.resolution_y=366
s.render.resolution_percentage=100
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.32,.31,1)
def mat(name,c,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 b.inputs['Base Color'].default_value=(*c,1)
 b.inputs['Metallic'].default_value=metal
 b.inputs['Roughness'].default_value=.38
 return m
bpy.ops.mesh.primitive_plane_add(size=80)
ground=bpy.context.object
bpy.ops.object.camera_add()
cam=s.camera=bpy.context.object
cam.data.lens=57
for a,power,tint in [((1,-2,3.3),275,(1,.89,.77)),((-2,2,1.6),140,(.64,.81,1))]:
 bpy.ops.object.light_add(type='AREA',location=a)
 light=bpy.context.object
 light.data.energy=power;light.data.shape='DISK';light.data.size=2;light.data.color=tint
 light.rotation_euler=(-Vector(a)).to_track_quat('-Z','Y').to_euler()
for name,view,tone in [('ServiceBoard',(2,1,4),(.18,.096,.038)),('HandMeter',(-.7,1.1,4),(.042,.128,.117)),('Portable',(3,-1,1),(.25,.23,.19)),('Iron',(2,1,2),(.13,.12,.12)),('Breakers',(3,1,1.8),(.18,.23,.31)),('TraceBench',(3,-1.45,1.6),(.157,.08,.04))]:
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.wm.fbx_import(filepath=str(src/('SM_'+name+'.fbx')))
 obj=bpy.context.selected_objects[0]
 for slot in obj.material_slots:
  k=slot.material.name.split('_')[1].split('.')[0]
  slot.material=mat(k,colors[k],.61 if k in ['Steel','Metal','Skin'] else 0)
 ground.data.materials.clear();ground.data.materials.append(mat('desk',tone))
 size=max(obj.dimensions)
 obj.scale*=1/size
 bpy.context.view_layer.update()
 center=sum([obj.matrix_world@Vector(v) for v in obj.bound_box],Vector())/8
 obj.location-=center
 ground.location.z=-obj.dimensions.z*.5-.0002
 cam.location=Vector(view).normalized()*dict(Portable=3.31,Iron=3.45,HandMeter=3.85,ServiceBoard=3.32,Breakers=3.3,TraceBench=3.09)[name]
 cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
 if name in ('Portable','Iron'):cam.location.z-=.164
 s.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
 bpy.data.objects.remove(obj,do_unlink=True)
