"""Download selected CC0 models and material maps from the Poly Haven API."""
from pathlib import Path
import urllib.request as u,hashlib,json,sys,time
base=Path(__file__).resolve().parents[1];cache=base.parent/'AssetLibrary/Cache/Solenne68'
cache.mkdir(exist_ok=True)
def fetch(url):
 for attempt in range(2):
  try:
   with u.urlopen(u.Request(url,headers={'User-Agent':'MeridianVR/1.0 personal architectural asset study'}),timeout=28) as f:return f.read()
  except Exception:
   if attempt:raise
   time.sleep(1)
def get(tag,model=False):
 d=cache/tag;d.mkdir(exist_ok=True)
 f=d/'files.json'
 if not f.exists():f.write_bytes(fetch('https://api.polyhaven.com/files/'+tag))
 a=json.loads(f.read_text())
 print(tag,list(a),flush=True)
 if model:
  m=a['gltf']['2k']['gltf'];print(list(m['include']),flush=True)
  items=[(tag+'.gltf',m)]+list(m['include'].items())
  if tag=='potted_plant_01':items.append(('textures/leaves_alpha.jpg',a['leaves_alpha']['2k']['jpg']))
 else:
  items=[(tag+'_'+name+'.jpg',a[name]['4k' if name=='Diffuse' else '2k']['jpg']) for name in ['Diffuse','Rough','nor_gl'] if name in a]
 rec=[]
 for name,s in items:
  assert s['url'].startswith('https://dl.polyhaven.org/') and (d/name).resolve().is_relative_to(d.resolve())
  dst=d/name;dst.parent.mkdir(exist_ok=True)
  blob=dst.read_bytes() if dst.exists() else fetch(s['url'])
  assert len(blob)==s['size'] and hashlib.md5(blob).hexdigest()==s['md5']
  if not dst.exists():dst.write_bytes(blob)
  rec.append(dict(file=name,source=s['url'],sha256=hashlib.sha256(blob).hexdigest(),bytes=len(blob)))
 print(len(rec),'verified for',tag,flush=True)
 (d/('model.json' if items[0][0].endswith('gltf') else 'manifest.json')).write_text(json.dumps(rec,indent=2))
for tag in sys.argv[1:]:
 try:
  if tag not in ('white_marble','wool_boucle'):get(tag,True)
  if not tag.startswith('potted_'):get(tag)
 except Exception as e:print(tag,repr(e),flush=True);raise
