"""Use the room's lamp parameter and package basename with an independent cool-white lens."""
import unreal as u
from pathlib import Path
assert Path(__file__).resolve().parents[1]==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
folder='/Game/Undercroft/Materials/Inspection'
path=folder+'/M_Glow'
e=u.EditorAssetLibrary
if not e.does_asset_exist(path):
 m=u.AssetToolsHelpers.get_asset_tools().create_asset('M_Glow',folder,u.Material,u.MaterialFactoryNew())
 assert m
 m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 M=u.MaterialEditingLibrary
 col=M.create_material_expression(m,u.MaterialExpressionConstant3Vector,-770,0)
 col.set_editor_property('constant',u.LinearColor(1.42,3.41,4.16,1.))
 amp=M.create_material_expression(m,u.MaterialExpressionScalarParameter,-770,195)
 amp.set_editor_property('parameter_name','Lanterns')
 amp.set_editor_property('default_value',1.)
 prod=M.create_material_expression(m,u.MaterialExpressionMultiply,-310,0)
 assert M.connect_material_expressions(col,'',prod,'A')
 assert M.connect_material_expressions(amp,'',prod,'B')
 assert M.connect_material_property(prod,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 M.recompile_material(m)
 assert e.save_loaded_asset(m,False)
assert u.load_asset(path)
