import bpy
from pathlib import Path
out = Path(__file__).parent / 'meshes'
out.mkdir(exist_ok=True)
for name, bevel, segments in [('SM_SoftBlock', 0.07, 4), ('SM_Cushion', 0.16, 6)]:
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    modifier = obj.modifiers.new('Soft edges', 'BEVEL')
    modifier.width = bevel
    modifier.segments = segments
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    modifier = obj.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.ops.export_scene.fbx(filepath=str(out / (name + '.fbx')), use_selection=True,
        object_types={'MESH'}, add_leaf_bones=False, axis_forward='-Y', axis_up='Z',
        apply_unit_scale=True, bake_anim=False)
