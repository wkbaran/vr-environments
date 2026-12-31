"""Daylight variations for the unlit landscape. Apply after all weather passes."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/storm_materials.py'))
M,E,expr,custom,send=[api[k] for k in ('M','E','expr','custom','send')]
# Scale diffuse sky response before the garden lamps, window spill and patina.
terrain=('Crown','Core','Slab','Rib','Loggia','Trunk','Banyan','Chasm','Leaf','Lime','Shade')
groups=[(terrain,(4.6,3.52,2.87)),(('Liana',),(4.4,3.55,2.92)),
        (('Sky',),(6.75,4.62,4.08)),(('Mist','Foothill','Range','Divide'),(5.7,4.12,3.53)),
        (('Water','Spray'),(3.35,2.66,2.24)),(('ValleyRain',),(3.05,2.51,2.29))]
def apply(k,gain):
 m=u.load_asset('/Game/Verdant/Materials/M_'+k)
 assert m,k
 m.modify()
 output=u.MaterialProperty.MP_EMISSIVE_COLOR
 src=M.get_material_property_input_node(m,output)
 assert src,k
 target=None
 if k in terrain:
  stack=[src]
  seen=set()
  while stack:
   n=stack.pop()
   if n in seen:continue
   seen.add(n)
   inputs=M.get_inputs_for_material_expression(m,n)
   if str(n.get_editor_property('desc'))=='Squall daylight':
    target=n
    src=inputs[1]
    break
   stack.extend(i for i in inputs if i)
  assert target,k
 code='return Base.rgb*lerp(float3(1.,1.,1.),float3(%s),Sun);'%(','.join(map(str,gain)))
 if target:code=code.replace('Base.rgb','Base.xxx')
 if str(src.get_editor_property('desc'))=='Ravine daylight':
  src.modify()
  src.set_editor_property('code',code)
 else:
  amount=expr(m,'ScalarParameter',-1740,-620,parameter_name='CloudBreak',default_value=0.)
  scale=custom(m,code,dict(Base=src,Sun=amount))
  scale.set_editor_property('desc','Ravine daylight')
  if target:send(scale,target,'B')
  else:assert M.connect_material_property(scale,'',output)
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 print('VERDANT DAYLIGHT',k)
if __name__=='__main__':
 for group,gain in groups:
  for k in group:apply(k,gain)
