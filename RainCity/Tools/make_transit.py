"""Run via Blender in background. Bake route distance into U so lanes bend with the roads."""
import bpy,sys,math
from pathlib import Path
here=Path(__file__).parent
sys.path.insert(0,str(here))
import basin_extension as ext
L=ext.bl.load()
bpy.ops.wm.read_factory_settings(use_empty=True)
def export(name,paths):
 vs=[];fs=[];uv=[]
 for phase,w,path,offset,rise in paths:
  dist=phase
  for i,(x,y,z) in enumerate(path):
   a=path[max(i-1,0)];b=path[min(i+1,len(path)-1)]
   if i:dist+=math.dist(a,path[i])
   theta=math.atan2(b[1]-a[1],b[0]-a[0])
   k=len(vs)
   for j in [0,1]:
    r=offset+w*(j-.5)
    vs.append((x-r*math.sin(theta),-y-r*math.cos(theta),z+rise))
    uv.append((dist/512,j))
   if i:fs.append((k-2,k-1,k+1,k))
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 layer=m.uv_layers.new(name='ArcLength')
 for lp in m.loops:layer.data[lp.index].uv=uv[lp.vertex_index]
 m.materials.append(bpy.data.materials.new('Road'))
 bpy.ops.export_scene.fbx(filepath=str(here/'nocturne_sources'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
routes=list(ext.roads(L))
export('SM_RainLanes',[(i*163.8,w,p,0,8 if ident=='terrace' else 3.2+i*.095) for i,(ident,w,p) in enumerate(routes) if ident!='mono'])
export('SM_HighPass',[(0,32,ext.line(L),5,2)])
export('SM_NightTrain',[(700,10,ext.line(L),-15,6)]+[(0,w,p,0,4) for ident,w,p in routes if ident=='mono'])
