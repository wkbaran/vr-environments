"""Run in Blender background. Compact fixed-fan hotel shuttle, forward +X, metres."""
import bpy, math
from pathlib import Path
from math import sin,cos,pi
bpy.ops.wm.read_factory_settings(use_empty=True)
verts=[]; faces=[]; indices=[]
slots=['Hull','Coach','Glass','Cabin','Ice','Amber','Stop']
def face(points,mat):
    faces.append(tuple(range(len(verts),len(verts)+len(points))))
    indices.append(slots.index(mat));verts.extend(points)
def loft(rows,mat):
    # stations x, half beam, keel, top, top half beam
    sections=[]
    for x,w,z,h,u in rows:
        a=(h-z)*.22
        sections.append([(x,y,b) for y,b in [(-w*.77,z),(w*.77,z),(w,z+a),(w,h-a),(u,h),(-u,h),(-w,h-a),(-w,z+a)]])
    face(sections[0][::-1],mat);face(sections[-1],mat)
    for l,r in zip(sections,sections[1:]):
        for j in range(8):face([l[j-1],l[j],r[j],r[j-1]],mat)
def block(x,y,z,l,w,h,mat):
    a=[(x+i*l/2,y+j*w/2,z-h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    b=[(X,Y,z+h/2) for X,Y,Z in a]
    face(a[::-1],mat);face(b,mat)
    for j in range(4):face([a[j-1],a[j],b[j],b[j-1]],mat)
def ring(x,y,z,r0,r1,h,mat):
    def p(i,r,b):return (x+r*cos(i*pi/16),y+r*sin(i*pi/16),z+b*h/2)
    for i in range(32):
        for a,b,c,d in [(r1,-1,r1,1),(r1,1,r0,1),(r0,1,r0,-1),(r0,-1,r1,-1)]:
            face([p(i,a,b),p(i+1,a,b),p(i+1,c,d),p(i,c,d)],mat)
loft([(-3.24,.81,-.34,.02,.75),(-2.2,1.05,-.69,.17,1),(.95,1.07,-.7,.16,1),(2.87,.87,-.46,.02,.75),(3.32,.56,-.25,-.09,.49)],'Hull')
loft([(-3.18,.88,-.14,.22,.79),(-2,1.09,-.31,.41,1),(1.11,1.09,-.32,.37,1),(2.83,.91,-.16,.14,.79),(3.3,.57,-.145,-.04,.54)],'Coach')
loft([(-2.65,.84,.32,.4,.73),(-1.51,.98,.35,1.11,.77),(.76,.98,.34,1.09,.78),(2.21,.76,.22,.29,.7)],'Glass')
loft([(-1.77,.75,1,1.08,.69),(-1.22,.84,1.03,1.17,.77),(.72,.82,1.02,1.13,.74),(1.06,.73,.91,.96,.68)],'Coach')
block(-.23,0,1.19,.94,.57,.09,'Hull')
block(-.23,0,1.33,.8,.43,.2,'Amber')
for s in (-1,1):
    for left,right in [(-1.49,-.55),(-.45,.07),(.18,.77)]:
        face([(x,s*.988,z) for x,z in [(left,.53),(right,.53),(right,.88),(left,.88)]][::s*-1],'Cabin')
    block(-.44,1.095*s,.12,2.96,.028,.165,'Hull')
    for i in range(12):
        block(-1.26+i*.16,1.116*s,.12+(-1)**i*.038,.155,.017,.075,'Amber')
    block(-.13,s*1.058,-.441,2.36,.058,.05,'Ice')
    block(-.24,s*.64,-.816,3.9,.18,.16,'Hull')
    for x in (-1.42,1.23):block(x,s*.64,-.65,.18,.15,.28,'Hull')
    block(-3.211,s*.5,.034,.09,.68,.147,'Stop')
    block(2.924,s*.63,.078,.18,.51,.109,'Ice')
    for x in (-2.27,2.1):
        y=s*1.42
        block(x,s*1.01,-.165,1.09,.65,.35,'Hull')
        ring(x,y,-.2,.46,.695,.51,'Hull')
        ring(x,y,.061,.46,.68,.11,'Coach')
        ring(x,y,-.251,.69,.701,.071,'Ice')
        ring(x,y,-.458,.4,.57,.04,'Ice')
        ring(x,y,-.055,.085,.47,.07,'Glass')
        ring(x,y,-.181,.04,.18,.45,'Hull')
        for i in range(9):
            a=i*pi*2/9
            face([(x+r*cos(a+b),y+r*sin(a+b),.015) for r,b in [(.15,0),(.45,.14),(.45,.31),(.15,.4)]],'Hull')
        block(x+(.659 if x>0 else -.659),y,.004,.15,.392,.132,'Ice' if x>0 else 'Stop')
        for j in range(3):block(x-.2+.194*j,y+s*.687,-.075,.085,.039,.112,'Amber')
block(-3.25,0,-.195,.07,1.23,.044,'Stop')
m=bpy.data.meshes.new('SM_AirCab');m.from_pydata(verts,[],faces);m.update()
for name in slots:m.materials.append(bpy.data.materials.new(name))
for f,i in zip(m.polygons,indices):f.material_index=i
m.uv_layers.new()
o=bpy.data.objects.new(m.name,m);bpy.context.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
out=Path(__file__).parent/'nocturne_sources'
bpy.ops.export_scene.fbx(filepath=str(out/(o.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
