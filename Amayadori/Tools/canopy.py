"""Apply the cedar stand and the timber apron after tailoring with Play stopped."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
d=runpy.run_path(str(root/'Tools/tailor.py'),run_name='forestry')
a,get,prop,model,material=[d[k] for k in ['a','get','prop','model']]+[d['z']['material']]
def stand():
 d['swap']('Sky','Sky')
 mesh=model('Canopy')
 mat=material('Canopy')
 for side in ('','West ','East '):
  trunk=a[side+'Bark']
  o=get(side+'Canopy',u.StaticMeshActor,(0,0,0))
  c=o.get_component_by_class(u.StaticMeshComponent)
  o.modify()
  c.modify()
  o.set_actor_transform(trunk.get_actor_transform(),False,True)
  c.set_static_mesh(mesh)
  c.set_material(0,mat)
  c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  prop(c,cast_shadow=True,cast_dynamic_shadow=True,cast_shadow_as_two_sided=True)
def apron():
 d['swap']('Reading Cushion','ReadCushion')
 d['swap']('Timber','ReadTimber')
 material('Charcoal')
def apply():
 apron()
 stand()
if __name__ in ('__main__','<run_path>'):apply()
