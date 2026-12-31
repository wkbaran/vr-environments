"""Continuous recessed seams on upholstered furniture. Normalized to 1m per axis."""
import bpy, math
from pathlib import Path
from math import cos,sin,pi
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
out=Path(__file__).resolve().parent/'nocturne_sources'
def make(name,back):
 # Rounded rectangle with a broad flat area on each side.
 v=[];f=[];slot=[];rings=[]
 def ring(z,inset,welt=False,cap=0):
  h=.498-inset
  r=min(h*.91,(.085 if back else .065)-inset*.5) if not cap else .13*h
  r=max(.001,r)
  xy=[]
  for k in range(4):
   vx,vy=[(1,1),(-1,1),(-1,-1),(1,-1)][k]
   cx,cy=vx*(h-r),vy*(h-r)
   for j in range(9):
    a=(k+j/8)*pi/2
    xy.append((cx+r*cos(a),cy+r*sin(a)))
   ux,uy=[(-1,0),(0,-1),(1,0),(0,1)][k]
   x,y=xy[-1]
   for j in range(1,17):
    s=j*(h-r)*2/17
    xy.append((x+s*ux,y+s*uy))
  ids=[]
  for x,y in xy:
   t=max(0,1-(x/.5)**2)*max(0,1-(y/.5)**2)
   height=z*(1+t*(.14 if back else .058))
   if z>0 and not back:height-=.022*t**4
   # Restrained compression on the pad only, no lateral waves.
   height+=.003*t*sin(9*x-2*y)
   ids.append(len(v));v.append((x,y,height))
  if rings:
   old=rings[-1]
   for i in range(len(ids)):
    f.append((old[i-1],old[i],ids[i],ids[i-1]));slot.append(int(welt))
  rings.append(ids)
 # 3 mm rolled edge when fitted to a 25 cm seat. Sewn into the surface.
 crown=.431 if back else .468
 profile=[(0,0),(.23,.0009),(.30,.002),(.319,.003),(.326,.005),
          (.332,.003),(.337,.0016),(.343,.0024),(.35,.004),(.365,.005)]
 for j in range(1,9):
  a=j*pi/16
  profile.append((.365+(crown-.365)*sin(a),.005+.041*(1-cos(a))))
 for i in range(1,11):profile.append((crown,.046+.041*i))
 for z,d in reversed(profile[1:]):ring(-z,d,.324<=z<=.337,z==crown)
 for z,d in profile:ring(z,d,.332<=z<=.343,z==crown)
 f.extend([tuple(reversed(rings[0])),tuple(rings[-1])]);slot.extend([0,0])
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
 assert not m.validate()
 for k in ['Field','Seam']:m.materials.append(bpy.data.materials.new(k))
 for p in m.polygons:p.use_smooth=True;p.material_index=slot[p.index]
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
 print(name,len(f),tuple(o.dimensions))
make('SM_TailoredSeat2',False)
make('SM_TailoredBack2',True)
