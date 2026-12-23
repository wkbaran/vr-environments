"""Create an original, reusable architectural kit in the live Blender scene.
Only our named collection is replaced. Unrelated Blender work is retained.
Normalized export meshes have their origin at the base; Unreal supplies metres.
"""
import bpy,math,json
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1];OUT=PROJECT/'Tools/plaza_sources';OUT.mkdir(exist_ok=True)
COL='RainCity_Plaza_Architecture'
old=bpy.data.collections.get(COL)
if old:
    for obj in list(old.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(old)
collection=bpy.data.collections.new(COL);bpy.context.scene.collection.children.link(collection)
SLOTS=['Glass','Structure','Roof','Accent','Sign','Stone']
colors=[(.025,.09,.10,1),(.15,.18,.19,1),(.04,.065,.05,1),(.05,.7,.8,1),(.1,.4,.5,1),(.015,.025,.035,1)]
materials=[]
for name,color in zip(SLOTS,colors):
    mat=bpy.data.materials.get('Plaza_'+name) or bpy.data.materials.new('Plaza_'+name);mat.diffuse_color=color;materials.append(mat)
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
        obj.location=(display_index*500,-2800,0);obj.scale=(140,140,180) if display_index<4 else ((680,680,1800) if display_index==4 else (490,490,1450))
        objects.append(obj);mesh.calc_loop_triangles()
        stats.append(dict(name=name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),slots=SLOTS))

def hall(a,x,y,z,w,d,h):
    a.block(x,y,z,w*.85,d*.85,h,0,.04)
    for xx in [-.45,.45]:
        for yy in [-.4,0,.4]:a.block(x+xx*w,y+yy*d,z,w*.055,d*.055,h,1,.01)
    a.block(x,y,z+h,w,d,.022,1)
    a.block(x,y,z+h+.022,w*.92,d*.92,.012,2)

# Descending terraces with broad roof gardens and small shaded pavilions.
a=Mesh();a.block(0,0,0,1,1,.07,1)
for z,h,w,d,x in [(.07,.26,.98,.98,0),(.364,.24,.76,.78,.10),(.638,.22,.54,.55,.20)]:
    hall(a,x,0,z,w,d,h)
a.block(.20,0,.892,.42,.43,.065,0)
a.block(.20,0,.957,.51,.52,.043,1)
a.export('SM_Plaza_Terrace',0)

# Recessed glazed hall under two floating roof plates and a clerestory.
a=Mesh();a.block(0,0,0,1,1,.08,1)
hall(a,0,0,.08,.97,.97,.38)
hall(a,.05,0,.50,.75,.83,.29)
hall(a,.05,0,.83,.45,.55,.136)
for y in [-.35,.35]:a.block(-.48,y,.47,.012,.18,.006,3,.01)
a.export('SM_Plaza_Pavilion',1)

# U-shaped courtyard retains an open center rather than filling its footprint.
a=Mesh();a.block(0,0,0,1,1,.08,1)
hall(a,.32,0,.08,.34,.98,.886)
hall(a,-.12,-.34,.08,.58,.30,.52)
hall(a,-.12,.34,.08,.58,.30,.66)
a.block(-.20,0,.085,.42,.28,.018,2)
a.export('SM_Plaza_Courtyard',2)

# Civic gallery: two volumes, a connecting canopy and staggered roof decks.
a=Mesh();a.block(0,0,0,1,1,.08,1)
hall(a,.14,-.29,.08,.72,.40,.886)
hall(a,-.08,.29,.08,.90,.40,.67)
a.block(.12,0,.57,.56,.30,.06,1)
a.block(-.46,.29,.75,.012,.25,.006,3,.01)
a.export('SM_Plaza_Gallery',3)

def pyramid(a,bands,crown):
    # Thin recessed belts interrupt a continuous opaque dark shell.
    z=0
    for lo,hi in bands:
        a.frustum(z,lo,1-z,1-lo,5)
        a.frustum(lo,hi,(1-lo)*.965,(1-hi)*.965,0)
        a.frustum(lo+(hi-lo)*.40,lo+(hi-lo)*.64,(1-lo-(hi-lo)*.40)*.975,(1-lo-(hi-lo)*.64)*.975,3)
        z=hi
    a.frustum(z,crown,1-z,1-crown,5)
    # A dark collar and inset luminous chamber keep the apex readable.
    a.frustum(crown,crown+.013,1-crown,1-crown-.013,1)
    a.frustum(crown+.013,crown+.032,(1-crown-.013)*.91,(1-crown-.032)*.91,0)
    a.frustum(crown+.024,crown+.027,(1-crown-.024)*.94,(1-crown-.027)*.94,3)
    a.frustum(crown+.032,1,1-crown-.032,.001,5)
    # Three luminous crest bars lie just above the sloped faces, below the crown.
    for lo,hi,span in [(crown-.055,crown-.051,.70),(crown-.041,crown-.037,.48),(crown-.027,crown-.023,.24)]:
        for side in range(4):
            n=len(a.v);pts=[]
            for z,t in [(lo,-1),(lo,1),(hi,1),(hi,-1)]:
                x=-(1-z)/2-.0003;y=t*(1-z)*span/2
                angle=side*math.pi/2
                pts.append((x*math.cos(angle)-y*math.sin(angle),x*math.sin(angle)+y*math.cos(angle),z))
            a.v.extend(pts);a.f.append((n+3,n+2,n+1,n));a.sl.append(4)


a=Mesh();pyramid(a,[(.26,.269),(.615,.628),(.845,.858)],.92)
a.export('SM_Plaza_Obsidian',4)
a=Mesh();pyramid(a,[(.31,.320),(.70,.712)],.89)
a.export('SM_Plaza_Lesser',5)
source=OUT/'Plaza_Architecture.blend'
bpy.data.libraries.write(str(source),{collection},fake_user=True)
(OUT/'mesh_manifest.json').write_text(json.dumps({'meshes':stats,'source':str(source)},indent=2))
print(json.dumps({'ok':True,'meshes':stats,'blend':str(source)}))
