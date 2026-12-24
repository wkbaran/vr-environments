"""Upgrade the reading pass in place, retaining original packages for rollback."""
import runpy,unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=runpy.run_path(str(root/'Tools/storm_place.py'),run_name='fit')
a,get,prop,base,E=[s[k] for k in ('a','get','prop','base','E')]
lib=runpy.run_path(str(root/'Tools/storm_sources.py'),run_name='fit')
def mesh(file,group):
 opts=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
 prop(opts.get_editor_property('static_mesh_import_data'),combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False)
 return lib['asset'](file,group,opts)
def fit():
 keys='Table Timber Ebony Brass Metal Pot Seal Tea Notebook Pages Edge Claret Pen'.split()
 for k in keys:
  name={'Timber':'Timber','Ebony':'Ebony','Pot':'Ceramic','Pages':'Pages'}.get(k,'Reading '+k)
  c=a[name].get_component_by_class(u.StaticMeshComponent)
  old=c.get_material(0)
  assert c.get_editor_property('static_mesh').get_name()=='SM_Read'+k
  obj=mesh(root/'Saved/Reading'/('SM_Read'+k+'.fbx'),'Meshes/Fitted')
  c.modify()
  c.set_static_mesh(obj)
  c.set_material(0,old)
 center,ext=a['Reading Table'].get_actor_bounds(False)
 assert abs(center.y+ext.y-36.52)<.01 and abs(center.x+159.5)<.01
 for n in ['pane','reverse']:
  actor=a['View '+n]
  pos=actor.get_actor_location()
  pos.x=-104.25
  actor.set_actor_location(pos,False,True)
def panel():
 path=base+'Materials/M_AmayaPanel'
 m=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset('/Engine/EngineMaterials/Widget3DPassThrough',path)
 prop(m,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,disable_depth_test=True,two_sided=True)
 err=u.MaterialEditingLibrary.recompile_material(m)
 assert not err,list(err)
 assert E.save_loaded_asset(m,False)
if __name__ in ('<run_path>','__main__'):
 fit()
 panel()
