"""Create an original, reusable architectural kit in the live Blender scene.
Only our named collection is replaced. Unrelated Blender work is retained.
Normalized export meshes have their origin at the base; Unreal supplies metres.
"""
import bpy,math,json
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1];OUT=PROJECT/'Tools/west_sources';OUT.mkdir(exist_ok=True)
COL='RainCity_West_Architecture'
old=bpy.data.collections.get(COL)
if old:
    for obj in list(old.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(old)
collection=bpy.data.collections.new(COL);bpy.context.scene.collection.children.link(collection)
SLOTS=['Glass','Structure','Roof','Accent','Sign']
colors=[(.06,.09,.11,1),(.23,.20,.16,1),(.035,.10,.06,1),(1,.55,.17,1),(.8,.9,1,1)]
materials=[]
for name,color in zip(SLOTS,colors):
    mat=bpy.data.materials.get('West_'+name) or bpy.data.materials.new('West_'+name);mat.diffuse_color=color;materials.append(mat)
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
        obj.location=(display_index*210,-1200,0);obj.scale=(140,140,600) if display_index<4 else (340,340,2300)
        objects.append(obj);mesh.calc_loop_triangles()
        stats.append(dict(name=name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),slots=SLOTS))

def masonry(a,x,y,z,w,d,h):
    a.block(x,y,z,w*.94,d*.94,h,0,.015)
    # Broad piers divide inset window bays, with solid service floors.
    for side in [-1,1]:
        for q in [-.44,-.15,.15,.44]:
            a.block(x+side*w*.48,y+q*d,z,w*.045,d*.06,h,1,.01)
            a.block(x+q*w,y+side*d*.48,z,w*.06,d*.045,h,1,.01)
    for f in [0,.25,.50,.75,.97]:a.block(x,y,z+h*f,w,d,h*.03,1,.025)
    a.block(x,y,z+h,w,d,.012,2,.025)

def plant(a,x,y,z,w,d,h):
    for q in [-.24,.22]:a.block(x,y+q*d,z,w*.40,d*.24,h,2,.02)
    a.block(x+w*.25,y,z,w*.10,d*.12,h*1.7,1,.01)

# Warehouse conversions with tall service cores and split roof levels.
a=Mesh();a.block(0,0,0,1,1,.09,1)
masonry(a,0,0,.09,.98,.98,.57)
masonry(a,.14,.12,.672,.68,.70,.25)
plant(a,.14,.12,.934,.60,.6,.036)
a.export('SM_West_Foundry',0)

# A slab paired with a visibly lower annex and exposed rooftop gantry.
a=Mesh();a.block(0,0,0,1,1,.08,1)
masonry(a,.19,0,.08,.58,.98,.79)
masonry(a,-.28,.06,.08,.39,.75,.48)
for y in [-.35,.35]:a.block(.19,y,.882,.06,.06,.09,1,.01)
a.block(.19,0,.972,.1,.86,.028,1,.01)
plant(a,-.28,.06,.572,.35,.65,.04)
a.export('SM_West_Gantry',1)

# Old commercial blocks with strong terraced setbacks.
a=Mesh();a.block(0,0,0,1,1,.07,1)
for z,h,w,d,x,y in [(.07,.40,.98,.98,0,0),(.482,.25,.78,.78,.08,.06),(.744,.19,.55,.57,.18,.11)]:
    masonry(a,x,y,z,w,d,h)
    a.block(x-w*.49,y,z+h-.008,.014,d*.45,.006,3,.01)
plant(a,.18,.11,.945,.48,.5,.025)
a.export('SM_West_Setback',2)

# Offset service spine, twin lower wings, mechanical penthouse.
a=Mesh();a.block(0,0,0,1,1,.07,1)
masonry(a,.25,0,.07,.46,.98,.86)
for y,h in [(-.30,.60),(.30,.73)]:masonry(a,-.22,y,.07,.51,.38,h)
a.block(.25,0,.942,.30,.42,.058,2)
a.block(.49,0,.18,.012,.065,.62,3,.01)
a.export('SM_West_ServiceSpine',3)

# Jellyfish Tower: buttressed shaft, deep media recess and cantilevered crown.
a=Mesh();a.block(0,0,0,1,1.2,.08,1)
masonry(a,.02,0,.08,.94,1.14,.78)
for y in [-.51,.51]:a.block(-.48,y,.10,.10,.12,.80,1,.025)
a.block(0,0,.872,1.38,1.56,.025,1)
a.block(0,0,.897,1.46,1.66,.022,2)
a.block(.08,0,.919,1.12,1.30,.032,1)
plant(a,.08,0,.951,.88,1.1,.026)
a.block(-.73,0,.895,.012,1.38,.004,3,.01)
a.block(-.51,0,.30,.055,.86,.54,1,.01)
a.block(-.544,0,.31,.008,.76,.52,4,.01)
for y in [-.425,.425]:a.block(-.55,y,.30,.01,.014,.54,3,.01)
a.export('SM_West_Jellyfish',4)
source=OUT/'West_Architecture.blend'
bpy.data.libraries.write(str(source),{collection},fake_user=True)
(OUT/'mesh_manifest.json').write_text(json.dumps({'meshes':stats,'source':str(source)},indent=2))
print(json.dumps({'ok':True,'meshes':stats,'blend':str(source)}))
