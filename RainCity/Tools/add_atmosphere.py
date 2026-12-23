"""Idempotent atmosphere pass for the current retreat level. Run in Unreal Editor.

All motion is in GPU materials; audio is native looping SoundWave playback.
No Python callback or editor dependency is needed during play.
"""
import unreal as u
import json, traceback
from pathlib import Path

ROOT='/Game/Retreat/Atmosphere'
HERE=Path(__file__).parent
SOURCE=HERE/'atmosphere_sources'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
lib=u.MaterialEditingLibrary
report={}
PROFILE=json.loads((HERE/'atmosphere_profile.json').read_text())

def run():
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    level_path=world.get_path_name().split('.')[0]
    assert level_path.startswith('/Game/Retreat/Maps/'), 'Open a retreat map first.'
    # Preserve a clean, reviewable baseline once; subsequent runs only replace tagged effects.
    backup=level_path+'_BeforeAtmosphere'
    if not assets.does_asset_exist(backup):
        assert levels.save_current_level()
        assert assets.duplicate_asset(level_path,backup)
        assets.save_asset(backup)
    for directory in ['Meshes','Materials','Audio']:
        assets.make_directory(ROOT+'/'+directory)
    for source in SOURCE.glob('*'):
        if source.suffix.lower() not in ['.fbx','.wav']: continue
        folder='Meshes' if source.suffix=='.fbx' else 'Audio'
        path=ROOT+'/'+folder+'/'+source.stem
        if assets.does_asset_exist(path) and folder=='Audio': continue
        task=u.AssetImportTask()
        task.filename=str(source);task.destination_path=ROOT+'/'+folder
        task.automated=True;task.save=True;task.replace_existing=(folder=='Meshes')
        if folder=='Meshes':
            opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False
            opt.import_textures=False;opt.import_as_skeletal=False
            opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
            opt.static_mesh_import_data.combine_meshes=True
            opt.static_mesh_import_data.generate_lightmap_u_vs=False
            opt.static_mesh_import_data.auto_generate_collision=False
            opt.static_mesh_import_data.vertex_color_import_option=u.VertexColorImportOption.REPLACE
            task.options=opt
        tools.import_asset_tasks([task])
        assert assets.does_asset_exist(path), 'Import failed: '+str(source)

    def material(name,emission,offset='',normal='',color=(.025,.04,.06),rough=.5,unlit=False):
        path=ROOT+'/Materials/'+name
        mat=u.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
        lib.delete_all_material_expressions(mat)
        mat.set_editor_property('two_sided',True)
        mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT if unlit else u.MaterialShadingModel.MSM_DEFAULT_LIT)
        time=lib.create_material_expression(mat,u.MaterialExpressionTime,-650,0)
        speed=lib.create_material_expression(mat,u.MaterialExpressionScalarParameter,-850,-100)
        speed.set_editor_property('parameter_name','MotionSpeed')
        speed.set_editor_property('default_value',float(PROFILE['rain_speed' if name=='M_RainStreaks' else 'water_motion_speed' if name=='M_MovingCanal' else 'traffic_speed']))
        scaled_time=lib.create_material_expression(mat,u.MaterialExpressionMultiply,-450,-100)
        lib.connect_material_expressions(time,'',scaled_time,'A')
        lib.connect_material_expressions(speed,'',scaled_time,'B')
        brightness=lib.create_material_expression(mat,u.MaterialExpressionScalarParameter,-850,-200)
        brightness.set_editor_property('parameter_name','Brightness')
        brightness.set_editor_property('default_value',float(PROFILE.get('rain_brightness' if name=='M_RainStreaks' else 'water_reflection_brightness' if name=='M_MovingCanal' else 'traffic_brightness',1)))
        vc=lib.create_material_expression(mat,u.MaterialExpressionVertexColor,-650,150)
        wp=lib.create_material_expression(mat,u.MaterialExpressionWorldPosition,-650,300)
        for code,prop in [(emission,u.MaterialProperty.MP_EMISSIVE_COLOR),(offset,u.MaterialProperty.MP_WORLD_POSITION_OFFSET),(normal,u.MaterialProperty.MP_NORMAL)]:
            if not code: continue
            custom=lib.create_material_expression(mat,u.MaterialExpressionCustom,-250,0)
            custom.set_editor_property('code',code)
            custom.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
            inputs=[]
            for input_name in ['T','C','P']:
                inp=u.CustomInput();inp.set_editor_property('input_name',input_name);inputs.append(inp)
            custom.set_editor_property('inputs',inputs)
            for source,output,target in [(scaled_time,'','T'),(vc,'','C'),(wp,'','P')]:
                assert lib.connect_material_expressions(source,output,custom,target), 'Connection failed: '+target
            if prop==u.MaterialProperty.MP_EMISSIVE_COLOR:
                scaled=lib.create_material_expression(mat,u.MaterialExpressionMultiply,0,-100)
                lib.connect_material_expressions(custom,'',scaled,'A')
                lib.connect_material_expressions(brightness,'',scaled,'B')
                assert lib.connect_material_property(scaled,'',prop)
            else:
                assert lib.connect_material_property(custom,'',prop)
        base=lib.create_material_expression(mat,u.MaterialExpressionConstant3Vector,-200,300)
        base.constant=u.LinearColor(*color,1)
        lib.connect_material_property(base,'',u.MaterialProperty.MP_BASE_COLOR)
        r=lib.create_material_expression(mat,u.MaterialExpressionConstant,-200,450);r.r=rough
        lib.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)
        if normal: mat.set_editor_property('tangent_space_normal',False)
        errors=list(lib.recompile_material(mat))
        assert not errors, name+': '+str(errors)
        assets.save_loaded_asset(mat)
        return mat

    rain=material('M_RainStreaks',
        'return float3(0.22,0.32,0.43)*(0.35+0.65*C.g);',
        'float a=frac(T*0.55+C.r); return float3(-25*a,0,420-1700*a);',unlit=True)
    traffic_move='float d=C.g<0.5 ? 1 : -1; return float3(0,d*(frac(T*0.065+C.r)*2300-1150),0);'
    traffic_materials=[
        material('M_TrafficBody','return float3(0.025,0.038,0.05);',traffic_move,color=(.035,.055,.07),rough=.4),
        material('M_TrafficWindows','return float3(0.12,0.19,0.23);',traffic_move,unlit=True),
        material('M_TrafficHeadlights','return float3(2.8,2.1,1.1);',traffic_move,unlit=True),
        material('M_TrafficTaillights','return float3(1.2,0.025,0.008);',traffic_move,unlit=True)]
    water=material('M_MovingCanal', '''
float w=sin(P.x*0.018+P.y*0.014-T*1.1)*12 + sin(P.x*0.043-T*0.7)*7;
float cyan=exp(-pow((P.y-180+w)/125,2));
float amber=exp(-pow((P.y+320+w)/95,2));
float ripple=pow(saturate(0.5+0.5*sin(P.x*0.075+P.y*0.012-T*1.3)),5);
float swell=0.5+0.5*sin(P.x*0.009-T*0.22);
return float3(0.012,0.028,0.043)+(float3(0.05,0.23,0.34)*cyan+float3(0.3,0.10,0.02)*amber)*ripple*(0.3+0.7*swell);
''',normal='return normalize(float3(0.10*sin(P.x*0.025+P.y*0.02-T*0.8),0.07*sin(P.y*0.04-P.x*0.018+T*0.6),1));',
        color=(.015,.033,.047),rough=.24)

    for actor in list(actors.get_all_level_actors()):
        if 'RetreatAtmosphere' in [str(tag) for tag in actor.tags]: actors.destroy_actor(actor)
    def spawn(cls,label,pos=(0,0,0)):
        actor=actors.spawn_actor_from_class(cls,u.Vector(*pos))
        actor.set_actor_label(label);actor.set_folder_path('Atmosphere')
        actor.tags=['RetreatAtmosphere'];return actor
    def mesh_actor(mesh_name,label,mats,positive,negative):
        mesh=u.load_asset(ROOT+'/Meshes/'+mesh_name)
        mesh.set_editor_property('positive_bounds_extension',u.Vector(*positive))
        mesh.set_editor_property('negative_bounds_extension',u.Vector(*negative))
        assets.save_loaded_asset(mesh)
        # FBX geometry is authored in centimetres; record bounds for import verification.
        report[mesh_name+'_bounds']=str(mesh.get_bounds())
        actor=spawn(u.StaticMeshActor,label)
        comp=actor.static_mesh_component;comp.set_mobility(u.ComponentMobility.MOVABLE)
        comp.set_static_mesh(mesh);comp.set_collision_profile_name('NoCollision');comp.set_cast_shadow(False)
        comp.set_editor_property('bounds_scale',1.0)
        for i,mat in enumerate(mats): comp.set_material(i,mat)
        return actor
    mesh_actor('SM_RainVolume','Rain — outside shelter',[rain],(0,0,450),(30,0,1300))
    mesh_actor('SM_BridgeTraffic','Traffic — three distant bridges',traffic_materials,(0,1200,0),(0,1200,0))
    canal_count=0
    for actor in actors.get_all_level_actors():
        for comp in actor.get_components_by_class(u.StaticMeshComponent):
            for index in range(comp.get_num_materials()):
                current=comp.get_material(index)
                if current and current.get_name() in ['M_Canal','M_MovingCanal']:
                    comp.set_material(index,water);canal_count+=1
    assert canal_count, 'No canal surface found.'

    audio=[]
    for name,label,pos,volume,spatial in [
        ('A_RainExterior','Sound — diffuse exterior rain',(500,0,180),PROFILE['rain_volume'],False),
        ('A_RoofPatters','Sound — rain on canopy',(0,0,315),PROFILE['roof_volume'],True),
        ('A_DistantCity','Sound — distant city',(3600,0,-600),PROFILE['city_volume'],True)]:
        sound=u.load_asset(ROOT+'/Audio/'+name)
        sound.set_editor_property('looping',True)
        assets.save_loaded_asset(sound)
        actor=spawn(u.AmbientSound,label,pos);comp=actor.audio_component
        comp.set_sound(sound);comp.set_volume_multiplier(volume)
        comp.set_editor_property('auto_activate',True)
        comp.set_editor_property('override_attenuation',True)
        attenuation=u.SoundAttenuationSettings()
        attenuation.set_editor_property('attenuate',spatial)
        attenuation.set_editor_property('spatialize',spatial)
        attenuation.set_editor_property('attenuation_shape_extents',u.Vector(500,0,0))
        attenuation.set_editor_property('falloff_distance',25000 if name=='A_DistantCity' else 1400)
        comp.set_editor_property('attenuation_overrides',attenuation)
        audio.append({'asset':sound.get_path_name(),'volume':volume,'spatial':spatial})
    assets.save_directory(ROOT,only_if_is_dirty=True,recursive=True)
    assert levels.save_current_level()
    report.update(ok=True,level=level_path,backup=backup,profile=PROFILE,rain_drops=1800,traffic_cars=18,
        canal_components=canal_count,audio=audio,effect_actors=5,
        limitations=['Stylized moving canal light streaks, not scene-traced reflections.',
        'Original synthesized audio; final sound design can replace the three loops.',
        'Headset performance is not yet measured.'])

try:
    run()
except Exception:
    report.update(ok=False,error=traceback.format_exc())
    u.log_error(report['error'])
finally:
    validation=Path(u.Paths.project_dir())/'Validation'
    validation.mkdir(exist_ok=True)
    (validation/'atmosphere_build.json').write_text(json.dumps(report,indent=2))
    u.log('RETREAT_ATMOSPHERE_RESULT '+json.dumps(report))
