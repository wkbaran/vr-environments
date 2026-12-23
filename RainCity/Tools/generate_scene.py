"""Build an original, asset-light seated VR balcony in Unreal Editor."""
import unreal as u
import json, math, random
from pathlib import Path

ROOT = '/Game/Retreat'
profile_path = Path(__file__).parent / 'scene_profile.json'
PROFILE = json.loads(profile_path.read_text()) if profile_path.exists() else {'map_name':'L_RainCity','seed':73}
LEVEL = ROOT + '/Maps/' + PROFILE['map_name']
if u.EditorAssetLibrary.does_asset_exist(LEVEL):
    raise RuntimeError('Map already exists. Choose a new map_name in scene_profile.json to preserve existing work.')
tools = u.AssetToolsHelpers.get_asset_tools()
assets = u.EditorAssetLibrary
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
data = u.SubobjectDataBlueprintFunctionLibrary
rng = random.Random(PROFILE['seed'])

for folder in ['Maps', 'Materials', 'Meshes', 'Blueprints']:
    assets.make_directory(ROOT + '/' + folder)

# Import the two small, original Blender meshes.
for source in (Path(__file__).parent / 'meshes').glob('*.fbx'):
    if assets.does_asset_exist(ROOT + '/Meshes/' + source.stem):
        continue
    task = u.AssetImportTask()
    task.filename = str(source)
    task.destination_path = ROOT + '/Meshes'
    task.automated = True
    task.save = True
    task.replace_existing = True
    options = u.FbxImportUI()
    options.import_mesh = True
    options.import_materials = False
    options.import_textures = False
    options.import_as_skeletal = False
    options.mesh_type_to_import = u.FBXImportType.FBXIT_STATIC_MESH
    options.static_mesh_import_data.combine_meshes = True
    task.options = options
    tools.import_asset_tasks([task])

def material(name, color, rough=0.6, glow=0.0, metal=0.0, emission=None):
    path = ROOT + '/Materials/' + name
    if assets.does_asset_exist(path):
        return u.load_asset(path)
    mat = tools.create_asset(name, ROOT + '/Materials', u.Material, u.MaterialFactoryNew())
    lib = u.MaterialEditingLibrary
    tint = lib.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -400, 0)
    tint.constant = u.LinearColor(*color, 1)
    lib.connect_material_property(tint, '', u.MaterialProperty.MP_BASE_COLOR)
    for prop, val, y in [(u.MaterialProperty.MP_ROUGHNESS, rough, 100), (u.MaterialProperty.MP_METALLIC, metal, 200)]:
        value = lib.create_material_expression(mat, u.MaterialExpressionConstant, -400, y)
        value.r = val
        lib.connect_material_property(value, '', prop)
    if glow or emission:
        em = lib.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -400, 300)
        em.constant = u.LinearColor(*(emission if emission else [c * glow for c in color]), 1)
        lib.connect_material_property(em, '', u.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(mat)
    assets.save_loaded_asset(mat)
    return mat

m = {
    'stone': material('M_WarmStone', (.19,.17,.15), .8),
    'dark': material('M_CharcoalMetal', (.032,.045,.052), .38, metal=.35),
    'wood': material('M_Walnut', (.17,.067,.025), .68),
    'red': material('M_OxbloodFabric', (.30,.016,.033), .92),
    'pillow': material('M_CopperFabric', (.48,.145,.044), .9),
    'rug': material('M_WovenRug', (.14,.085,.052), 1),
    'soil': material('M_Soil', (.018,.012,.008), 1),
    'leaves': material('M_Leaves', (.022,.11,.055), .8),
    'ceramic': material('M_Ceramic', (.41,.32,.23), .32),
    'amber': material('M_AmberLight', (1,.38,.075), .4, 4),
    'cyan': material('M_CyanLight', (.06,.56,1), .4, 2),
    'pink': material('M_RoseLight', (.85,.06,.22), .4, 2),
    'window': material('M_WindowLight', (.51,.68,.80), .6, .8),
    'city': material('M_CityStone', (.048,.068,.087), .7, emission=(.10,.17,.26)),
    'city2': material('M_CityBlue', (.03,.049,.072), .7, emission=(.065,.12,.21)),
    'water': material('M_Canal', (.018,.048,.06), .22, metal=.25),
}
meshes = {name: u.load_asset('/Engine/BasicShapes/' + name) for name in ['Cube','Sphere','Cylinder']}
meshes['Soft'] = u.load_asset(ROOT + '/Meshes/SM_SoftBlock') or meshes['Cube']
meshes['Cushion'] = u.load_asset(ROOT + '/Meshes/SM_Cushion') or meshes['Cube']
assert levels.new_level(LEVEL), 'Could not create level'
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()

def spawn(cls, name, pos=(0,0,0), rot=(0,0,0), folder='Retreat'):
    a = actors.spawn_actor_from_class(cls, u.Vector(*pos), u.Rotator(*rot))
    a.set_actor_label(name)
    a.set_folder_path(folder)
    return a

batches = {}
counts = {}
def shape(name, pos, size, mat='dark', mesh='Cube', rot=(0,0,0), group='Balcony', collision=True):
    if group.startswith('City') and 1500 < pos[0] < 3100:
        pos = (pos[0]*1.35,pos[1],-1200+(pos[2]+1200)*.48)
        size = (size[0],size[1],size[2]*.48)
    key = (group,mat,mesh,collision)
    if key not in batches:
        a = spawn(u.Actor, group + '_' + mat + '_' + mesh, folder=group)
        parent = sub.k2_gather_subobject_data_for_instance(a)[0]
        handle, reason = sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.InstancedStaticMeshComponent))
        if not data.is_handle_valid(handle):
            raise RuntimeError(str(reason))
        comp = data.get_associated_object(data.get_data(handle))
        comp.set_static_mesh(meshes[mesh])
        comp.set_material(0,m[mat])
        comp.set_mobility(u.ComponentMobility.STATIC)
        comp.set_collision_profile_name('BlockAll' if collision else 'NoCollision')
        if group.startswith('City') or group == 'Lights':
            comp.set_cast_shadow(False)
        batches[key] = comp
    transform = u.Transform(location=u.Vector(*pos),rotation=u.Rotator(*rot),scale=u.Vector(*(v/100.0 for v in size)))
    batches[key].add_instance(transform, world_space=True)
    counts[group] = counts.get(group,0) + 1

# A 7m-wide, covered lounge. Units are centimetres, forward is +X.
shape('Deck', (0,0,-18), (720,840,36), 'stone')
for y in range(-400,401,32):
    shape('Deck plank', (0,y,1), (700,30,3), 'wood')
shape('Back wall', (-350,0,145), (24,840,290), 'stone')
shape('Ceiling', (0,0,315), (760,900,24), 'dark')
for y in [-406,406]:
    for x in [-325,310]:
        shape('Column',(x,y,148),(16,16,296),'dark')
    shape('Side parapet',(0,y,37),(700,14,74),'stone')
    shape('Side handrail',(0,y,90),(700,8,8),'dark')
for y in range(-390,391,130):
    shape('Rail post',(340,y,46),(6,6,92),'dark')
shape('Front handrail',(340,0,92),(8,810,8),'dark')
for z in [25,54]:
    shape('Front rail',(340,0,z),(4,810,4),'dark')
for y in range(-375,376,75):
    shape('Ceiling slat',(0,y,298),(705,9,10),'wood')
for y in [-300,300]:
    shape('Warm cove strip',(0,y,291),(640,3,3),'amber',group='Lights',collision=False)
shape('Rug',(30,0,5),(320,430,2),'rug')

# Seating faces the view; player starts in the centre of this sofa.
shape('Sofa plinth',(-220,0,16),(110,296,26),'wood','Soft',group='Furniture')
shape('Sofa base',(-220,0,32),(105,292,24),'red','Soft',group='Furniture')
shape('Back',(-264,0,72),(26,292,85),'red','Cushion',group='Furniture')
for y in [-96,0,96]:
    shape('Seat',(-209,y,48),(90,94,24),'red','Cushion',group='Furniture')
    shape('Back cushion',(-246,y,83),(26,93,70),'red','Cushion',rot=(0,-8,0),group='Furniture')
for y in [-155,155]:
    shape('Sofa arm',(-220,y,57),(112,24,68),'red','Soft',group='Furniture')
for y in [-105,105]:
    shape('Pillow',(-232,y,82),(29,48,48),'pillow','Cushion',rot=(0,12,12),group='Furniture')
# Side chaise and low table preserve an unobstructed central view.
shape('Chaise base',(-10,-287,26),(230,95,35),'red','Soft',group='Furniture')
shape('Chaise cushion',(-10,-281,47),(220,90,24),'red','Cushion',group='Furniture')
shape('Chaise back',(-10,-330,75),(230,22,78),'red','Cushion',group='Furniture')
shape('Table top',(45,0,41),(150,185,10),'wood','Soft',group='Furniture')
for x in [-10,100]:
    for y in [-67,67]:
        shape('Table leg',(x,y,23),(7,7,36),'dark',group='Furniture')
shape('Tray',(45,-30,48),(42,50,4),'dark','Soft',group='Details')
shape('Cup',(38,-27,55),(11,11,12),'ceramic','Cylinder',group='Details')
shape('Book',(65,43,49),(29,40,5),'pillow','Soft',rot=(0,0,-12),group='Details')
shape('Book',(65,43,54),(26,36,4),'stone','Soft',rot=(0,0,-4),group='Details')

def plant(x,y,height):
    shape('Planter',(x,y,23),(42,42,46),'ceramic','Cylinder',group='Plants')
    shape('Soil',(x,y,46),(37,37,2),'soil','Cylinder',group='Plants')
    shape('Stem',(x,y,46+height/2),(5,5,height),'wood','Cylinder',group='Plants')
    for i in range(12):
        ang = i * 2.399
        z = 55 + height*(i/15)
        reach = 20 + 12*math.sin(i)
        shape('Leaf',(x+math.cos(ang)*reach,y+math.sin(ang)*reach,z),
            (14,52,5),'leaves','Sphere',rot=(25*math.cos(ang),0,math.degrees(ang)),group='Plants',collision=False)
for x,y,h in [(255,-345,115),(255,345,150),(-265,325,140)]:
    plant(x,y,h)
for y in [-245,245]:
    shape('Lamp base',(-230,y,6),(32,32,8),'dark','Cylinder',group='Furniture')
    shape('Lamp stem',(-230,y,93),(4,4,180),'dark','Cylinder',group='Furniture')
    shape('Lamp shade',(-230,y,183),(43,43,30),'amber','Cylinder',group='Lights')

# A true 3D city, with a canal and several depth bands. Window lights are
# instanced geometry: thousands of windows share a handful of draw batches.
shape('City base',(14000,0,-1300),(43000,54000,200),'city2',group='City',collision=False)
shape('Canal',(9000,0,-1185),(36000,1800,10),'water',group='City',collision=False)
for band, distance in enumerate([2400,6000,11500,19000]):
    for col in range(-5,6):
        x = distance + rng.uniform(-450,450)
        y = col*(1700+band*500) + rng.uniform(-350,350)
        if abs(y) < 1100:
            y += 1800 if y >= 0 else -1800
        w = rng.uniform(650,1100)*(1+band*.16)
        depth = rng.uniform(700,1200)
        height = rng.uniform(2100,5600)*(1+band*.22)
        base = -1200
        shape('Tower',(x,y,base+height/2),(depth,w,height),'city' if col%2 else 'city2',group='City',collision=False)
        shape('Roof cap',(x,y,base+height+25),(depth+40,w+40,50),'dark',group='City',collision=False)
        floors = int(height/260)
        columns = max(3,int(w/190))
        for floor in range(floors):
            for column in range(columns):
                if rng.random() < .48:
                    continue
                yy = y-w/2+(column+.5)*w/columns
                zz = base+160+floor*260
                light = rng.choice(['window','window','amber','cyan'])
                shape('Window',(x-depth/2-4,yy,zz),(5,65,95),light,group='CityWindows',collision=False)
        if col % 3 == 0:
            neon = 'cyan' if col%2 else 'pink'
            shape('Vertical sign',(x-depth/2-12,y-w*.30,base+height*.62),(12,65,height*.45),neon,group='CityNeon',collision=False)
        if col % 2 == 0:
            shape('Roof antenna',(x,y,base+height+200),(12,12,400),'dark',group='City',collision=False)
            shape('Beacon',(x,y,base+height+405),(32,32,25),'pink',group='CityNeon',collision=False)
for x in [3600,8200,14500]:
    shape('Bridge',(x,0,-690),(250,2500,100),'dark',group='City',collision=False)
    for y in range(-1000,1001,200):
        shape('Bridge light',(x-130,y,-620),(15,45,20),'amber',group='CityNeon',collision=False)

# Modest conventional lighting, no Lumen or ray tracing requirement.
sun = spawn(u.DirectionalLight,'Moon',rot=(0,-35,-40),folder='Lighting')
sun.light_component.set_mobility(u.ComponentMobility.MOVABLE)
sun.light_component.set_intensity(.8)
sun.light_component.set_light_color(u.LinearColor(.48,.64,1,1))
sky = spawn(u.SkyLight,'Sky fill',folder='Lighting')
sky.light_component.set_mobility(u.ComponentMobility.MOVABLE)
sky.light_component.set_intensity(.4)
sky.light_component.set_editor_property('lower_hemisphere_is_black',False)
sky.light_component.set_editor_property('lower_hemisphere_color',u.LinearColor(.06,.085,.13,1))
sky.light_component.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
cube = u.load_asset('/Engine/EngineResources/DefaultTextureCube')
if cube:
    sky.light_component.set_editor_property('cubemap',cube)
for y in [-245,245]:
    light = spawn(u.PointLight,'Warm lamp',(-205,y,170),folder='Lighting')
    c = light.point_light_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units',u.LightUnits.LUMENS)
    c.set_intensity(1200)
    c.set_light_color(u.LinearColor(1,.51,.23,1))
    c.set_attenuation_radius(680)
    c.set_cast_shadows(False)
fill = spawn(u.PointLight,'Balcony bounce',(120,0,240),folder='Lighting')
fill.point_light_component.set_mobility(u.ComponentMobility.MOVABLE)
fill.point_light_component.set_editor_property('intensity_units',u.LightUnits.LUMENS)
fill.point_light_component.set_intensity(800)
fill.point_light_component.set_light_color(u.LinearColor(.65,.76,1,1))
fill.point_light_component.set_attenuation_radius(1000)
fill.point_light_component.set_cast_shadows(False)
fog = spawn(u.ExponentialHeightFog,'Distance haze',(0,0,-800),folder='Lighting')
fog.component.set_editor_property('fog_density',.012)
fog.component.set_editor_property('fog_height_falloff',.12)
fog.component.set_editor_property('fog_inscattering_luminance',u.LinearColor(.15,.25,.40,1))
fog.component.set_editor_property('start_distance',1200.0)
fog.component.set_editor_property('enable_volumetric_fog',False)

post = spawn(u.PostProcessVolume,'Stable exposure',folder='Lighting')
post.unbound = True
settings = post.settings
for key,value in {'override_auto_exposure_method':True,'auto_exposure_method':u.AutoExposureMethod.AEM_MANUAL,
    'override_auto_exposure_bias':True,'auto_exposure_bias':-2.5,
    'override_auto_exposure_apply_physical_camera_exposure':True,'auto_exposure_apply_physical_camera_exposure':False,
    'override_bloom_intensity':True,'bloom_intensity':.20,
    'override_vignette_intensity':True,'vignette_intensity':0.0,
    'override_motion_blur_amount':True,'motion_blur_amount':0.0}.items():
    settings.set_editor_property(key,value)
post.settings = settings

sky_material = material('M_DuskSky',(.045,.085,.16),glow=1)
sky_material.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
sky_material.set_editor_property('two_sided',True)
u.MaterialEditingLibrary.recompile_material(sky_material)
dome = spawn(u.StaticMeshActor,'Dusk sky',folder='Lighting')
dome.static_mesh_component.set_static_mesh(meshes['Sphere'])
dome.static_mesh_component.set_material(0,sky_material)
dome.static_mesh_component.set_collision_profile_name('NoCollision')
dome.static_mesh_component.set_cast_shadow(False)
dome.set_actor_scale3d(u.Vector(2000,2000,2000))

# Use Epic's OpenXR pawn for the first hardware check.
start = spawn(u.PlayerStart,'Seated start',(-205,0,5),folder='VR')
gm = assets.load_blueprint_class('/Game/Retreat/Blueprints/BP_RetreatGameMode')
if not gm:
    raise RuntimeError('Run setup_pawn.py before generating a scene.')
world.get_world_settings().set_editor_property('default_game_mode',gm)
u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(-195,30,135),u.Rotator(pitch=-5,yaw=0,roll=0))
assets.save_directory(ROOT, only_if_is_dirty=True, recursive=True)
assert levels.save_current_level(), 'Level save failed'
report = {'level':LEVEL,'instances':counts,'batches':len(batches),'actors':len(actors.get_all_level_actors()),'seed':PROFILE['seed'],
    'notes':['Original geometry; no reference-video assets used.','VR comfort and 75 Hz performance require headset testing.']}
(Path(u.Paths.project_dir())/'Saved'/'build_report.json').write_text(json.dumps(report,indent=2))
u.log('RETREAT_BUILD_COMPLETE: ' + json.dumps(report))

# Every newly generated retreat can use the same independent atmosphere pass.
if PROFILE.get('atmosphere', True):
    atmosphere_script=Path(__file__).parent/'add_atmosphere.py'
    atmosphere_context={'__name__':'__main__','__file__':str(atmosphere_script)}
    exec(compile(atmosphere_script.read_text(encoding='utf-8'),str(atmosphere_script),'exec'),atmosphere_context)
    assert atmosphere_context['report'].get('ok'), atmosphere_context['report'].get('error')
