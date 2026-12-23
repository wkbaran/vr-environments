"""Independent weather materials and traffic for kilometre-scale V2 geometry."""
import unreal as u
from pathlib import Path
import json
ROOT='/Game/Retreat/V2/ScaleEffects'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
lib=u.MaterialEditingLibrary
PROFILE=json.loads((Path(__file__).parent/'atmosphere_profile.json').read_text())
def material(name, emission, offset='', normal='', color=(0.025, 0.04, 0.06), rough=0.5, unlit=False):
    path = ROOT + '/Materials/' + name
    mat = u.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name, ROOT + '/Materials', u.Material, u.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat)
    mat.set_editor_property('two_sided', True)
    mat.set_editor_property('shading_model', u.MaterialShadingModel.MSM_UNLIT if unlit else u.MaterialShadingModel.MSM_DEFAULT_LIT)
    time = lib.create_material_expression(mat, u.MaterialExpressionTime, -650, 0)
    speed = lib.create_material_expression(mat, u.MaterialExpressionScalarParameter, -850, -100)
    speed.set_editor_property('parameter_name', 'MotionSpeed')
    speed.set_editor_property('default_value', float(PROFILE['rain_speed' if 'Rain' in name else 'water_motion_speed' if 'Canal' in name else 'traffic_speed']))
    scaled_time = lib.create_material_expression(mat, u.MaterialExpressionMultiply, -450, -100)
    lib.connect_material_expressions(time, '', scaled_time, 'A')
    lib.connect_material_expressions(speed, '', scaled_time, 'B')
    brightness = lib.create_material_expression(mat, u.MaterialExpressionScalarParameter, -850, -200)
    brightness.set_editor_property('parameter_name', 'Brightness')
    brightness.set_editor_property('default_value', float(PROFILE.get('rain_brightness' if 'Rain' in name else 'water_reflection_brightness' if 'Canal' in name else 'traffic_brightness', 1)))
    vc = lib.create_material_expression(mat, u.MaterialExpressionVertexColor, -650, 150)
    wp = lib.create_material_expression(mat, u.MaterialExpressionWorldPosition, -650, 300)
    for (code, prop) in [(emission, u.MaterialProperty.MP_EMISSIVE_COLOR), (offset, u.MaterialProperty.MP_WORLD_POSITION_OFFSET), (normal, u.MaterialProperty.MP_NORMAL)]:
        if not code:
            continue
        custom = lib.create_material_expression(mat, u.MaterialExpressionCustom, -250, 0)
        custom.set_editor_property('code', code)
        custom.set_editor_property('output_type', u.CustomMaterialOutputType.CMOT_FLOAT3)
        inputs = []
        for input_name in ['T', 'C', 'P']:
            inp = u.CustomInput()
            inp.set_editor_property('input_name', input_name)
            inputs.append(inp)
        custom.set_editor_property('inputs', inputs)
        for (source, output, target) in [(scaled_time, '', 'T'), (vc, '', 'C'), (wp, '', 'P')]:
            assert lib.connect_material_expressions(source, output, custom, target), 'Connection failed: ' + target
        if prop == u.MaterialProperty.MP_EMISSIVE_COLOR:
            scaled = lib.create_material_expression(mat, u.MaterialExpressionMultiply, 0, -100)
            lib.connect_material_expressions(custom, '', scaled, 'A')
            lib.connect_material_expressions(brightness, '', scaled, 'B')
            assert lib.connect_material_property(scaled, '', prop)
        else:
            assert lib.connect_material_property(custom, '', prop)
    base = lib.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -200, 300)
    base.constant = u.LinearColor(*color, 1)
    lib.connect_material_property(base, '', u.MaterialProperty.MP_BASE_COLOR)
    r = lib.create_material_expression(mat, u.MaterialExpressionConstant, -200, 450)
    r.r = rough
    lib.connect_material_property(r, '', u.MaterialProperty.MP_ROUGHNESS)
    if normal:
        mat.set_editor_property('tangent_space_normal', False)
    errors = list(lib.recompile_material(mat))
    assert not errors, name + ': ' + str(errors)
    assets.save_loaded_asset(mat)
    return mat

def apply_city_effects(report):
    assets.make_directory(ROOT+'/Materials')
    move='float d=C.g<0.5 ? 1 : -1; return float3(0,d*(frac(T*0.025+C.r)*46000-23000),0);'
    mats=[material('M_DistantTrafficBody','return float3(.025,.038,.05);',move),
          material('M_DistantTrafficWindows','return float3(.12,.19,.23);',move,unlit=True),
          material('M_DistantTrafficHeadlights','return float3(8,6,3);',move,unlit=True),
          material('M_DistantTrafficTaillights','return float3(4,.06,.01);',move,unlit=True)]
    water=material('M_PanoramaCanal', """
float distance=length(P.xy);
float transmission=exp(-distance/520000)*.75;
P=(P-float3(50000,0,-64000))/20;
float w=sin(P.x*.018+P.y*.014-T*1.1)*12+sin(P.x*.043-T*.7)*7;
float cyan=exp(-pow((P.y-180+w)/125,2));
float amber=exp(-pow((P.y+320+w)/95,2));
float ripple=pow(saturate(.5+.5*sin(P.x*.075+P.y*.012-T*1.3)),5);
float3 local=float3(.012,.028,.043)+(float3(.05,.23,.34)*cyan+float3(.3,.10,.02)*amber)*ripple;
return lerp(float3(.48,.80,1.05),local,transmission);
""",unlit=True)
    rain=material('M_PanoramaRain','return float3(.18,.30,.40)*(.2+.5*C.g);',
        'float a=frac(T*.55+C.r); return float3(-25*a,0,420-1700*a);',unlit=True)
    rain.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
    assert not list(lib.recompile_material(rain))
    assets.save_loaded_asset(rain)
    mesh=u.load_asset('/Game/Retreat/V2/Meshes/SM_DistantTraffic')
    assert mesh
    mesh.set_editor_property('positive_bounds_extension',u.Vector(0,23500,0))
    mesh.set_editor_property('negative_bounds_extension',u.Vector(0,23500,0))
    assets.save_loaded_asset(mesh)
    matched=0
    for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        if actor.get_actor_label().startswith('Traffic '):
            comp=actor.static_mesh_component
            comp.set_static_mesh(mesh)
            actor.set_actor_location(u.Vector(0,0,0),False,False)
            actor.set_actor_scale3d(u.Vector(1,1,1))
            for i,mat in enumerate(mats):comp.set_material(i,mat)
            matched+=1
        if actor.get_actor_label().startswith('Rain '):actor.static_mesh_component.set_material(0,rain)
        if str(actor.get_folder_path())=='V2/City/Water':
            for comp in actor.get_components_by_class(u.InstancedStaticMeshComponent):comp.set_material(0,water)
    assert matched==1,matched
    report['distant_effects']={'traffic_cars':18,'car_length_metres':4.368,'crossing_span_metres':460,'speed_metres_per_second':11.5,'traffic_actors':matched,'independent_materials':6}
