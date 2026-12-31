"""Read back a saved Amayadori map in a fresh UE Python commandlet."""
from pathlib import Path
import unreal as u
import json,math
root=Path(__file__).resolve().parents[1]
layout=json.loads((root/'Planning/layout.json').read_text())
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not editor.get_game_world()
world=editor.get_editor_world() if globals().get('LIVE') else u.EditorLoadingAndSavingUtils.load_map(layout['map'])
assert world and world.get_path_name().split('.')[0]==layout['map']
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
ours=[a for a in actors if a.get_actor_label().startswith('Amayadori | ')]
a={o.get_actor_label().split(' | ')[1]:o for o in ours}
assert len(a)==len(ours)
for n,v in layout['views'].items():
 c=a['View '+n]
 assert isinstance(c,u.CameraActor)
 assert c.get_actor_location().distance(u.Vector(*v['eye']))<.01
 assert abs(c.get_actor_rotation().yaw-v['yaw'])<.01
assert a['View home'].get_editor_property('auto_activate_for_player')==u.AutoReceiveInput.PLAYER0
meshes=set()
materials=set()
mats=set()
for actor in ours:
 if not isinstance(actor,u.StaticMeshActor):continue
 comp=actor.get_component_by_class(u.StaticMeshComponent)
 mesh=comp.get_editor_property('static_mesh')
 m=comp.get_material(0)
 assert mesh and m,actor.get_actor_label()
 assert mesh.get_path_name().startswith('/Game/Amayadori/Meshes/') and m.get_path_name().startswith('/Game/Amayadori/Materials/')
 meshes.add(mesh.get_name())
 mats.add(m.get_name())
 materials.add(m)
if 'Drape' in a:
 if 'Reading Table' in a:
  if 'Rain controls' in a:
   if layout['revision']>=4:
    if layout['revision']>=5:
     if layout['revision']>=6:
      assert (len(ours),len(meshes),len(mats))==((615,63,55) if layout["revision"]>=11 else (574,62,55) if layout["revision"]>=7 else (573,61,54))
      def part(k):return a[k].get_component_by_class(u.StaticMeshComponent)
      for side in ('','East ','West '):
       k=side+'Canopy'
       tree=a[side+'Bark']
       assert part(k).static_mesh==part('Canopy').static_mesh
       assert part(k).get_material(0).get_name()=='M_WetCanopy'
       assert part(k).cast_shadow and part(k).get_editor_property('cast_dynamic_shadow')
       assert part(k).get_editor_property('cast_shadow_as_two_sided')
       assert a[k].get_actor_location().distance(tree.get_actor_location())<.01
       assert abs(a[k].get_actor_rotation().yaw-tree.get_actor_rotation().yaw)<.01
       assert part(k).get_editor_property('mobility')==u.ComponentMobility.STATIC
      assert not part('Sky').cast_shadow
      if layout['revision']>=7:
       for label in ('Sky','Ebony','Catchment','Outer cedars','Underwood','Moss'):
        assert '/Ridge/' in part(label).static_mesh.get_path_name()
       for prefix in ('','West ','East '):
        for tag in ('Bark','Crown','Canopy'):
         assert '/Flanks/' in part(prefix+tag).static_mesh.get_path_name()
       ridge=part('Outer cedars')
       assert '/Silhouettes/' in ridge.static_mesh.get_path_name()
       assert not ridge.cast_shadow and ridge.get_material(0).get_name()=='M_WetRidge'
       loc,ext=a['Outer cedars'].get_actor_bounds(False)
       assert loc.x+ext.x>8150 and ext.y-abs(loc.y)>8100
       density=.47
       if layout['revision']>=8:
        density=.235
        assert '/Silhouettes/UV/' in ridge.static_mesh.get_path_name()
        assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_num_uv_channels(ridge.static_mesh,0)==2
        quilt=a['Drape']
        center,extent=quilt.get_actor_bounds(False)
        assert center.x+extent.x < -300 and center.z+extent.z > 78
        assert center.y-extent.y > -52 and center.y+extent.y < 34
        assert 'SM_Drape' not in meshes and part('Drape').cast_shadow
       assert abs(a['Forest mist'].get_component_by_class(u.ExponentialHeightFogComponent).get_editor_property('fog_density')-density)<.001
      else:assert '/Crowns/' in part('Sky').static_mesh.get_path_name()
      assert '/Apron/' in part('Timber').static_mesh.get_path_name()
      center,radius=a['Reading Cushion'].get_actor_bounds(False)
      assert abs(center.z+radius.z-49.53)<.02
      assert u.load_asset('/OpenXR/Devices/HTCVive/HTCViveController')
     else:assert (len(ours),len(meshes),len(mats))==(570,60,53)
     pillows=[o for o in ours if 'LoosePillow' in o.get_editor_property('tags')]
     assert len(pillows)==4
     for o in pillows:
      c=o.get_component_by_class(u.StaticMeshComponent)
      assert c.mobility==u.ComponentMobility.MOVABLE
      assert c.static_mesh.get_name()=='SM_ReadPillow'
      assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_simple_collision_count(c.static_mesh)==1
      origin,ext=o.get_actor_bounds(False)
      assert abs(origin.z-ext.z-49.53)<.2
     for side in ('','West ','East '):
      assert '/Tailored/' in a[side+'Bark'].get_component_by_class(u.StaticMeshComponent).static_mesh.get_path_name()
     for name in ('T_Weave026','T_Weave048','T_Sugi'):
      for suffix in (('N','R') if name=='T_Sugi' else ('Color','NormalDX','Roughness')):
       tex=u.load_asset('/Game/Amayadori/Textures/'+name+'_'+suffix)
       assert tex and tex.get_editor_property('srgb')==(suffix=='Color')
    else:assert (len(meshes),len(mats))==(60,52)
    pane=a['Window glass']
    assert abs(2*pane.get_actor_bounds(False)[1].x-layout['window']['glass_cm'])<.01
    assert pane.get_component_by_class(u.StaticMeshComponent).get_material(0).get_name()=='M_WindowGlass'
    assert u.load_asset('/Game/Amayadori/Textures/T_Room')
    tea=a['Reading Tea'].get_component_by_class(u.StaticMeshComponent).get_material(0)
    assert tea.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
    if layout['revision']>=9:
     cube=u.load_asset('/Game/Amayadori/Textures/T_TeaRoom')
     assert isinstance(cube,u.TextureCube) and cube in u.MaterialEditingLibrary.get_used_textures(tea)
    if layout['revision']>=10:
     for layer in ('PaneRain','Drizzle','Cascade'):
      mat=a[layer].get_component_by_class(u.StaticMeshComponent).get_material(0)
      assert {'RainDensity','DryStart','StopAt'} <= set(map(str,u.MaterialEditingLibrary.get_scalar_parameter_names(mat))),layer
    for key in ('C','N','ORM'):
     t=u.load_asset('/Game/Amayadori/Textures/T_Litter_'+key)
     assert t and t.get_editor_property('srgb')==(key=='C')
    for name in ('Bark','Crown'):
     models=[a[side+name].get_component_by_class(u.StaticMeshComponent).get_editor_property('static_mesh') for side in ('','West ','East ')]
     assert all(mesh==models[0] for mesh in models)
     assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_num_uv_channels(models[0],0)==2
    assert sum('AmayaLantern' in o.get_editor_property('tags') for o in ours)==4
    assert u.load_asset('/Game/Amayadori/Materials/M_AmayaPanel')
    assert u.load_asset('/Game/Retreat/Movement/IMC_Terrace')
   else:assert (len(meshes),len(mats))==(59,51)
   ctrl=a['Rain controls']
   assert ctrl.get_editor_property('auto_receive_input')==u.AutoReceiveInput.PLAYER0
   for name,material in [('PaneRain','M_PaneRain'),('Drizzle','M_ForestRain'),('Cascade','M_Cascade')]:
    assert ctrl.get_editor_property('Ref_'+name)==a[name]
    assert a[name].get_component_by_class(u.StaticMeshComponent).get_material(0).get_name()==material
   for name in ['Roof','Distant','Ground','LeftEave','RightEave','Splash']:
    actor=a['Rain '+name]
    assert ctrl.get_editor_property('Ref_'+name)==actor
    c=actor.get_component_by_class(u.AudioComponent)
    sound=c.get_editor_property('sound')
    assert sound.get_path_name().startswith('/Game/Amayadori/Audio/')
    assert sound.get_editor_property('looping') and c.get_editor_property('auto_activate')==(layout['revision']<11)
    assert c.get_editor_property('override_attenuation')==(name!='Distant')
   for name in ('Paper lamp','Window spill','Tea bounce'):
    assert a[name].get_component_by_class(u.PointLightComponent).get_editor_property('cast_shadows')
  else:assert (len(meshes),len(mats))==(56,49)
  center,extent=a['Reading Table'].get_actor_bounds(False)
  if layout['revision']>=4:
   assert abs(center.y+extent.y-layout['daybed']['cushion_xyxy'][3])<.01
   assert abs(center.x-layout['coffee_table']['center_xy'][0])<.01
  assert abs(center.z+extent.z-layout['coffee_table']['top_cm'])<.01
  assert abs(2*extent.x-58)<.01 and abs(2*extent.y-124)<.01
  for key in ['Tea','Lamp','Washi','Needles','Trunk','Pillow','Pen','Notebook','Russet','Bottle','Indigo','Ink','Ochre','Claret']:
   assert 'SM_Read'+key in meshes and 'M_Read'+key in mats
  for i in range(80):assert 'Edge fern %03d'%i in a
  for n in ['home','window','pillow','tea']:
   assert a['Seat views'].get_editor_property('Seat_'+n)==a['View '+n]
  assert a['Seat views'].get_editor_property('auto_receive_input')==u.AutoReceiveInput.PLAYER0
 else:assert (len(meshes),len(mats))==(27,21)
 for label,stem in [('Bark','Forest'),('Crown','Sprays'),('Throw','Bolsters'),('Moss','Bog')]+[(k,k) for k in ['Drizzle','Drape','Underwood','Saplings','Leaves']]:
  if label=='Drape' and layout['revision']>=8 and 'Outer cedars' in a:stem='FoldedQuilt'
  comp=a[label].get_component_by_class(u.StaticMeshComponent)
  assert comp.get_editor_property('static_mesh').get_name()=='SM_'+stem,label
  if stem!='Drizzle' or 'Rain controls' not in a:
   assert comp.get_material(0).get_name()=='M_Wet'+stem,label
 for i in range(175):
  comp=a['Bank fern %03d'%i].get_component_by_class(u.StaticMeshComponent)
  assert comp.get_material(0).get_name()=='M_Fern'
 assert u.load_asset('/Game/Amayadori/Materials/M_WetDrizzle').get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
else:
 assert len(meshes)==22 and len(mats)==16
for m in materials:
 assert u.MaterialEditingLibrary.get_num_material_expressions(m)>0,m.get_path_name()
for name in ['M_Fern','M_Shrub']:
 m=u.load_asset('/Game/Amayadori/Materials/'+name)
 assert m.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
 assert m.get_editor_property('two_sided')
if layout['revision']>=11:
 for label in ('Cloud cover','Forest mist','Window spill','Linen bounce','Sill bounce','Wet foliage','Understory'):
  tags=set(map(str,a[label].get_editor_property('tags')))
  assert 'AmayaDaylight' in tags and 'AmayaLantern' not in tags,label
 for key in ('Sky','WetRidge','WetForest','WetCanopy','WetSprays','WetBog','WetLeaves','Fern','Shrub','WetUnderwood','WetSaplings','ForestRain','PaneRain','Cascade'):
  mat=u.load_asset('/Game/Amayadori/Materials/M_'+key)
  assert 'ForestSky' in map(str,u.MaterialEditingLibrary.get_vector_parameter_names(mat)),key
  if key in ('Fern','Shrub','WetUnderwood','WetSaplings','ForestRain','PaneRain','Cascade'):
   assert 'WindowPower' in map(str,u.MaterialEditingLibrary.get_scalar_parameter_names(mat)),key
 sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 weighted={}
 for actor in a.values():
  if not isinstance(actor,u.StaticMeshActor):continue
  component=actor.get_component_by_class(u.StaticMeshComponent)
  sm=component.static_mesh
  key=sm.get_name()
  if key not in ('SM_FernA','SM_FernB','SM_FernC','SM_FernD','SM_ShrubA','SM_ShrubB','SM_ShrubC','SM_ShrubD','SM_Underwood','SM_Catchment','SM_Saplings'):continue
  assert '/LeafWater/' in sm.get_path_name(),key
  if key not in weighted:assert sub.get_num_uv_channels(sm,0)==4,key
  weighted[key]=weighted.get(key,0)+1
 assert len(weighted)==11 and sum(weighted.values())==525,weighted
 c=part('Drizzle')
 assert '/Throughfall/' in c.static_mesh.get_path_name()
 assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_num_uv_channels(c.static_mesh,0)==3
 shift=layout['evergreen_offset_y_cm']
 assert a['Evergreen stems'].get_actor_location().distance(u.Vector(0,shift,0))<.01
 tips=root/'Saved/Throughfall/paths.json'
 sprigs=json.loads(tips.read_text())['sprigs'] if tips.exists() else None
 for i in range(40):
  label='Evergreen %02d'%i
  assert part(label).get_material(0).get_name()=='M_Shrub'
  if sprigs is not None:
   _,x,y,z,_,_=sprigs[i]
   assert a[label].get_actor_location().distance(u.Vector(x,y+shift,z))<.01,label
 for name in ['Fern','Shrub','WetCanopy','WetForest','WetBog','WetUnderwood','WetSaplings','WetSprays','WetLeaves']:
  mat=u.load_asset('/Game/Amayadori/Materials/M_'+name)
  assert {'FilmFrom','FilmTo','FilmAt'}<=set(map(str,u.MaterialEditingLibrary.get_scalar_parameter_names(mat))),name
  if name in ('Fern','Shrub','WetSaplings','WetUnderwood'):
   assert {'LeafExposure','LeafRate'}<=set(map(str,u.MaterialEditingLibrary.get_scalar_parameter_names(mat))),name
plants=[n for n in a if n.startswith(('Shrub','Fern'))]
assert len(plants)==227
plants.extend(n for n in a if n.startswith(("Bank fern ","Edge fern ")))
if layout["revision"]>=11:plants.extend("Evergreen %02d"%i for i in range(40))
print('AMAYA READ',len(ours),'actors',len(meshes),'meshes',len(mats),'materials',len(plants),'plants',len(layout['views']),'cameras')
