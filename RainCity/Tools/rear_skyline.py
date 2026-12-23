"""Terraced foundations and upward facade illumination for the rear skyline."""
import unreal as u,json,sys,importlib,traceback
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
import basin_layout,basin_mood,city_lighting
ROOT='/Game/Retreat/V2/SkylineV1';GROUP='V2/City/RearTerraces'

def material(name,code):
 assets=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary;path=ROOT+'/'+name
 assets.make_directory(ROOT)
 mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,u.Material,u.MaterialFactoryNew())
 lib.delete_all_material_expressions(mat);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 e=lib.create_material_expression(mat,u.MaterialExpressionCustom);e.set_editor_property('code',code);e.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
 fields=[('P',u.MaterialExpressionWorldPosition),('N',u.MaterialExpressionVertexNormalWS),('R',u.MaterialExpressionPerInstanceRandom),('UV',u.MaterialExpressionTextureCoordinate)]
 inputs=[]
 for n,c in fields:
  i=u.CustomInput();i.set_editor_property('input_name',n);inputs.append(i)
 e.set_editor_property('inputs',inputs)
 for n,c in fields:
  node=lib.create_material_expression(mat,c);assert lib.connect_material_expressions(node,'',e,n)
 assert lib.connect_material_property(e,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 errors=list(lib.recompile_material(mat));assert not errors,(path,errors)
 assets.save_loaded_asset(mat);return mat

def apply_hero_lighting():
 global ROOT
 ROOT='/Game/Retreat/V2/AtmosphereV1/Hero' if basin_mood.polish().get('enabled') else '/Game/Retreat/V2/SkylineV1'
 L=basin_layout.load()
 if not L.get('rear_skyline_pass'):return
 h=next(p for p in L['landmarks'] if p['id']=='core');x,y,z=basin_layout.world(L,h['x'],h['y']);z+=h.get('base_raise_m',0)
 flood=f'''float h=saturate((P.z-({z*100}))/{h['height_m']*100});
float lateral=P.y-({y*100});float beams=0;
for(int i=0;i<11;i++){{float center=(i-5)*{h['width_m']*100*.15};float w=2200+h*14000;beams+=exp(-pow((lateral-center)/w,2));}}
float fade=exp(-h*4.2)*smoothstep(0,.025,h);
float3 uplight=float3(.08,.65,.85)*min(beams,1.5)*fade*2.4*(.25+.75*saturate(-N.x));
'''
 haze=basin_mood.building_haze()+flood
 profile=json.loads((P/'Tools/city_lighting_profile.json').read_text())['districts']['core']
 glass=city_lighting.GLASS.replace('WARM_FRACTION',str(profile['warm_fraction'])).replace('DISTRICT_GAIN',str(profile['window_gain']))
 glass=glass.replace('return lerp(air,local,transmission);','return lerp(air,local,transmission)+uplight;')
 mats={'Glass':material('M_Lit_Core_Glass',haze+glass),
       'Structure':material('M_Lit_Core_Structure',haze+'return lerp(air,float3(.045,.075,.087)*face,transmission)+uplight;'),
       'Roof':material('M_Lit_Core_Roof',haze+'return lerp(air,float3(.018,.027,.029)*face,transmission)+uplight*.25;')}
 for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  if str(a.get_folder_path())!='V2/City/Landmarks/core':continue
  for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
   for i,s in enumerate(c.static_mesh.static_materials):
    key=str(s.material_slot_name).removeprefix('Core_')
    if key in mats:c.set_material(i,mats[key])
 return {'materials':list(mats),'compile_errors':[],'dynamic_lights_added':0}

def apply(refresh=True):
 L=basin_layout.load()
 if not L.get('rear_skyline_pass'):return {'enabled':False}
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
 if refresh:
  import refresh_city_composition
  importlib.reload(refresh_city_composition);refresh_city_composition.apply()
 actors=u.get_editor_subsystem(u.EditorActorSubsystem)
 for a in list(actors.get_all_level_actors()):
  if str(a.get_folder_path())==GROUP:actors.destroy_actor(a)
 sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);data=u.SubobjectDataBlueprintFunctionLibrary;batches={}
 def place(ident,xyz,dims,yaw):
  if ident not in batches:
   actor=actors.spawn_actor_from_class(u.Actor,u.Vector());actor.set_actor_label('Rear terraces · '+ident);actor.set_folder_path(GROUP);actor.tags=['RainCityV2','RearSkyline']
   parent=sub.k2_gather_subobject_data_for_instance(actor)[0]
   handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.InstancedStaticMeshComponent));assert data.is_handle_valid(handle),str(reason)
   c=data.get_associated_object(data.get_data(handle));actor.get_editor_property('root_component').set_mobility(u.ComponentMobility.STATIC)
   c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'));c.set_material(0,u.load_asset('/Game/Retreat/V2/DepthV1/M_Lit_'+ident.title()+'_Glass'))
   c.set_mobility(u.ComponentMobility.STATIC);c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision');batches[ident]=c
  batches[ident].add_instance(u.Transform(location=u.Vector(*(v*100 for v in xyz)),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0),scale=u.Vector(*dims)),world_space=True)
 def terrace(ident,x,y,w,d,rise,angle,sizes=(1.06,1.03,1)):
  base=L['world']['ground_elevation_m'];bottom=base
  for size,fraction in zip(sizes,[.40,.35,.25]):
   hh=rise*fraction;place(ident,(x,y,bottom+hh/2),(d*size,w*size,hh),angle);bottom+=hh
 for b in L['buildings']:
  if b.get('base_raise_m',0)<=0:continue
  x,y,z=basin_layout.world(L,b['x'],b['y']);terrace(b['district'],x,y,b['width']*10,b['depth']*10,b['base_raise_m'],b['rotation'])
 h=next(p for p in L['landmarks'] if p['id']=='core');x,y,z=basin_layout.world(L,h['x'],h['y'])
 terrace('core',x,y,1580,730,h['base_raise_m'],0,sizes=(1.03,1.015,1))
 lighting=apply_hero_lighting()
 assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
 result={'ok':True,'revision':L['revision'],'complexes':len(L['rear_skyline_pass']['complex_ids']),'foundation_instances':sum(c.get_instance_count() for c in batches.values()),'batches':len(batches),'hero_lighting':lighting}
 (P/'Validation/rear_skyline_editor.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
 try:apply()
 except Exception:
  (P/'Validation/rear_skyline_editor.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
