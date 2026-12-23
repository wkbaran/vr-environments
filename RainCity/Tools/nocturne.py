"""Rain City V2 art direction. Run from the full builder or review a single stage."""
import unreal as u,json,math,sys,random,importlib,re
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
import basin_layout as layout
A=u.get_editor_subsystem(u.EditorActorSubsystem);E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
ROOT='/Game/Retreat/V2/Nocturne';LEVEL='/Game/Retreat/Maps/L_RainCity_V2'
def actors():return list(A.get_all_level_actors())
def comps(a):return a.get_components_by_class(u.StaticMeshComponent)
def lab(a):return a.get_actor_label()
def group(a):return str(a.get_folder_path())
def texture(name,code,blend=False,lit=False,rough=.67,scalars=None):
 root=ROOT+'/Materials';E.make_directory(root);path=root+'/M_'+name
 m=u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_'+name,root,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(m);m.set_editor_property('two_sided',True)
 m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_DEFAULT_LIT if lit else u.MaterialShadingModel.MSM_UNLIT)
 m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE if blend else u.BlendMode.BLEND_OPAQUE)
 m.set_editor_property('used_with_instanced_static_meshes',True)
 if blend:m.set_editor_property('use_translucency_vertex_fog',False)
 expr=M.create_material_expression(m,u.MaterialExpressionCustom);expr.set_editor_property('code',code);expr.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
 fields={'P':u.MaterialExpressionWorldPosition,'N':u.MaterialExpressionVertexNormalWS,'UV':u.MaterialExpressionTextureCoordinate,'T':u.MaterialExpressionTime,'V':u.MaterialExpressionCameraVectorWS,'R':u.MaterialExpressionPerInstanceRandom}
 fields={k:v for k,v in fields.items() if re.search(r'\b'+k+r'\b',code)}
 inputs=[]
 for k in list(fields)+list(scalars or {}):
  i=u.CustomInput();i.set_editor_property('input_name',k);inputs.append(i)
 expr.set_editor_property('inputs',inputs)
 for k,v in (scalars or {}).items():
  param=M.create_material_expression(m,u.MaterialExpressionScalarParameter)
  param.set_editor_property('parameter_name',k);param.set_editor_property('default_value',v)
  assert M.connect_material_expressions(param,'',expr,k)
 for k,cls in fields.items():assert M.connect_material_expressions(M.create_material_expression(m,cls),'',expr,k)
 assert M.connect_material_property(expr,'',u.MaterialProperty.MP_BASE_COLOR if lit else u.MaterialProperty.MP_EMISSIVE_COLOR)
 if lit:
  r=M.create_material_expression(m,u.MaterialExpressionConstant);r.r=rough;M.connect_material_property(r,'',u.MaterialProperty.MP_ROUGHNESS)
 if blend:
  o=M.create_material_expression(m,u.MaterialExpressionConstant);o.r=1;M.connect_material_property(o,'',u.MaterialProperty.MP_OPACITY)
 errors=list(M.recompile_material(m));assert not errors,(name,str(errors)[:650]);E.save_loaded_asset(m);return m
def mat(name):return u.load_asset(ROOT+'/Materials/M_'+name)
def point(a,power,col,radius):
 c=a.point_light_component;c.set_intensity(power);c.set_light_color(u.LinearColor(*col,1));c.set_attenuation_radius(radius)
def stage1():
 sky=texture('RainSky','''
float3 d=-normalize(V);float h=saturate(d.z*1.55+.08);
float2 q=float2(d.y,d.z)*float2(3.7,6.7)+float2(T*.0009,0);
float t=0;float amp=.5;
[unroll] for(int j=0;j<5;j++){
 float2 i=floor(q),f=frac(q);f=f*f*(3-2*f);
 float4 v4=frac(sin(dot(i,float2(17.13,39.37))+float4(0,17.13,39.37,56.5))*45758.21);
 t+=amp*lerp(lerp(v4.x,v4.y,f.x),lerp(v4.z,v4.w,f.x),f.y);
 q=mul(float2x2(1.75,1.2,-1.2,1.75),q)+7.2;amp*=.49;
}
float wash=exp(-4.0*d.y*d.y)*saturate(d.x);
float3 c=lerp(float3(.24,.46,.61),float3(.038,.10,.20),h);
return c*(.62+t*.82)+float3(.13,.32,.57)*wash*(.3+t)*exp(-2*h);
''')
 for a in actors():
  name=lab(a)
  if name=='Dusk sky':a.static_mesh_component.set_material(0,sky)
  if name=='Moon':a.light_component.set_intensity(.22)
  if name=='Sky fill':a.light_component.set_intensity(.27)
  if name=='Warm lounge key':point(a,185,(1,.39,.16),360)
  if name=='Warm lamp':point(a,88,(1,.30,.105),250)
  if name=='Balcony bounce':point(a,195,(.26,.58,1),430)
  if name=='Lantern pool':
   q=a.get_actor_location();point(a,68 if abs(q.y)<10 else 116,(1,.31,.085),155 if abs(q.y)<10 else 195)
  if name=='Distance haze':
   c=a.component
   for k,v in [('fog_density',.00062),('fog_height_falloff',.0012),('fog_inscattering_luminance',u.LinearColor(.33,.59,.88,1)),('fog_max_opacity',.54),('start_distance',70000.)]:c.set_editor_property(k,v)
  if name=='Stable exposure':
   s=a.settings
   for key,value in {'bloom_intensity':.68,'bloom_threshold':.28,'vignette_intensity':0.,'motion_blur_amount':0.}.items():
    s.set_editor_property('override_'+key,True);s.set_editor_property(key,value)
   a.settings=s
 return {'sky':'rolling cloud gradient','interior':'lantern pools, blue reflected fill'}
def apply(stage=13,full=False):
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]==LEVEL
 assert E.does_asset_exist(LEVEL+'_BeforeDecember')
 res={}
 for n in (range(1,stage+1) if full else [stage]):res[n]=globals()['stage'+str(n)]()
 A.clear_actor_selection_set();u.EditorLevelLibrary.editor_set_game_view(True)
 u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(19795,0,-14865),u.Rotator(pitch=-6,yaw=0,roll=0))
 assert levels.save_current_level()
 return {'ok':True,'stage':stage,'changes':res}
def stage13():
 import nocturne_13 as v
 return importlib.reload(v).build()
def stage12():
 import nocturne_12 as v
 return importlib.reload(v).build()
def stage11():
 import nocturne_11 as v
 return importlib.reload(v).build()
def stage10():
 import nocturne_10 as v
 return importlib.reload(v).build()
def stage9():
 import nocturne_9 as v
 return importlib.reload(v).build()
def stage8():
 import nocturne_8 as v
 return importlib.reload(v).build()
def stage7():
 import nocturne_7 as v
 return importlib.reload(v).build()
def stage6():
 import nocturne_6 as v
 return importlib.reload(v).build()
def stage5():
 import nocturne_5 as v
 return importlib.reload(v).build()
def stage4():
 import nocturne_4 as v
 return importlib.reload(v).build()
def stage3():
 import nocturne_3 as v
 return importlib.reload(v).build()
def stage2():
 import nocturne_2 as v
 return importlib.reload(v).build()
