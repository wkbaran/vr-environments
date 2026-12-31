"""Weave the end bands in the fabric UVs so they continue across folds."""
from pathlib import Path
import runpy, unreal as u
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/storm_materials.py'))
M,E=api['M'],api['E']
def tailor():
 m=u.load_asset('/Game/Verdant/Materials/M_Throw')
 channel=u.MaterialProperty.MP_BASE_COLOR
 fabric=M.get_material_property_input_node(m,channel)
 mark='Verdant woven border'
 code="""float d=min(UV.y,2.4-UV.y)*.4;
 float aa=max(.0005,.54*fwidth(d));
 float band=1.-smoothstep(.013-aa,.013+aa,abs(d-.062));
 float trim=1.-smoothstep(.002-aa,.002+aa,abs(abs(d-.062)-.021));
 float flax=1.-smoothstep(.0014-aa,.0014+aa,abs(d-.063));
 float hem=1.-smoothstep(.011-aa,.011+aa,d);
 float3 wool=Cloth*float3(1.21,1.17,1.1);
 float3 yarn=Cloth*float3(.285,.576,.614);
 float3 result=lerp(wool,yarn,saturate(band+.82*trim+.45*hem));
 return lerp(result,Cloth*float3(1.37,1.13,.76),flax*.94);"""
 m.modify()
 if fabric.get_editor_property('desc')==mark:
  fabric.modify()
  fabric.set_editor_property('code',code)
 else:
  uv=api['expr'](m,'TextureCoordinate',-1050,-920)
  node=api['custom'](m,code,dict(Cloth=fabric,UV=uv))
  node.set_editor_property('desc',mark)
  assert M.connect_material_property(node,'',channel)
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 print('VERDANT HEMS')
if __name__=='__main__':tailor()
