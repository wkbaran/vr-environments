"""Read-only check of the saved conversion in a fresh copy of Unreal Editor."""
from pathlib import Path
import unreal as u,sys,json
root=Path(__file__).resolve().parents[1]
assert root.name=='RainCity2' and root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
sys.path.insert(0,str(root/'Tools'))
from nocturne import LEVEL,levels,actors,comps,lab,group,E,M,mat
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=editor.get_editor_world()
assert not levels.is_in_play_in_editor()
assert world.get_path_name().split('.')[0]==LEVEL
saved=json.loads((root/'Tools'/'baseline.json').read_text())
assert len(saved['fixed'])==14
for path in saved['fixed']:
 assert u.load_asset(path).get_editor_property('used_with_instanced_static_meshes'),path
report=json.loads((root/'Tools'/'raincity2.json').read_text())
rain=[p for p in report['rain'] if E.get_metadata_tag(u.load_asset(p),'RainCity2Control')=='1']
assert len(rain)==5,rain
pillow=[];roofs={};meshCounts={}
for a in actors():
 for c in comps(a):
  if not c.static_mesh: continue
  n=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1
  if a.actor_has_tag('LoosePillow'): pillow.append(c.static_mesh.get_name())
  if group(a)=='V2/Nocturne/RainCity2Roof': roofs[lab(a).split(' / ')[-1]]=n
  name=c.static_mesh.get_name()
  meshCounts[name]=meshCounts.get(name,0)+n
assert roofs==report['roofs'],roofs
assert len(pillow)==6 and set(pillow)=={'SM_LooseSateen'},pillow
scene={lab(a):a for a in actors()}
flax=mat('Fabric026_LooseFlax')
for i in (1,2):
 c=comps(scene['Flax pillow '+str(i)])[0]
 assert all(m==flax for m in c.get_materials())
normal=M.get_material_property_input_node(flax,u.MaterialProperty.MP_NORMAL)
assert 'RC2 flax weave' in M.get_inputs_for_material_expression(flax,normal)[0].get_editor_property('code')
assert 'Cloth' in M.get_material_property_input_node(flax,u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code')
assert comps(scene['CrownSupports / Structure'])[0].get_instance_count()==18
glass=comps(scene['CrownSupports / Windows'])[0]
tops=comps(scene['AfterHours / M_StripGlass'])[0]
assert glass.get_instance_count()==2
for i in (0,1):
 t=glass.get_instance_transform(i,world_space=True)
 center=t.translation*.01
 cap=tops.get_instance_transform(41+2*i,world_space=True)
 assert abs(center.x-cap.translation.x*.01)<.2 and abs(center.y-cap.translation.y*.01)<.2
 assert center.z+t.scale3d.z*.5>cap.translation.z*.01-cap.scale3d.z*.5
 assert center.z-t.scale3d.z*.5<(1447 if i==0 else 1180)
for mesh in ('SM_ArecaBay','SM_ArecaRain','SM_TumbledGlass'):assert meshCounts.get(mesh),mesh
assert 'rcAvenue' in M.get_material_property_input_node(mat('EveningTenements'),u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code')
assert meshCounts.get('SM_TailoredSeat2')==9 and meshCounts.get('SM_TailoredBack2')==17
assert next(comps(a)[0].get_instance_count() for a in actors() if lab(a)=='SeatJoinery / Outer bolsters')==2
for material,marker in [('HearthJets','RC2FlameTime'),('RainForest','RC2Street'),('LowerStreets','streetlamp'),('DistantCity','float4 gx='),('EveningTenements','float4 gx='),('Midnight','float4 gx=')]:
 assert marker in M.get_material_property_input_node(mat(material),u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code'),material
# Verify the actual playing mesh uses the wind field and the existing intensity control.
rain_mesh=[c for a in actors() for c in comps(a) if c.static_mesh and c.static_mesh.get_name()=='SM_RainDepthLayers']
assert len(rain_mesh)==3 and all(c.get_editor_property('visible') for c in rain_mesh)
assert sorted(round(c.get_world_transform().rotation.rotator().yaw) for c in rain_mesh)==[-90,0,90]
streaks=rain_mesh[0].get_material(0)
assert all(c.get_material(0)==streaks for c in rain_mesh)
assert streaks==mat('SilverRain') and E.get_metadata_tag(streaks,'RainCity2Control')=='1'
assert isinstance(M.get_material_property_input_node(streaks,u.MaterialProperty.MP_OPACITY),u.MaterialExpressionMultiply)
assert 'RC11 rain depth' in M.get_material_property_input_node(streaks,u.MaterialProperty.MP_WORLD_POSITION_OFFSET).get_editor_property('code')
assert 'RC11 glints' in M.get_material_property_input_node(streaks,u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code')
edge=next(a for a in actors() if lab(a)=='Terrace weather / Drip edge')
trough=next(a for a in actors() if lab(a)=='Rain garden / Surface')
ep,ee=edge.get_actor_bounds(False)
tp,te=trough.get_actor_bounds(False)
assert abs(ep.x-tp.x)+ee.x+16<te.x and abs(ep.y-tp.y)+ee.y+20<te.y
assert abs(ep.z-ee.z+15000-399.)<.5
assert sum(lab(a).startswith('Terrace weather / Rafter') for a in actors())==9
drips=next(a for a in actors() if lab(a)=='Canopy edge drips').static_mesh_component.get_material(0)
drip_light=M.get_material_property_input_node(drips,u.MaterialProperty.MP_EMISSIVE_COLOR)
assert 'DrainAge' in drip_light.get_editor_property('code')
assert any(isinstance(n,u.MaterialExpressionScalarParameter) and str(n.get_editor_property('parameter_name'))=='DrainAge' for n in M.get_inputs_for_material_expression(drips,drip_light))
for obj,pattern in [('Canopy edge drips','float flight='),('Rain impact rings','former exposed deck')]:
 m=next(c.get_material(0) for a in actors() if lab(a)==obj for c in comps(a))
 assert pattern in M.get_material_property_input_node(m,u.MaterialProperty.MP_WORLD_POSITION_OFFSET).get_editor_property('code')
# Local service and active weather controls, after Tools/terrace_service.py.
assert meshCounts.get('SM_CeladonR4')==1
service=next(a for a in actors() if lab(a)=='Tea and fire / Celadon')
p,e=service.get_actor_bounds(False)
assert abs(p.z-e.z+15000-42.5)<.1 and abs(p.y+36.8)<.01 and abs(p.x-19917)<.01
assert p.y-e.y>-57.5 and p.y+e.y<-16 and p.x-e.x>19893
assert {m.get_name() for m in comps(service)[0].get_materials()}=={'M_TeaCeladon','M_TeaWalnut','M_TeaBrass','M_TeaSpout','M_TeaSencha'}
assert meshCounts.get('SM_CeramicCup',0)==0
from sencha_capture import PROBE
drink=mat('TeaSencha')
assert drink.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert drink in comps(service)[0].get_materials()
glaze=mat('TeaCeladon')
assert glaze in comps(service)[0].get_materials()
assert glaze.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE
probe=u.load_asset(PROBE)
assert isinstance(probe,u.TextureCube) and not probe.get_editor_property('srgb')
for surface,signature,blur in [(drink,'RC2 sencha',.95),(glaze,'RC2 speckled celadon',3.07)]:
 out=M.get_material_property_input_node(surface,u.MaterialProperty.MP_EMISSIVE_COLOR)
 assert signature in out.get_editor_property('code')
 inputs=M.get_inputs_for_material_expression(surface,out)
 env=next(n for n in inputs if isinstance(n,u.MaterialExpressionTextureSample))
 assert env.get_editor_property('texture')==probe
 pins=M.get_inputs_for_material_expression(surface,env)
 assert any(isinstance(n,u.MaterialExpressionCustom) and 'RC2 tray parallax' in n.get_editor_property('code') for n in pins)
 assert any(isinstance(n,u.MaterialExpressionConstant) and abs(n.r-blur)<.01 for n in pins)
 assert {str(n.get_editor_property('parameter_name')) for n in inputs if isinstance(n,u.MaterialExpressionScalarParameter)}=={'LampGain','Burner'}
for prop in (u.MaterialProperty.MP_BASE_COLOR,u.MaterialProperty.MP_ROUGHNESS):
 assert 'fleck' in M.get_material_property_input_node(glaze,prop).get_editor_property('code')
assert (service.get_actor_location()-u.Vector(19917.,-36.8,-14957.5)).length()<.02
assert 'return alpha;' in M.get_material_property_input_node(drink,u.MaterialProperty.MP_OPACITY).get_editor_property('code')

for tag,expected in [('DimmableLamp',9),('LampDiffuser',3),('ReflectsBurner',2)]:
 found=sum(a.actor_has_tag(tag) for a in actors())
 assert found==expected,(tag,expected,found)
for name in ['BreezeBayFrond','BreezeStem']:
 assert 'float front=' in M.get_material_property_input_node(mat(name),u.MaterialProperty.MP_WORLD_POSITION_OFFSET).get_editor_property('code')
assert 'RC8 ribbon' in M.get_material_property_input_node(mat('HearthJets'),u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code')
# Check the actual saved chamber, both reflecting surfaces and their local volume dependency.
ring_parts={'Hearth / Flame chamber':'M_HearthRing96','Hearth / Cobalt glass':'M_RingCobalt96','Hearth / Glass':'M_RingGuard96'}
assert {lab(a):comps(a)[0].get_material(0).get_name() for a in actors() if lab(a) in ring_parts}==ring_parts
assert all(a.actor_has_tag('ReflectsBurner') for a in actors() if lab(a) in ('Hearth / Cobalt glass','Hearth / Glass'))
from ring_volume import path as gas_path
jets=mat('HearthRing96')
gas=u.load_asset(gas_path)
assert isinstance(gas,u.VolumeTexture) and not gas.get_editor_property('srgb')
assert gas.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_GRAYSCALE
assert M.get_material_default_texture_parameter_value(jets,'Gas')==gas
assert gas.get_editor_property('mip_gen_settings')==u.TextureMipGenSettings.TMGS_NO_MIPMAPS
shader=M.get_material_property_input_node(jets,u.MaterialProperty.MP_EMISSIVE_COLOR).get_editor_property('code')
assert 'RC9 baked ring 96' in shader and 'GAP_TABLE' not in shader and 'Texture3DSampleLevel' in shader
print('RING audited',ring_parts,gas.get_path_name())
cvars={k:u.SystemLibrary.get_console_variable_int_value(k) for k in ('r.MSAACount','r.AntiAliasingMethod','r.ForwardShading','vr.InstancedStereo')}
result=dict(renderer=cvars,world=world.get_path_name(),play=False,actors=len(actors()),fixed=len(saved['fixed']),pillows=pillow,roofs=roofs,rain=rain,meshes=meshCounts)
(root/'Saved'/'audit.json').write_text(json.dumps(result,indent=1))
print('RC2_AUDIT',cvars,world.get_path_name(),len(actors()),len(pillow),len(rain),roofs)
