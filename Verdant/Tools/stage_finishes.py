"""Stage local, pinned CC0 maps for UE. Use the AssetLibrary cache or give its path."""
import os,sys,subprocess,zipfile,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
cache=Path(sys.argv[1]) if len(sys.argv)>1 else Path(os.environ.get('VR_ASSET_CACHE') or root.parent/'AssetLibrary/Cache')
out=root/'Saved/Finishes'
out.mkdir(exist_ok=True,parents=True)
log={}
def resize(src,name,size):
 target=out/(name+'.png')
 subprocess.run(['ffmpeg','-xerror','-v','error','-y','-i',str(src),'-vf',f'scale={size}:{size}:flags=lanczos,format=rgb24','-frames:v','1',str(target)],check=True)
 log[name]=[src.name,hashlib.sha256(src.read_bytes()).hexdigest(),size]
for key,token,stem,size in [('ambientcg-wood067-4k@1','Wood067','Board',2048),('ambientcg-fabric026-8k@1','Fabric026','Basket',2048)]:
 for role in ['Color','Roughness','NormalDX']:
  resize(next((cache/key).glob(token+'*_'+role+'.png')),'T_'+stem+'_'+role,size)
for key,token in [('polyhaven-fern-02-4k@1','fern_02'),('polyhaven-shrub-04-4k@1','shrub_04')]:
 with zipfile.ZipFile(cache/key/(token+'_4k.blend.zip')) as z:
  for role in (['nor_gl','rough'] if token=='fern_02' else ['nor_gl']):
   src=out/(token+'_'+role+'_4k.exr')
   src.write_bytes(z.read('textures/'+src.name))
   resize(src,'T_'+token+'_'+role,2048 if role=='nor_gl' else 1024)
# The model is shared. Only the local exported mesh and its three maps ship with Verdant.
key='polyhaven-rock-moss-set-01-4k@1'
archive=cache/key/'rock_moss_set_01_4k.blend.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='2eb434e948b03e82edeeab2ae82f0043ac9fea76491a6c546480cc2c36e60d52'
stone=root/'Saved/StoneSource'
stone.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(archive) as z:
 z.extract('rock_moss_set_01_4k.blend',stone)
 for role,ext,size in [('diff','jpg',2048),('rough','jpg',1024),('nor_gl','exr',2048)]:
  src=Path(z.extract('textures/rock_moss_set_01_'+role+'_4k.'+ext,stone))
  resize(src,'T_Cascade_'+role,size)
(out/'recipe.json').write_text(json.dumps(log,indent=2))
print('Staged',len(log),'maps',out)
