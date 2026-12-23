"""Original lounge meshes and seamless temporary PBR textures. Run in Blender."""
import bpy, math, random, json
import numpy as np
from pathlib import Path
from mathutils import Vector
OUT=Path(__file__).parent/'v2_sources'
OUT.mkdir(exist_ok=True)
rng=random.Random(121)

def clear():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)
def cube(name,bevel=.1):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object;o.name=name
    b=o.modifiers.new('Rounded corners','BEVEL');b.width=bevel;b.segments=5
    bpy.ops.object.modifier_apply(modifier=b.name)
    return o
def curve(name,points,radius,material,closed=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=2
    s=c.splines.new('POLY');s.points.add(len(points)-1)
    for p,v in zip(s.points,points):p.co=(*v,1)
    s.use_cyclic_u=closed
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(mat(material))
    return o
def export(name):
    bpy.ops.object.select_all(action='SELECT')
    for obj in list(bpy.context.selected_objects):
        bpy.context.view_layer.objects.active=obj
        if obj.type=='CURVE': bpy.ops.object.convert(target='MESH')
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
    bpy.ops.object.join()
    obj=bpy.context.object;obj.name=name
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for f in obj.data.polygons:f.use_smooth=True
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.1519,island_margin=.02)
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,
        object_types={'MESH'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',
        apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
    return len(obj.data.polygons)

polys={}
clear();o=cube('Pad',.13);o.data.materials.append(mat('Fabric'));o.data.materials.append(mat('Piping'))
mod=o.modifiers.new('Cloth surface','SUBSURF');mod.subdivision_type='SIMPLE';mod.levels=2
bpy.ops.object.modifier_apply(modifier=mod.name)
for v in o.data.vertices:
    x,y,z=v.co
    edge=math.exp(-((max(abs(x),abs(y))-.37)/.10)**2)
    v.co.z+=math.copysign(.015,z)*math.sin(32*x+5*math.sin(y*9))*edge*(abs(z)>.25)
for z in [-.36,.36]:
    points=[]
    for i in range(96):
        a=2*math.pi*i/96
        points.append((.47*math.copysign(abs(math.cos(a))**.25,math.cos(a)),
                       .47*math.copysign(abs(math.sin(a))**.25,math.sin(a)),z))
    curve('Tailored welt',points,.006,'Piping',True)
polys['SM_TailoredCushion']=export('SM_TailoredCushion')

clear();verts=[];faces=[]
for j in range(25):
    lat=-math.pi/2+.001+(math.pi-.002)*j/24
    for i in range(48):
        a=2*math.pi*i/48
        signed=lambda v,p: math.copysign(abs(v)**p,v)
        x=.5*signed(math.cos(lat),.55)*signed(math.cos(a),.4)
        y=.5*signed(math.cos(lat),.55)*signed(math.sin(a),.4)
        z=.5*signed(math.sin(lat),.55)
        z+=.007*math.sin(35*x)*math.sin(23*y)
        verts.append((x,y,z))
for j in range(24):
    for i in range(48):
        a=j*48+i;b=j*48+(i+1)%48;faces.append((a,b,b+48,a+48))
mesh=bpy.data.meshes.new('Pillow');mesh.from_pydata(verts,[],faces);mesh.update()
o=bpy.data.objects.new('Pillow',mesh);bpy.context.collection.objects.link(o);o.data.materials.append(mat('Fabric'))
polys['SM_PlumpPillow']=export('SM_PlumpPillow')

clear();verts=[];faces=[]
for j in range(33):
    for i in range(49):
        x=-.7+i*1.4/48;y=-.5+j/32
        z=.025*math.sin(y*34+x*5)+.012*math.sin(y*61-x*9)-max(0,x-.36)*1.3
        verts.append((x,y,z))
for j in range(32):
    for i in range(48):
        a=j*49+i;faces.append((a,a+1,a+50,a+49))
mesh=bpy.data.meshes.new('Draped cloth');mesh.from_pydata(verts,[],faces);mesh.update()
o=bpy.data.objects.new('Throw',mesh);bpy.context.collection.objects.link(o);o.data.materials.append(mat('Throw'))
sol=o.modifiers.new('Fabric hem thickness','SOLIDIFY');sol.thickness=.003
bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=sol.name)
polys['SM_DrapedThrow']=export('SM_DrapedThrow')

clear()
for leaf in range(15):
    angle=leaf*2.399;h=.55+leaf*.055;reach=.38+(leaf%4)*.08
    direction=Vector((math.cos(angle),math.sin(angle),0));side=Vector((-direction.y,direction.x,0))
    points=[(0,0,0),tuple(direction*.08+Vector((0,0,h*.55))),tuple(direction*reach*.38+Vector((0,0,h)))]
    curve('Stem',points,.006,'Stem')
    verts=[];faces=[]
    for j in range(13):
        t=j/12;center=direction*(reach*.3+reach*t)+Vector((0,0,h+.13*math.sin(math.pi*t)-.32*t*t))
        width=.15*math.sin(math.pi*t)**.7
        for s in [-1,0,1]:verts.append(tuple(center+side*width*s+Vector((0,0,-abs(s)*width*.22))))
    for j in range(12):
        a=j*3;faces.extend([(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)])
    mesh=bpy.data.meshes.new('Curved leaf');mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new('Leaf',mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(mat('Leaf'))
polys['SM_LoungePlant']=export('SM_LoungePlant')

clear();verts=[];faces=[]
profile=[(.042,0),(.047,.012),(.052,.105),(.05,.115),(.044,.115),(.044,.105),(.038,.014),(0,.014)]
for radius,z in profile:
    for i in range(48):
        a=2*math.pi*i/48;verts.append((radius*math.cos(a),radius*math.sin(a),z))
for j in range(len(profile)-1):
    for i in range(48):
        a=j*48+i;b=j*48+(i+1)%48;faces.append((a,b,b+48,a+48))
mesh=bpy.data.meshes.new('Glazed cup');mesh.from_pydata(verts,[],faces);mesh.update()
obj=bpy.data.objects.new('Cup',mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(mat('Ceramic'))
curve('Handle',[(.049+.035*math.sin(math.pi*i/24),0,.06+.033*math.cos(math.pi*i/24)) for i in range(25)],.006,'Ceramic')
polys['SM_CeramicCup']=export('SM_CeramicCup')

clear();o=cube('Rounded hardwood',.025);o.data.materials.append(mat('Wood'))
polys['SM_RoundedJoinery']=export('SM_RoundedJoinery')

# Periodic texture signals produce seamless maps. No reference images are used.
N=1024
y,x=np.mgrid[0:N,0:N].astype(np.float32)/N
def save_png(name,rgb):
    rgb=np.asarray(rgb,dtype=np.float32)
    if rgb.ndim==2:rgb=np.repeat(rgb[:,:,None],3,axis=2)
    rgba=np.ones((N,N,4),dtype=np.float32);rgba[:,:,:3]=np.clip(rgb,0,1)
    image=bpy.data.images.new(name,width=N,height=N,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(rgba.ravel());image.filepath_raw=str(OUT/(name+'.png'));image.file_format='PNG';image.save()
    bpy.data.images.remove(image)
def pbr(name,height,color,rough,normal_strength):
    height=np.asarray(height,dtype=np.float32)
    variation=(height-height.mean())/(height.std()+1e-6)
    base=np.stack([np.clip(c*(1+.055*variation),0,1) for c in color],axis=2)
    dx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*normal_strength
    dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*normal_strength
    norm=np.stack([-dx,-dy,np.ones_like(dx)],axis=2);norm/=np.linalg.norm(norm,axis=2)[:,:,None]
    orm=np.zeros((N,N,3),dtype=np.float32);orm[:,:,0]=1;orm[:,:,1]=np.clip(rough+.025*variation,.1,1)
    save_png(name+'_BaseColor',base);save_png(name+'_Normal',norm*.5+.5);save_png(name+'_ORM',orm)
weave=np.sin(2*math.pi*x*128)*np.sin(2*math.pi*y*128)+.25*np.cos(2*math.pi*x*32)+.2*np.sin(2*math.pi*y*35)
pbr('T_Weave',weave,(.66,.63,.58),.88,.07)
grain=np.sin(2*math.pi*(y*30+.3*np.sin(x*2*math.pi)+.13*np.sin(x*6*math.pi)))+.35*np.sin(2*math.pi*y*101+.4*np.sin(2*math.pi*x*3))
pbr('T_Walnut',grain,(.36,.21,.10),.64,.035)
stone=np.zeros((N,N),np.float32)
for i in range(1,16):stone+=np.sin(2*math.pi*(x*(i*3)+y*(i*7))+.7*i)*np.cos(2*math.pi*y*(i*4))/(i**.7)
pbr('T_Stone',stone,(.24,.25,.25),.78,.4)
(OUT/'source_report.json').write_text(json.dumps({'mesh_polygons':polys,'texture_size':N,'license':'Original procedural assets created for this project'},indent=2))
print('V2_SOURCES_COMPLETE',polys)
