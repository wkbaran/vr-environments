"""Controlled saved-level patch. Run with Tools/Author.ps1 rail_pass, editor closed."""
import unreal as u,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parents[1]
assert p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve() and p.name=='Undercroft'
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
base='/Game/Undercroft/'
keys=['NightNetwork','DispatchSlips','BayGuard','Arcade','Apron','LowerWard','QuayReturns']
runpy.run_path(str(p/'Tools/import_kit.py'),init_globals={'only_meshes':keys})
tools=u.AssetToolsHelpers.get_asset_tools()
E=u.EditorAssetLibrary
def prop(o,**v):
 for k,x in v.items():o.set_editor_property(k,x)
 return o
inputs=[p/'Art/Letterpress'/('T_'+k+'.png') for k in keys[:2]]
for name in ['Alloy','Walnut','Flax','Twill','Pile']:
 inputs.append(p/'Art/Letterpress'/('T_'+name+'_R.jpg'))
for src in inputs:
 assert src.is_file(),src
 dst=base+'Textures/'+src.stem
 if not E.does_asset_exist(dst):
  task=prop(u.AssetImportTask(),filename=str(src),destination_path=base+'Textures',automated=True,replace_existing=False,save=True)
  tools.import_asset_tasks([task])
 tex=u.load_asset(dst)
 assert tex,src
 if src.suffix=='.jpg':
  prop(tex,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
 else:
  prop(tex,srgb=True,compression_settings=u.TextureCompressionSettings.TC_BC7)
 if src.stem in ('T_Flax_R','T_Twill_R'):
  prop(tex,power_of_two_mode=u.TexturePowerOfTwoSetting.RESIZE_TO_SPECIFIC_RESOLUTION,resize_during_build_x=4096,resize_during_build_y=4096)
 prop(tex,max_texture_size=4096)
 assert E.save_loaded_asset(tex,False)
 print('RAIL_TEX',src.name,tex.blueprint_get_size_x(),tex.blueprint_get_size_y())
subset=['NightNetwork','DispatchSlips','Timber','Steel','Skin','Linen','Petrol','Pillow','Rug','Wet','Road','Guard']
runpy.run_path(str(p/'Tools/surfaces.py'),init_globals={'subset':globals().get('material_subset',subset)})
if not globals().get('materials_only'):
 F=u.EditorLoadingAndSavingUtils
 level=base+'Maps/L_Undercroft'
 world=F.load_map(level)
 assert world and world.get_path_name()==level+'.L_Undercroft'
 runpy.run_path(str(p/'Tools/rail_layout.py'),init_globals={'update':True})
 runpy.run_path(str(p/'Tools/district_layout.py'),init_globals={'generated':True})
 assert F.save_map(world,level)
 print('RAIL_LEVEL_SAVED')
