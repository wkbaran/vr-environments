"""Create an original, reusable architectural kit in the live Blender scene.
Only our named collection is replaced. Unrelated Blender work is retained.
Normalized export meshes have their origin at the base; Unreal supplies metres.
"""
import bpy,math,json
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1];OUT=PROJECT/'Tools/crim_sources';OUT.mkdir(exist_ok=True)
COL='RainCity_Crim_Architecture'
old=bpy.data.collections.get(COL)
if old:
    for obj in list(old.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(old)
collection=bpy.data.collections.new(COL);bpy.context.scene.collection.children.link(collection)
SLOTS=['Glass','Structure','Roof','Accent','Sign']
colors=[(.06,.045,.055,1),(.12,.08,.09,1),(.03,.025,.04,1),(.95,.025,.05,1),(1,.13,.25,1)]
materials=[]
for name,color in zip(SLOTS,colors):
    mat=bpy.data.materials.get('Crim_'+name) or bpy.data.materials.new('Crim_'+name);mat.diffuse_color=color;materials.append(mat)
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
        obj.location=(display_index*210,-1800,0);obj.scale=(140,140,600) if display_index<4 else (340,340,2300)
        objects.append(obj);mesh.calc_loop_triangles()
        stats.append(dict(name=name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),slots=SLOTS))

def facade(a,x,y,z,w,d,h):
    a.block(x,y,z,w*.94,d*.94,h,0,.045)
    for side in [-1,1]:
        for q in [-.43,0,.43]:
            a.block(x+side*w*.48,y+q*d,z,w*.035,d*.045,h,1,.01)
    for f in [0,.22,.46,.70,.96]:a.block(x,y,z+h*f,w,d,h*.025,1)
    a.block(x,y,z+h,w,d,.014,2)

def sign(a,x,y,z,w,h):
    # Recessed display with a solid frame, facing the terrace side of the basin.
    a.block(x,y,z,.026,w,h,1,.01)
    a.block(x-.018,y,z+.008,.006,w*.82,h-.016,4,.01)

def crown(a,x,y,z,w,d):
    a.block(x,y,z,w,d,.025,1)
    a.block(x-w*.5-.004,y,z+.006,.012,d*.72,.009,3,.01)
    a.block(x+.08,y,z+.025,w*.40,d*.42,.035,2)

# Tall hotel slab above a broad club podium, with a vertical blade sign.
a=Mesh();facade(a,0,0,0,.98,.98,.21)
facade(a,.08,.04,.224,.78,.72,.70)
crown(a,.08,.04,.938,.82,.77)
sign(a,-.34,-.18,.33,.26,.51)
a.block(-.50,0,.18,.012,.89,.012,3,.01)
a.export('SM_Crim_BladeHotel',0)

# Stacked venues with alternating setbacks and several separate media panels.
a=Mesh()
for z,h,w,d,x in [(0,.28,.98,.98,0),(.294,.27,.85,.90,.055),(.578,.28,.72,.79,.11)]:
    facade(a,x,0,z,w,d,h)
    sign(a,x-w*.5-.015,-.08,z+.045,d*.60,h*.64)
crown(a,.11,0,.87,.78,.85)
a.block(.2,.12,.93,.26,.24,.07,2)
a.export('SM_Crim_StackedClubs',1)

# Paired narrow towers enclosing a dark slot, joined by a rooftop marquee.
a=Mesh();facade(a,0,0,0,1,1,.16)
for y,h in [(-.28,.70),(.28,.78)]:
    facade(a,.06,y,.174,.80,.38,h)
    sign(a,-.365,y,.35,.24,.43)
a.block(.07,0,.965,.91,.96,.035,1)
a.block(-.395,0,.972,.012,.86,.009,3,.01)
a.export('SM_Crim_TwinMarquee',2)

# Broad theater base and an offset tower with a rooftop billboard structure.
a=Mesh();facade(a,0,0,0,1,1,.32)
facade(a,.12,.15,.334,.70,.62,.48)
for y in [-.27,.27]:a.block(.04,y,.826,.04,.04,.14,1,.01)
sign(a,-.18,0,.84,.76,.16)
sign(a,-.515,.10,.10,.62,.17)
for z in [.06,.29]:a.block(-.515,0,z,.01,.90,.009,3,.01)
a.export('SM_Crim_MediaTheater',3)
source=OUT/'Crim_Architecture.blend'
bpy.data.libraries.write(str(source),{collection},fake_user=True)
(OUT/'mesh_manifest.json').write_text(json.dumps({'meshes':stats,'source':str(source)},indent=2))
print(json.dumps({'ok':True,'meshes':stats,'blend':str(source)}))
