"""Install independent OpenXR Vive wand actions and teleport marker materials."""
import unreal as u,json
from pathlib import Path
p=Path(u.Paths.project_dir())
root='/Game/Retreat/Movement'
E=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
E.make_directory(root)
def asset(name,cls,factory):
 path=root+'/'+name
 a=u.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,root,cls,factory())
 assert a,name
 return a
ctx=asset('IMC_Terrace',u.InputMappingContext,u.InputMappingContext_Factory)
ctx.unmap_all()
ctx.set_editor_property('context_description','Vantage Terrace Vive')
bindings={}
for hand in ('Left','Right'):
 for suffix in ['2D','Click','Hold','Mix','Menu']:
  t=u.InputActionValueType.AXIS2D if suffix=='2D' else u.InputActionValueType.BOOLEAN
  k='Vive_'+hand+{'Hold':'_Trigger_Click','Mix':'_Grip_Click','Menu':'_Menu_Click'}.get(suffix,'_Trackpad_'+suffix)
  key=u.Key();key.import_text(k);assert key.export_text()==k
  a=asset('IA_Terrace'+hand+suffix,u.InputAction,u.InputAction_Factory)
  a.set_editor_property('value_type',t)
  a.set_editor_property('action_description','Terrace '+hand+' '+suffix)
  assert E.save_loaded_asset(a,False)
  ctx.map_key(a,key)
for x in ctx.default_key_mappings.mappings:bindings[x.key.export_text()]=x.action.get_name()
assert len(bindings)==10,bindings
assert len(ctx.default_key_mappings.mappings)==10
assert E.save_loaded_asset(ctx,False)
M=u.MaterialEditingLibrary
for name,color in [('M_Landing',(0.22,5.7,5.0)),('M_Blocked',(6.0,.59,.18))]:
 m=asset(name,u.Material,u.MaterialFactoryNew)
 M.delete_all_material_expressions(m);m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('used_with_instanced_static_meshes',True)
 c=M.create_material_expression(m,u.MaterialExpressionConstant3Vector);c.set_editor_property('constant',u.LinearColor(*color,1))
 assert M.connect_material_property(c,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 assert not list(M.recompile_material(m));assert E.save_loaded_asset(m,False)
(p/'Validation').mkdir(exist_ok=True)
(p/'Validation/terrace_input.json').write_text(json.dumps(bindings,indent=1))
