"""Import CC0 Poly Haven source files with DX normal orientation, linear masks and mip chains."""
from pathlib import Path
import unreal as u
def load_scan(code,f):
 p=code['prop']
 dst='/Game/Xpedition/Scans'
 path=dst+'/'+f.stem
 if not code['E'].does_asset_exist(path):
  task=p(u.AssetImportTask(),filename=str(f),automated=True,save=False,destination_path=dst,replace_existing=False)
  code['tools'].import_asset_tasks([task])
 t=u.load_asset(path)
 assert t and isinstance(t,u.Texture2D),path
 role=f.stem[-1]
 if role=='N':
  p(t,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False,flip_green_channel=True)
 elif role=='R':
  p(t,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
 else:
  p(t,compression_settings=u.TextureCompressionSettings.TC_BC7,srgb=True)
 if f.stem.startswith(('T_Flax','T_Twill')):
  p(t,power_of_two_mode=u.TexturePowerOfTwoSetting.RESIZE_TO_SPECIFIC_RESOLUTION,resize_during_build_x=4096,resize_during_build_y=4096)
 p(t,never_stream=False,max_texture_size=4096)
 assert code['E'].save_loaded_asset(t,False)
 return (f.stem,t.blueprint_get_size_x(),t.blueprint_get_size_y())
