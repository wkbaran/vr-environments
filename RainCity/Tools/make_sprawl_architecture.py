"""Create an original, reusable architectural kit in the live Blender scene.
Only our named collection is replaced. Unrelated Blender work is retained.
Normalized export meshes have their origin at the base; Unreal supplies metres.
"""
import bpy,math,json
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1];OUT=PROJECT/'Tools/sprawl_sources';OUT.mkdir(exist_ok=True)
COL='RainCity_Sprawl_Architecture'
old=bpy.data.collections.get(COL)
if old:
    for obj in list(old.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(old)
collection=bpy.data.collections.new(COL);bpy.context.scene.collection.children.link(collection)
SLOTS=['Glass','Structure','Roof','Accent','Sign','Stone']
colors=[(.025,.08,.12,1),(.07,.10,.14,1),(.025,.035,.05,1),(.05,.35,.95,1),(.15,.75,1,1),(.012,.022,.035,1)]
materials=[]
for name,color in zip(SLOTS,colors):
    mat=bpy.data.materials.get('Sprawl_'+name) or bpy.data.materials.new('Sprawl_'+name);mat.diffuse_color=color;materials.append(mat)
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
        obj.location=(display_index*500,-6600,0);obj.scale=(90,90,160) if display_index<4 else (300,300,500)
        objects.append(obj);mesh.calc_loop_triangles()
        stats.append(dict(name=name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),slots=SLOTS))

def volume(a,x,y,z,w,d,h,bands=5):
    a.block(x,y,z,w*.94,d*.94,h,0,.04)
    for i in range(bands+1):a.block(x,y,z+h*i/bands,w,d,.012,1,.04)
    for yy in [-.43,.43]:a.block(x-w*.49,y+yy*d,z,w*.045,d*.055,h,1,.01)
    a.block(x,y,z+h,w,d,.018,2)
def panel(a,x,y,z,w,h):
    a.block(x,y,z,.03,w,h,1,.02)
    a.block(x-.02,y,z+.008,.008,w*.88,h-.016,4,.01)
def rooftop(a,x,y,z,w,d,h):
    for q in [-.23,.23]:a.block(x,y+q*d,z,w*.28,d*.23,h,2)
def ring(a,r,z,slot=3):
    a.path([(r*math.cos(i*math.tau/64),r*math.sin(i*math.tau/64),z) for i in range(65)],.008,slot)

a=Mesh();a.block(0,0,0,1,1,.08,1)
for y,h in [(-.33,.78),(0,.91),(.33,.67)]:
    volume(a,0,y,.08,.95,.29,h,6);rooftop(a,0,y,.08+h+.018,.7,.25,.012)
a.export('SM_Sprawl_Rowhouses',0)
a=Mesh();a.block(0,0,0,1,1,.07,1)
volume(a,.31,0,.07,.35,.96,.91,7)
for y,h in [(-.34,.68),(.34,.78)]:volume(a,-.13,y,.07,.55,.29,h,6)
a.block(-.14,0,.08,.40,.32,.02,2);a.export('SM_Sprawl_Courtyard',1)
a=Mesh();volume(a,0,0,0,.98,.98,.55,5);volume(a,.14,.07,.568,.63,.72,.36,4)
rooftop(a,.14,.07,.946,.50,.55,.054)
for y in [-.32,.32]:a.block(-.50,y,.18,.012,.19,.016,3,.01)
a.export('SM_Sprawl_Workshop',2)
a=Mesh();a.block(0,0,0,1,1,.08,1)
for z,h,w,d,x in [(.08,.35,.96,.96,0),(.448,.28,.76,.77,.09),(.746,.21,.55,.58,.19)]:volume(a,x,0,z,w,d,h,3)
rooftop(a,.19,0,.975,.4,.4,.025);a.export('SM_Sprawl_TerracedBlock',3)
a=Mesh();a.block(0,0,0,1.2,1.2,.025,1,.30);a.block(0,0,.025,1.02,1.02,.025,5,.30)
ring(a,.55,.06);ring(a,.39,.068);ring(a,.18,.075,4)
for j in range(16):
    t=j*math.tau/16
    pts=[]
    for k in range(17):
        f=k/16;r=.40*(1-f)+.06*f;z=.08+.82*math.sin(f*math.pi)*(.82+.18*math.sin(j*1.7))
        pts.append((r*math.cos(t),r*math.sin(t),z))
    a.path(pts,.006,4)
a.export('SM_Sprawl_Fountain',4)

source=OUT/'Sprawl_Architecture.blend'
bpy.data.libraries.write(str(source),{collection},fake_user=True)
(OUT/'mesh_manifest.json').write_text(json.dumps({'meshes':stats,'source':str(source)},indent=2))
print(json.dumps({'ok':True,'meshes':stats}))
