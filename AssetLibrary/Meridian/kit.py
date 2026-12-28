"""Meridian. Run inside live Blender via MCP. Never change the active scene or its edit state."""
import bpy, math, json, random, sys
from pathlib import Path
from math import pi,sin,cos,tau
from mathutils import Vector
root=Path(__file__).resolve().parent
out=root/'Exchange'
out.mkdir(exist_ok=True)
materials=dict(Twill='b6a892',Steel='364150',Seal='101725',Glass='466280',Glaze='233750',Metal='bc8855',Stone='565565',Timber='784631',Linen='ddd1b9',Thread='bc9361',Rug='714040',Pot='8bb5a4',Tea='a4a345',Pillow='a74c42',Petrol='286366',Leaf='386348',Tip='558756',Paper='e9c896',Rust='884530',Skin='495961',Dark='151c2b',Glow='ffb962',Gold='ff9450',Cyan='28dffa',Rose='ff387d',Blue='407aff',Warm='ffca90',Ice='bce7ff',Lit='7397c6',Dim='293753',Panel='183149',Rain='8fc9ef',Wet='334455',Sky='11203c')
def color(c):return [pow(int(c[i:i+2],16)/255,2.2) for i in (0,2,4)]
materials={k:color(c) for k,c in materials.items()}
for src in ['shapes','handcraft','upholstery']:
 exec((root/(src+'.py')).read_text(encoding='utf-8-sig'))
def block(k,x,y,z,w,d,h):
 b=batches[k]; rows=[]
 for t in [z,z+h]:
  rows.append([b.point((x+i*w*.5,y+j*d*.5,t)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 b.face(*rows[0][::-1]);b.connect(*rows,False);b.face(*rows[1])
def cord(k,a,b,s,r):
 path_tube(k,[Vector(a).lerp(Vector(b),i/22)-Vector((0,0,s*sin(pi*i/22))) for i in range(23)],r)
def hoop(k,x,y,z,r,w,axis=0):
 path_tube(k,[(x if not axis else x+r*cos(a),y+r*cos(a) if not axis else y,z+r*sin(a)) for a in [tau*i/48 for i in range(48)]],w,8,True)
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
  scale={'Linen':.46,'Pillow':.37,'Petrol':.37,'Timber':1.3,'Metal':.5,'Rug':.68}.get(slots[poly.material_index],1.)
  for li in poly.loop_indices:
   x,y,z=vv[m.loops[li].vertex_index]
   uv.data[li].uv=((y if a==0 else x)/scale,(z if a!=2 else y)/scale)
 m.calc_loop_triangles()
 assert min(t.area for t in m.loop_triangles)>1e-13,name
 obj=bpy.data.objects.new('SM_'+name,m)
 col=bpy.data.collections.new('NL_'+name);lib.children.link(col);col.objects.link(obj);col.asset_mark()
 col.asset_data.description='Meridian / '+name+' / metres'
 obj.asset_mark()
 layer=scene.view_layers[0];layer.update()
 with bpy.context.temp_override(scene=scene,view_layer=layer,active_object=obj,object=obj,selected_objects=[obj]):
  obj.select_set(True,view_layer=layer);layer.objects.active=obj
  assert bpy.ops.export_scene.fbx(filepath=str(out/('SM_'+name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}
  obj.select_set(False,view_layer=layer)
 stats[name]=dict(slots=slots,tris=len(m.loop_triangles),size=list(obj.dimensions))
 batches={k:Batch(k) for k in materials}
def init():
 global scene,lib,stats,mats
 scene=bpy.data.scenes.new('Meridian Library')
 lib=bpy.data.collections.new('Meridian');scene.collection.children.link(lib)
 stats={};mats={}
 for k,c in materials.items():
  mat=bpy.data.materials.new('NL_'+k);mat.diffuse_color=(*c,1);mat.use_nodes=True
  p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  p.inputs['Base Color'].default_value=(*c,1)
  if k in ['Metal','Steel','Skin']:p.inputs['Metallic'].default_value=.68
  if k in ['Glow','Cyan','Gold','Rose','Blue','Warm','Ice','Lit']:
   p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=2
  mats[k]=mat
def save():
 (out/'kit.json').write_text(json.dumps(dict(assets=stats,palette=materials),indent=1))
 bpy.data.scenes.remove(bpy.data.scenes['Scene']); bpy.ops.wm.save_as_mainfile(filepath=str(root/'Meridian.blend'),compress=True)
 print('MERIDIAN',len(stats),sum(v['tris'] for v in stats.values()),list(stats)[-4:])
init()



for src in ['district','home','suite','extras','finishing','landmarks']:exec((root/(src+'.py')).read_text(encoding='utf-8-sig'))
exec((root/'catalog.py').read_text(encoding='utf-8-sig'))
save()
