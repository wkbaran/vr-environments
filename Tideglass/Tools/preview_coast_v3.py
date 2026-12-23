"""Offline Blender layout study using the actual exported V3 geometry.

It deliberately uses approximate Blender shaders rather than pretending to
render Unreal's animated material graphs. No desktop or headset is required.
"""
from pathlib import Path
import bpy, math, json
from math import sin,cos,exp
from mathutils import Vector

root=Path(__file__).resolve().parent.parent
src=root/'Tools'/'SourcesV3';review=root/'Review'
bpy.ops.wm.read_factory_settings(use_empty=True)

def imported(name):
 path=src/(name+'.fbx');assert path.is_file(),path
 old=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(path))
 meshes=[o for o in bpy.data.objects if o not in old and o.type=='MESH'];assert len(meshes)==1,name
 return meshes[0]

def mat(name,color,rough=.72,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 return m,b

def assign(obj,m):obj.data.materials.clear();obj.data.materials.append(m)

def noise_color(m,b,a,c,scale,roughness=.6,bump=.12,detail=3):
 n=m.node_tree.nodes;l=m.node_tree.links
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=detail;tex.inputs['Roughness'].default_value=roughness
 coord=n.new('ShaderNodeTexCoord');l.new(coord.outputs['Object'],tex.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*a,1);ramp.color_ramp.elements[1].color=(*c,1)
 l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],b.inputs['Base Color'])
 norm=n.new('ShaderNodeBump');norm.inputs['Strength'].default_value=bump;norm.inputs['Distance'].default_value=.013;l.new(tex.outputs['Fac'],norm.inputs['Height']);l.new(norm.outputs['Normal'],b.inputs['Normal'])

palettes={
 'Stone':((.29,.32,.30),(.56,.58,.51),17,.68), 'Timber':((.13,.059,.024),(.39,.23,.10),19,.48),
 'Linen':((.24,.038,.017),(.58,.134,.062),135,.91), 'Sage':((.21,.054,.023),(.46,.114,.057),130,.9),
 'Rug':((.13,.16,.11),(.39,.42,.25),95,.96), 'Throw':((.14,.07,.034),(.46,.30,.16),130,.92),
 'Fern':((.035,.095,.028),(.24,.41,.12),14,.84), 'Charcoal':((.025,.013,.008),(.15,.07,.025),62,.8),
 'Ceramic':((.21,.25,.23),(.43,.48,.42),44,.42), 'Seam':((.06,.073,.044),(.14,.18,.12),120,.87),
}
layout=json.loads((src/'perch_layout.json').read_text())
for file in sorted(src.glob('SM_Perch*.fbx')):
 key=file.stem.removeprefix('SM_Perch');o=imported(file.stem)
 if key=='Bolster':
  template=o;m,b=mat('Lumbar',(.48,.17,.08),.9);assign(o,m)
 elif key in palettes:
  a,c,scale,rough=palettes[key];m,b=mat('Perch '+key,c,rough);noise_color(m,b,a,c,scale,bump=.16);assign(o,m)
 elif key=='Glass':
  m,b=mat('Perch glass',(.52,.66,.67),.07);n=m.node_tree.nodes; links=m.node_tree.links; trans=n.new('ShaderNodeBsdfTransparent'); mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.96;links.new(b.outputs[0],mix.inputs[1]);links.new(trans.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],n.get('Material Output').inputs['Surface']);assign(o,m)
 elif key=='Tea':
  m,b=mat('Green tea',(.24,.39,.05),.1);b.inputs['Transmission Weight'].default_value=.48;assign(o,m)
 elif key=='Flame':
  # Unreal integrates the flame volume. Hide its solid proxy offline.
  o.hide_render=True
 elif key in ('Glow','Ember'):
  c=(.96,.53,.21) if key=='Glow' else (.76,.13,.018);m,b=mat(key,c,.6);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=3.4 if key=='Glow' else 1.4;assign(o,m)
 elif key=='Metal':m,b=mat('Dark bronze',(.045,.066,.071),.3,.83);assign(o,m)
 elif key=='GutterWater':m,b=mat('Wet gutter',(.06,.10,.11),.18);assign(o,m)

head=imported('SM_HeadlandHQ');m,b=mat('Coastal basalt',(.12,.18,.12),.79);noise_color(m,b,(.046,.071,.071),(.19,.28,.12),2.2,bump=.16,detail=5);assign(head,m)
canopy=imported('SM_CanopyHQ');m,b=mat('Coastal canopy',(.12,.29,.10),.91);noise_color(m,b,(.025,.077,.026),(.20,.34,.10),8.2,bump=.06);assign(canopy,m)
habitat=imported('SM_HabitatHQ');m,b=mat('Coastal houses',(.48,.52,.54),.52)
n=m.node_tree.nodes;l=m.node_tree.links;tex=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tex.outputs['UV'],sep.inputs[0])
div=n.new('ShaderNodeMath');div.operation='DIVIDE';div.inputs[1].default_value=14.;l.new(sep.outputs['X'],div.inputs[0])
def band(values):
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='CONSTANT';r=ramp.color_ramp
 r.elements[0].position=0;r.elements[0].color=(*values[0],1);r.elements[1].color=(*values[-1],1)
 for k,c in enumerate(values[1:],1):r.elements.new(max(.001,(k-.5)/14)).color=(*c,1)
 l.new(div.outputs[0],ramp.inputs[0]);return ramp.outputs[0]
colors=[(.08,.12,.14),(.49,.55,.58),(.065,.092,.105),(.07,.23,.10),(.44,.19,.057),(.78,.29,.065),(.06,.41,.44),(.07,.25,.09),(.14,.27,.08),(.35,.16,.046),(.25,.125,.052),(.98,.53,.15),(.26,.18,.11),(.67,.42,.23)]
l.new(band(colors),b.inputs['Base Color']);emissions=[(0,0,0)]*14
for k,c in [(4,(.99,.38,.075)),(5,(.97,.44,.095)),(6,(.12,.58,.60)),(11,(1.,.64,.21))]:emissions[k]=c
l.new(band(emissions),b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.7;assign(habitat,m)
glaze=imported('SM_GlazingHQ');m,b=mat('Habitat glazing',(.67,.77,.78),.09);b.inputs['Transmission Weight'].default_value=1.;assign(glaze,m)
sea=imported('SM_SoundHQ');m,b=mat('Ocean study',(.035,.16,.21),.20);noise_color(m,b,(.018,.087,.12),(.18,.39,.43),2.2,bump=.27,detail=5);assign(sea,m)
# Match the broad wave geometry at a fixed time for the study.
for v in sea.data.vertices:
 x,y=v.co.x,-v.co.y;t=3.7
 a=.132*x+.44*y+t*2.13+.58*sin(x*.31+t*.53);b0=-.33*x+.721*y+t*2.77+.51*sin(y*.65-t*.32);e=.69*x+1.03*y+t*3.49
 amp=.81+.22*sin(.17*x+.081*y+t*.54)+.13*sin(.09*y+t*.261)
 h=amp*(.64*sin(a)+.16*sin(2*a-1.57)+.31*sin(b0)+.175*sin(e)+.088*sin(1.5*x+1.74*y+t*4.74))
 v.co.z+=h
sea.data.update()

scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=48;scene.cycles.use_denoising=True
scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('Overcast sky');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.52,.66,.76,1);bg.inputs['Strength'].default_value=.66
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.1

# Mist shares the horizon tone (not an exact copy of Unreal's distance shader).
fog,b=mat('Sea haze',(.41,.52,.60));n=fog.node_tree.nodes;l=fog.node_tree.links
n.remove(b);vol=n.new('ShaderNodeVolumeScatter');vol.inputs['Color'].default_value=(.60,.73,.80,1);vol.inputs['Density'].default_value=.0032;vol.inputs['Anisotropy'].default_value=.28
l.new(vol.outputs['Volume'],n.get('Material Output').inputs['Volume'])
bpy.ops.mesh.primitive_cube_add(size=1,location=(185,-115,40));o=bpy.context.object;o.scale=(410,440,180);assign(o,fog)

for i,(x,y,z,yaw) in enumerate(layout['pillows']):
 obj=template.copy();bpy.context.collection.objects.link(obj)
 obj.location=(x*.01,-y*.01,z*.01);obj.rotation_euler.z=-math.radians(yaw)
template.hide_render=True
def light(name,loc,tgt,energy,color,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.color=color;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler()
light('Cool sky',(11,-10,18),(0,0,0),4200,(.75,.87,1),19)
for f in layout['fixtures']:
 x,y,z=[v*.01 for v in f['location']]
 light(f['name'],(x,-y,z),(x,-y,.25),f['lumens']*.06,(1.,.78,.49),.35)
light('Hearth',(.79,-1.89,.68),(.60,-1.7,.25),43,(1.,.36,.10),.7)
cam=bpy.data.objects.new('Study camera',bpy.data.cameras.new('Camera'));bpy.context.collection.objects.link(cam);scene.camera=cam
cam.data.lens=21;cam.data.clip_end=1400
cam.location=(-1.83,-.11,1.35)
for degree in [18]:
 yaw=math.radians(degree);target=cam.location+Vector((cos(yaw)*10,-sin(yaw)*10,-1.48))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(review/f'PerchV3-Coast-{degree}.png');bpy.ops.render.render(write_still=True)

