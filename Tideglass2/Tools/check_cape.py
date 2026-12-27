"""Run in background Blender after exporting the tower and the two cliff meshes."""
from pathlib import Path
from math import sin, cos, radians
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

assert bpy.app.background
art = Path(__file__).resolve().parents[1] / 'Art'
bpy.ops.wm.read_factory_settings(use_empty=True)

def geometry(name):
    bpy.ops.import_scene.fbx(filepath=str(art / ('SM_' + name + '.fbx')))
    obj, = bpy.context.selected_objects
    vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
    if name != 'Talus':
        trees[name] = BVHTree.FromPolygons(vertices, [tuple(f.vertices) for f in obj.data.polygons])
    return np.asarray(vertices)

def bluff(points):
    # Undo the export Y flip. Match the 1488 x 852 annotation, 90 degree horizontal FOV.
    x, y, z = points.T
    x, y, z = x + .582533, -y + .336072, z - 1.1686
    a, b = radians(12.6), radians(4.8)
    forward = x*cos(a) - y*sin(a)
    scale = 744/(forward*cos(b) + z*sin(b))
    return 744 + scale*(y*cos(a) + x*sin(a)), 426 - scale*(z*cos(b) - forward*sin(b))

trees = {}
tower = geometry('Skyport')
bank = geometry('Banks')
coast = np.concatenate([bank, geometry('Talus')])
assert trees['Skyport'].overlap(trees['Banks']), 'The tower has lost contact with the cliff'
for height in (56, 62, 68):
    hit = trees['Banks'].ray_cast((201, -100, height), (0, 1, 0))[0]
    assert hit and 48 < -hit.y < 60, (height, hit)

u, v = bluff(tower)
print('Tower right edge and crown height in the markup:', round(u.max()), round(v.min()))
assert abs(u.max() - 1305) < 20 and abs(v.min() - 15) < 20
# Allow individual outcrops to break the slope between the two red arrow tips.
u, v = bluff(coast[coast[:, 0] > 114])
for row in range(245, 536, 30):
    edge = u[abs(v-row) < 10].max()
    guide = 1115 + (row-245)*150/288
    assert abs(edge-guide) < 26, (row, edge, guide)
print('Cape contact and projected silhouette verified.')
