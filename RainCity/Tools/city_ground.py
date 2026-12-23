"""Black basin surface, subdued route strips and scattered urban ground dressing.
City-only material overrides, opaque canopies and additive light patches; no dynamic lights or fog changes.
"""
import unreal as u,json,random,math,sys,traceback
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
import basin_layout,city_massing
ROOT='/Game/Retreat/V2/GroundV1';GROUP='V2/City/GroundDressing'
lib=u.MaterialEditingLibrary;assets=u.EditorAssetLibrary
GROUND_DEPTH='float haze=pow(saturate(length(P.xy)/1800000),1.6);float3 ground=lerp(float3(.0002,.0002,.0002),float3(.48,.80,1.05),haze);'

def material(name,code,additive=False):
    path=ROOT+'/'+name
    mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE if additive else u.BlendMode.BLEND_OPAQUE)
    mat.set_editor_property('two_sided',additive)
    if additive:mat.set_editor_property('use_translucency_vertex_fog',False)
    expr=lib.create_material_expression(mat,u.MaterialExpressionCustom);expr.set_editor_property('code',code);expr.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    fields=[('P',u.MaterialExpressionWorldPosition),('N',u.MaterialExpressionVertexNormalWS),('R',u.MaterialExpressionPerInstanceRandom),('UV',u.MaterialExpressionTextureCoordinate)]
    inputs=[]
    for name_,cls in fields:
        inp=u.CustomInput();inp.set_editor_property('input_name',name_);inputs.append(inp)
    expr.set_editor_property('inputs',inputs)
    for name_,cls in fields:
        node=lib.create_material_expression(mat,cls);assert lib.connect_material_expressions(node,'',expr,name_)
    assert lib.connect_material_property(expr,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert not list(lib.recompile_material(mat)),path
    assets.save_loaded_asset(mat);return mat

def generate(L):
    rng=random.Random(20261026);occupied=list(L['buildings']);patches=[]
    for attempt in range(8000):
        x=rng.uniform(25,1170);y=rng.uniform(100,685)
        if not any(basin_layout.pip(x,y,d['poly']) for d in L['districts']):continue
        kind='vegetation' if rng.random()<.58 else 'light'
        size=rng.uniform(3.5,7.5)
        b=dict(x=x,y=y,width=size,depth=size*rng.uniform(.65,1.3),rotation=rng.uniform(-180,180))
        if any(city_massing.overlaps(b,o) for o in occupied) or not city_massing.clearance(b,L,margin=2):continue
        b.update(kind=kind,seed=rng.random());patches.append(b);occupied.append(b)
        if len(patches)==220:break
    assert len(patches)>120,len(patches)
    return patches

def apply():
    global ROOT,GROUND_DEPTH
    import basin_mood,importlib
    importlib.reload(basin_mood)
    if basin_mood.profile().get('enabled'):
        ROOT='/Game/Retreat/V2/DepthGroundV1';GROUND_DEPTH=basin_mood.ground_haze()
    if basin_mood.polish().get('enabled'):ROOT='/Game/Retreat/V2/AtmosphereV1/Ground'
    L=basin_layout.load();assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
    assets.make_directory(ROOT)
    black=material('M_Ground_Black',GROUND_DEPTH+'return ground;')
    route=material('M_Ground_DarkRoute',GROUND_DEPTH+'return ground+float3(.001,.0015,.0018);')
    canopy=material('M_Ground_Canopy',GROUND_DEPTH+'''float face=.15+.85*saturate(dot(normalize(N),normalize(float3(-.4,-.5,1))));
float variation=.6+R*.7;return ground*(.45+.25*face)+float3(.008,.014,.009)*face*variation;''')
    pool=material('M_Ground_LightPool','''float2 q=(UV-.5)*2;
float radius=length(q*float2(1,.8));float glow=pow(saturate(1-radius),2);
float broken=.75+.25*sin(q.x*8+R*21)*sin(q.y*11-R*7);
float3 color=lerp(float3(1.2,.43,.12),float3(.22,.55,.68),step(.86,R));
float fade=exp(-length(P.xy)/900000);
return color*glow*broken*fade*(.5+R)*3;''',additive=True)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem);ground_count=0;route_count=0
    for actor in list(actors.get_all_level_actors()):
        folder=str(actor.get_folder_path())
        if folder==GROUP:actors.destroy_actor(actor);continue
        for c in actor.get_components_by_class(u.StaticMeshComponent):
            if folder=='V2/City/Ground':
                c.set_material(0,black);ground_count+=1
            elif folder.startswith('V2/City/Routes/'):
                if 'pan_cyan' in actor.get_actor_label() or 'pan_amber' in actor.get_actor_label():c.set_visibility(False)
                for i in range(c.get_num_materials()):
                    old=c.get_material(i)
                    if old and old.get_name() in ['M_BasinRoofs','M_BasinCyan','M_BasinAmber','M_Ground_Black','M_Ground_DarkRoute']:
                        c.set_material(i,route if old.get_name() in ['M_BasinCyan','M_BasinAmber','M_Ground_DarkRoute'] else black);route_count+=1
    assert ground_count>0 and route_count>0
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);data=u.SubobjectDataBlueprintFunctionLibrary;batches={}
    def place(kind,mesh,mat,xyz,dims,yaw):
        if kind not in batches:
            actor=actors.spawn_actor_from_class(u.Actor,u.Vector());actor.set_actor_label('Ground dressing · '+kind);actor.set_folder_path(GROUP);actor.tags=['RainCityV2','GroundDressing']
            parent=sub.k2_gather_subobject_data_for_instance(actor)[0]
            handle,reason=sub.add_new_subobject(u.AddNewSubobjectParams(parent_handle=parent,new_class=u.InstancedStaticMeshComponent));assert data.is_handle_valid(handle),str(reason)
            c=data.get_associated_object(data.get_data(handle));actor.get_editor_property('root_component').set_mobility(u.ComponentMobility.STATIC)
            asset=u.load_asset('/Engine/BasicShapes/'+mesh);assert asset
            c.set_static_mesh(asset);c.set_material(0,mat);c.set_mobility(u.ComponentMobility.STATIC);c.set_cast_shadow(False);c.set_collision_profile_name('NoCollision');batches[kind]=c
        batches[kind].add_instance(u.Transform(location=u.Vector(*(v*100 for v in xyz)),rotation=u.Rotator(pitch=0,yaw=yaw,roll=0),scale=u.Vector(*dims)),world_space=True)
    patches=generate(L);factor=L['map']['metres_per_unit']*L['world']['city_scale'];base=L['world']['ground_elevation_m'];rng=random.Random(261026)
    for p in patches:
        x,y,z=basin_layout.world(L,p['x'],p['y']);w=p['width']*factor;d=p['depth']*factor
        if p['kind']=='light':place('Light pools','Plane',pool,(x,y,base+.2),(d,w,1),p['rotation'])
        else:
            for i in range(3):
                height=rng.uniform(13,28);dx=rng.uniform(-.17,.17)*d;dy=rng.uniform(-.17,.17)*w
                place('Vegetation','Sphere',canopy,(x+dx,y+dy,base+height*.48),(d*.46,w*.46,height),rng.uniform(-180,180))
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    (P/'Layout/city_ground_dressing.json').write_text(json.dumps({'layout_revision':L['revision'],'patches':patches},indent=2))
    result={'ok':True,'revision':L['revision'],'black_ground_components':ground_count,'darkened_route_slots':route_count,'patches':len(patches),
            'instances':{k:c.get_instance_count() for k,c in batches.items()},'materials_compile':True,'dynamic_lights_added':0,'global_fog_and_exposure_changed':False,'material_root':ROOT}
    (P/'Validation/city_ground.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
    try:apply()
    except Exception:
        (P/'Validation/city_ground.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
