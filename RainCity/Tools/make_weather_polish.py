"""Generate small deterministic rain, eave drip and splash meshes in Blender."""
import bpy,random,json
from pathlib import Path
OUT=Path(__file__).resolve().parent/'weather_polish_sources';OUT.mkdir(exist_ok=True)
rng=random.Random(512027)
def export(name,verts,faces,colors):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x/100,y/100,z/100) for x,y,z in verts],[],faces);mesh.update()
 obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
 mesh.materials.append(bpy.data.materials.new('Weather'))
 uv=mesh.uv_layers.new(name='UVMap')
 for face in mesh.polygons:
  for idx,coord in zip(face.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):uv.data[idx].uv=coord
 attr=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
 for loop in mesh.loops:attr.data[loop.index].color=colors[loop.vertex_index]
 bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},add_leaf_bones=False,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,colors_type='LINEAR',mesh_smooth_type='FACE')
def ribbons(v,f,c,x,y,z,width,length,color):
 for dx,dy in [(width,0),(0,width)]:
  n=len(v);v.extend([(x-dx,y-dy,z-length/2),(x+dx,y+dy,z-length/2),(x+dx-1,y+dy,z+length/2),(x-dx-1,y-dy,z+length/2)])
  f.append((n,n+1,n+2,n+3));c.extend([color]*4)
v=[];f=[];c=[]
for i in range(2100):
 tier=0 if i<700 else 1 if i<1600 else 2
 x=rng.uniform(*[(310,1800),(1800,6500),(6500,18000)][tier]);span=[1500,4800,12000][tier]
 ribbons(v,f,c,x,rng.uniform(-span,span),0,[.22,.6,1.3][tier],rng.uniform(*[(10,23),(18,38),(30,65)][tier]),(rng.random(),rng.uniform(.3,1),tier/2,1))
export('SM_RainDepthLayers',v,f,c)
v=[];f=[];c=[]
for i in range(90):
 if i<50:x=173+rng.uniform(-1,1);y=rng.uniform(-270,270)
 else:x=rng.uniform(-280,170);y=(-277 if i%2 else 277)
 ribbons(v,f,c,x,y,314,.18,rng.uniform(3,9),(rng.random(),rng.uniform(.5,1),0,1))
export('SM_EaveDrips',v,f,c)
v=[];f=[];c=[]
for i in range(120):
 if i<30:x=rng.uniform(180,220);y=rng.uniform(-220,220);z=4.5
 else:
  x=rng.uniform(-400,430);y=rng.uniform(-680,680);z=-99.6
  if -310<x<255 and abs(y)<260:y=(1 if y>=0 else -1)*rng.uniform(280,660)
 size=rng.uniform(2.5,6);n=len(v)
 v.extend([(x-size,y-size,z),(x+size,y-size,z),(x+size,y+size,z),(x-size,y+size,z)]);f.append((n,n+1,n+2,n+3));c.extend([(rng.random(),rng.random(),0,1)]*4)
export('SM_RainSplashes',v,f,c)
(OUT/'manifest.json').write_text(json.dumps({'rain_drops':2100,'eave_drips':90,'splash_cards':120,'seed':512027},indent=2))
