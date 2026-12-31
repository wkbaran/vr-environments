"""Import the approved baked Niagara temperatures as a cookable UE volume."""
import unreal as u, sys, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root.name=='RainCity2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
sys.path.insert(0,str(root/'Tools'))
from nocturne import E,ROOT
folder=ROOT+'/Textures'
path=folder+'/T_RingGas96'
def volume():
 if E.does_asset_exist(path):
  tex=u.load_asset(path)
 else:
  src=root/'Tools/nocturne_sources/T_RingGas96.dds'
  assert hashlib.sha256(src.read_bytes()[148:]).hexdigest()=='3AACCD71951D1F4026686FEB38DC58F703B08D7EE585244E38AF9CC90C87489D'.lower()
  task=u.AssetImportTask()
  for key,value in dict(filename=str(src),destination_path=folder,automated=True,save=False,replace_existing=False).items():
   task.set_editor_property(key,value)
  u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
  imported=task.get_objects()
  print('RING imported',imported)
  assert len(imported)==1 and isinstance(imported[0],u.VolumeTexture)
  tex=imported[0]
  assert tex.get_path_name().split('.')[0]==path
  for k,v in [('srgb',False),('compression_settings',u.TextureCompressionSettings.TC_GRAYSCALE),('mip_gen_settings',u.TextureMipGenSettings.TMGS_NO_MIPMAPS),('never_stream',True),('filter',u.TextureFilter.TF_BILINEAR)]:
   tex.set_editor_property(k,v)
  assert E.save_loaded_asset(tex,False)
 assert isinstance(tex,u.VolumeTexture) and not tex.get_editor_property('srgb')
 assert tex.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_GRAYSCALE
 print('RING volume',tex.get_path_name())
 return tex
