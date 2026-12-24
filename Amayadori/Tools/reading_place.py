"""Apply the reading room to the idle Amayadori layout. Leave the map open for review."""
import unreal as u,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert project in (root,root/'Saved/Probe')
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not editor.get_game_world() and editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Amayadori/Maps/L_Amayadori'
base='/Game/Amayadori/'
out=root/'Saved/Reading'
scene=json.loads((out/'reading.json').read_text())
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
layout=json.loads((root/'Planning/layout.json').read_text())
assert 'Drape' in a
old={'Timber':'Timber','Ebony':'Ebony','Linen':'Linen','Glow':'Glow','Pot':'Ceramic','Pages':'Pages'}
existing={'Linen':'M_WetSeat','Ebony':'M_WetCharcoal','Timber':'M_WetJoinery','Table':'M_WetJoinery','Glow':'M_Glow'}
for k in scene['stats']:
 get('Meshes','SM_'+k)
 get('Materials',existing.get(k[4:],'M_'+k))
for k in scene['stats']:
 n=k[4:]
 label=old.get(n,'Reading '+n)
 change(label,k,existing.get(n,'M_'+k))
 if n in ('Glow','Lamp','Washi','Wicker'):a[label].get_component_by_class(u.StaticMeshComponent).set_editor_property('cast_shadow',False)
change('Paper','Paper','M_ReadShoji')
for n in ('window','pane','reverse'):
 v=layout['views'][n]
 label='View '+n
 pos=u.Vector(*v['eye'])
 rot=u.Rotator(yaw=v['yaw'],pitch=v['pitch'],roll=0)
 cam=a.get(label)
 if not cam:
  cam=A.spawn_actor_from_class(u.CameraActor,pos,rot)
  cam.set_actor_label(prefix+label)
  a[label]=cam
 cam.set_actor_location_and_rotation(pos,rot,False,True)
 cc=cam.get_component_by_class(u.CameraComponent)
 cc.set_editor_property('field_of_view',90.)
 cc.set_editor_property('constrain_aspect_ratio',False)
def light(name,xyz,power,rgb,radius,src=18):
 l=a.get(name)
 if not l:
  l=A.spawn_actor_from_class(u.PointLight,u.Vector(*xyz))
  l.set_actor_label(prefix+name)
  a[name]=l
 c=l.get_component_by_class(u.PointLightComponent)
 c.set_mobility(u.ComponentMobility.MOVABLE)
 l.set_actor_location(u.Vector(*xyz),False,True)
 for k,v in dict(cast_shadows=False,intensity_units=u.LightUnits.LUMENS,intensity=power,attenuation_radius=radius,source_radius=src,specular_scale=.25,light_color=u.Color(r=rgb[0],g=rgb[1],b=rgb[2],a=255)).items():c.set_editor_property(k,v)
light('Sill lantern',layout['window']['lantern_xyz'],11,(255,171,89),214,8)
light('Paper lamp',(-79.7,255.6,99.9),9,(255,177,102),285,12)
light('Reading light bounce',(-110,177,132),48,(255,209,162),248,30)
light('Tea bounce',(-203,32,132),23,(255,213,170),215,28)
light('Sill bounce',(-93,-22,149),32,(172,204,222),259,32)
# Extend the understory to either side of the original sightline.
import random
rng=random.Random(2181)
for j in range(80):
 x=rng.uniform(51,440)
 y=rng.uniform(247,621)*(-1 if j%2 else 1)
 change('Edge fern %03d'%j,'Fern'+rng.choice('ABCD'),'M_Fern',(x,y,11),rng.uniform(0,360),rng.uniform(1.12,2.57))
print('READING PLACED',len(a))
