"""Unreal Python. Run these functions explicitly after a geometry or marker rebuild."""
import unreal as u

def configure_teleport():
 mel=u.MaterialEditingLibrary
 save=u.EditorAssetLibrary.save_loaded_asset
 result=[]
 for key,col in [('Landing',(.085,2.9,2.35)),('Blocked',(3.45,.26,.055))]:
  m=u.load_asset('/Game/Retreat/Movement/M_'+key)
  assert m and m.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
  rgb=mel.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
  assert isinstance(rgb,u.MaterialExpressionConstant3Vector)
  m.modify()
  rgb.set_editor_property('constant',u.LinearColor(*col,1))
  # This post-TSR pass has no fixed-function depth test. Use scene depth
  # for the occlusion and soften the final 4 mm at contacts.
  m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
  m.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_AFTER_MOTION_BLUR)
  m.set_editor_property('used_with_instanced_static_meshes',True)
  fade=mel.get_material_property_input_node(m,u.MaterialProperty.MP_OPACITY)
  if not fade:fade=mel.create_material_expression(m,u.MaterialExpressionDepthFade,-360,340)
  assert isinstance(fade,u.MaterialExpressionDepthFade)
  fade.set_editor_property('fade_distance_default',.4)
  fade.set_editor_property('opacity_default',1.)
  assert mel.connect_material_property(fade,'',u.MaterialProperty.MP_OPACITY)
  mel.recompile_material(m)
  assert not mel.get_material_error_expressions(m),key
  assert save(m,False)
  result.append((key,mel.get_num_material_expressions(m),str(m.get_editor_property('translucency_pass'))))
 return result


def refine_instrument_precision():
 meshes=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 for k in ('Legend','Graphite','Bone'):
  m=u.load_asset('/Game/Xpedition/Ship/SM_'+k)
  settings=meshes.get_nanite_settings(m)
  assert settings.get_editor_property('enabled')
  settings.set_editor_property('position_precision',6)
  meshes.set_nanite_settings(m,settings,True)
  assert u.EditorAssetLibrary.save_loaded_asset(m,False)
  assert meshes.get_nanite_settings(m).get_editor_property('position_precision')==6

VIEWS=[("Cabinet",-54,478,150,-6,92),("Grip",-44,694,132,-8,90),("Island",-78,-425,162,-39,-90),("Knob",-10,-493,106,-52,-87),("Station",-112,-1302,122,-12,-45),("Seat",-12,-1202,126,-12,-45),("Keys",32,-1248,119,-53,-45),("Bank",-3,-1280,121,-49,-52),("Pilot",33,-1247,119,-5,-45),("Wide",68,-615,147,-21,151),("Wall",-195,-462,140,-5,180)]+[("Left",-145,-486,110,-47,-99),("Ledge",0,-482,90,-18,-94),("Labels",4,-492,137,-58,-100),("PilotControls",-5,-1211,143,-32,-50),("Console",-88,-436,131,-32,-85)]
