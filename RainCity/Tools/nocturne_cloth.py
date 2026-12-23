"""Settle a quilt on a proxy of the left sofa. Bake only the final surface for Unreal."""
import bpy,math,json
from pathlib import Path
from math import sin,cos,pi
out=Path(__file__).parent/'nocturne_sources';out.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add(size=1,location=(-.37,0,.29))
proxy=bpy.context.object;proxy.dimensions=(1.34,2.35,.58);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
b=proxy.modifiers.new('Seat radius','BEVEL');b.width=.095;b.segments=6;bpy.ops.object.modifier_apply(modifier=b.name)
proxy.modifiers.new('Sofa collision','COLLISION');proxy.collision.thickness_outer=.009
v=[];f=[];nx=43;ny=39
for j in range(ny+1):
 for i in range(nx+1):
  x=i/nx;y=j/ny
  v.append((-.40+1.16*x+.115*(y-.5)+.033*sin(7*y),1.14*(y-.5)-.11*x+.035*sin(6*x+3*y),.725+.055*cos(12*y+1.7*x)+.031*sin(19*y+4*x)+.026*sin(10*x+9*y)+.08*x))
  if i*j:
   k=len(v)-1;f.append((k-nx-2,k-nx-1,k,k-1))
m=bpy.data.meshes.new('Quilt');m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new('QuiltDrop',m);bpy.context.collection.objects.link(o)
uv=m.uv_layers.new(name='ClothUV')
for l in m.loops:
 i=l.vertex_index;uv.data[l.index].uv=((i%(nx+1))/nx*1.29,(i//(nx+1))/ny*1.22)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
pins=o.vertex_groups.new(name='Tucked inner seam');pins.add([j*(nx+1) for j in range(ny+1)],1,'REPLACE')
for j in range(ny+1):
 k=j*(nx+1);m.vertices[k].co.z=.605+.017*sin(j*.6)
cloth=o.modifiers.new('Quilt drop','CLOTH');s=cloth.settings;s.quality=6;s.mass=.42;s.tension_stiffness=24;s.compression_stiffness=18;s.shear_stiffness=12;s.bending_stiffness=.56;s.vertex_group_mass=pins.name
cc=cloth.collision_settings;cc.collision_quality=4;cc.distance_min=.008;cc.use_self_collision=True;cc.self_distance_min=.009
sc=bpy.context.scene
for frame in range(1,66):
 sc.frame_set(frame);bpy.context.view_layer.update()
 if frame%15==0:print('drop frame',frame,flush=True)
bpy.ops.object.modifier_apply(modifier=cloth.name)
sub=o.modifiers.new('Smooth drape','SUBSURF');sub.levels=1;bpy.ops.object.modifier_apply(modifier=sub.name)
sol=o.modifiers.new('Bound edge','SOLIDIFY');sol.thickness=.013;sol.offset=0;bpy.ops.object.modifier_apply(modifier=sol.name)
for face in o.data.polygons:face.use_smooth=True
o.data.materials.append(bpy.data.materials.new('Quilt'));o.name='SM_SettledQuilt'
bpy.ops.export_scene.fbx(filepath=str(out/(o.name+'.fbx')),use_selection=True,object_types={'MESH'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'SettledQuilt.blend'))
(out/'drop.json').write_text(json.dumps(dict(frames=65,verts=len(o.data.vertices),bounds=[[min(v.co[k] for v in o.data.vertices),max(v.co[k] for v in o.data.vertices)] for k in range(3)])))
