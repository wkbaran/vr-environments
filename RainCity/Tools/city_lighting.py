"""Reusable city lighting pass. New assets preserve earlier maps' source materials.
Only city mesh material assignments change; atmosphere and exposure are untouched.
"""
import unreal as u,json,re,traceback,ast,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1];ROOT='/Game/Retreat/V2/LightingV1'
sys.path.insert(0,str(P/'Tools'))
lib=u.MaterialEditingLibrary;assets=u.EditorAssetLibrary
HAZE='''float depth=length(P.xy);float valley=.18*exp(-pow((P.z+55000)/50000,2));
float upperTransmission=exp(-depth/900000)*(1-valley);
float groundTransmission=exp(-depth/520000)*(1-.32*exp(-pow((P.z+55000)/50000,2)));
float transmission=lerp(groundTransmission,upperTransmission,smoothstep(-100000,-62000,P.z));float3 air=float3(.48,.80,1.05);
float face=.55+.45*saturate(dot(normalize(N),normalize(float3(-.7,-.4,.6))));
'''
ORIGINAL_HAZE=HAZE
MOOD_ACTIVE=False
GLASS='''
float s=abs(N.x)>abs(N.y)?P.y:P.x;
float2 cell=float2(s/420,(P.z+100000)/420);
// Analytic coverage keeps the physical window grid stable at distance.
float2 fp=max(fwidth(cell),.025);float2 lo=cell-fp*.5,hi=cell+fp*.5;
float2 span=float2(.68,.56),start=float2(.16,.20);
float2 a=floor(lo)*span+clamp(frac(lo)-start,0,span);
float2 b=floor(hi)*span+clamp(frac(hi)-start,0,span);
float pane=saturate((b-a)/fp).x*saturate((b-a)/fp).y;
// One identity per building, then wings, floor groups and smaller room clusters.
float identity=frac(sin(R*913.71+2.3)*43758.5453);
float colorSeed=frac(sin(R*431.3+8.1)*31913.731);
float occupancyBase=lerp(.15,.82,frac(sin(R*719.6+3.7)*17239.13));
float2 wing=floor(cell/float2(22,16));
float wingHash=frac(sin(dot(wing,float2(12.9898,78.233))+R*993)*43758.5453);
float floorHash=frac(sin(floor(cell.y/3)*71.71+R*401)*13179.3);
float2 cluster=floor(cell/float2(4,3));
float clusterHash=frac(sin(dot(cluster,float2(39.346,11.135))+R*751)*47453.5453);
float roomHash=frac(sin(dot(floor(cell),float2(17.13,91.7))+R*319)*13758.5453);
float occupancy=saturate(occupancyBase+(wingHash-.5)*.95+(floorHash-.5)*.38);
float occupied=step(1-occupancy,clusterHash)*lerp(.38,1.0,step(.23,roomHash));
float officeFloor=step(.91,floorHash)*step(.55,identity)*step(.32,wingHash);
occupied=max(occupied,officeFloor*.75);
float buildingGain=identity<.18?.18:identity>.90?2.5:lerp(.48,1.45,identity);
float wingGain=lerp(.28,1.3,wingHash);
float warm=step(colorSeed,WARM_FRACTION);
float3 warmColor=lerp(float3(3.5,1.3,.35),float3(2.8,2.1,1.15),frac(colorSeed*9));
float3 coolColor=lerp(float3(.32,1.25,2.3),float3(1.55,2.05,2.5),frac(colorSeed*7));
float3 lamp=lerp(coolColor,warmColor,warm);
// Minority suites depart from the building's dominant lamp temperature.
lamp=lerp(lamp,lerp(warmColor,coolColor,warm),step(.91,clusterHash)*.7);
float roomGain=lerp(.55,1.35,roomHash);
float3 local=float3(.012,.028,.037)*face;
local+=pane*(.012+occupied*buildingGain*wingGain*roomGain)*lamp*DISTRICT_GAIN;
local*=1-step(.6,abs(N.z));
return lerp(air,local,transmission);
'''

def glass_material(ident,profile):
    name='M_Lit_'+ident.title()+'_Glass';path=ROOT+'/'+name
    mat=u.load_asset(path) if assets.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,u.Material,u.MaterialFactoryNew())
    lib.delete_all_material_expressions(mat);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    custom=lib.create_material_expression(mat,u.MaterialExpressionCustom)
    custom.set_editor_property('code',HAZE+GLASS.replace('WARM_FRACTION',str(profile['warm_fraction'])).replace('DISTRICT_GAIN',str(profile['window_gain'])))
    custom.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    fields=[('P',u.MaterialExpressionWorldPosition),('N',u.MaterialExpressionVertexNormalWS),('R',u.MaterialExpressionPerInstanceRandom)]
    inputs=[]
    for name_,cls in fields:
        inp=u.CustomInput();inp.set_editor_property('input_name',name_);inputs.append(inp)
    custom.set_editor_property('inputs',inputs)
    for name_,cls in fields:
        node=lib.create_material_expression(mat,cls);assert lib.connect_material_expressions(node,'',custom,name_)
    assert lib.connect_material_property(custom,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert not list(lib.recompile_material(mat)),path
    assets.save_loaded_asset(mat);return mat

def enhanced_material(ident,slot,gain):
    source=f'/Game/Retreat/V2/{ident.title()}Architecture/Materials/M_{ident.title()}_{slot}'
    target=ROOT+f'/M_Lit_{ident.title()}_{slot}'
    mat=u.load_asset(target) if assets.does_asset_exist(target) else assets.duplicate_asset(source,target)
    assert mat,source
    # Always start from the original source code, so repeated application does not compound gain.
    tree=ast.parse((P/'Tools'/f'{ident}_district.py').read_text(encoding='utf-8'))
    haze=next(ast.literal_eval(x.value) for x in ast.walk(tree) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='haze' for t in x.targets))
    call=next(x for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='make_material' and isinstance(x.args[0],ast.Constant) and x.args[0].value==slot)
    def literal(node):
        if isinstance(node,ast.Name) and node.id=='haze':return haze
        if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Add):return literal(node.left)+literal(node.right)
        return ast.literal_eval(node)
    code,n=re.subn(r'return lerp\(air,(.*),transmission\);',lambda m:'return lerp(air,('+m.group(1)+')*'+str(gain)+',transmission);',literal(call.args[1]),flags=re.S)
    assert n==1,source
    if MOOD_ACTIVE:code=code.replace(haze,HAZE,1)
    lib.delete_all_material_expressions(mat)
    expr=lib.create_material_expression(mat,u.MaterialExpressionCustom)
    expr.set_editor_property('code',code);expr.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    fields=[('P',u.MaterialExpressionWorldPosition),('N',u.MaterialExpressionVertexNormalWS),('R',u.MaterialExpressionPerInstanceRandom),('UV',u.MaterialExpressionTextureCoordinate),('T',u.MaterialExpressionTime)]
    inputs=[]
    for name,cls in fields:
        inp=u.CustomInput();inp.set_editor_property('input_name',name);inputs.append(inp)
    expr.set_editor_property('inputs',inputs)
    for name,cls in fields:
        node=lib.create_material_expression(mat,cls);assert lib.connect_material_expressions(node,'',expr,name)
    assert lib.connect_material_property(expr,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert not list(lib.recompile_material(mat)),target
    assets.save_loaded_asset(mat);return mat

def apply(districts=None,save_level=True):
    global ROOT,HAZE,MOOD_ACTIVE
    import basin_mood,importlib
    importlib.reload(basin_mood);MOOD_ACTIVE=basin_mood.profile().get('enabled',False)
    ROOT='/Game/Retreat/V2/DepthV1' if MOOD_ACTIVE else '/Game/Retreat/V2/LightingV1'
    atmosphere=basin_mood.polish()
    if atmosphere.get('enabled'):ROOT='/Game/Retreat/V2/AtmosphereV1/City'
    HAZE=basin_mood.building_haze() if MOOD_ACTIVE else ORIGINAL_HAZE
    config=json.loads((P/'Tools/city_lighting_profile.json').read_text())
    if not config['enabled']:return {'enabled':False}
    profiles=config['districts'];ids=list(profiles) if districts is None else districts
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]=='/Game/Retreat/Maps/L_RainCity_V2'
    assets.make_directory(ROOT);materials={}
    for ident in ids:
        v=dict(profiles[ident])
        if atmosphere.get('enabled'):
            v['accent_gain']*=atmosphere['accent_gain'];v['sign_gain']*=atmosphere['sign_gain']
        materials[ident]={'Glass':glass_material(ident,v),'Accent':enhanced_material(ident,'Accent',v['accent_gain']),'Sign':enhanced_material(ident,'Sign',v['sign_gain'])}
        if MOOD_ACTIVE:
            for slot in ['Structure','Roof','Stone']:
                source=f'/Game/Retreat/V2/{ident.title()}Architecture/Materials/M_{ident.title()}_{slot}'
                if assets.does_asset_exist(source):materials[ident][slot]=enhanced_material(ident,slot,1.0)
    counts={ident:0 for ident in ids};instances={ident:0 for ident in ids}
    for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        if not str(actor.get_folder_path()).startswith('V2/City/'):continue
        for c in actor.get_components_by_class(u.InstancedStaticMeshComponent):
            mesh=c.static_mesh
            if not mesh:continue
            ident=next((x for x in ids if mesh.get_name().startswith('SM_'+x.title()+'_')),None)
            if ident is None:continue
            for i,slot in enumerate(mesh.static_materials):
                key=str(slot.material_slot_name).removeprefix(ident.title()+'_')
                if key in materials[ident]:c.set_material(i,materials[ident][key])
            counts[ident]+=1;instances[ident]+=c.get_instance_count()
    assert all(counts.values()),counts
    if 'core' in ids:
        import basin_layout
        if basin_layout.load().get('rear_skyline_pass'):
            import rear_skyline
            importlib.reload(rear_skyline);rear_skyline.apply_hero_lighting()
    if save_level:assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    result={'ok':True,'material_errors':[],'batches':counts,'instances_including_landmarks':instances,'profile':'Tools/city_lighting_profile.json','global_fog_and_exposure_changed':False,'material_depth_pass':MOOD_ACTIVE,'material_root':ROOT}
    if districts is None:(P/'Validation/city_lighting.json').write_text(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    try:apply()
    except Exception:
        (P/'Validation/city_lighting.json').write_text(json.dumps({'ok':False,'error':traceback.format_exc()},indent=2));raise
