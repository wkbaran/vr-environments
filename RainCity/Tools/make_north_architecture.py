"""Create an original, reusable architectural kit in the live Blender scene.
Only our named collection is replaced. Unrelated Blender work is retained.
Normalized export meshes have their origin at the base; Unreal supplies metres.
"""
import bpy,math,json
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1];OUT=PROJECT/'Tools/north_sources';OUT.mkdir(exist_ok=True)
COL='RainCity_North_Architecture'
old=bpy.data.collections.get(COL)
if old:
    for obj in list(old.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(old)
collection=bpy.data.collections.new(COL);bpy.context.scene.collection.children.link(collection)
SLOTS=['Glass','Structure','Roof','Accent','Sign']
colors=[(.06,.09,.11,1),(.23,.20,.16,1),(.035,.10,.06,1),(1,.55,.17,1),(.8,.9,1,1)]
materials=[]
for name,color in zip(SLOTS,colors):
    mat=bpy.data.materials.get('North_'+name) or bpy.data.materials.new('North_'+name);mat.diffuse_color=color;materials.append(mat)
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
        # Deselect, without changing or deleting the user's other objects.
        for selected in list(bpy.context.selected_objects):selected.select_set(False)
        obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
        # A metre-scale display lineup in Blender; export above stays normalized.
        obj.location=(display_index*210,-600,0);obj.scale=(140,140,600) if display_index<4 else (390,390,2350)
        objects.append(obj);mesh.calc_loop_triangles()
        stats.append(dict(name=name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),slots=SLOTS))

def residence(a,x,y,z,w,d,h,bands=18):
    a.block(x,y,z,w*.96,d*.96,h,0,.10)
    # Horizontal grouped-floor bands, recessed glazing and broad corner piers.
    for i in range(bands+1):
        f=i/bands
        a.block(x,y,z+h*f,w,d,min(.007,h*.025),1,.10)
    for side in [-1,1]:
        for q in [-.38,.38]:
            a.block(x+side*w*.47,y+q*d,z,w*.036,d*.05,h,1,.03)
    a.block(x,y,z+h,w,d,.008,2,.10)
    for side in [-1,1]:
        a.block(x-w*.5,y+side*d*.25,z+h-.006,w*.012,d*.24,.005,3,.01)

# Full-height ends stay within each map footprint; roof machinery fits under z=1.
a=Mesh();a.block(0,0,0,1,1,.07,1)
residence(a,0,0,.07,.98,.90,.81,24)
residence(a,.04,0,.89,.80,.72,.075,3)
a.block(.04,0,.973,.50,.40,.027,2)
a.export('SM_North_Ribbon',0)

a=Mesh();a.block(0,0,0,1,1,.065,1)
for y,top in [(-.25,.87),(.25,.98)]:
    residence(a,0,y,.065,.87,.43,top-.065,21)
for z in [.25,.57]:a.block(.20,0,z,.40,.22,.025,1)
a.block(0,.25,.988,.4,.2,.012,2)
a.export('SM_North_Paired',1)

a=Mesh();a.block(0,0,0,1,1,.06,1)
for z,h,ww,dd,x in [(.06,.23,.98,.98,0),(.30,.24,.87,.84,.04),(.55,.23,.73,.71,.08),(.79,.19,.57,.56,.12)]:
    residence(a,x,0,z,ww,dd,h,6)
    for y in [-dd*.35,dd*.35]:a.block(x-ww*.32,y,z+h+.008,ww*.26,dd*.18,.008,2)
a.block(.12,0,.988,.32,.30,.012,1)
a.export('SM_North_GardenStack',2)

a=Mesh();a.block(0,0,0,1,1,.07,1)
residence(a,.32,0,.07,.32,.96,.91,25)
residence(a,-.14,-.33,.07,.60,.30,.67,19)
residence(a,-.14,.33,.07,.60,.30,.81,23)
a.block(.32,0,.988,.20,.50,.012,2)
a.export('SM_North_Courtyard',3)

# District anchor: a broad shouldered tower with a double crown and pale display.
a=Mesh();a.block(0,0,0,1,1,.10,1)
residence(a,0,0,.10,.98,.98,.57,38)
residence(a,.04,0,.68,.82,.84,.23,20)
a.block(.04,0,.915,.98,.98,.025,1)
a.block(.04,0,.944,.86,.86,.014,2)
a.block(.04,0,.961,.94,.94,.018,1)
a.block(.04,0,.982,.64,.60,.018,2)
for y in [-.40,.40]:a.block(-.46,y,.92,.012,.17,.009,3,.01)
a.block(-.50,0,.41,.035,.47,.44,1,.01)
a.block(-.522,0,.415,.008,.40,.42,4,.01)
for y in [-.40,.40]:a.block(-.495,y,.18,.01,.01,.49,3,.01)
a.export('SM_North_AdSpire',4)
source=OUT/'North_Architecture.blend'
bpy.data.libraries.write(str(source),{collection},fake_user=True)
(OUT/'mesh_manifest.json').write_text(json.dumps({'meshes':stats,'source':str(source)},indent=2))
print(json.dumps({'ok':True,'meshes':stats,'blend':str(source)}))
