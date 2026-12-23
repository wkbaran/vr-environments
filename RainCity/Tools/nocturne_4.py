from nocturne import *
from nocturne_util import Batch,mesh
def cloth():
 import fabric_texture as f
 importlib.reload(f)
 out={}
 maps={k:u.load_asset(f.ROOT+'/Textures/Fabric026_8K_PNG_'+k) for k in ['Color','NormalDX','Roughness']}
 try:
  f.ROOT=ROOT;f.PALETTE={'Cinnamon':(.72,.158,.082),'Copper':(1,.31,.143),'Spruce':(.043,.31,.265),'Flax':(.81,.76,.58)}
  for k in f.PALETTE:
   m=f.make_material(k,maps);m.set_editor_property('used_with_instanced_static_meshes',True);M.recompile_material(m);E.save_loaded_asset(m);out[k]=m
 finally:importlib.reload(f)
 src='/Game/Retreat/V2/Fabric048/Materials/M_Fabric048_IvoryQuilt';dest=ROOT+'/Materials/M_Dunlin'
 m=u.load_asset(dest) if E.does_asset_exist(dest) else E.duplicate_asset(src,dest)
 e=M.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
 e.set_editor_property('code','return T*float3(.32,.31,.255);')
 m.set_editor_property('used_with_instanced_static_meshes',True);assert not list(M.recompile_material(m));E.save_loaded_asset(m);out['Throw']=m
 return out
def build():
 b=Batch('Upholstery')
 cloths=cloth();cinn=cloths['Cinnamon']
 seat,back,pad,quilt,palm=[mesh('SM_'+k) for k in ['DeepSeat','Bolster','Sateen','SettledQuilt','Areca']]
 leaf=texture('Areca','return float3(.021,.156,.085)*(.48+.25*sin(P.x*.42+P.y*.37)+.48*R);',lit=True,rough=.47)
 stem=texture('Petiole','return float3(.095,.18,.057);',lit=True)
 stitch=texture('Welt','return float3(.16,.037,.014);',lit=True)
 for a in actors():
  if group(a)=='V2/Lounge':
   if lab(a).endswith(('TailoredCushion','PlumpPillow','DrapedThrow')):
    for c in comps(a):c.set_visibility(False);c.set_hidden_in_game(True)
   if 'red' in lab(a) and 'RoundedJoinery' in lab(a):
    for c in comps(a):c.set_material(0,cinn)
  if group(a)=='V2/Plants' and lab(a).endswith('LoungePlant'):
   for c in comps(a):c.set_static_mesh(palm);c.set_material(0,leaf);c.set_material(1,stem)
  if lab(a)=='Warm lounge key':
   a.set_actor_location(u.Vector(19933,-38,-14798),False,False);point(a,518,(1,.56,.31),435)
  if lab(a)=='Balcony bounce':
   a.set_actor_location(u.Vector(20122,75,-14822),False,False);point(a,420,(.34,.62,1),443)
  if lab(a)=='Distance haze':a.component.set_editor_property('fog_density',.00137)
  if lab(a)=='Radiance / Twin signals':
   c=comps(a)[0]
   for i,y in enumerate([910,1350]):
    t=c.get_instance_transform(i,world_space=True);v=t.translation;v.y=y*100;t.translation=v;c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=True)
 def put(k,o,p,d,r=(0,0,0),m=cinn):b.put(k,p,d,[m,stitch if m==cinn else m],r,o,True,True)
 for y in [-76,0,76]:
  put('Deep seats',seat,(-217,y,49),(96,76,25))
  put('Slouch backs',back,(-278,y,79),(77,72,32),(77,0,90))
 for side in [-1,1]:
  put('Arm rests',back,(-233,side*124,62),(111,54,26),(side*90,0,0))
  for i,x in enumerate([-110,-35,40]):
   put('Deep seats',seat,(x,side*140,48.5),(75.5,89,25),(0,0,[1,-1,.7][i]*side))
   put('Slouch backs',back,(x,side*183,[78,75,77][i]),(79,[69,65,68][i],34),(side*[75,72,79][i],[-3,3,-2][i],side*(2-i*2)))
  for x in [-159,89]:put('Arm rests',back,(x,side*145,59),(52,104,28),(0,90,0))
 def pillow(k,p,d,r):put(k,pad,p,d,r,cloths[k])
 pillow('Spruce',(-253,77,80),(50,51,26),(68,5,92))
 pillow('Copper',(-253,-84,78),(55,46,26),(75,-4,77))
 pillow('Copper',(-109,-140,78),(50,46,26),(-54,-21,25))
 pillow('Spruce',(-74,-146,82),(53,55,25),(-69,12,-13))
 pillow('Flax',(6,-147,80),(64,42,23),(-65,10,-9))
 pillow('Copper',(53,-147,81),(49,57,25),(-57,-13,-39))
 pillow('Copper',(-103,143,78),(51,50,23),(64,-12,16))
 pillow('Flax',(-32,136,76),(53,43,23),(49,14,-16))
 pillow('Spruce',(14,148,81),(53,53,26),(70,15,13))
 pillow('Copper',(53,131,79),(54,48,24),(64,-15,48))
 b.put('Dropped throw',(-17,-126,8),(102,102,92),cloths['Throw'],(0,0,90),quilt,True,True)
 return {'furniture':b.counts(),'bounds_cm':{m.get_name():str(m.get_bounding_box()) for m in [seat,quilt,palm]}}
