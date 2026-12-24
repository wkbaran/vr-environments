"""Apply the VR detail pass to the open room. Save the map separately after review."""
import runpy,unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Detail'
def tool(name):return runpy.run_path(str(root/'Tools'/f'{name}.py'),run_name='detail')
fit=tool('fit_room')
a=fit['a']
def geometry():
 staged=[]
 for name,key,count in [('Timber','ReadTimber',1),('Bark','Forest',2),('Crown','Sprays',2)]:
  c=a[name].get_component_by_class(u.StaticMeshComponent)
  prev=c.get_editor_property('static_mesh')
  mesh=fit['mesh'](out/f'SM_{key}.fbx','Meshes/Detail')
  assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_num_uv_channels(mesh,0)==count,key
  assert prev.get_bounds().box_extent.distance(mesh.get_bounds().box_extent)<.05
  assert prev.get_name()==mesh.get_name()
  staged.append((c,mesh,c.get_material(0)))
  if key in ('Forest','Sprays'):
   for side in ('West ','East '):
    if side+name in a:
     part=a[side+name].get_component_by_class(u.StaticMeshComponent)
     assert part.get_editor_property('static_mesh').get_name()==mesh.get_name()
     staged.append((part,mesh,part.get_material(0)))
 for c,mesh,mat in staged:
  c.modify()
  c.set_static_mesh(mesh)
  c.set_material(0,mat)
def finishes():
 for name in ['Pot','Tea','Cushion']:tool('reading_materials')['material'](name)
 for name in ['Forest','Sprays','Joinery','Charcoal']:tool('wet_materials')['material'](name)
 tool('window_glass')['install']()
def litter():
 for suffix in ['C','N','ORM']:
  t=fit['lib']['asset'](out/('T_Litter_'+suffix+'.png'),'Textures')
  assert isinstance(t,u.Texture2D)
  mode={'C':'TC_DEFAULT','N':'TC_NORMALMAP','ORM':'TC_MASKS'}[suffix]
  fit['prop'](t,compression_settings=getattr(u.TextureCompressionSettings,mode),srgb=suffix=='C',flip_green_channel=False,never_stream=False)
  assert fit['E'].save_loaded_asset(t,False)
def ground():
 for name in ['Bog','Leaves']:tool('wet_materials')['material'](name)
if __name__ in ('<run_path>','__main__'):
 geometry()
 litter()
 finishes()
 ground()
