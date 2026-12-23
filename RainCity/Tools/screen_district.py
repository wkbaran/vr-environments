"""Replace only Screen District and screen with the authored Blender kit."""
import unreal as u,math,json,traceback,sys
from pathlib import Path
if str(Path(__file__).parent) not in sys.path:sys.path.insert(0,str(Path(__file__).parent))
import basin_layout
ROOT='/Game/Retreat/V2/ScreenArchitecture';PROJECT=Path(__file__).resolve().parents[1]
assets=u.EditorAssetLibrary;lib=u.MaterialEditingLibrary

def make_material(name,code):
    path=ROOT+'/Materials/M_Screen_'+name
    mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_Screen_'+name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    expr=lib.create_material_expression(mat,u.MaterialExpressionCustom);expr.set_editor_property('code',code);expr.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    inputs=[]
    for name,cls in [('P',u.MaterialExpressionWorldPosition),('N',u.MaterialExpressionVertexNormalWS),('R',u.MaterialExpressionPerInstanceRandom),('UV',u.MaterialExpressionTextureCoordinate),('T',u.MaterialExpressionTime)]:
        inp=u.CustomInput();inp.set_editor_property('input_name',name);inputs.append(inp)
    expr.set_editor_property('inputs',inputs)
    for name,cls in [('P',u.MaterialExpressionWorldPosition),('N',u.MaterialExpressionVertexNormalWS),('R',u.MaterialExpressionPerInstanceRandom),('UV',u.MaterialExpressionTextureCoordinate),('T',u.MaterialExpressionTime)]:
        node=lib.create_material_expression(mat,cls);assert lib.connect_material_expressions(node,'',expr,name)
    assert lib.connect_material_property(expr,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    errors=list(lib.recompile_material(mat));assert not errors,(path,errors)
    assets.save_loaded_asset(mat);return mat

def apply(report=None):
    report=report if report is not None else {};L=basin_layout.load()
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2','Open L_RainCity_V2 before applying the Screen kit'
    assert (PROJECT/'Tools/screen_sources/mesh_manifest.json').exists(),'Generate the Blender Screen kit first'
    assets.make_directory(ROOT+'/Meshes');assets.make_directory(ROOT+'/Materials')
    for source in (PROJECT/'Tools/screen_sources').glob('*.fbx'):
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
float2 suite=floor(cell/float2(3,3));
float hash=frac(sin(dot(suite,float2(12.9898,78.233))+R*319)*43758.5453);
float occupancy=smoothstep(.48,.74,hash);
float floorStrip=.75+.25*sin((P.z+100000)/420*.29);
float reflection=.025+.07*pow(saturate(N.z*.2+abs(N.y)*.65+.2),2);
float3 local=float3(.016,.040,.050)*face+float3(.03,.10,.14)*reflection;
local+=pane*(.025+occupancy*.8)*lerp(float3(1.8,1.05,.48),float3(.5,1.0,1.2),step(.86,hash))*floorStrip;
local*=1-step(.6,abs(N.z));
return lerp(air,local,transmission);
'''.replace('prod(saturate((b-a)/fp))','(saturate((b-a)/fp).x*saturate((b-a)/fp).y)')
    mats={
      'Glass':make_material('Glass',haze+glass),
      'Structure':make_material('Structure',haze+'return lerp(air,float3(.065,.085,.09)*face,transmission);'),
      'Roof':make_material('Roof',haze+'return lerp(air,float3(.025,.032,.04)*face,transmission);'),
      'Accent':make_material('Accent',haze+'return lerp(air,float3(2.4,.15,1.5),transmission);'),
      'Stone':make_material('Stone',haze+'return lerp(air,float3(.008,.017,.023)*face,transmission);'),
      'Sign':make_material('Sign',haze+'''
float2 p=(UV-.5)*2;float aa=max(length(fwidth(p)),.008);float r=length(p);
float v=1-smoothstep(.018,.018+aa,abs(r-.73));
for(int i=-2;i<=2;i++){float y=i*.23;float edge=sqrt(max(.73*.73-y*y,0));v+=(1-smoothstep(.012,.012+aa,abs(p.y-y)))*step(abs(p.x),edge);}
float meridian=abs(length(float2(p.x/.48,p.y))-.73);v+=(1-smoothstep(.014,.014+aa,meridian))*.7;
float a=T*.06;float node=1-smoothstep(.035,.035+aa,length(p-float2(cos(a),sin(a))*.73));
float3 local=float3(.01,.025,.05)+float3(.2,2.4,4.0)*(v+node);
return lerp(air,local,transmission);
''')}
    actor_sub=u.get_editor_subsystem(u.EditorActorSubsystem)
    groups=['V2/City/Districts/screen','V2/City/Landmarks/screen']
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
            actor=actor_sub.spawn_actor_from_class(u.Actor,u.Vector());actor.set_actor_label('Screen architecture · '+family);actor.set_folder_path(group);actor.tags=['RainCityV2','ScreenArchitecture']
            parent=sub.k2_gather_subobject_data_for_instance(actor)[0]
            handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.InstancedStaticMeshComponent));assert data.is_handle_valid(handle),str(reason)
            c=data.get_associated_object(data.get_data(handle))
            actor.get_editor_property('root_component').set_mobility(u.ComponentMobility.STATIC)
            mesh=u.load_asset(ROOT+'/Meshes/SM_Screen_'+family);assert mesh
            c.set_static_mesh(mesh);c.set_mobility(u.ComponentMobility.STATIC);c.set_collision_profile_name('NoCollision');c.set_cast_shadow(False)
            for i,slot in enumerate(mesh.static_materials):
                slotname=str(slot.material_slot_name).removeprefix('Screen_');assert slotname in mats,slotname;c.set_material(i,mats[slotname])
            batches[key]=c
        c=batches[key];index=c.add_instance(u.Transform(location=u.Vector(x*100,y*100,z*100),rotation=u.Rotator(pitch=0,yaw=angle,roll=0),scale=u.Vector(d,w,h)),world_space=True)
        instances.append(dict(id=name,family=family,index=index,group=group,position_m=[x,y,z],dimensions_m=[d,w,h]))
    factor=L['map']['metres_per_unit']*L['world']['city_scale'];base=L['world']['ground_elevation_m']
    screen=[b for b in L['buildings'] if b['district']=='screen'];families=['MediaSlab', 'RoofBillboard', 'StackedMedia', 'ArcadeBlock']
    for i,b in enumerate(screen):
        x,y,_=basin_layout.world(L,b['x'],b['y']);place(b['id'],L.get('rear_skyline_pass',{}).get('family_overrides',{}).get(b['id'],families[i%4]),x,y,base+b.get('base_raise_m',0),b['width']*factor,b['depth']*factor,b['height_m'],b['rotation'])
    hero=next(p for p in L['landmarks'] if p['id']=='screen')
    x,y,_=basin_layout.world(L,hero['x'],hero['y'])
    place('screen','ScreenTower',x,y,base,hero['width_m'],hero['width_m'],hero['height_m'],angle=hero.get('rotation_degrees',0),group=groups[1])
    after={a.get_path_name():signature(a) for a in actor_sub.get_all_level_actors() if str(a.get_folder_path()) not in groups}
    assert untouched==after,'A non-Screen actor changed'
    result=dict(revision=L['revision'],district_buildings=len(screen),families=families,instances=instances,batches=len(batches),unchanged_other_actors=len(untouched),material_errors=[],source='Tools/screen_sources/Screen_Architecture.blend',ok=True)
    report['screen_architecture']=result
    import city_lighting,importlib
    importlib.reload(city_lighting)
    result['lighting']=city_lighting.apply(districts=['screen'],save_level=False)
    assets.save_directory(ROOT,only_if_is_dirty=True,recursive=True)
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    (PROJECT/'Validation/screen_architecture.json').write_text(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    try:apply()
    except Exception:
        (PROJECT/'Validation/screen_architecture.json').write_text(json.dumps(dict(ok=False,error=traceback.format_exc()),indent=2));raise
