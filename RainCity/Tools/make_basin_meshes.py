"""Generate hillside and moving traffic geometry from the shared basin map."""
import bpy,sys,math,random
from pathlib import Path
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE))
from basin_layout import load,world,edge,terrain_height
L=load();OUT=HERE/'v2_sources'
def export(name,verts,faces,colors=None,slots=None,indices=None):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    uv=mesh.uv_layers.new(name='UVMap')
    for loop in mesh.loops:
        v=mesh.vertices[loop.vertex_index].co;uv.data[loop.index].uv=(v.x*.01,v.y*.01)
    if colors:
        attr=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
        for loop in mesh.loops:attr.data[loop.index].color=colors[loop.vertex_index]
    for slot in slots or ['Surface']:mesh.materials.append(bpy.data.materials.new(slot))
    if indices:
        for poly,i in zip(mesh.polygons,indices):poly.material_index=i
    bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},add_leaf_bones=False,
        axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE',colors_type='LINEAR')
verts=[];faces=[]
for i in range(61):
    x=i*20
    for j in range(25):
        y=edge(x)+(900-edge(x))*j/24
        verts.append(world(L,x,y,terrain_height(L,x,y)-.4))
for i in range(60):
    for j in range(24):
        a=i*25+j;b=(i+1)*25+j;faces.extend([(a,b,b+1),(a,b+1,a+1)])
export('SM_BasinHillside',verts,faces)
verts=[];faces=[];colors=[];indices=[]
def box(center,size,color,slot):
    base=len(verts);x,y,z=center;sx,sy,sz=[s/2 for s in size]
    verts.extend([(x+dx*sx,y+dy*sy,z+dz*sz) for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
    colors.extend([color]*8)
    for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:faces.append(tuple(base+i for i in f));indices.append(slot)
for route,count in [(0,18),(1,10),(2,3)]:
    for i in range(count):
        color=(i/count,route/2,float(i%2),1);length=28 if route==2 else 4.4;width=3 if route==2 else 2.1
        box((0,0,1.0),(length,width,1.5),color,0)
        box((0,0,2.0),(length*.65,width*.85,.65),color,1)
        for y in [-.65,.65]:
            box((length/2,y,1),(0.12,.4,.3),color,2)
            box((-length/2,y,1),(.12,.4,.25),color,3)
export('SM_BasinTraffic',verts,faces,colors,['Body','Windows','Headlights','Taillights'],indices)
