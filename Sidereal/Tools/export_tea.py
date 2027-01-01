"""Export Sidereal's five-slot tea service in Blender 5.3, in metres."""
import bpy
from pathlib import Path
from math import pi,sin,cos,tau
from mathutils import Vector
root=Path(__file__).resolve().parent
out=root.parent/'Art'/'Exchange'
out.mkdir(parents=True,exist_ok=True)
materials=dict(Seal='101725',Pot='8bb5a4',Tea='a4a345',Tray='533a2c',Inlay='b19869')
materials={k:[pow(int(c[i:i+2],16)/255,2.2) for i in (0,2,4)] for k,c in materials.items()}

class Batch:
 def __init__(self,name):self.name=name;self.v=[];self.faces=[];self.uv=[];self.smooth=[];self.authored_uv=[]
 def point(self,p,uv=None):
  self.v.append((p[0],-p[1],p[2]));self.uv.append((uv[0],1-uv[1]) if uv is not None else (p[0],p[1]));self.authored_uv.append(uv is not None);return len(self.v)-1
 def face(self,*ids,smooth=False):self.faces.append(ids[::-1]);self.smooth.append(smooth)
 def connect(self,a,b,smooth=True):
  for i in range(len(a)):
   j=(i+1)%len(a);self.face(a[i],a[j],b[j],b[i],smooth=smooth)
def tube(name,a,b,r,r2=None,n=12):
 A=Vector(a);B=Vector(b);axis=(B-A).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
 batch=batches[name];r2=r if r2 is None else r2
 rings=[]
 for P,R in ((A,r),(B,r2)):
  rings.append([batch.point(P+R*(cos(i*tau/n)*u+sin(i*tau/n)*v)) for i in range(n)])
 batch.connect(*rings);batch.face(*rings[0][::-1]);batch.face(*rings[1])

def shift(dx,dy,dz):
 for b in batches.values():b.v=[(x+dx,y-dy,z+dz) for x,y,z in b.v]
def finish(name):
 global batches
 slots=[];vv=[];ff=[];ii=[];ss=[]
 for k,b in batches.items():
  if not b.v:continue
  ii.extend([len(slots)]*len(b.faces));slots.append(k);off=len(vv)
  vv.extend(b.v);ff.extend(tuple(i+off for i in f) for f in b.faces);ss.extend(b.smooth)
 m=bpy.data.meshes.new('NL_'+name);m.from_pydata(vv,[],ff);m.update()
 for k in slots:m.materials.append(mats[k])
 m.polygons.foreach_set('material_index',ii);m.polygons.foreach_set('use_smooth',ss)
 uv=m.uv_layers.new(name='UVMap')
 for poly in m.polygons:
  a=max(range(3),key=lambda i:abs(poly.normal[i]))
  for li in poly.loop_indices:
   x,y,z=vv[m.loops[li].vertex_index]
   uv.data[li].uv=(y if a==0 else x,z if a!=2 else y)
 m.calc_loop_triangles()
 assert min(t.area for t in m.loop_triangles)>1e-14,name
 obj=bpy.data.objects.new('SM_'+name,m)
 col=bpy.data.collections.new('NL_'+name);lib.children.link(col);col.objects.link(obj);col.asset_mark()
 col.asset_data.description='Sidereal / '+name+' / metres'
 obj.asset_mark()
 layer=scene.view_layers[0];layer.update()
 with bpy.context.temp_override(scene=scene,view_layer=layer,active_object=obj,object=obj,selected_objects=[obj]):
  obj.select_set(True,view_layer=layer);layer.objects.active=obj
  assert bpy.ops.export_scene.fbx(filepath=str(out/('SM_'+name+'R4.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}
  obj.select_set(False,view_layer=layer)
 stats[name]=dict(slots=slots,tris=len(m.loop_triangles),size=list(obj.dimensions))
 batches={k:Batch(k) for k in materials}
def init():
 global scene,lib,stats,mats
 scene=bpy.data.scenes.new('Sidereal Library')
 lib=bpy.data.collections.new('Sidereal');scene.collection.children.link(lib)
 stats={};mats={}
 for k,c in materials.items():
  mat=bpy.data.materials.new('NL_'+k);mat.diffuse_color=(*c,1);mat.use_nodes=True
  p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  p.inputs['Base Color'].default_value=(*c,1)
  if k=='Pot':p.inputs['Roughness'].default_value=.145
  if k=='Inlay':p.inputs['Metallic'].default_value=.68
  mats[k]=mat

init()

batches={k:Batch(k) for k in materials}
profile=root/'tea_service.py'
exec(compile(profile.read_text(),str(profile),'exec'))
shift(.162,-.055,-.44)
finish('Celadon')
print(stats)
