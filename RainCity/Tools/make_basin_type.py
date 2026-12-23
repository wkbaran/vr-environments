"""Original local wordmarks, built as a single front-facing emissive mesh in Blender."""
import bpy,math
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path(__file__).parent/'nocturne_sources'
def sign(s,xyz,width,height,yaw=0,style='ariblk.ttf',spacing=1.02,shear=0):
 font=bpy.data.curves.new(s,'FONT');font.body=s;font.align_x='CENTER';font.align_y='CENTER'
 font.font=bpy.data.fonts.load('C:/Windows/Fonts/'+style,check_existing=True)
 font.space_character=spacing;font.shear=shear;font.resolution_u=5
 ob=bpy.data.objects.new(s,font);bpy.context.collection.objects.link(ob)
 bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 bpy.ops.object.convert(target='MESH')
 v=ob.data.vertices
 a,b=[min(q.co[i] for q in v) for i in (0,1)];c,d=[max(q.co[i] for q in v) for i in (0,1)]
 t=math.radians(yaw)
 for q in v:
  u=((q.co.x-a)/(c-a)-.5)*width;z=((q.co.y-b)/(d-b)-.5)*height
  q.co=(xyz[0]-math.sin(t)*u,-xyz[1]-math.cos(t)*u,xyz[2]+z)
 ob.select_set(False)
sign('NIMBUS',(6410,-4580,1526),447,84,-6,'GOTHICB.TTF',1.04,.13)
sign('OSSA',(6690,-2815,1625),365,87,0,'ariblk.ttf',1.06)
sign('AZURE',(6554,2200,1690),498,94,3,'ariblk.ttf',1.01,.12)
sign('09',(6566,2350,1218),113,101,3,'bahnschrift.ttf')
sign('PORT',(7062,3820,1774),378,92,3,'GOTHICB.TTF',1.15)
sign('SOLA',(5994,3350,1150),300,67,0,'ariblk.ttf',1.04,.16)
sign('DUSK',(5726,-1382,1047),211,57,0,'impact.ttf',1.13)
sign('MIRA',(5489,928,1044),242,64,0,'ariblk.ttf',1.04)
sign('V E S P E R',(6263,-150,3102),342,47,0,'arialbd.ttf')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.join()
o=bpy.context.object;o.name='SM_BasinLetters'
o.data.materials.append(bpy.data.materials.new('Lettering'))
bpy.ops.export_scene.fbx(filepath=str(out/(o.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
print(len(o.data.polygons),'faces')
