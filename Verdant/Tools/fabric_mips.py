"""Restore the mip chains on Verdant's local copies of the fabric scans.
UE Python commandlet, disposable project with no editor open.
"""
from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
for name in ('Flax','Twill'):
 for channel in ('C','N','R'):
  tex=u.load_asset(f'/Game/Verdant/Textures/T_{name}_{channel}')
  assert isinstance(tex,u.Texture2D)
  mode=u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE
  if tex.get_editor_property('mip_gen_settings')!=mode:
   tex.set_editor_property('mip_gen_settings',mode)
   assert u.EditorAssetLibrary.save_loaded_asset(tex,False)
  print('VERDANT FABRIC',tex.get_name(),tex.get_editor_property('mip_gen_settings'))
