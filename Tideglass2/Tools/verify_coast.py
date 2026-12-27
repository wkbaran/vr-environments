"""Check an actual persisted review and compare with the untouched V3 baseline."""
from pathlib import Path
import ast,hashlib,json,math,re,sys
import squall
root=Path(__file__).resolve().parents[1]
tag=sys.argv[1]
assert tag.isalnum()
out=root/'Review'/tag
base=root/'Review/Baseline'
def actors(folder):
 records={}
 for line in (folder/'scene.txt').read_text().splitlines():
  name,v,r=ast.literal_eval(line)
  assert name not in records,name
  records[name]=(v.split('{')[1],r.split('{')[1])
 return records
a=actors(base);b=actors(out)
assert all(a[k]==b[k] for k in a),[k for k in a if b.get(k)!=a[k]]
shore={'Salt coast | '+k for k in ('Littoral','WindGarden','Eaves')}
land={'Coast | '+k for k in ('Banks','Talus','Thrift','Upland')}
lights={'Canopy | Downlight %02d'%i for i in range(1,7)}
patches={f'Surf | {i}{j}' for i in range(8) for j in range(8) if (i,j)!=(3,3)}
tiled='Surf | 00' in b
grove={}
if 'Grove | 31' in b:
 for piece in json.loads((root/'Art/Canopy/pieces.json').read_text()):
  name=piece['name']
  key='Canopy' if name=='SM_Grove_34' else 'Grove | '+name[-2:]
  grove[key]=name
  assert b[key]==b['Canopy']

assert set(b)-set(a)==shore|land|lights|(patches if tiled else set())|(set(grove)-{'Canopy'})
if tiled:assert all(b[key]==b['Sound'] for key in patches)
sites=json.loads((root/'Art/villa_layout.json').read_text())
units=[v for v in sites if v[-1]!=1]
annexes=[v for v in sites if v[-1]==1]
assert len(units)==4 and len(annexes)==2
assert units[0][2]>units[2][2]>units[3][2] and units[1][2]>units[0][2]+7
# Project the room centres from the fixed couch. Include a conservative
# footprint radius so the study's closest corner stays clear of the perch.
def bearing(site):
 return math.degrees(math.atan2(site[1]-.11,site[0]+1.83))
study,lookout=annexes
def clearance(site):
 return math.hypot(site[0]+1.83,site[1]-.11)-.5*math.hypot(*site[4:6])
assert clearance(study)>clearance(units[0])
assert bearing(study)+8<bearing(units[0])
assert all(bearing(a)<bearing(b) for a,b in zip(units,units[1:]))
assert study[2]>units[0][2]+units[0][6]+3.14
assert abs(bearing(lookout)-bearing(units[1]))<4 and lookout[2]>units[1][2]+units[1][6]+3.14
assert (out/'done.txt').exists()
import tides
current=(out/'SoundHQ_WORLD_POSITION_OFFSET.usf').read_text().strip()==tides.wpo.strip()
if (out/'meshes.txt').exists():
 assert current,'The reloaded map has lost the tidal wave graph'
 meshes=dict(line.rsplit(' ',1) for line in (out/'meshes.txt').read_text().splitlines())
 # Resolve visibility variants to their original role.
 for key,label in {"Skyport":"Cliff galleries","HeadlandHQ":"Headland","Banks":"Coast | Banks","Upland":"Coast | Upland","Residences":"Habitat","Buttresses":"Salt coast | Eaves","Foreshore":"Salt coast | WindGarden","Thrift":"Coast | Thrift","CanopyShared":"Canopy"}.items():
  if meshes.get(label)==f'/Game/Tideglass2/Visible/SM_View{key}.SM_View{key}':
   base='/Game/TideglassV3' if key=='HeadlandHQ' else '/Game/Tideglass2/Villas'
   meshes[label]=f'{base}/SM_{key}.SM_{key}'
 for key in ('Banks','Talus','Thrift','Upland'):
  assert meshes['Coast | '+key].endswith('/SM_'+key+'.SM_'+key)
 shared=meshes['Sound'].endswith('/SM_ShelfShared.SM_ShelfShared')
 if tiled:
  for key in patches:
   name='SM_Surf_'+key[-2:]
   assert meshes[key]==f'/Game/Tideglass2/Shelf/{name}.{name}'
  assert meshes['Sound']=='/Game/Tideglass2/Shelf/SM_Surf_33.SM_Surf_33'
 if grove:
  for label,name in grove.items():assert meshes[label]==f'/Game/Tideglass2/Canopy/{name}.{name}'
 elif tiled or shared:assert meshes['Canopy']=='/Game/Tideglass2/Villas/SM_CanopyShared.SM_CanopyShared'
 for actor,mesh in {'Habitat':'Residences','Cliff galleries':'Skyport','Glazing':'LanternGlass','Winter gardens':'PerchVase','Western ferns':'PerchFerns','Salt coast | Eaves':'Buttresses','Salt coast | WindGarden':'Foreshore','Sound':'ShelfShared' if shared else 'TidalShelf','Spindrift':'SpindriftHQ'}.items():
  if tiled and actor=='Sound':continue
  assert meshes[actor]==f'/Game/Tideglass2/Villas/SM_{mesh}.SM_{mesh}',actor
 if tag.startswith('Villas'):
  assert (root/'Tools/Villas.usf').read_text().strip() in (out/'Villas.usf').read_text()
  assert len({hashlib.sha256((out/f'WaveEdge{i}.png').read_bytes()).digest() for i in range(10)})==10
if current:
 for key in ('Residences','Skyport','LanternGlass','Buttresses','PerchFerns','PerchVase','Foreshore','TidalShelf','SpindriftHQ'):
  assert (root/f'Content/Tideglass2/Villas/SM_{key}.uasset').stat().st_size>1000,key
 for key,(emissive,offset) in tides.graphs.items():
  assert (out/(key+'_EMISSIVE_COLOR.usf')).read_text().strip()==emissive.strip(),key
  assert (out/(key+'_WORLD_POSITION_OFFSET.usf')).read_text().strip()==offset.strip(),key
for key,code in squall.materials.items():
 if current and key in tides.graphs:continue
 if key in ('Littoral','WindGarden','Eaves'):
  assert (root/('Content/Tideglass2/Shore/M_'+key+'.uasset')).stat().st_size>1000
  continue
 assert (out/(key+'_EMISSIVE_COLOR.usf')).read_text().strip()==code.strip(),key
if not current:
 assert (out/'SpindriftHQ_WORLD_POSITION_OFFSET.usf').read_text().strip()==squall.spray_wpo.strip()
for name in ('SoundHQ','HeadlandHQ','CanopyHQ'):
 if name=='SoundHQ' and current:continue
 f=name+'_WORLD_POSITION_OFFSET.usf'
 expected=squall.botany['canopy'] if name=='CanopyHQ' else (base/f).read_text()
 if name=='HeadlandHQ':
  expected=expected.split('float2 coastXY=')[0]+(root/'Tools/CrestOffset.usf').read_text()
 assert (out/f).read_text().strip()==expected.strip(),name
if 'meshes' in globals():
 assert meshes['Perch Fern'].endswith('SM_Tendrils.SM_Tendrils')
 assert meshes['Perch Throw'].endswith('SM_Wool.SM_Wool')
 for part in ('Glow','Stone','Timber','Metal'):
  assert meshes['Perch '+part].endswith(f'SM_Cove{part}.SM_Cove{part}')
 if tag.startswith('VillasCapeRoofFire'):
  for part in ('Ember','Charcoal'):
   assert meshes['Perch '+part].endswith(f'SM_Fire{part}.SM_Fire{part}')
  assert (out/'Hearth.png').read_bytes()!=(out/'HearthB.png').read_bytes()
 if tag.startswith('VillasRain'):
  for shot in ['Vine','Leaves','Fern','Study']:
   assert (out/(shot+'.png')).read_bytes()!=(out/(shot+'Later.png')).read_bytes(),shot
for name in ['Seat','Homes','Station','Surf','Island','SeatLater','Wave1','Wave2','Wave3','Left','Right','Rail','Runoff','RunoffB']:
 f=out/(name+'.png')
 assert f.stat().st_size>10000,name
assert (out/'Seat.png').read_bytes()!=(out/'SeatLater.png').read_bytes()
assert len({hashlib.sha256((out/f'Wave{i}.png').read_bytes()).digest() for i in (1,2,3)})==3
layout=json.loads((root/'Art/perch_layout.json').read_text())
assert layout['views'][0]==[-183,11,18,-80,78]
assert layout==json.loads((root/'Tools/perch_layout.json').read_text())
header=(root/'Plugins/TerraceMotion/Source/TerraceMotion/Private/TideglassPerch.generated.inl').read_text()
assert '{-183,11,18,-80,78}' in header
for log in [root/'Saved'/(tag+'.log'),root/'Saved/movement.log']:
 data=log.read_text(errors='replace')
 assert not re.search('Failed to compile Material|LogShaderCompilers: Error|LogPython: Error|Fatal error|LogMaterial: Error|Failed to compile global',data,re.I),log
 if 'movement' in log.name:assert 'PERCH TEST COMPLETE failures=0' in data
 elif tag.startswith('Villas'):
  samples=re.findall(r'REVIEW TIME WaveEdge(\d+) ([0-9.]+)',data)
  assert [int(i) for i,_ in samples]==list(range(10)),samples
  clock=[float(t) for _,t in samples]
  assert all(b>a for a,b in zip(clock,clock[1:])),clock
  print('Ten distinct surf frames over %.2f s of world time.'%(clock[-1]-clock[0]))
print('Verified',len(a),'original transforms, four homes, two annexes, slope and rock meshes, V3 view, shaders, distinct captures and movement.')
