"""Spatialized motor loops fixed to the three short-range aircraft."""
from pathlib import Path
import unreal as u,runpy
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
folder='/Game/Solenne/Airway'
E=u.EditorAssetLibrary
path=folder+'/A_DuctedFan'
mix=runpy.run_path(str(root/'Tools/rotor.py'))['mix']
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def prepare():
 if not E.does_asset_exist(path):
  t=prop(u.AssetImportTask(),filename=str(root/'Art/Airway/A_DuctedFan.wav'),destination_path=folder,automated=True,replace_existing=False,save=True)
  u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
 clip=u.load_asset(path)
 assert clip
 prop(clip,looping=True,virtualization_mode=u.VirtualizationMode.PLAY_WHEN_SILENT)
 assert E.save_loaded_asset(clip,False)
 return clip
def install(A):
 clip=u.load_asset(path)
 assert clip and clip.get_editor_property('looping')
 actors={a.get_actor_label().removeprefix('Solenne | '):a for a in A.get_all_level_actors()}
 for name,(gain,pitch,inner,outer,cutoff) in mix.items():
  parent=actors['Flight '+name]
  label='Fan '+name
  a=actors.get(label)
  if a is None:
   a=A.spawn_actor_from_class(u.AmbientSound,parent.get_actor_location())
   a.set_actor_label('Solenne | '+label)
   a.set_folder_path('Solenne/Air traffic')
  a.modify()
  c=a.get_component_by_class(u.AudioComponent)
  c.modify();c.set_mobility(u.ComponentMobility.MOVABLE);c.set_sound(clip)
  prop(c,auto_activate=True,volume_multiplier=gain,pitch_multiplier=pitch,allow_spatialization=True,override_attenuation=True,enable_low_pass_filter=True,low_pass_filter_frequency=cutoff)
  att=c.get_editor_property('attenuation_overrides')
  prop(att,attenuate=True,spatialize=True,attenuation_shape=u.AttenuationShape.SPHERE,attenuation_shape_extents=u.Vector(inner*100,0,0),falloff_distance=(outer-inner)*100,distance_algorithm=u.AttenuationDistanceModel.LINEAR,non_spatialized_radius_start=1300.,non_spatialized_radius_end=5200.)
  prop(c,attenuation_overrides=att)
  rule=u.AttachmentRule.SNAP_TO_TARGET
  a.attach_to_actor(parent,'None',rule,rule,u.AttachmentRule.KEEP_WORLD,False)
  assert a.get_attach_parent_actor()==parent
 return list(mix)
if __name__=="__main__":prepare()
