"""Blender. UV0 supports MikkTSpace. UV1 encodes the rest shape and available fall."""
import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Exchange'
tips=json.loads((out/'TipWeights.json').read_text())
scene=bpy.data.scenes.new('Leaf runoff export')
old=bpy.context.window.scene
me=bpy.data.meshes.new('SM_TipRain')
ob=bpy.data.objects.new('SM_TipRain',me)
scene.collection.objects.link(ob)
try:
 verts=[];faces=[];coords=[]
 for x,y,z,h,*_ in tips:
  base=len(verts)
  for j,(i,k,t) in enumerate([(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)]):
   verts.append(((x+.215*i)/100,-(y+.215*k)/100,(z+.29*t)/100))
   coords.append((float(j),1-h/64))
  for j in range(4):
   a,b=base+j,base+(j+1)%4
   faces.extend([(a,base+4,b),(b,base+5,a)])
 me.from_pydata(verts,[],faces)
 me.update()
 # Unfold the equator into four panels. Give each pole a separate UV
 # per panel so neither cap collapses and the seam stays at the first rib.
 me.uv_layers.new(name='Surface')
 me.uv_layers.new(name='DropData',do_init=False)
 surface,data=me.uv_layers
 for face in me.polygons:
  j=(face.index//2)%4
  for li in face.loop_indices:
   vi=me.loops[li].vertex_index
   v=vi%6
   if v>=4:
    uv=((j+.5)/4,1. if v==4 else 0.)
   else:
    uv=((j if v==j else j+1)/4,.5)
   surface.data[li].uv=uv
   data.data[li].uv=coords[vi]
 for j,name in enumerate(('Blade','Rib','Planter')):
  layer=me.uv_layers.new(name=name,do_init=False)
  for loop in me.loops:
   a=tips[loop.vertex_index//6]
   layer.data[loop.index].uv=(a[4+j*2],1.-a[5+j*2])
 me.uv_layers.active_index=0
 surface.active_render=True
 for f in me.polygons:f.use_smooth=True
 me.calc_tangents(uvmap='Surface')
 assert all(loop.tangent.length>.99 and loop.bitangent.length>.99 for loop in me.loops)
 me.free_tangents()
 bpy.context.window.scene=scene
 bpy.context.view_layer.update()
 ob.select_set(True)
 bpy.context.view_layer.objects.active=ob
 assert list(bpy.context.selected_objects)==[ob]
 assert bpy.ops.export_scene.fbx(filepath=str(out/'SM_TipRain.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}
 print(len(tips),len(faces))
finally:
 bpy.context.window.scene=old
 bpy.data.scenes.remove(scene)
 if ob.users==0:bpy.data.objects.remove(ob)
 if me.users==0:bpy.data.meshes.remove(me)
