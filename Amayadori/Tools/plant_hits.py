"""Apply just the weighted ground foliage and impact shaders in the idle editor."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
def install_meshes(actors,mesh):
 folder=root/'Saved/LeafWater/Meshes'
 sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 replacements={}
 checks=[]
 for key in 'FernA FernB FernC FernD ShrubA ShrubB ShrubC ShrubD Saplings Catchment Underwood'.split():
  stem='SM_'+key
  model=mesh(folder/(stem+'.fbx'),'Meshes/Tailored/Ridge/LeafWater')
  assert sub.get_num_uv_channels(model,0)==4,stem
  replacements[stem]=model
 for label,a in actors.items():
  if not isinstance(a,u.StaticMeshActor):continue
  c=a.get_component_by_class(u.StaticMeshComponent)
  orig=c.get_editor_property('static_mesh')
  if not orig or orig.get_name() not in replacements:continue
  new=replacements[orig.get_name()]
  before,after=orig.get_bounds(),new.get_bounds()
  assert (before.origin-after.origin).length()<.05 and (before.box_extent-after.box_extent).length()<.05,(label,before,after)
  checks.append((c,new,c.get_material(0)))
 counts={k:sum(new==v for c,new,m in checks) for k,v in replacements.items()}
 print('LEAF COUNTS',counts)
 assert all(counts.values()) and len(checks)==525,counts
 for c,new,m in checks:
  c.modify()
  c.set_static_mesh(new)
  c.set_material(0,m)
  c.set_editor_property('bounds_scale',1.35)
def install():
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
 assert world.get_name()=='L_Amayadori'
 api=runpy.run_path(str(root/'Tools/throughfall.py'),run_name='plant_pass')
 install_meshes(api['actors'],api['script']('fit_room')['mesh'])
 for name in ('Fern','WetSaplings','WetUnderwood','Shrub'):api['plants'](name)
 runpy.run_path(str(root/'Tools/verify_map.py'),init_globals={'LIVE':True})
 assert u.EditorLoadingAndSavingUtils.save_map(world,'/Game/Amayadori/Maps/L_Amayadori')
 print('FOREST INSTALLED with leaf impacts')
if __name__ in ('__main__','<run_path>'):install()
