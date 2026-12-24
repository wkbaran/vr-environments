"""Apply the rain pass to the idle Amayadori layout. Leave the map open for review."""
import unreal as u,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert project in (root,root/'Saved/Probe')
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not editor.get_game_world() and editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Amayadori/Maps/L_Amayadori'
base='/Game/Amayadori/'
out=root/'Saved/WetForest'
scene=json.loads((out/'wet.json').read_text())
E=u.EditorAssetLibrary
A=u.get_editor_subsystem(u.EditorActorSubsystem)
F=u.EditorLoadingAndSavingUtils
prefix='Amayadori | '
a={o.get_actor_label()[len(prefix):]:o for o in A.get_all_level_actors() if o.get_actor_label().startswith(prefix)}
assert all(k in a for k in ['Throw','Bark','West Crown','Moss','View home'])
def get(folder,n):
 obj=u.load_asset(base+folder+'/'+n)
 assert obj,n
 return obj
def change(label,k,mat=None,pos=(0,0,0),yaw=0,scale=1):
 actor=a.get(label)
 if not actor:
  actor=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos),u.Rotator(yaw=yaw,pitch=0,roll=0))
  assert actor,label
  actor.set_actor_label(prefix+label)
  actor.set_actor_scale3d(u.Vector(scale,scale,scale))
  a[label]=actor
 c=actor.get_component_by_class(u.StaticMeshComponent)
 c.modify()
 c.set_static_mesh(get('Meshes','SM_'+k))
 c.set_material(0,get('Materials',mat or ('M_Wet'+k)))
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 if k in ('Drizzle','Underwood','Leaves','Sprays') or k.startswith('Fern'):c.set_editor_property('cast_shadow',False)
for k in scene['stats']:
 get('Meshes','SM_'+k)
 get('Materials','M_Wet'+k)
for side in ('','West ','East '):
 change(side+'Bark','Forest')
 change(side+'Crown','Sprays')
change('Throw','Bolsters')
change('Moss','Bog')
for k in ['Drape','Leaves','Underwood','Saplings','Drizzle']:change(k,k)
for key,m in [('Linen','Seat'),('Timber','Joinery'),('Ebony','Charcoal'),('Seam','Cushion'),('Wall','Plaster')]:change(key,key,'M_Wet'+m)
for i,(key,x,y,z,yaw,scale) in enumerate(scene['ferns']):
 change('Bank fern %03d'%i,'Fern'+key,'M_Fern',(x,y,z),yaw,scale)
def light(label,power,rgb,radius):
 c=a[label].get_component_by_class(u.LightComponent)
 for k,v in dict(intensity=power,light_color=u.Color(r=rgb[0],g=rgb[1],b=rgb[2],a=255),attenuation_radius=radius).items():c.set_editor_property(k,v)
light('Linen bounce',90,(211,217,224),354)
light('Reading light bounce',59,(255,204,160),259)
light('Wet foliage',168,(168,214,231),674)
light('Understory',572,(156,204,212),1280)
light('Window spill',86,(137,188,228),520)
print('WET APPLIED',len(a),len(scene['ferns']))
