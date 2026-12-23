"""Blender 5.3. Tideglass winter gardens and coastal brasswork in deck metres."""
import bpy,random,math
from math import sin,cos,pi,tau
from mathutils import Vector
from pathlib import Path
out=Path(__file__).resolve().parent/'SourcesV3'
rng=random.Random(315)
U=rng.uniform
collection=bpy.data.collections.new('Tideglass | Winter gardens')
bpy.context.scene.collection.children.link(collection)
sources=[bpy.data.objects['fern_02_'+k] for k in 'abcd']
v=[];f=[];uv=[];plants=[]
def plant(x,y,z,r):
    plants.append((rng.choice(sources),x,y,z,r,U(0,tau)))
def loop(points,k):
    start=len(v)
    for x,y,z in points:v.append((x,-y,z));uv.append((k,.2))
    return list(range(start,len(v)))
def join(a,b):
    for i in range(len(a)):f.append((a[i-1],b[i-1],b[i],a[i]))
def slab(x,y,z,a,b,h,k,r=.035,bevel=.012,rot=0,n=5):
    r=min(r,a*.499,b*.499);e=min(r*.79,h*.42,bevel)
    last=None
    for zz,d in [(z,e),(z+e,0),(z+h-e,0),(z+h,e)]:
        p=[]
        for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for j in range(n+1):
                t=pi*.5*(i+j/n)
                dx=sx*(a*.5-r)+(r-d)*cos(t);dy=sy*(b*.5-r)+(r-d)*sin(t)
                p.append((x+dx*cos(rot)-dy*sin(rot),y+dy*cos(rot)+dx*sin(rot),zz))
        ring=loop(p,k)
        if last:join(last,ring)
        else:f.append(ring)
        last=ring
    f.append(ring[::-1])
def post(x,y,z,r,h,k):
    slab(x,y,z,r*2,r*2,h,k,r,.01,0,3)
def room(x,y,z,w,d,h):
    # Projecting structural shells with an open corner and a deeply set back wall.
    for dz,delta,thick,k in [(-.44,-.59,.18,2),(-.28,0,.28,1),(0,-.25,.095,3),(h-.16,-.16,.18,3),(h,0,.245,1),(h+.23,-.31,.12,2)]:
        slab(x,y,z+dz,w+delta,d+delta,thick,k,1.15,.078,n=12)
    slab(x+.77,y-.73,z+.08,w-2.68,d-2.74,h-.2,8,.56,.04)
    for i in range(10):
        xx=x-w*.5+1.05+i*(w-2.1)/9
        slab(xx,y+d/2-.42,z,.06,.13,h,2,n=2)
        if i in [0,1,7,8]:
            for j in range(1,5):
                slab(xx+j*(w-2.1)/45,y+d/2-.32,z,.055,.24,h,3,rot=-.42,n=2)
        if i%3==1:
            post(xx+.28,y+d/2-1.1,z+h-1,.016,.94,2)
            post(xx+.28,y+d/2-1.1,z+h-1.14,.22,.18,4)
            post(xx+.28,y+d/2-1.1,z+h-1.01,.23,.08,3)
    for j in range(5):
        yy=y-d/2+1+j*(d-2)/4
        slab(x-w/2+.36,yy,z,.16,.065,h,2,n=2)
    for j in range(3):
        slab(x-w/2+1.1,y+.45,z+.64+j*.5,.62,2.6,.055,3)
        for l in range(7):
            slab(x-w/2+1.02,y-.57+l*.31,z+.70+j*.5,.25,.2,U(.14,.42),rng.choice([3,6,7]),n=2)
    slab(x,y+d/2-.97,z+.11,3.2,.74,.42,7,.19,.1)
    slab(x,y+d/2-1.26,z+.52,3.2,.19,.53,7,.085,.05)
    slab(x,y+d/2-.26,z+h-.17,w-1.97,.038,.036,4)
    # Suspended garden lip, stepped ceramic fascia, slatted drainage.
    for zz in [z-.06,z+h+.31]:
        slab(x,y+d/2-.15,zz,w-1.3,.72,.27,6,.3,.05)
        slab(x,y+d/2-.15,zz+.26,w-1.42,.6,.035,2,.23)
        for j in range(15):plant(x+(w-2)*(j/14-.5),y+d/2-.12,zz+.28,U(.64,1.46))
    for j in range(9):plant(x-w/2+.57,y+(d-1.7)*(j/8-.5),z+h+.34,U(.81,1.65))
room(17.7,-9.59,5.99,6.76,4.39,2.77)
room(26.8,-7.08,10.95,8.45,5.91,2.6)
room(37.7,-5.45,.19,7.77,5.3,2.4)
# Exterior catwalks, tapered bronze sun screens, aircraft lighting and rooftop fins
for x,y,z,a,b,count in [(150,22,25.8,37,31,94),(149,20,33.5,32,27,82),(151,16,41.2,26,23,68),(145,19,48.9,12,11,36)]:
    for j in range(count//2):
        t=.54+j*tau/count
        xx=x+(a+.55)*cos(t);yy=y+(b+.55)*sin(t)
        if j%13 in (1,2,3,4):
            for s0 in (-.36,0,.36):
                slab(xx-s0*sin(t),yy+s0*cos(t),z+.12,1.17,.15,3.48,3,rot=t+.31,n=2)
        else:post(xx,yy,z+.06,.065,1.12,2)
        slab(xx,yy,z+1.13,.119,tau*a/count+.1,.118,2,rot=t,n=2)
        if j%7==0:slab(xx,yy,z+.18,.28,1.21,.15,4,rot=t,n=2)
for x,y,z,r in [(145,19,63.33,11),(155,34,56.88,6),(143,1,56.88,7),(162,13,60.12,7)]:
    for i in range(6):
        slab(x-1,y+(i-2.5)*r*.21,z-.26,r*1.14,.42,.84,6,.2,.09)
    for i in range(3):
        post(x,y+i*.94,z-.15,.106,2.46+i,2)
        post(x,y+i*.94,z+2.31+i,.12,.27,4)
for j in range(16):plant(17.8+U(-3.8,3.8),-7.46,5.67,U(.7,1.22))
for j in range(7):plant(2.31+U(-.055,.055),-1.61+j*.16,.207,U(.39,.65))
for j in range(5):plant(1.57+U(-.17,.17),-2.08+U(-.15,.15),.321,U(.54,.91))
# Fluted vase with bronze foot on the tea table
last=None
for z,r in [(0,.031),(.006,.035),(.013,.036),(.03,.046),(.054,.049),(.073,.044),(.097,.029),(.118,.019),(.125,.021),(.125,.016),(.108,.015)]:
    ring=loop([(.087+(r+.0011*sin(18*t))*cos(t),.102+(r+.0011*sin(18*t))*sin(t),.441+z) for t in [tau*i/108 for i in range(108)]],9)
    if last:join(last,ring)
    last=ring
post(.087,.102,.44,.033,.006,3)
plant(.087,.102,.564,.211)
def export(name):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
    assert not mesh.validate(),name
    ob=bpy.data.objects.new(name,mesh);collection.objects.link(ob)
    layer=mesh.uv_layers.new()
    for l in mesh.loops:layer.data[l.index].uv=uv[l.vertex_index]
    mesh.materials.append(bpy.data.materials.new(name))
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
    print(name,len(v),len(f))
    v.clear();f.clear();uv.clear()
export('SM_WinterGardens')
for o,x,y,z,r,t in plants:
    m=o.data;layer=m.uv_layers.active
    cache={}
    for poly in m.polygons:
        face=[]
        for j in poly.loop_indices:
            l=m.loops[j];coord=tuple(layer.data[j].uv);key=(l.vertex_index,coord)
            if key not in cache:
                dx,dy,dz=m.vertices[l.vertex_index].co*r
                cache[key]=len(v);uv.append(coord)
                v.append((x+dx*cos(t)-dy*sin(t),-y+dy*cos(t)+dx*sin(t),z+dz))
            face.append(cache[key])
        f.append(face)
export('SM_Bracken')
im=bpy.data.images['fern_02_nor_gl.png']
im.file_format='PNG'
im.save(filepath=str(out/'T_BrackenNormal.png'),save_copy=True)
# Keep Blender preview materials separate from Unreal's single draw section.
garden=bpy.data.objects['SM_WinterGardens']
ferns=bpy.data.objects['SM_Bracken']
ferns.data.materials[0]=bpy.data.objects['fern_02_b'].data.materials[0]
colors=[('Pearl enamel',(.54,.6,.61)),('Graphite',(.025,.037,.041)),('Bronze',(.35,.125,.046)),('Opal',(1,.67,.26)),('Seal',(.03,.031,.032)),('Verdigris',(.083,.22,.2)),('Sienna',(.57,.117,.044)),('Amber',(.94,.34,.08)),('Celadon',(.086,.29,.25))]
garden.data.materials.clear()
for label,rgb in colors:
    material=bpy.data.materials.new('Tideglass '+label)
    material.diffuse_color=(*rgb,1)
    material.use_nodes=True
    shader=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value=(*rgb,1)
    shader.inputs['Roughness'].default_value=.27 if label in ('Celadon','Bronze') else .48
    if label=='Bronze':shader.inputs['Metallic'].default_value=.78
    if label in ('Amber','Opal'):
        shader.inputs['Emission Color'].default_value=(*rgb,1)
        shader.inputs['Emission Strength'].default_value=2.5 if label=='Opal' else .55
    garden.data.materials.append(material)
for p in garden.data.polygons:p.material_index=round(garden.data.uv_layers[0].data[p.loop_start].uv.x)-1
preview=bpy.data.scenes.new('Tideglass | Gardens')
preview.collection.children.link(garden.users_collection[0])
preview.world=bpy.context.scene.world
bpy.data.libraries.write(str(out/'TideglassGardens.blend'),{preview},fake_user=True,compress=True)
