"""Original normalized architectural meshes for the framed rain-city panorama."""
import bpy
from pathlib import Path
OUT=Path(__file__).parent/'v2_sources'
def export(name,vertices,faces,uvs=None):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    uv=mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        for loop in poly.loop_indices:
            v=mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv=(v.y+.5,v.z+.5) if uvs else (v.x+.5,v.y+.5)
    bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},
        add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
export('SM_Pyramid', [(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(0,0,.5)],
       [(0,3,2,1),(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
export('SM_HoloPanel', [(0,-.5,-.5),(0,.5,-.5),(0,.5,.5),(0,-.5,.5)],[(0,3,2,1)],True)
# A tapered slab provides setbacks without a stack of identical cubes.
export('SM_TaperedTower', [(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),
                          (-.28,-.28,.5),(.28,-.28,.5),(.28,.28,.5),(-.28,.28,.5)],
       [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
