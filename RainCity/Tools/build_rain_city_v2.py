"""Build/rebuild the independent Rain City V2 map from original assets.
Run in Unreal Editor with Play stopped. V1 and its assets are not modified.
"""
import unreal as u, math, random, json, traceback, sys
from pathlib import Path
HERE=Path(__file__).parent
if str(HERE) not in sys.path:sys.path.insert(0,str(HERE))
ROOT='/Game/Retreat/V2'
LEVEL='/Game/Retreat/Maps/L_RainCity_V2'
SOURCE='/Game/Retreat/Maps/L_RainCity'
# Centimetres throughout. Never change WorldToMeters to create perceived height.
CITY_SCALE=20.0
CITY_OFFSET=(50000.0,0.0,-64000.0)
assets=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);data=u.SubobjectDataBlueprintFunctionLibrary
lib=u.MaterialEditingLibrary
rng=random.Random(208)
report={'level':LEVEL,'seed':208,'material_errors':{}}

def build():
    import importlib
    import basin_layout
    importlib.reload(basin_layout)
    basin_layout.save(basin_layout.load())
    import export_basin_map
    export_basin_map.export()
    if not assets.does_asset_exist(LEVEL):
        assert assets.duplicate_asset(SOURCE,LEVEL)
        assert assets.save_asset(LEVEL)
    assert levels.load_level(LEVEL)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().split('.')[0]==LEVEL
    for folder in ['Meshes','Materials','Textures']:assets.make_directory(ROOT+'/'+folder)
    for source in (HERE/'v2_sources').glob('*'):
        if source.suffix not in ['.fbx','.png']:continue
        folder='Meshes' if source.suffix=='.fbx' else 'Textures'
        if folder=='Meshes' and not source.stem.startswith('SM_Basin') and assets.does_asset_exist(ROOT+'/'+folder+'/'+source.stem):continue
        task=u.AssetImportTask();task.filename=str(source);task.destination_path=ROOT+'/'+folder
        task.automated=True;task.save=True;task.replace_existing=(folder=='Textures' or source.stem.startswith('SM_Basin'))
        if folder=='Meshes':
            opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False
            opt.import_as_skeletal=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
            opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False
            opt.static_mesh_import_data.generate_lightmap_u_vs=False
            opt.static_mesh_import_data.vertex_color_import_option=u.VertexColorImportOption.REPLACE
            task.options=opt
        tools.import_asset_tasks([task])
        assert assets.does_asset_exist(ROOT+'/'+folder+'/'+source.stem),str(source)
    for path in assets.list_assets(ROOT+'/Textures'):
        tex=u.load_asset(path)
        if '_Normal' in path:
            tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property('srgb',False);tex.set_editor_property('flip_green_channel',True)
        if '_ORM' in path:
            tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
            tex.set_editor_property('srgb',False)
        assets.save_loaded_asset(tex)

    def node(mat,cls):return lib.create_material_expression(mat,cls)
    def constant(mat,value):
        n=node(mat,u.MaterialExpressionConstant);n.r=value;return n
    def vector(mat,value):
        n=node(mat,u.MaterialExpressionConstant3Vector);n.constant=u.LinearColor(*value,1);return n
    def custom(mat,code,inputs):
        n=node(mat,u.MaterialExpressionCustom);n.set_editor_property('code',code)
        n.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
        entries=[]
        for name in inputs:
            entry=u.CustomInput();entry.set_editor_property('input_name',name);entries.append(entry)
        n.set_editor_property('inputs',entries)
        for name,source in inputs.items():assert lib.connect_material_expressions(source,'',n,name),name
        return n
    def material(name,color,rough=.6,emission=None,texture=None,tiling=1,metal=0,code=None,unlit=False):
        path=ROOT+'/Materials/'+name
        if assets.does_asset_exist(path) and name not in ['M_DistantCityFacade','M_DistantBlueFacade'] and not name.startswith(('M_Panorama','M_Basin')):
            report.setdefault('materials_reused',[]).append(name)
            return u.load_asset(path)
        mat=u.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
        lib.delete_all_material_expressions(mat)
        mat.set_editor_property('two_sided',True)
        mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT if unlit else u.MaterialShadingModel.MSM_DEFAULT_LIT)
        tint=vector(mat,color)
        if texture:
            uv=node(mat,u.MaterialExpressionTextureCoordinate);uv.set_editor_property('u_tiling',tiling);uv.set_editor_property('v_tiling',tiling)
            samples={}
            for suffix in ['BaseColor','Normal','ORM']:
                sample=node(mat,u.MaterialExpressionTextureSample)
                sample.set_editor_property('texture',u.load_asset(ROOT+'/Textures/'+texture+'_'+suffix))
                sample.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_NORMAL if suffix=='Normal' else u.MaterialSamplerType.SAMPLERTYPE_MASKS if suffix=='ORM' else u.MaterialSamplerType.SAMPLERTYPE_COLOR)
                lib.connect_material_expressions(uv,'',sample,'UVs');samples[suffix]=sample
            mul=node(mat,u.MaterialExpressionMultiply)
            lib.connect_material_expressions(samples['BaseColor'],'RGB',mul,'A');lib.connect_material_expressions(tint,'',mul,'B')
            lib.connect_material_property(mul,'',u.MaterialProperty.MP_BASE_COLOR)
            lib.connect_material_property(samples['Normal'],'RGB',u.MaterialProperty.MP_NORMAL)
            lib.connect_material_property(samples['ORM'],'G',u.MaterialProperty.MP_ROUGHNESS)
        else:
            lib.connect_material_property(tint,'',u.MaterialProperty.MP_BASE_COLOR)
            lib.connect_material_property(constant(mat,rough),'',u.MaterialProperty.MP_ROUGHNESS)
        lib.connect_material_property(constant(mat,metal),'',u.MaterialProperty.MP_METALLIC)
        if code:
            e=custom(mat,code,{'P':node(mat,u.MaterialExpressionWorldPosition),'N':node(mat,u.MaterialExpressionVertexNormalWS),'R':node(mat,u.MaterialExpressionPerInstanceRandom)})
            lib.connect_material_property(e,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
        elif emission:
            lib.connect_material_property(vector(mat,emission),'',u.MaterialProperty.MP_EMISSIVE_COLOR)
        errors=list(lib.recompile_material(mat));report['material_errors'][name]=errors
        assert not errors,str(errors)
        assets.save_loaded_asset(mat);return mat

    facade='''
float s=abs(N.x)>abs(N.y)?P.y:P.x;
float2 cell=float2(s/360,(P.z+100000)/400);
// Integrate the periodic window pattern over the pixel footprint instead of losing
// all window coverage when a facade recedes below one pixel per window.
float2 footprint=max(fwidth(cell),float2(0.025,0.025));
float2 lo=cell-footprint*.5; float2 hi=cell+footprint*.5;
float2 span=float2(.47,.48); float2 start=float2(.20,.25);
float2 a=floor(lo)*span+clamp(frac(lo)-start,0,span);
float2 b=floor(hi)*span+clamp(frac(hi)-start,0,span);
float2 coverage=saturate((b-a)/footprint);
float mask=coverage.x*coverage.y;
float2 zone=floor(cell/3);
float h=frac(sin(dot(zone,float2(12.9898,78.233))+R*319)*43758.5453);
float lit=(.2+.8*step(0.65,h))*mask*(1-step(0.5,abs(N.z)));
float3 warm=float3(0.85,0.43,0.16); float3 cool=float3(0.14,0.42,0.52);
float depth=saturate((length(P.xy)-60000)/1000000);
float3 haze=lerp(float3(0.06,0.13,0.18),float3(0.20,0.34,0.44),pow(depth,0.45));
return haze+lerp(warm,cool,step(0.65,h))*lit*(1.0+1.4*h)*(1-0.65*depth);
'''
    m={
      'red':material('M_GarnetUpholstery',(.92,.07,.105),texture='T_Weave',tiling=3),
      'rust':material('M_RustCushions',(.95,.31,.12),texture='T_Weave',tiling=2),
      'teal':material('M_TealCushions',(.055,.32,.32),texture='T_Weave',tiling=2),
      'ivory':material('M_LinenThrow',(.95,.83,.60),texture='T_Weave',tiling=4),
      'rug':material('M_WovenTealRug',(.10,.22,.23),texture='T_Weave',tiling=8),
      'wood':material('M_WalnutJoinery',(1.5,1.4,1.2),texture='T_Walnut',tiling=2),
      'stone':material('M_CharcoalStone',(.75,.82,.87),texture='T_Stone',tiling=3),
      'plaster':material('M_WarmPlaster',(.23,.18,.13),.9),
      'metal':material('M_BurnishedBronze',(.11,.07,.038),.32,metal=.6),
      'dark':material('M_BlackenedSteel',(.022,.032,.039),.38,metal=.45),
      'leaf':material('M_LivingLeaves',(.04,.19,.08),.58),
      'soil':material('M_PottingSoil',(.012,.009,.007),1),
      'ceramic':material('M_GlazedCeramic',(.33,.42,.38),.2),
      'amber':material('M_LanternAmber',(1,.4,.07),.4,emission=(3.8,1.25,.24)),
      'warm':material('M_WarmCityLight',(1,.4,.08),.4,emission=(1.8,.64,.16)),
      'cyan':material('M_CyanCityLight',(.05,.5,.7),.4,emission=(.12,1.15,1.6)),
      'pink':material('M_CoralCityLight',(.6,.07,.1),.4,emission=(1.15,.08,.18)),
      'city':material('M_DistantCityFacade',(.045,.075,.095),.65,code=facade),
      'city2':material('M_DistantBlueFacade',(.035,.058,.08),.4,code=facade.replace('0.65,h','0.72,h')),
      'roof':material('M_Rooftops',(.05,.075,.085),.8,emission=(.025,.045,.055)),
      'water':u.load_asset('/Game/Retreat/Atmosphere/Materials/M_MovingCanal')}

    # Keep the proven pawn, weather and lighting actors from V1; replace only environment geometry.
    for actor in list(actors.get_all_level_actors()):
        folder=str(actor.get_folder_path())
        if folder.startswith(('City','V2')) or folder in ['Furniture','Details','Plants','Lights','Balcony']:
            actors.destroy_actor(actor)
    meshes={name:u.load_asset('/Engine/BasicShapes/'+name) for name in ['Cube','Sphere','Cylinder']}
    for name in ['TailoredCushion','PlumpPillow','DrapedThrow','LoungePlant','CeramicCup','RoundedJoinery']:
        meshes[name]=u.load_asset(ROOT+'/Meshes/SM_'+name)
    batches={};counts={}
    def spawn(cls,label,pos=(0,0,0),folder='V2'):
        actor=actors.spawn_actor_from_class(cls,u.Vector(*pos));actor.set_actor_label(label);actor.set_folder_path(folder)
        actor.tags=['RainCityV2'];return actor
    def shape(label,pos,size,mat='dark',mesh='Cube',rot=(0,0,0),group='V2/Lounge',collision=False):
        if group.startswith('V2/City'):
            pos=tuple(v*CITY_SCALE+offset for v,offset in zip(pos,CITY_OFFSET))
            size=tuple(v*CITY_SCALE for v in size)
        key=(group,mat,mesh,collision)
        if key not in batches:
            actor=spawn(u.Actor,group.split('/')[-1]+' · '+mat+' · '+mesh,folder=group)
            parent=sub.k2_gather_subobject_data_for_instance(actor)[0]
            handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.InstancedStaticMeshComponent))
            assert data.is_handle_valid(handle),str(reason)
            comp=data.get_associated_object(data.get_data(handle))
            if actor.get_editor_property('root_component'):actor.get_editor_property('root_component').set_mobility(u.ComponentMobility.STATIC)
            comp.set_static_mesh(meshes[mesh]);comp.set_mobility(u.ComponentMobility.STATIC)
            comp.set_collision_profile_name('BlockAll' if collision else 'NoCollision')
            comp.set_cast_shadow(not group.startswith('V2/City'))
            for i in range(max(1,len(meshes[mesh].static_materials))):comp.set_material(i,m[mat])
            if mesh=='LoungePlant':
                for i,slot in enumerate(meshes[mesh].static_materials):
                    if 'Stem' in str(slot.material_slot_name):comp.set_material(i,m['wood'])
            batches[key]=comp
        batches[key].add_instance(u.Transform(location=u.Vector(*pos),rotation=u.Rotator(pitch=rot[1],yaw=rot[2],roll=rot[0]),scale=u.Vector(*(v/100 for v in size))),world_space=True)
        counts[group]=counts.get(group,0)+1

    # Compact 5.45 x 4.9m nook. A lower roof apron occludes the sheer drop.
    shape('Terrace slab',(-37.5,0,-20),(545,490,40),'stone',collision=True)
    for y in range(-224,225,28):shape('Long deck boards',(-37.5,y,2),(535,26,4),'wood',mesh='RoundedJoinery')
    shape('Sheltered back wall',(-310,0,160),(24,490,320),'plaster')
    shape('Canopy',(-85,0,325),(510,550,22),'dark')
    for y in range(-240,241,60):shape('Ceiling beam',(-85,y,308),(510,7,14),'wood',mesh='RoundedJoinery')
    for y in [-240,240]:
        for x in [-295,165]:shape('Bronze column',(x,y,154),(8,8,308),'metal')
        shape('Side parapet',(-35,y,22),(540,12,44),'stone')
        shape('Side rail',(-35,y,96),(540,5,5),'metal')
    for y in [-235,-140,0,140,235]:shape('Front baluster',(230,y,47),(3,3,94),'metal')
    shape('Front handrail',(230,0,96),(5,485,5),'metal')
    shape('Low rail',(230,0,23),(3,485,3),'dark')
    for y in [-215,215]:shape('Recessed cove',(-85,y,310),(480,2,2),'warm',group='V2/Lighting')
    shape('Rug border',(-70,0,5),(345,345,1.5),'ivory',mesh='RoundedJoinery')
    shape('Handwoven rug',(-70,0,6),(335,335,1.5),'rug',mesh='RoundedJoinery')
    shape('Lower roof apron',(0,0,-125),(900,1400,50),'stone',group='V2/Platform',collision=True)
    shape('Apron front fascia',(455,0,-180),(20,1420,160),'dark',group='V2/Platform')
    for y in [-700,700]:shape('Apron side fascia',(0,y,-180),(900,20,160),'dark',group='V2/Platform')
    for y in [-650,-500,-350,350,500,650]:
        shape('Apron drainage seam',(260,y,-99),(360,4,1),'dark',group='V2/Platform')
    # Side walls preserve the map's outer landmark sightlines when turning the head.
    import basin_layout
    layout=basin_layout.load()
    wall_end=-205+240/math.tan(math.radians(layout['world']['opening_degrees']/2))
    wall_length=wall_end+310;wall_center=(wall_end-310)/2
    m['sidewall']=material('M_BasinShelterWall',(.045,.055,.048),rough=.9)
    for side in [-1,1]:
        shape('Sheltering side wall',(wall_center,side*250,160),(wall_length,20,320),'sidewall',group='V2/SideWalls',collision=True)
        shape('Walnut wall dado',(wall_center,side*238,48),(wall_length-10,5,96),'wood',group='V2/SideWalls')
        for i in range(4):
            x=-295+(wall_length-30)*i/3
            shape('Wall panel division',(x,side*237,210),(3,3,210),'metal',group='V2/SideWalls')
        shape('Wall picture rail',(wall_center,side*235,101),(wall_length-10,3,3),'metal',group='V2/SideWalls')
    # Main sofa surrounds the real seat position. Two side couches frame the view.
    shape('Main sofa hardwood base',(-235,0,16),(115,244,22),'wood',mesh='RoundedJoinery')
    shape('Main sofa upholstered base',(-230,0,32),(109,240,22),'red',mesh='RoundedJoinery')
    for y in [-76,0,76]:
        shape('Main seat',(-217,y,49),(96,74,24),'red',mesh='TailoredCushion')
        shape('Main back',(-278,y,83),(23,76,79),'red',mesh='TailoredCushion',rot=(0,8,0))
    for y in [-124,124]:shape('Main arm',(-233,y,64),(111,20,65),'red',mesh='TailoredCushion')
    for y,fabric_key in [(-80,'rust'),(80,'teal')]:shape('Main loose pillow',(-254,y,87),(26,48,48),fabric_key,mesh='PlumpPillow',rot=(5,10,-12))
    for side in [-1,1]:
        y=side*145
        shape('Side sofa frame',(-35,y,16),(230,100,22),'wood',mesh='RoundedJoinery')
        shape('Side sofa base',(-35,y,32),(224,98,23),'red',mesh='RoundedJoinery')
        for x in [-110,-35,40]:
            shape('Side seat',(x,y-side*5,49),(71,87,24),'red',mesh='TailoredCushion')
            shape('Side back',(x,y+side*39,83),(73,24,76),'red',mesh='TailoredCushion',rot=(side*8,0,0))
        for x in [-159,89]:shape('Side arm',(x,y,64),(20,101,65),'red',mesh='TailoredCushion')
        for x,fabric_key in [(-105,'teal'),(40,'rust')]:
            shape('Loose side pillow',(x,y+side*20,84),(48,24,48),fabric_key,mesh='PlumpPillow',rot=(side*14,0,side*12))
    shape('Draped linen blanket',(15,-142,65),(85,70,65),'ivory',mesh='DrapedThrow',rot=(0,0,18))
    # A smaller table leaves the skyline open from the seated viewpoint.
    shape('Coffee table',(-72,0,39),(70,115,7),'wood',mesh='RoundedJoinery')
    shape('Table lower shelf',(-72,0,18),(58,100,3),'wood',mesh='RoundedJoinery')
    for x in [-96,-48]:
        for y in [-43,43]:shape('Table leg',(x,y,21),(5,5,36),'metal',mesh='RoundedJoinery')
    shape('Tray',(-74,-25,44),(34,40,3),'dark',mesh='RoundedJoinery')
    shape('Handmade cup',(-82,-29,46),(100,100,100),'ceramic',mesh='CeramicCup',rot=(0,0,30))
    shape('Tea surface',(-82,-29,55.3),(8,8,.15),'soil',mesh='Cylinder')
    for z,fabric_key,angle in [(45,'teal',8),(49,'rust',-5)]:
        shape('Book cover',(-67,31,z),(28,32,3.5),fabric_key,mesh='RoundedJoinery',rot=(0,0,angle))
        shape('Book pages',(-67,31,z+.2),(27,30,2.8),'ivory',rot=(0,0,angle))
    def plant(x,y,scale):
        shape('Planter',(x,y,25),(42,42,50),'stone',mesh='Cylinder',group='V2/Plants')
        shape('Planter rim',(x,y,49),(45,45,5),'metal',mesh='Cylinder',group='V2/Plants')
        shape('Soil',(x,y,52),(38,38,2),'soil',mesh='Cylinder',group='V2/Plants')
        shape('Lush plant',(x,y,53),(scale,scale,scale),'leaf',mesh='LoungePlant',rot=(0,0,rng.uniform(0,360)),group='V2/Plants')
    for x,y,s in [(173,-205,80),(173,205,90),(-270,-200,65),(-270,200,70)]:plant(x,y,s)
    def point(label,pos,color,intensity,radius,shadow=False):
        actor=spawn(u.PointLight,label,pos,folder='V2/Lighting');c=actor.point_light_component
        c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS)
        c.set_light_color(u.LinearColor(*color,1));c.set_intensity(intensity);c.set_attenuation_radius(radius);c.set_cast_shadows(shadow)
    def lantern(x,y,z,scale=1):
        shape('Lantern foot',(x,y,z+2*scale),(24*scale,24*scale,4*scale),'metal',mesh='RoundedJoinery',group='V2/Lighting')
        shape('Lantern glowing paper',(x,y,z+18*scale),(16*scale,16*scale,27*scale),'amber',mesh='Cylinder',group='V2/Lighting')
        for angle in range(0,360,45):
            a=math.radians(angle)
            shape('Lantern rib',(x+10*scale*math.cos(a),y+10*scale*math.sin(a),z+18*scale),(1.4*scale,1.4*scale,32*scale),'metal',group='V2/Lighting')
        shape('Lantern cap',(x,y,z+35*scale),(24*scale,24*scale,4*scale),'metal',mesh='RoundedJoinery',group='V2/Lighting')
        point('Lantern pool',(x,y,z+20*scale),(1,.43,.16),95*scale,350)
    for y in [-192,192]:
        shape('Lantern side table',(-197,y,33),(42,42,6),'wood',mesh='RoundedJoinery')
        for xoff in [-14,14]:shape('Side table legs',(-197+xoff,y,16),(4,30,31),'metal')
        lantern(-197,y,37,.8)
    lantern(147,140,5,.8);lantern(-56,-3,43,.45)
    # One shadowed key gives the cloth and furniture contact depth; smaller lamps stay inexpensive.
    point('Warm lounge key',(-90,-100,235),(1,.65,.38),1000,480,True)

    # One shared layout drives the interactive map and the actual 3D city.
    import basin_city, importlib
    importlib.reload(basin_city)
    basin_city.build(shape,m,meshes,material,report)
    import core_district
    importlib.reload(core_district)
    core_district.apply(report)
    counts['V2/City/Districts/core']=report['core_architecture']['district_buildings']
    counts['V2/City/Landmarks/core']=1
    import north_district
    importlib.reload(north_district)
    north_district.apply(report)
    counts['V2/City/Districts/north']=report['north_architecture']['district_buildings']
    counts['V2/City/Landmarks/adspire']=1
    import west_district
    importlib.reload(west_district)
    west_district.apply(report)
    counts['V2/City/Districts/west']=report['west_architecture']['district_buildings']
    counts['V2/City/Landmarks/jelly']=1
    import crim_district
    importlib.reload(crim_district)
    crim_district.apply(report)
    counts['V2/City/Districts/crim']=report['crim_architecture']['district_buildings']
    import plaza_district
    importlib.reload(plaza_district)
    plaza_district.apply(report)
    counts['V2/City/Districts/plaza']=report['plaza_architecture']['district_buildings']
    counts['V2/City/Landmarks/obsidian']=1
    counts['V2/City/Landmarks/lesser']=1
    import circuit_district
    importlib.reload(circuit_district)
    circuit_district.apply(report)
    counts['V2/City/Districts/circuit']=report['circuit_architecture']['district_buildings']
    counts['V2/City/Landmarks/grid']=1
    import east_district
    importlib.reload(east_district)
    east_district.apply(report)
    counts['V2/City/Districts/east']=report['east_architecture']['district_buildings']
    import screen_district
    importlib.reload(screen_district)
    screen_district.apply(report)
    counts['V2/City/Districts/screen']=report['screen_architecture']['district_buildings']
    import sprawl_district
    importlib.reload(sprawl_district)
    sprawl_district.apply(report)
    counts['V2/City/Districts/sprawl']=report['sprawl_architecture']['district_buildings']
    counts['V2/City/Landmarks/window']=3
    counts['V2/City/Landmarks/screen']=1
    counts['V2/City/Landmarks/fountain']=1

    # Separate V2 sky material and tuned existing light actors.
    sky=material('M_PanoramaSky',(.03,.06,.1),unlit=True,code='float h=saturate(P.z/max(length(P),1)); return lerp(float3(0.48,0.80,1.05),float3(0.10,0.22,0.36),pow(h,0.45));')
    for actor in actors.get_all_level_actors():
        label=actor.get_actor_label()
        if label=='Dusk sky':
            actor.static_mesh_component.set_material(0,sky)
            actor.set_actor_scale3d(u.Vector(100000,100000,100000))
        elif label=='Distance haze':
            actor.set_actor_location(u.Vector(0,0,-50000),False,False)
            c=actor.component;c.set_editor_property('fog_density',.00015)
            c.set_editor_property('fog_height_falloff',.002)
            c.set_editor_property('fog_inscattering_luminance',u.LinearColor(.48,.80,1.05,1))
            c.set_editor_property('fog_max_opacity',.25);c.set_editor_property('start_distance',200000.0)
        elif label=='Sky fill':actor.light_component.set_intensity(.65)
        elif label=='Balcony bounce':
            actor.point_light_component.set_intensity(450)
            actor.point_light_component.set_light_color(u.LinearColor(.48,.65,1,1))
        elif label.startswith('Warm lamp'):actor.point_light_component.set_intensity(450)
        elif label.startswith('Rain '):
            actor.set_actor_location(u.Vector(-150,0,0),False,False)
        elif label=='Sound — rain on canopy':
            actor.set_actor_location(u.Vector(-85,0,308),False,False)
    # Keep effects in the same coordinate frame as the new city, using independent assets.
    import basin_effects
    importlib.reload(basin_effects)
    basin_effects.apply_city_effects(report)
    if layout.get('rear_skyline_pass'):
        import rear_skyline
        importlib.reload(rear_skyline)
        report['rear_skyline']=rear_skyline.apply()
    # The latest massing stage includes a black basin and sparse ground dressing.
    if layout.get('massing_pass'):
        import city_ground
        importlib.reload(city_ground)
        report['city_ground']=city_ground.apply()
    u.EditorLevelLibrary.editor_set_game_view(True)
    import position_terrace
    importlib.reload(position_terrace)
    report['terrace_position']=position_terrace.apply()
    if (HERE.parent/'AssetSources/Wood067_4K/Wood067_4K-PNG_Color.png').exists():
        import wood_texture
        importlib.reload(wood_texture)
        report['wood067']=wood_texture.apply()
    if (HERE.parent/'AssetSources/Fabric026_8K/Fabric026_8K-PNG_Color.png').exists():
        import fabric_texture
        importlib.reload(fabric_texture)
        report['fabric026']=fabric_texture.apply()
    if (HERE.parent/'AssetSources/Terrazzo003_4K/Terrazzo003_4K-PNG_Color.png').exists():
        import stone_texture
        importlib.reload(stone_texture)
        report['terrazzo003']=stone_texture.apply()
    if (HERE.parent/'AssetSources/Fabric048_4K/Fabric048_4K-PNG_Color.png').exists():
        import blanket_texture
        importlib.reload(blanket_texture)
        report['fabric048']=blanket_texture.apply()
    import atmosphere_polish
    importlib.reload(atmosphere_polish)
    report['atmosphere_polish']=atmosphere_polish.apply()
    if layout.get('nocturne'):
        import nocturne
        importlib.reload(nocturne)
        report['nocturne']=nocturne.apply(13,full=True)
    camera=report['terrace_position'].get('seated_camera_cm',[-205,0,135])
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(*camera),u.Rotator(pitch=-6,yaw=0,roll=0))
    actors.clear_actor_selection_set()
    assets.save_directory(ROOT,only_if_is_dirty=True,recursive=True)
    assert levels.save_current_level()
    report.update(ok=True,instances=counts,batches=sum(len(a.get_components_by_class(u.InstancedStaticMeshComponent)) for a in actors.get_all_level_actors()),actors=len(actors.get_all_level_actors()),
        scale={'terrace_metres':[5.45,4.9],'table_metres':[.70,1.15,.425],
        'city_ground_below_seat_metres':layout['world']['terrace_elevation_m']-layout['world']['ground_elevation_m'],'city_layout_multiplier':layout['world']['city_scale'],
        'tower_height_multiplier':1.0,
        'city_offset_cm':CITY_OFFSET,'window_module_metres':layout['world']['window_module_m'],
        'world_to_metres':world.get_world_settings().get_editor_property('world_to_meters')},
        notes=['V1 retained. V2 materials are independent.','Original procedural 1K PBR placeholders; ready for sourced texture replacements.',
        'Atmosphere actors and VR pawn retained from the working scene.','75 Hz headset frame timing is not yet measured.'])

try:build()
except Exception:
    report.update(ok=False,error=traceback.format_exc());u.log_error(report['error'])
finally:
    (Path(u.Paths.project_dir())/'Validation'/'rain_city_v2_build.json').write_text(json.dumps(report,indent=2))
    u.log('RAIN_CITY_V2_RESULT '+json.dumps(report))
