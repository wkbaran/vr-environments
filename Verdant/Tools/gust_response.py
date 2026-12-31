"""Refresh only the motion expressions, retaining the light and spill graphs."""
from pathlib import Path
import unreal as u,runpy
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/rain_film.py'))
M,E=api['M'],api['E']
for key in ('FernWild','ShrubWild','TipRain'):
 mat=u.load_asset('/Game/Verdant/Materials/M_'+key)
 expr=M.get_material_property_input_node(mat,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
 assert str(expr.get_editor_property('desc'))=='Monsoon motion'
 mat.modify()
 expr.modify()
 old=list(expr.get_editor_property('inputs'))
 if 'Blade' not in [str(pin.get_editor_property('input_name')) for pin in old]:
  def add(name,**kw):return api['expr'](mat,name,-1450,720,**kw)
  def scalar(n,v):return add('ScalarParameter',parameter_name=n,default_value=v)
  pins=api['blade_pins'](key,add,scalar,scalar('FilmAt',0.))
  expr.set_editor_property('inputs',old+[api['setp'](u.CustomInput(),input_name=n) for n in pins])
  for n,node in pins.items():api['api']['send'](node,expr,n)
 expr.set_editor_property('code',api['wpo'](key))
 M.recompile_material(mat)
 assert E.save_loaded_asset(mat,False)
 print('VERDANT GUST',key)
if __name__=='__main__':runpy.run_path(str(root/'Tools/vine_wind.py'),run_name='__main__')
