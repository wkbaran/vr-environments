"""Spatialize site sounds separately from rain. Their gain is independent of the rainfall slider."""
for src,xyz,gain,inner,outer,cutoff in [('LateShift',(129,-376,189),.26,180,1220,1240),('Underpass',(1514,113,-383),.39,967,2711,1362),('Chiller',(-155,354,31),.21,57,578,1385),('Downpipe',(11,-284,64),.11,126,531,2043),('Extractor',(54,253,36),.17,71,639,1950),('DuctedFan',(3650,0,313),.15,2100,6300,2130)]:
 path=base+'Audio/A_'+src
 if not E.does_asset_exist(path):
  folder=root/'Art'
  if src=='DuctedFan':folder=folder/'Airway'
  task=prop(u.AssetImportTask(),filename=str(folder/('A_'+src+'.wav')),destination_path=base+'Audio',automated=True,replace_existing=False,save=True)
  tools.import_asset_tasks([task])
 snd=u.load_asset(path)
 assert snd,src
 if not snd.get_editor_property('looping'):
  prop(snd,looping=True);assert E.save_loaded_asset(snd,False)
 o=spawn(u.AmbientSound,src,xyz)
 prop(o,tags=[u.Name('LocalHum')]+([u.Name('Courier')] if src=='DuctedFan' else []))
 c=o.get_component_by_class(u.AudioComponent)
 c.set_mobility(u.ComponentMobility.MOVABLE)
 c.set_sound(snd)
 prop(c,auto_activate=True,volume_multiplier=gain,allow_spatialization=True,override_attenuation=True,enable_low_pass_filter=True,low_pass_filter_frequency=cutoff)
 att=c.get_editor_property('attenuation_overrides')
 prop(att,attenuate=True,spatialize=True,attenuation_shape=u.AttenuationShape.SPHERE,attenuation_shape_extents=u.Vector(inner,0,0),falloff_distance=outer,distance_algorithm=u.AttenuationDistanceModel.LINEAR)
 prop(c,attenuation_overrides=att)
