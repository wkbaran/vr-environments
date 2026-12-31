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
