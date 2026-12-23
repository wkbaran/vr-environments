"""Author distant traffic at real car dimensions; city layout uses centimetres."""
import bpy, random
from pathlib import Path
OUT=Path(__file__).parent/'v2_sources'
def export_mesh(name, verts, faces, colors, slots, face_slots):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x / 100, y / 100, z / 100) for (x, y, z) in verts], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for slot in slots:
        mesh.materials.append(bpy.data.materials.new(slot))
    for (poly, slot) in zip(mesh.polygons, face_slots):
        poly.material_index = slot
    uv = mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        for (loop_index, coord) in zip(poly.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[loop_index].uv = coord
    attr = mesh.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='CORNER')
    for loop in mesh.loops:
        attr.data[loop.index].color = colors[loop.vertex_index]
    bpy.ops.export_scene.fbx(filepath=str(OUT / (name + '.fbx')), use_selection=True, object_types={'MESH'}, add_leaf_bones=False, axis_forward='-Y', axis_up='Z', apply_unit_scale=True, bake_anim=False, colors_type='LINEAR', mesh_smooth_type='FACE')

def box(center, size, color, slot):
    base = len(verts)
    (x, y, z) = center
    (sx, sy, sz) = [v / 2 for v in size]
    verts.extend([(x + dx * sx, y + dy * sy, z + dz * sz) for (dx, dy, dz) in [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]])
    colors.extend([color] * 8)
    for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        faces.append(tuple((base + j for j in f)))
        face_slots.append(slot)
verts,faces,colors,face_slots=[],[],[],[]
rng=random.Random(814)
for bridge,x in enumerate([3600,8200,14500]):
    for direction in [0,1]:
        for car in range(3):
            color=((car/3+rng.uniform(0,.12))%1,direction,.3+bridge*.25,1)
            center_x=50000+x*20+(-600 if direction==0 else 600)
            def part(center,size,slot):
                dx,y,z=center
                box((center_x+dx*2.8,y*2.8,-76800+(z+634)*2.8),tuple(v*2.8 for v in size),color,slot)
            part((0,0,-611),(78,156,46),0)
            part((0,0,-579),(65,82,23),1)
            front=1 if direction==0 else -1
            for lx in [-24,24]:
                part((lx,front*80,-605),(16,4,12),2)
                part((lx,-front*80,-605),(13,4,10),3)
export_mesh('SM_DistantTraffic',verts,faces,colors,['Body','Windows','Headlights','Taillights'],face_slots)
