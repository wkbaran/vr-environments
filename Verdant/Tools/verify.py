"""Unreal Editor Python commandlet. Load the saved map and audit all game dependencies."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
reg=u.AssetRegistryHelpers.get_asset_registry()
reg.search_all_assets(True)
world=u.EditorLoadingAndSavingUtils.load_map('/Game/Verdant/Maps/L_Verdant')
assert world and world.get_name()=='L_Verdant'
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
print('VERDANT MAP',world.get_path_name(),len(actors))
assert sum(isinstance(a,u.AmbientSound) for a in actors)==8
assert sum(isinstance(a,u.CameraActor) for a in actors)==4
assert sum(a.actor_has_tag('LoosePillow') for a in actors)==3
homes=sorted((round(a.get_actor_location().x),round(a.get_actor_location().y)) for a in actors if a.actor_has_tag('LoosePillow'))
assert homes==[(-390,78),(-219,8),(-41,-104)],homes
throw=u.load_asset('/Game/Verdant/Meshes/SM_Pillow')
assert throw.get_static_mesh_description(0).get_triangle_count()==25088
geometry=throw.get_editor_property('body_setup').get_editor_property('agg_geom')
assert len(geometry.get_editor_property('convex_elems'))==1
for a in actors:
 if a.actor_has_tag('LoosePillow'):
  c=a.get_component_by_class(u.StaticMeshComponent)
  assert c.get_editor_property('static_mesh')==throw
  assert c.get_editor_property('mobility')==u.ComponentMobility.MOVABLE
  assert c.get_material(0).get_name()==('M_Twill' if round(a.get_actor_location().x)==-41 else 'M_Pillow')
assert all(a.get_actor_label()!='Verdant | Door gap' for a in actors)
options=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
by_label={a.get_actor_label():a for a in actors}
for label in ('Liana','Loggia','Lantern','Lift','Atrium','Foothill','Range','Divide','Spray','Tea','Crown','CrownLight','Banyan','CascadeRock','Pool','Water','Linen','Creeper'):
 comp=by_label['Verdant | '+label].get_component_by_class(u.StaticMeshComponent)
 assert comp.get_material(0).get_name()=='M_'+label
 assert comp.get_editor_property('static_mesh').get_name()=='SM_'+label
lift=by_label['Verdant | Lift'].get_component_by_class(u.StaticMeshComponent)
assert lift.get_editor_property('bounds_scale')>=43.
half_height=lift.get_editor_property('static_mesh').get_bounds().box_extent.z
assert half_height*(lift.get_editor_property('bounds_scale')-1.)>8220.
for label in ['main','lower']:
 ac=by_label['Verdant | Rain Falls '+label].get_component_by_class(u.AudioComponent)
 assert ac.get_editor_property('allow_spatialization') and ac.get_editor_property('override_attenuation')
 snd=ac.get_editor_property('sound')
 assert snd.get_path_name().startswith('/Game/Verdant/Audio/Falls/') and snd.get_editor_property('looping')
fog=by_label['Verdant | Basin fog'].get_component_by_class(u.ExponentialHeightFogComponent)
assert abs(fog.get_editor_property('fog_density')-.00775)<.000001
tea=u.load_asset('/Game/Verdant/Materials/M_Tea')
assert tea.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert '/Game/Verdant/Textures/T_TeaRoom' in [str(x) for x in reg.get_dependencies('/Game/Verdant/Materials/M_Tea',options)]
print('VERDANT CHECKED FACADE AND TRANSLUCENT TEA')
for textile in ('Flax','Twill'):
 for channel in ('C','N','R'):
  tex=u.load_asset(f'/Game/Verdant/Textures/T_{textile}_{channel}')
  assert tex.get_editor_property('mip_gen_settings')==u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE
# Guard the dimmer links, local reflection and real leaf sources.
assert not {'Verdant | Bounce','Verdant | Sky fill','Verdant | Tea bounce'} & set(by_label)
assert sum(o.actor_has_tag('VerdantLantern') for o in actors)==22
for label in ('Tea pendant','Celadon lamp','Main glazing'):
 c=by_label['Verdant | '+label].get_component_by_class(u.PointLightComponent)
 assert c.get_editor_property('cast_shadows')
assert sum(key.startswith('Verdant | Frond ') for key in by_label)==111
# Keep fern roots inside their dedicated shelf pots, away from the book rows.
for row,x,y,z in [(5,-147,183,129),(6,-251,184,175.8)]:
 for i in range(4):
  loc=by_label[f'Verdant | Garden {row}.{i}'].get_actor_location()
  assert abs(loc.x-x)<=7.01 and abs(loc.y-y)<=4.01 and abs(loc.z-z)<.1
assert not any(isinstance(o,u.SkyLight) for o in actors)
for label,expected in [('Glass','WindowGlass'),('ReadWashi','ReadWashi'),('Glow','Glow')]:
 m=by_label['Verdant | '+label].get_component_by_class(u.StaticMeshComponent).get_material(0)
 assert m.get_name()=='M_'+expected
glass=u.load_asset('/Game/Verdant/Materials/M_WindowGlass')
assert glass.get_editor_property('refraction_method')==u.RefractionMode.RM_2D_OFFSET
for key,dep in [('CascadeRock','T_Cascade_diff'),('CascadeRock','T_Cascade_nor_gl'),('CascadeRock','T_Cascade_rough'),('WindowGlass','T_VerdantRoom'),('Timber','T_Board_Roughness'),('Linen','T_Basket_NormalDX'),('FernWild','T_fern_02_nor_gl'),('ShrubWild','T_shrub_04_nor_gl')]:
 assert '/Game/Verdant/Textures/'+dep in [str(x) for x in reg.get_dependencies('/Game/Verdant/Materials/M_'+key,options)]
print('VERDANT VERIFIED FIXTURES, GLASS AND FOLIAGE')
seen=set()
for group in ('Verdant','Retreat'):
 for entry in reg.get_assets_by_path('/Game/'+group,recursive=True):
  name=str(entry.package_name)
  seen.add(name)
missing=set()
for key in seen:
 for dep in reg.get_dependencies(key,options) or []:
  other=str(dep)
  if other.startswith('/Game/') and other not in seen:missing.add((key,other))
print('VERDANT DEPENDENCIES',len(seen),sorted(missing))
assert not missing and len(seen)>=100
clouds=by_label['Verdant | Passing clouds']
assert isinstance(clouds,u.LevelSequenceActor)
assert clouds.get_editor_property('playback_settings').get_editor_property('auto_play')
assert clouds.get_editor_property('playback_settings').get_editor_property('loop_count').get_editor_property('value')==-1
assert clouds.get_sequence().get_name()=='LS_Daylight'
assert '/Game/Verdant/Textures/T_CloudDeck' in [str(x) for x in reg.get_dependencies('/Game/Verdant/Materials/M_Sky',options)]
for key in ('Distant','Ground','Roof','LeftEave','RightEave','Splash'):
 snd=by_label['Verdant | Rain '+key].get_component_by_class(u.AudioComponent).get_editor_property('sound')
 assert '/Audio/Showers/' in snd.get_path_name() and snd.get_editor_property('looping')
 assert abs(snd.get_editor_property('duration')-113)<.02
# Rain response is shared per surface in play. Check base packages before play.
import runpy
films=runpy.run_path(str(root/'Tools/rain_film.py'))['timing']
assert len(films)==18 and 'Liana' in films
for key in films:
 mat=u.load_asset('/Game/Verdant/Materials/M_'+key)
 assert {'FilmFrom','FilmTo','FilmAt','DrainTime','SoakTime'} <= set(map(str,u.MaterialEditingLibrary.get_scalar_parameter_names(mat))),key
for key in ('Fern','Shrub','Timber','Tea','Pillow'):
 mat=u.load_asset('/Game/Verdant/Materials/M_'+key)
 assert 'DrainTime' not in set(map(str,u.MaterialEditingLibrary.get_scalar_parameter_names(mat))),key
vine=by_label['Verdant | Liana'].get_component_by_class(u.StaticMeshComponent)
assert vine.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
assert vine.get_material(0).get_editor_property('two_sided')
assert vine.get_editor_property('static_mesh').get_num_vertices(0)>1000
tip=by_label['Verdant | TipRain'].get_component_by_class(u.StaticMeshComponent)
assert tip.get_material(0).get_name()=='M_TipRain'
assert tip.get_editor_property('static_mesh').get_name()=='SM_TipRain'
assert tip.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
# UV1 deliberately has constant V within a drop. MikkTSpace must use UV0.
beads=tip.get_editor_property('static_mesh')
desc=beads.get_static_mesh_description(0)
assert desc.get_triangle_count()>0
for i in range(desc.get_triangle_count()):
 ids=desc.get_triangle_vertex_instances(u.TriangleID(id_value=i))
 a,b,c=[desc.get_vertex_instance_uv(j,0) for j in ids]
 assert abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))>1.e-6,('TipRain UV0',i)
 data=[desc.get_vertex_instance_uv(j,1) for j in ids]
 assert all(0<=v.x<=5 and v.x==round(v.x) and 0<v.y<1 for v in data)
 assert len({v.x for v in data})==3 and len({v.y for v in data})==1
mel=u.MaterialEditingLibrary
mat=tip.get_material(0)
offset=mel.get_material_property_input_node(mat,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
inputs=mel.get_inputs_for_material_expression(mat,offset)
assert sorted(n.get_editor_property('coordinate_index') for n in inputs if isinstance(n,u.MaterialExpressionTextureCoordinate))==[1,2,3,4]
for key in ('FernWild','ShrubWild','TipRain'):
 m=u.load_asset('/Game/Verdant/Materials/M_'+key)
 assert {'LeafExposure','LeafRate'}<=set(map(str,mel.get_scalar_parameter_names(m)))
 node=mel.get_material_property_input_node(m,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
 assert 'heavyImpacts' in node.get_editor_property('code')
 if key!='TipRain':
  assert sorted(x.get_editor_property('coordinate_index') for x in mel.get_inputs_for_material_expression(m,node) if isinstance(x,u.MaterialExpressionTextureCoordinate))==[1,3]
for key in ('Fern','Shrub'):
 m=u.load_asset('/Game/Verdant/Materials/M_'+key)
 assert 'LeafRate' not in set(map(str,mel.get_scalar_parameter_names(m)))
assert u.load_asset('/Game/Verdant/Meshes/SM_Throw').get_static_mesh_description(0).get_triangle_count()==108624
assert mel.get_material_property_input_node(u.load_asset('/Game/Verdant/Materials/M_Throw'),u.MaterialProperty.MP_BASE_COLOR).get_editor_property('desc')=='Verdant woven border'
print('VERDANT VERIFIED LEAF IMPACTS AND WOVEN HEMS')
ship=by_label['Verdant | Shuttle']
c=ship.get_component_by_class(u.StaticMeshComponent)
assert (ship.get_actor_location()-u.Vector(18900,0,2300)).length()<.1
hull=c.get_editor_property('static_mesh')
assert hull.get_name()=='SM_Shuttle' and hull.get_num_vertices(0)>3000
assert hull.get_bounds().box_extent.y*(c.get_editor_property('bounds_scale')-1)>73000
assert not ship.is_temporarily_hidden_in_editor()
sm=c.get_material(0)
assert sm.get_name()=='M_Shuttle'
assert u.MaterialEditingLibrary.get_material_default_scalar_parameter_value(sm,'ReviewPhase')==-1.
for key in ('Core','Atrium','Slab','Loggia','Rib','Banyan','Trunk','Chasm'):
 assert '/Game/Verdant/Textures/T_Patina' in [str(x) for x in reg.get_dependencies('/Game/Verdant/Materials/M_'+key,options)],key
texture=u.load_asset('/Game/Verdant/Textures/T_Patina')
assert not texture.get_editor_property('srgb')
assert texture.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
drizzle=by_label['Verdant | Drizzle'].get_component_by_class(u.StaticMeshComponent)
assert drizzle.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
assert abs(by_label['Verdant | Drizzle'].get_actor_location().z+126)<.01
paths=drizzle.get_editor_property('static_mesh').get_static_mesh_description(0)
assert paths.get_triangle_count()==55776
# Every crossed card and its paired impact must have one constant release seed.
from collections import Counter
counts=Counter()
for i in range(paths.get_triangle_count()):
 ids=paths.get_triangle_vertex_instances(u.TriangleID(id_value=i))
 tag=paths.get_vertex_instance_uv(ids[0],0).x
 if 1.5<tag<5.5:continue
 a,b,c=[paths.get_vertex_instance_uv(j,1) for j in ids]
 assert a==b and a==c and 0<a.x<1 and 0<a.y<1
 counts[(a.x,a.y,tag>=8)]+=1
assert sum(n for (_,_,roof),n in counts.items() if roof)==256
assert all(n%(8 if roof else 4)==0 for (_,_,roof),n in counts.items())
for group,_ in runpy.run_path(str(root/'Tools/ravine_light.py'))['groups']:
 for k in group:
  m=u.load_asset('/Game/Verdant/Materials/M_'+k)
  assert 'CloudBreak' in set(map(str,mel.get_scalar_parameter_names(m))),k
print('VERDANT VERIFIED RAIN PATHS AND DAYLIGHT')
assert '/Game/Verdant/Textures/T_Patina' in [str(x) for x in reg.get_dependencies('/Game/Verdant/Materials/M_ValleyRain',options)]
for label,material in [('Drizzle','ValleyRain'),('Pane','PaneRain')]:
 m=by_label['Verdant | '+label].get_component_by_class(u.StaticMeshComponent).get_material(0)
 assert m.get_name()=='M_'+material
 assert {'RainDensity','DryStart','StopAt'}<=set(map(str,u.MaterialEditingLibrary.get_scalar_parameter_names(m)))
# UV1 bend weights pin roots, preserve the original tree motion and carry phase per shoot.
for key in ('Banyan','Crown','Liana'):
 c=by_label['Verdant | '+key].get_component_by_class(u.StaticMeshComponent)
 assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 mesh=c.get_editor_property('static_mesh')
 desc=mesh.get_static_mesh_description(0)
 weights=[desc.get_vertex_instance_uv(desc.get_triangle_vertex_instances(u.TriangleID(id_value=i))[0],1)
          for i in range(0,desc.get_triangle_count(),541)]
 assert min(v.x for v in weights)<.01 and 20.<max(v.x for v in weights)<=45.
 assert all(0.<=v.y<=1. or 2.<=v.y<=3. for v in weights)
 if key!='Liana':
  assert any(v.y>=2. and v.x>19 for v in weights)
  assert any(0.<v.y<=1. and v.x>5 for v in weights)
 m=c.get_material(0)
 node=mel.get_material_property_input_node(m,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
 assert node.get_editor_property('desc')=='Verdant suspended vines'
 assert any(isinstance(v,u.MaterialExpressionTextureCoordinate) and v.get_editor_property('coordinate_index')==1
            for v in mel.get_inputs_for_material_expression(m,node))
 if key!='Liana':
  assert 'float rootPhase=' in node.get_editor_property('code')
for key in ('Core','Atrium','Slab','Loggia','Rib'):
 m=u.load_asset('/Game/Verdant/Materials/M_'+key)
 expr=mel.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
 assert str(expr.get_editor_property('desc'))=='Verdant surface wear'
 assert ('float lichen=' if key in ('Slab','Loggia','Rib') else 'float trails=') in expr.get_editor_property('code')
 samples=[n for n in mel.get_inputs_for_material_expression(m,expr) if isinstance(n,u.MaterialExpressionTextureSample)]
 assert len(samples)==2 and all(s.get_editor_property('texture').get_name()=='T_Patina' for s in samples)
c=by_label['Verdant | CrownLight'].get_component_by_class(u.StaticMeshComponent)
assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
assert not c.get_editor_property('cast_shadow')
mesh=c.get_editor_property('static_mesh')
desc=mesh.get_static_mesh_description(0)
assert desc.get_triangle_count()>35000
m=c.get_material(0)
assert m.get_name()=='M_CrownLight'
code=mel.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code')
assert 'Opal garden globes' in code and 'float pulse=' in code
modes={int(desc.get_vertex_instance_uv(desc.get_triangle_vertex_instances(u.TriangleID(id_value=i))[0],0).x) for i in range(0,desc.get_triangle_count(),19)}
assert {10,12,14,16}<=modes,modes
sp=runpy.run_path(str(root/'Tools/garden_spill.py'))
grid=u.load_asset(sp['asset'])
assert grid and not grid.get_editor_property('srgb')
assert grid.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP
assert grid.get_editor_property('mip_gen_settings')==u.TextureMipGenSettings.TMGS_NO_MIPMAPS
assert grid.get_editor_property('never_stream')
for key in sp['keys']:
 m=u.load_asset('/Game/Verdant/Materials/M_'+key)
 assert sp['asset'] in [str(x) for x in reg.get_dependencies('/Game/Verdant/Materials/M_'+key,options)],key
 nodes=[n for n in (u.find_object(m,'MaterialExpressionCustom_'+str(i)) for i in range(64)) if n]
 spill,=[n for n in nodes if str(n.get_editor_property('desc'))==sp['tag']]
 sheen,=[n for n in nodes if str(n.get_editor_property('desc'))=='Monsoon sheen']
 assert spill in mel.get_inputs_for_material_expression(m,sheen)
 assert 'Bank.Load' in spill.get_editor_property('code')
 inputs=mel.get_inputs_for_material_expression(m,spill)
 assert any(str(n.get_editor_property('desc'))=='Monsoon exposure' for n in inputs)
 assert any(isinstance(n,u.MaterialExpressionTextureObject) and n.get_editor_property('texture')==grid for n in inputs)
window=runpy.run_path(str(root/'Tools/window_spill.py'))
wg=u.load_asset(window['asset'])
assert wg and not wg.get_editor_property('srgb') and wg.get_editor_property('never_stream')
assert wg.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP
assert wg.get_editor_property('mip_gen_settings')==u.TextureMipGenSettings.TMGS_NO_MIPMAPS
for key in window['keys']:
 m=u.load_asset('/Game/Verdant/Materials/M_'+key)
 assert window['asset'] in [str(x) for x in reg.get_dependencies('/Game/Verdant/Materials/M_'+key,options)],key
 nodes=[n for n in (u.find_object(m,'MaterialExpressionCustom_'+str(i)) for i in range(64)) if n]
 spill,=[n for n in nodes if str(n.get_editor_property('desc'))==window['tag']]
 host,=[n for n in nodes if str(n.get_editor_property('desc'))==(sp['tag'] if key in sp['keys'] else 'Monsoon sheen')]
 assert spill in mel.get_inputs_for_material_expression(m,host)
 code=spill.get_editor_property('code')
 assert 'float resident=' in code and 'float2 projection=' in code
 inputs=mel.get_inputs_for_material_expression(m,spill)
 assert any(str(n.get_editor_property('desc'))=='Monsoon exposure' for n in inputs)
 assert any(isinstance(n,u.MaterialExpressionTime) for n in inputs)
 assert any(isinstance(n,u.MaterialExpressionTextureObject) and n.get_editor_property('texture')==wg for n in inputs)
assert hull.get_static_mesh_description(0).get_triangle_count() in range(20000,40001)
assert '/Game/Verdant/Textures/T_Patina' in [str(x) for x in reg.get_dependencies('/Game/Verdant/Materials/M_Shuttle',options)]
paint=mel.get_material_property_input_node(sm,u.MaterialProperty.MP_EMISSIVE_COLOR)
assert 'float pelmet=' in paint.get_editor_property('code')
assert sum(isinstance(n,u.MaterialExpressionTextureSample) for n in mel.get_inputs_for_material_expression(sm,paint))==2
for exterior in ('Shuttle','CascadeRock'):
 c=by_label['Verdant | '+exterior].get_component_by_class(u.StaticMeshComponent)
 assert c.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
 assert not c.get_editor_property('cast_shadow')
print('VERDANT VERIFIED')
