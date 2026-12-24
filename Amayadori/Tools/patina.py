"""Final layer after canopy.py. Run with Play stopped. Verify before saving."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
d=runpy.run_path(str(root/'Tools/tailor.py'),run_name='finish')
a,get,prop,model,swap=[d[k] for k in ('a','get','prop','model','swap')]
wet=d['z']['material']
read=runpy.run_path(str(root/'Tools/reading_materials.py'),run_name='finish')['material']
def bedding():
 swap('Drape','FoldedQuilt')
 c=a['Drape'].get_component_by_class(u.StaticMeshComponent)
 c.set_material(0,wet('FoldedQuilt'))
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 prop(c,cast_shadow=True)
def landscape():
 for side in ('','West ','East '):
  for key,stem in [('Bark','Forest'),('Crown','Sprays'),('Canopy','Canopy')]:
   swap(side+key,stem)
 for key,stem in [('Underwood','Underwood'),('Moss','Bog'),('Sky','Sky'),('Ebony','ReadEbony'),('Catchment','Catchment')]:
  swap(key,stem)
 ridge=get('Outer cedars',u.StaticMeshActor,(0,0,0))
 c=ridge.get_component_by_class(u.StaticMeshComponent)
 c.modify()
 c.set_static_mesh(model('Ridge'))
 c.set_material(0,wet('Ridge'))
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 prop(c,cast_shadow=False)
 fog=a['Forest mist'].get_component_by_class(u.ExponentialHeightFogComponent)
 fog.modify()
 fog.set_fog_density(.235)

def finishes():
 for k in 'Joinery Charcoal Plaster Drape'.split():wet(k)
 for k in 'Russet Bottle Ink Claret Ochre Indigo Brass Metal Pen Wicker Shoji Glaze Pages Edge Notebook'.split():read(k)
 textiles()
def textiles():
 cloth=d['cloth']
 cloth('M_ReadCushion','026',(.105,.155,.136),2.44,True)
 cloth('M_WetSeat','026',(.10,.126,.149),2.32)
 cloth('M_WetBolsters','026',(.156,.168,.133),2.44)
 cloth('M_ReadPiping','026',(.18,.159,.104),2.7)
 cloth('M_WetCushion','026',(.211,.19,.145),2.7)
 cloth('M_ReadPillow','026',(.39,.29,.178),2.14)
 cloth('M_Quilt','048',(.26,.257,.202),1.94)
if __name__ in ('__main__','<run_path>'):
 landscape()
 finishes()
 bedding()
