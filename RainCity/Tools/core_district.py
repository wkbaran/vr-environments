"""Replace only Core District and Megatower with the authored Blender kit."""
import unreal as u,math,json,traceback,sys
from pathlib import Path
if str(Path(__file__).parent) not in sys.path:sys.path.insert(0,str(Path(__file__).parent))
import basin_layout
ROOT='/Game/Retreat/V2/CoreArchitecture';PROJECT=Path(__file__).resolve().parents[1]
assets=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary

def make_material(name,code):
    path=ROOT+'/Materials/M_Core_'+name
    mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_Core_'+name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    expr=lib.create_material_expression(mat,u.MaterialExpressionCustom);expr.set_editor_property('code',code);expr.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs=[]
    for name,cls in [('P',u.MaterialExpressionWorldPosition),('N',u.MaterialExpressionVertexNormalWS),('R',u.MaterialExpressionPerInstanceRandom),('UV',u.MaterialExpressionTextureCoordinate)]:
        inp=u.CustomInput();inp.set_editor_property('input_name',name);inputs.append(inp)
    expr.set_editor_property('inputs',inputs)
    for name,cls in [('P',u.MaterialExpressionWorldPosition),('N',u.MaterialExpressionVertexNormalWS),('R',u.MaterialExpressionPerInstanceRandom),('UV',u.MaterialExpressionTextureCoordinate)]:
        node=lib.create_material_expression(mat,cls);assert lib.connect_material_expressions(node,'',expr,name)
    assert lib.connect_material_property(expr,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    errors=list(lib.recompile_material(mat));assert not errors,(path,errors)
    assets.save_loaded_asset(mat);return mat

def apply(report=None):
    report=report if report is not None else {};L=basin_layout.load()
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2','Open L_RainCity_V2 before applying the Core kit'
    assert (PROJECT/'Tools/core_sources/mesh_manifest.json').exists(),'Generate the Blender Core kit first'
    assets.make_directory(ROOT+'/Meshes');assets.make_directory(ROOT+'/Materials')
    for source in (PROJECT/'Tools/core_sources').glob('*.fbx'):
        task=u.AssetImportTask();task.filename=str(source);task.destination_path=ROOT+'/Meshes'
        task.automated=True;task.save=True;task.replace_existing=True
        opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False
        opt.import_as_skeletal=False;opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
        opt.static_mesh_import_data.combine_meshes=True;opt.static_mesh_import_data.auto_generate_collision=False;opt.static_mesh_import_data.generate_lightmap_u_vs=False
        task.options=opt;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        assert assets.does_asset_exist(ROOT+'/Meshes/'+source.stem)
    haze='''float depth=length(P.xy);float valley=.18*exp(-pow((P.z+55000)/50000,2));
float upperTransmission=exp(-depth/900000)*(1-valley);
float groundTransmission=exp(-depth/520000)*(1-.32*exp(-pow((P.z+55000)/50000,2)));
float transmission=lerp(groundTransmission,upperTransmission,smoothstep(-100000,-62000,P.z));float3 air=float3(.48,.80,1.05);
float face=.55+.45*saturate(dot(normalize(N),normalize(float3(-.7,-.4,.6))));
'''
    glass='''
float s=abs(N.x)>abs(N.y)?P.y:P.x;
float2 cell=float2(s/420,(P.z+100000)/420);
float2 fp=max(fwidth(cell),.025);float2 lo=cell-fp*.5,hi=cell+fp*.5;
float2 span=float2(.68,.56),start=float2(.16,.20);
float2 a=floor(lo)*span+clamp(frac(lo)-start,0,span);
float2 b=floor(hi)*span+clamp(frac(hi)-start,0,span);
float pane=prod(saturate((b-a)/fp));
float2 suite=floor(cell/float2(5,4));
float hash=frac(sin(dot(suite,float2(12.9898,78.233))+R*319)*43758.5453);
float occupancy=smoothstep(.53,.70,hash);
float floorStrip=.75+.25*sin((P.z+100000)/420*.29);
float reflection=.025+.07*pow(saturate(N.z*.2+abs(N.y)*.65+.2),2);
float3 local=float3(.016,.040,.050)*face+float3(.03,.10,.14)*reflection;
local+=pane*(.025+occupancy*.8)*lerp(float3(1.5,1.05,.58),float3(.35,.90,1.0),step(.82,hash))*floorStrip;
local*=1-step(.6,abs(N.z));
return lerp(air,local,transmission);
'''.replace('prod(saturate((b-a)/fp))','(saturate((b-a)/fp).x*saturate((b-a)/fp).y)')
    mats={
      'Glass':make_material('Glass',haze+glass),
      'Structure':make_material('Structure',haze+'return lerp(air,float3(.045,.075,.087)*face,transmission);'),
      'Roof':make_material('Roof',haze+'return lerp(air,float3(.018,.027,.029)*face,transmission);'),
      'Accent':make_material('Accent',haze+'return lerp(air,float3(.15,2.5,3.0),transmission);'),
      'Sign':make_material('Sign',haze+'''
float2 p=float2(UV.x/.4+.5,1-(UV.y-.415)/.42);
float2 aa=max(fwidth(p),.002);float row=floor(p.y*9);float2 q=float2(p.x,frac(p.y*9));
float glyph=(1-smoothstep(.022,.022+aa.x,abs(q.x-(.30+.09*sin(row*2.5)))))*step(.20,q.y)*step(q.y,.78);
glyph+=step(.25,q.x)*step(q.x,.72)*(1-smoothstep(.026,.026+aa.y*9,abs(q.y-.28)));
glyph+=step(.4,q.x)*step(q.x,.76)*(1-smoothstep(.026,.026+aa.y*9,abs(q.y-.70)));
float border=1-smoothstep(.015,.015+aa.x,abs(abs(p.x-.5)-.46));
float3 local=float3(.19,.004,.014)+float3(1.6,.10,.13)*(glyph+border*.18);
return lerp(air,local,transmission);
''')}
    actor_sub=u.get_editor_subsystem(u.EditorActorSubsystem)
    groups=['V2/City/Districts/core','V2/City/Landmarks/core']
    # Capture the rest of the scene before touching our two target groups.
    def signature(a):
        p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d()
        return (p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z)
    untouched={a.get_path_name():signature(a) for a in actor_sub.get_all_level_actors() if str(a.get_folder_path()) not in groups}
    for a in list(actor_sub.get_all_level_actors()):
        if str(a.get_folder_path()) in groups:actor_sub.destroy_actor(a)
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);data=u.SubobjectDataBlueprintFunctionLibrary
    batches={};instances=[]
    def place(name,family,x,y,z,w,d,h,angle=0,group=groups[0]):
        key=(group,family)
        if key not in batches:
            actor=actor_sub.spawn_actor_from_class(u.Actor,u.Vector());actor.set_actor_label('Core architecture · '+family);actor.set_folder_path(group);actor.tags=['RainCityV2','CoreArchitecture']
            parent=sub.k2_gather_subobject_data_for_instance(actor)[0]
            handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.InstancedStaticMeshComponent));assert data.is_handle_valid(handle),str(reason)
            c=data.get_associated_object(data.get_data(handle))
            actor.get_editor_property('root_component').set_mobility(u.ComponentMobility.STATIC)
            mesh=u.load_asset(ROOT+'/Meshes/SM_Core_'+family);assert mesh
            c.set_static_mesh(mesh);c.set_mobility(u.ComponentMobility.STATIC);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
            for i,slot in enumerate(mesh.static_materials):
                slotname=str(slot.material_slot_name).removeprefix('Core_');assert slotname in mats,slotname;c.set_material(i,mats[slotname])
            batches[key]=c
        c=batches[key];index=c.add_instance(u.Transform(location=u.Vector(x*100,y*100,z*100),rotation=u.Rotator(pitch=0,yaw=angle,roll=0),scale=u.Vector(d,w,h)),world_space=True)
        instances.append(dict(id=name,family=family,index=index,group=group,position_m=[x,y,z],dimensions_m=[d,w,h]))
    factor=L['map']['metres_per_unit']*L['world']['city_scale'];base=L['world']['ground_elevation_m']
    core=[b for b in L['buildings'] if b['district']=='core'];families=['Stepped','Terraced','Slender','Crown']
    for i,b in enumerate(core):
        x,y,_=basin_layout.world(L,b['x'],b['y']);place(b['id'],L.get('rear_skyline_pass',{}).get('family_overrides',{}).get(b['id'],families[i%4]),x,y,base+b.get('base_raise_m',0),b['width']*factor,b['depth']*factor,b['height_m'],b['rotation'])
    hero=next(p for p in L['landmarks'] if p['id']=='core');x,y,_=basin_layout.world(L,hero['x'],hero['y'])
    place('core','Megatower',x,y,base+hero.get('base_raise_m',0),hero['width_m'],hero.get('depth_m',hero['width_m']),hero['height_m'],group=groups[1])
    after={a.get_path_name():signature(a) for a in actor_sub.get_all_level_actors() if str(a.get_folder_path()) not in groups}
    assert untouched==after,'A non-Core actor changed'
    result=dict(revision=L['revision'],district_buildings=len(core),families=families,instances=instances,batches=len(batches),unchanged_other_actors=len(untouched),material_errors=[],source='Tools/core_sources/Core_Architecture.blend',ok=True)
    report['core_architecture']=result
    import city_lighting,importlib
    importlib.reload(city_lighting)
    result['lighting']=city_lighting.apply(districts=['core'],save_level=False)
    assets.save_directory(ROOT,only_if_is_dirty=True,recursive=True)
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    (PROJECT/'Validation/core_architecture.json').write_text(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    try:apply()
    except Exception:
        (PROJECT/'Validation/core_architecture.json').write_text(json.dumps(dict(ok=False,error=traceback.format_exc()),indent=2));raise
