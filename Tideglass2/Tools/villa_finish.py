"""Install once after building the villa graph. Keep UV0 luminance and all other UVs."""
def install(u,mat):
 M=u.MaterialEditingLibrary
 prop=u.MaterialProperty.MP_CUSTOMIZED_U_VS0
 # Blender gives each face a nonzero tangent chart (+/- 0.125 about the ID).
 # MSAA pixel centers can lie outside a thin triangle. Round at the vertices,
 # before extrapolation can turn a leaf, bronze fin or roof into a lamp.
 code='return float2(floor(Finish.x + .5), Finish.y);'
 existing=M.get_material_property_input_node(mat,prop)
 if existing:
  assert isinstance(existing,u.MaterialExpressionCustom) and existing.get_editor_property('code')==code
  return
 mat.modify()
 mat.set_editor_property('num_customized_u_vs',1)
 uv=M.create_material_expression(mat,u.MaterialExpressionTextureCoordinate,-1150,2880)
 x=M.create_material_expression(mat,u.MaterialExpressionCustom,-715,2880)
 pin=u.CustomInput()
 pin.set_editor_property('input_name','Finish')
 x.set_editor_property('inputs',[pin])
 x.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT2)
 x.set_editor_property('code',code)
 assert M.connect_material_expressions(uv,'',x,'Finish')
 assert M.connect_material_property(x,'',prop)
