"""Stage only the CC0 source files needed for a Tideglass2 rebuild."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
root=Path(__file__).resolve().parents[1]
cache=root.parent/'AssetLibrary/Cache'
def stage(key,digest,files):
 archive,= (cache/key).glob('*.zip')
 assert sha256(archive.read_bytes()).hexdigest()==digest
 with ZipFile(archive) as z:
  for name,rel in files.items():
   p=root/rel
   p.parent.mkdir(exist_ok=True,parents=True)
   data=z.read(name)
   if p.exists():
    assert data==p.read_bytes(),p
   else:p.write_bytes(data)
   print(rel,sha256(data).hexdigest())
stage('polyhaven-rock-moss-set-01-4k@1','2eb434e948b03e82edeeab2ae82f0043ac9fea76491a6c546480cc2c36e60d52',{
 'rock_moss_set_01_4k.blend':'Saved/StoneSource/rock_moss_set_01_4k.blend',
 'textures/rock_moss_set_01_diff_4k.jpg':'Art/T_Littoral.jpg'})
stage('polyhaven-mossy-rock-4k@1','2253faba15080cc76b624d137ed7be49287e21ef13867160de7ae4832b0d0a99',{
 'textures/mossy_rock_diff_4k.jpg':'Art/T_Fault.jpg'})
