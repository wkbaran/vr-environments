"""Faceted tumbled glass, with the same nominal bounds as the former sphere."""
import bpy,random
from pathlib import Path
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.5)
o=bpy.context.object
o.name='SM_TumbledGlass'
rng=random.Random(37)
for v in o.data.vertices:
 v.co*=rng.uniform(.87,1.08)
 v.co.z=max(-.34,min(.39,v.co.z))
bpy.ops.object.shade_flat()
bpy.ops.object.modifier_add(type='BEVEL')
b=o.modifiers[-1]
b.width=.018
b.segments=1
b.limit_method='ANGLE'
b.angle_limit=.46
out=Path(__file__).resolve().parent/'nocturne_sources'
bpy.ops.export_scene.fbx(filepath=str(out/(o.name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
