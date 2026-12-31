"""Update the saved light rig without rerunning daylight or changing exposure."""
from pathlib import Path
import runpy
import unreal as u

root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not levels.is_in_play_in_editor() and levels.get_current_level().get_path_name().split('.')[0]=='/Game/Xpedition/L_Xpedition'
layout=runpy.run_path(str(root/'Tools/place.py'))
present=layout['present']
prop=layout['prop']
# Old upward-facing sources lit the enclosure from below and the broad
# emitter between each pair was visible in specular reflections.
helpers=['Cabin bulb '+str(j) for j in range(-5,5,2)]
helpers+=[kind+str(j) for kind in ('Lamp rim ','Skylight rim ') for j in range(-10,6,2)]
for key in helpers:
 a=present['XP | '+key]
 assert a.actor_has_tag('CabinLight')
 c=a.get_component_by_class(u.LightComponent)
 prop(c,intensity=0.)
 assert c.get_editor_property('intensity')==0.
for j in range(-10,6):
 a=present['XP | Downlight '+str(j)]
 c=a.get_component_by_class(u.SpotLightComponent)
 assert c and c.get_editor_property('intensity')>0
 a.set_actor_location(u.Vector(-115.5,j*145-45,395),False,True)
 prop(c,source_radius=2.)
surf=runpy.run_path(str(root/'Tools/surfaces.py'))
ice=surf['surface']('Ice',(0,0,0))
# The capture already excludes Ice and all CabinLight actors. Only
# the analytic panel reflection in the two service materials changes.
for key in ('Pot','Tea'):
 surf['surface'](key,(0,0,0))
assert levels.save_current_level()
print('CABIN ceiling complete',ice.get_path_name(),len(helpers),'helpers muted, 16 downlights retained')
