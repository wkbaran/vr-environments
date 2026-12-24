"""Build a CPU lighting study from the generated Blender library."""
import bpy,json,math
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
folder=root/'Saved/Exchange'
out=root/'Saved/Review'
out.mkdir(exist_ok=True)
with bpy.data.libraries.load(str(folder/'Amayadori.blend'),link=False) as (src,dst):
 dst.scenes=['Amayadori']
scene=dst.scenes[0]
bpy.context.window.scene=scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.render.resolution_x=912
scene.render.resolution_y=513
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.exposure=.2
world=scene.world=bpy.data.worlds.new('Rain')
world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs[0].default_value=(.25,.43,.66,1)
bg.inputs[1].default_value=.88
def light(p,kind,power,color,radius,aim=None):
 l=bpy.data.lights.new(kind,kind)
 o=bpy.data.objects.new(kind,l)
 scene.collection.objects.link(o)
 o.location=p
 l.energy=power
 l.color=color
 if aim:
  l.size=radius
  o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
 else:l.shadow_soft_size=radius
light((-2.02,.31,2.32),'AREA',32,(.78,.81,.84),1.4,(-2.68,.31,.24))
light((.22,.38,2.18),'AREA',115,(.53,.73,1),3,(-2.72,.63,.1))
light((2.9,.26,4.48),'AREA',520,(.57,.79,1),5,(.9,0,.3))
light((-.8,-2.55,1.03),'POINT',15,(1,.49,.165),.2)
light((-.115,2.07,.79),'POINT',4,(1,.43,.125),.08)
light((-1.3,-2.31,1.36),'AREA',13,(1,.53,.234),.75,(-1,-2.74,1.43))
for o in scene.objects:
 if o.type!='MESH' or not o.name.startswith('SM_'):continue
 key=o.name[3:]
 if key.startswith(('Fern','Shrub')):continue
 m=o.data.materials[0]
 n=m.node_tree.nodes
 bs=next(a for a in n if a.type=='BSDF_PRINCIPLED')
 if key=='Glow':
  o.visible_shadow=False
  bs.inputs['Emission Strength'].default_value=4.
 if key=='Sky':
  bs.inputs['Emission Color'].default_value=(.138,.258,.37,1)
  bs.inputs['Emission Strength'].default_value=.65
 if key in ('Timber','Bark','Linen','Throw','Ebony'):
  tex=n.new('ShaderNodeTexImage')
  tex.image=bpy.data.images.load(str(next((root/'Saved/SourceReview').rglob({'Timber':'T_Walnut_C.jpg','Ebony':'T_Walnut_C.jpg','Bark':'tree_bark_03_diff_4k.jpg','Linen':'T_Flax_C.jpg','Throw':'T_Twill_C.jpg'}[key]))),check_existing=True)
  mix=n.new('ShaderNodeMixRGB')
  mix.blend_type='MULTIPLY'
  mix.inputs[0].default_value=.92
  mix.inputs[1].default_value=tuple(min(1,x*3.3) for x in bs.inputs['Base Color'].default_value)
  m.node_tree.links.new(tex.outputs[0],mix.inputs[2])
  m.node_tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
  bs.inputs['Roughness'].default_value=.66
# Atmospheric perspective for this lighting study.
bpy.ops.mesh.primitive_cube_add(size=2,location=(17,0,10))
fog=bpy.context.object
fog.scale=(16.8,26,12)
m=bpy.data.materials.new('Forest haze')
m.use_nodes=True
n=m.node_tree.nodes
n.clear()
sc=n.new('ShaderNodeVolumeScatter')
sc.inputs['Density'].default_value=.053
sc.inputs['Color'].default_value=(.52,.75,.86,1)
m.node_tree.links.new(sc.outputs[0],n.new('ShaderNodeOutputMaterial').inputs['Volume'])
fog.data.materials.append(m)
scene.cycles.volume_bounces=1
cam=bpy.data.cameras.new('Study')
viewer=bpy.data.objects.new('Study',cam)
scene.collection.objects.link(viewer)
scene.camera=viewer
views=json.loads((root/'Planning/layout.json').read_text())['views']
views.update(daybed=dict(eye=[-358,221,158],yaw=-44,pitch=-15),room=dict(eye=[-406,162,179],yaw=-31,pitch=-16))
for name in ['daybed','room','composition','home','pillow','tea']:
 v=views[name]
 x,y,z=v['eye']
 viewer.location=(x/100,-y/100,z/100)
 a=math.radians(v['yaw'])
 viewer.rotation_euler=Vector((math.cos(a),-math.sin(a),math.tan(math.radians(v['pitch'])))).to_track_quat('-Z','Y').to_euler()
 cam.lens=17 if name in ('room','daybed','composition') else 22
 scene.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
