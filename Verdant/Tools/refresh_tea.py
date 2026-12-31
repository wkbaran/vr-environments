"""Run as a commandlet after tea_probe.py. Leave map and other finishes intact."""
from pathlib import Path
source=Path(__file__).with_name('build.py')
prefix,marker,_=source.read_text().partition('\nmats={k:surface(')
assert marker
exec(compile(prefix,str(source),'exec'))
for key in ('Metal','Pot','Tea'):
 material=surface(key,scene['materials'][key])
 if key=='Tea':
  assert M.get_material_property_input_node(material,u.MaterialProperty.MP_OPACITY)
  assert M.get_material_property_input_node(material,u.MaterialProperty.MP_REFRACTION)
 assert M.get_material_property_input_node(material,u.MaterialProperty.MP_EMISSIVE_COLOR)
 errors=M.recompile_material(material)
 if errors:raise ValueError((key,list(errors)))
 assert E.save_loaded_asset(material,False)
 print('VERDANT TEA FINISH',key)
