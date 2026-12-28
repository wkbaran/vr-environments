"""Produce a provenance record from the verified source downloads and runtime images."""
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parents[1];d=root.parent/'AssetLibrary/Cache/Solenne68'
files={};records=[]
for group in ['models','textures']:
 p=root/('Saved/'+group+'.json')
 if p.exists():files.update(json.loads(p.read_text()))
dst=root/'Art/Finishes.json'
if dst.exists():
 for row in json.loads(dst.read_text())['sources']:files.setdefault(row['id'],row)
for tag in ['brass_vase_02','ceramic_vase_02','throw_pillows_01','potted_plant_01','potted_plant_04','white_marble','wool_boucle']:
 src=d/tag
 if tag not in files:
  import urllib.request as u
  meta=src/'asset.json'
  if not meta.exists():
   req=u.Request('https://api.polyhaven.com/info/'+tag,headers={'User-Agent':'MeridianVR/1.0 personal architectural asset study'})
   with u.urlopen(req,timeout=16) as res:meta.write_bytes(res.read())
  files[tag]=json.loads(meta.read_text())
 metadata=files[tag]
 rows=[]
 for f in [src/'manifest.json',src/'model.json']:
  if f.exists():rows.extend(json.loads(f.read_text()))
 assert rows
 for item in rows:
  assert hashlib.sha256((src/item['file']).read_bytes()).hexdigest()==item['sha256']
 records.append(dict(id=tag,name=metadata['name'],authors=metadata['authors'],url='https://polyhaven.com/a/'+tag,files=rows))
sources={rec['sha256']:rec for s in records for rec in s['files']}
for f in (root/'Art/Maps').glob('*.jpg'):
 dig=hashlib.sha256(f.read_bytes()).hexdigest()
 if dig in sources:sources[dig]['destination']='Art/Maps/'+f.name
assert sum(1 for r in sources.values() if 'destination' in r)==24
dst.write_text(json.dumps(dict(license='CC0-1.0',license_url='https://polyhaven.com/license',sources=records),indent=2,ensure_ascii=False),encoding='utf8')
print('Verified 7 source sets, 24 assigned textures')
for rec in records:print(rec['id'],list(rec['authors']))
