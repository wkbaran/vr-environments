"""Shared by the shore rebuild and the targeted pixel shader refresh."""
def connect(u,root,mat,node,pin_name="CloudCorners"):
 E=u.EditorAssetLibrary
 M=u.MaterialEditingLibrary
 pins=list(node.get_editor_property('inputs'))
 if pin_name in [str(i.get_editor_property('input_name')) for i in pins]:
  return
 folder='/Game/Tideglass2/'+('Sky' if pin_name=='CloudCorners' else 'Shelf')
 name='T_'+pin_name
 path=folder+'/'+name
 if not E.does_asset_exist(path):
  task=u.AssetImportTask()
  task.filename=str(root/'Art'/(name+'.png'))
  task.destination_path=folder
  task.destination_name=name
  task.automated=True
  task.save=True
  u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 tex=u.load_asset(path)
 assert tex and tex.blueprint_get_size_x()==tex.blueprint_get_size_y()==2048
 tex.modify()
 for key,value in dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_GRAYSCALE,
                        mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,never_stream=True,
                        filter=u.TextureFilter.TF_BILINEAR,address_x=u.TextureAddress.TA_WRAP,
                        address_y=u.TextureAddress.TA_WRAP).items():
  tex.set_editor_property(key,value)
 assert E.save_loaded_asset(tex,False)
 mat.modify()
 node.modify()
 inp=M.create_material_expression(mat,u.MaterialExpressionTextureObject,-810,740)
 inp.set_editor_property('texture',tex)
 inp.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
 pin=u.CustomInput()
 pin.set_editor_property('input_name',pin_name)
 node.set_editor_property('inputs',pins+[pin])
 assert M.connect_material_expressions(inp,'',node,pin_name)
