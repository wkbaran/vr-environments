"""Create an original, reusable architectural kit in the live Blender scene.
Only our named collection is replaced. Unrelated Blender work is retained.
Normalized export meshes have their origin at the base; Unreal supplies metres.
"""
import bpy,math,json
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1];OUT=PROJECT/'Tools/core_sources';OUT.mkdir(exist_ok=True)
COL='RainCity_Core_Architecture'
old=bpy.data.collections.get(COL)
if old:
    for obj in list(old.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(old)
collection=bpy.data.collections.new(COL);bpy.context.scene.collection.children.link(collection)
SLOTS=['Glass','Structure','Roof','Accent','Sign']
colors=[(.035,.11,.14,1),(.11,.15,.17,1),(.035,.055,.065,1),(.12,.65,.7,1),(.8,.04,.06,1)]
materials=[]
for name,color in zip(SLOTS,colors):
    mat=bpy.data.materials.get('Core_'+name) or bpy.data.materials.new('Core_'+name);mat.diffuse_color=color;materials.append(mat)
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
        obj.location=(display_index*190,0,0);obj.scale=(120,120,600) if display_index<4 else (440,440,3200)
        objects.append(obj);mesh.calc_loop_triangles()
        stats.append(dict(name=name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),slots=SLOTS))

families=[
 [('Stepped',[(0,.42,1,0),(.42,.73,.84,.025),(.73,.94,.65,.07)])],
 [('Terraced',[(0,.25,1,0),(.25,.55,.88,-.04),(.55,.78,.73,-.09),(.78,.94,.55,-.14)])],
 [('Slender',[(0,.18,1,0),(.18,.66,.70,0),(.66,.94,.57,0)])],
 [('Crown',[(0,.20,1,0),(.20,.83,.81,0),(.83,.94,.93,0)])]
]
for i,entry in enumerate(families):
    name,tiers=entry[0];a=Mesh();a.tower(0,0,.98,.98,0,1,tiers)
    a.block(0,0,0,1,1,.06,1)
    a.export('SM_Core_'+name,i)
# A central blade with two buttress towers and open bridges between them.
a=Mesh()
a.tower(0,0,.90,.68,0,1,[(0,.38,1,0),(.38,.68,.91,.02),(.68,.88,.77,.05),(.88,.98,.59,.08)])
for side,top in [(-1,.75),(1,.85)]:
    a.tower(.06,side*.66,.72,.42,0,top,[(0,.45,1,0),(.45,.78,.82,.04),(.78,.94,.60,.08)])
    for f in [.30,.59]:a.block(.02,side*.40,f,.48,.18,.015,1)
# Distinct broad top crown, three antennae, a recessed red media facade.
a.block(.06,0,.955,.65,.50,.025,1)
for y,z in [(-.15,1.045),(0,1.08125),(.15,1.025)]:
    a.block(.08,y,.98,.012,.012,z-.98,1,.01);a.block(.08,y,z-.005,.018,.018,.005,3,.01)
a.block(-.48,0,.40,.045,.45,.45,1,.01)
a.block(-.505,0,.415,.008,.40,.42,4,.01)
for side in [-1,1]:a.block(-.46,side*.27,.19,.012,.012,.70,3,.01)
a.export('SM_Core_Megatower',4)
# Save a separate editable asset library; the previously open scene is not overwritten.
source=OUT/'Core_Architecture.blend'
bpy.data.libraries.write(str(source),{collection},fake_user=True)
(OUT/'mesh_manifest.json').write_text(json.dumps({'meshes':stats,'source':str(source)},indent=2))
print(json.dumps({'ok':True,'meshes':stats,'blend':str(source)}))
