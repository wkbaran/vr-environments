"""Create an original, reusable architectural kit in the live Blender scene.
Only our named collection is replaced. Unrelated Blender work is retained.
Normalized export meshes have their origin at the base; Unreal supplies metres.
"""
import bpy,math,json
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1];OUT=PROJECT/'Tools/circuit_sources';OUT.mkdir(exist_ok=True)
COL='RainCity_Circuit_Architecture'
old=bpy.data.collections.get(COL)
if old:
    for obj in list(old.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(old)
collection=bpy.data.collections.new(COL);bpy.context.scene.collection.children.link(collection)
SLOTS=['Glass','Structure','Roof','Accent','Sign','Stone']
colors=[(.025,.08,.12,1),(.07,.10,.14,1),(.025,.035,.05,1),(.05,.35,.95,1),(.15,.75,1,1),(.012,.022,.035,1)]
materials=[]
for name,color in zip(SLOTS,colors):
    mat=bpy.data.materials.get('Circuit_'+name) or bpy.data.materials.new('Circuit_'+name);mat.diffuse_color=color;materials.append(mat)
stats=[];objects=[]

class Mesh:
    def __init__(self):self.v=[];self.f=[];self.sl=[]
    def block(self,x,y,z,w,d,h,slot=0,cut=.06):
        # Chamfered corners catch light and break the box silhouette.
        c=min(w,d)*cut
        points=[(-w/2+c,-d/2),(w/2-c,-d/2),(w/2,-d/2+c),(w/2,d/2-c),(w/2-c,d/2),(-w/2+c,d/2),(-w/2,d/2-c),(-w/2,-d/2+c)]
        n=len(self.v)
        self.v.extend([(x+a,y+b,z+zz) for zz in [0,h] for a,b in points])
        self.f.extend([tuple(n+i for i in reversed(range(8))),tuple(n+8+i for i in range(8))]);self.sl.extend([slot]*2)
        for i in range(8):self.f.append((n+i,n+(i+1)%8,n+(i+1)%8+8,n+i+8));self.sl.append(slot)
    def beam(self,start,end,radius=.005,slot=1):
        from mathutils import Vector
        p=Vector(start);q=Vector(end);d=(q-p).normalized()
        ref=Vector((0,0,1)) if abs(d.z)<.9 else Vector((1,0,0))
        u=d.cross(ref).normalized()*radius;v=d.cross(u).normalized()*radius;n=len(self.v)
        for center in [p,q]:
            for i in range(6):self.v.append(tuple(center+u*math.cos(i*math.tau/6)+v*math.sin(i*math.tau/6)))
        self.f.extend([tuple(n+i for i in reversed(range(6))),tuple(n+6+i for i in range(6))]);self.sl.extend([slot]*2)
        for i in range(6):self.f.append((n+i,n+(i+1)%6,n+(i+1)%6+6,n+i+6));self.sl.append(slot)
    def path(self,points,radius=.005,slot=3):
        for p,q in zip(points,points[1:]):self.beam(p,q,radius,slot)

    def frustum(self,z0,z1,w0,w1,slot=5):
        n=len(self.v)
        for z,w in [(z0,w0),(z1,w1)]:
            self.v.extend([(-w/2,-w/2,z),(w/2,-w/2,z),(w/2,w/2,z),(-w/2,w/2,z)])
        self.f.extend([(n+3,n+2,n+1,n),(n+4,n+5,n+6,n+7)])
        self.sl.extend([slot]*2)
        for i in range(4):
            self.f.append((n+i,n+(i+1)%4,n+(i+1)%4+4,n+i+4));self.sl.append(slot)

    def tower(self,x,y,w,d,z,h,tiers,style=0):
        for j,(lo,hi,shrink,shift) in enumerate(tiers):
            ww=w*shrink;dd=d*shrink;xx=x+shift*w;bottom=z+lo*h;hh=(hi-lo)*h
            self.block(xx,y,bottom,ww,dd,hh,0)
            # Deep reveals at corners and regularly spaced external ribs.
            for side in [-1,1]:
                for q in [-.43,-.22,0,.22,.43]:
                    self.block(xx+side*ww*.493,y+q*dd,bottom,.018*w,.018*d,hh,1,.01)
                    self.block(xx+q*ww,y+side*dd*.493,bottom,.018*w,.018*d,hh,1,.01)
            for f in [.24,.49,.74]:
                self.block(xx,y,bottom+hh*f,ww*1.012,dd*1.012,h*.006,1)
            self.block(xx,y,bottom+hh-h*.022,ww*1.03,dd*1.03,h*.022,1)
            self.block(xx,y,bottom+hh,ww*1.01,dd*1.01,h*.006,2)
            # Roof garden/infrastructure decks and restrained illuminated cornices.
            self.block(xx-ww*.5,y,bottom+hh-h*.007,w*.012,dd*.78,h*.003,3,.01)
        top=z+tiers[-1][1]*h;sw=w*tiers[-1][2];sd=d*tiers[-1][2];xx=x+tiers[-1][3]*w
        for q in [-.24,.24]:self.block(xx,y+q*sd,top,sw*.28,sd*.26,h*.025,2)
        self.block(xx,y,top,sw*.08,sd*.08,h*.05,1,.01)
    def export(self,name,display_index):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.update()
        obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj)
        for mat in materials:mesh.materials.append(mat)
        for p,slot in zip(mesh.polygons,self.sl):p.material_index=slot
        uv=mesh.uv_layers.new(name='UVMap')
        for p in mesh.polygons:
            for loop in p.loop_indices:
                v=mesh.vertices[mesh.loops[loop].vertex_index].co
                uv.data[loop].uv=(v.y,v.z) if abs(p.normal.x)>.5 else (v.x,v.z)
                if p.material_index==4:
                    # Each display has its own 0..1 coordinates; FBX flips V in Unreal.
                    axis=1 if abs(p.normal.x)>.5 else 0
                    vv=[mesh.vertices[i].co for i in p.vertices]
                    lo=min(t[axis] for t in vv);hi=max(t[axis] for t in vv)
                    bottom=min(t.z for t in vv);top=max(t.z for t in vv)
                    uv.data[loop].uv=((v[axis]-lo)/max(hi-lo,.00001),(v.z-bottom)/max(top-bottom,.00001))
        # Deselect, without changing or deleting the user's other objects.
        for selected in list(bpy.context.selected_objects):selected.select_set(False)
        obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
        # A metre-scale display lineup in Blender; export above stays normalized.
        obj.location=(display_index*500,-3900,0);obj.scale=(90,90,160) if display_index<4 else (850,850,1000)
        objects.append(obj);mesh.calc_loop_triangles()
        stats.append(dict(name=name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),slots=SLOTS))

def equipment(a,x,y,z,w,d,h):
    a.block(x,y,z,w*.94,d*.94,h,0,.03)
    for yy in [-.43,-.21,0,.21,.43]:
        a.block(x-w*.49,y+yy*d,z,w*.035,d*.045,h,1,.01)
    for f in [.05,.32,.64,.95]:a.block(x,y,z+h*f,w,d,.018,1,.025)
    a.block(x,y,z+h,w,d,.025,2)

def trace(a,x,y,z,w,d):
    a.path([(x-w*.36,y-d*.32,z),(x-w*.36,y+d*.12,z),(x+w*.16,y+d*.12,z),(x+w*.16,y+d*.36,z)],.006,3)
    a.block(x+w*.16,y+d*.36,z-.004,.035,.035,.012,4)

# Relay blocks with offset roof equipment and an illuminated right-angle route.
a=Mesh();a.block(0,0,0,1,1,.08,1)
equipment(a,0,0,.08,.96,.96,.59)
equipment(a,.12,.16,.705,.53,.51,.23)
trace(a,0,0,.70,.94,.94)
a.block(.12,.16,.96,.21,.19,.04,1)
a.export('SM_Circuit_Relay',0)

# A cooling plant: narrow mechanical stacks with deep dark gaps between them.
a=Mesh();a.block(0,0,0,1,1,.10,1)
for y,h in [(-.32,.76),(0,.86),(.32,.66)]:
    equipment(a,.03,y,.10,.91,.26,h)
    a.block(-.43,y,.16,.012,.035,h*.8,3,.01)
a.block(.03,0,.985,.30,.18,.015,1)
a.export('SM_Circuit_CoolingStack',1)

# Two data halls joined by a high service bridge.
a=Mesh();a.block(0,0,0,1,1,.08,1)
equipment(a,0,-.29,.08,.94,.39,.88)
equipment(a,.08,.29,.08,.75,.39,.69)
a.block(.08,0,.60,.47,.26,.095,1)
a.path([(-.45,-.29,.87),(-.45,-.10,.87),(-.20,-.10,.87),(-.20,.29,.87)],.006,3)
a.export('SM_Circuit_BridgeNode',2)

# Armored vault with a recessed glazed upper lantern and a patterned rooftop.
a=Mesh();a.block(0,0,0,1,1,.60,5,.18)
for yy in [-.36,-.12,.12,.36]:a.block(-.49,yy,.08,.04,.08,.44,1,.02)
equipment(a,.10,0,.60,.65,.72,.31)
trace(a,0,0,.61,.95,.95)
a.block(.10,0,.935,.40,.50,.065,2)
a.export('SM_Circuit_DataVault',3)

# Grid Heart: a compact physical hub under two interlocking spatial rings.
# Grid Heart uses a 1,000 m height parameter, with its main ring centered there.
# Its upper arc reaches about 1,449 m above the basin, visible from the seated view.
a=Mesh();a.block(0,0,0,.70,.70,.06,1,.30)
for y in [-.23,.23]:equipment(a,.08,y,.06,.43,.17,.28)
equipment(a,.10,0,.06,.30,.25,.64)
a.block(.10,0,.725,.36,.31,.04,1,.20)
for y in [-.30,-.15,0,.15,.30]:
    a.path([(-.31,y,.066),(-.08,y,.066),(-.08,y*.65,.066),(.20,y*.65,.066)],.0035,3)
for x,y in [(-.21,-.23),(-.21,.23),(.25,0)]:
    a.beam((x,y,.12),(x,y,.76),.008,1)
    a.beam((x,y,.76),(-.02,y*.75,.98),.006,1)
for cx,cy,cz,ry,rz,tilt in [(-.03,-.04,1,.34,.445,.10),(.06,.14,1.13,.19,.248,.13)]:
    points=[]
    for j in range(65):
        t=j*math.tau/64
        points.append((cx+tilt*math.sin(t),cy+ry*math.cos(t),cz+rz*math.sin(t)))
    a.path(points,.0038,4)
    for j in range(0,64,8):
        p=points[j];a.block(p[0],p[1],p[2]-.008,.013,.013,.016,4,.20)
a.export('SM_Circuit_GridHeart',4)
source=OUT/'Circuit_Architecture.blend'
bpy.data.libraries.write(str(source),{collection},fake_user=True)
(OUT/'mesh_manifest.json').write_text(json.dumps({'meshes':stats,'source':str(source)},indent=2))
print(json.dumps({'ok':True,'meshes':stats,'blend':str(source)}))
