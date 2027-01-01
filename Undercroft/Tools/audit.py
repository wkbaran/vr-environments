"""Traverse local game dependencies from the persisted level and dynamically resolved inputs."""
from pathlib import Path
import unreal as u
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
reg=u.AssetRegistryHelpers.get_asset_registry()
reg.wait_for_completion()
e=u.EditorAssetLibrary
opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
queue=['/Game/Retreat/V2/Nocturne/Audio/A_TerraceAir','/Game/Undercroft/Maps/L_Undercroft','/Game/Undercroft/Materials/M_UndercroftPanel']
queue.extend('/Game/'+f.relative_to(p/'Content').with_suffix('').as_posix() for f in (p/'Content/Retreat/Movement').glob('*.uasset'))
seen=set();missing=set()
for package in queue:
 if package in seen: continue
 seen.add(package)
 if not e.does_asset_exist(package):missing.add(package);continue
 for dep in reg.get_dependencies(package,opts) or []:
  key=str(dep)
  if key.startswith('/Game/'):queue.append(key)
print('LOCAL_AUDIT',len(seen),{k:sum(v.startswith('/Game/'+k+'/') for v in seen) for k in ['Solenne','BenchTableProps','PrivateLinen','CitySampleBuildings','CyberpunkUrbanEssentials','Retreat','Undercroft']},'missing',sorted(missing))
assert not missing and not any(x.startswith('/Game/Solenne/') for x in seen)
for k in ['TC_LandingTray','TC_LandingView']:
 assert '/Game/Undercroft/Optics/'+k in seen,k
for k in ['A_CanopyRain','A_Express','A_DuctedFan','A_Downpipe','A_Extractor','A_Chiller','A_EaveEast','A_EaveWest','A_Underpass','A_RainExterior','A_LateShift']:
 assert '/Game/Undercroft/Audio/'+k in seen,k
assert not any(k.split('/')[2] in ['PrivateLinen', 'CyberpunkUrbanEssentials', 'CitySampleBuildings', 'BenchTableProps'] for k in seen)
assert '/Game/Undercroft/Meshes/SM_Down' in seen
for k in ['ReturnDuct','BenchExtract','FeedLines','Dogleg','CableSwags','RiserCaps']:
 assert '/Game/Undercroft/Meshes/SM_'+k in seen
assert '/Game/Undercroft/Materials/Inspection/M_Glow' in seen
assert '/Game/Undercroft/Meshes/SM_RelayShell' not in seen
assert '/Game/Undercroft/Maps/LS_PatioLights' in seen
for name in ['NightNetwork','DispatchSlips','BayGuard','MarketDeck','NightSupper','QuaySupper','ShutterBay','WashLine0','WashLine1','WashLine2','GalleyFit','ZoneDials','PantryTray','GardenRack','ServicePanel','Gyoza','DryMugs','TagLamp','Supplies0','Supplies1','Supplies2','Supplies3','Mends','ServiceBoard','PlyLoft','TradingPC','PorchLamp','ColdLetters','Peripherals','Apron','LowerWard']:
 assert '/Game/Undercroft/Meshes/SM_'+name in seen,name
for name in ['NightNetwork','DispatchSlips','QuayMarket','Alloy_R','Flax_R','Twill_R','Pile_R','Walnut_R']:
 assert '/Game/Undercroft/Textures/T_'+name in seen,name
for name in ['Ply','QuayMarket','CabMetal','CabSeal','PorchLit','PorchDark','Guard','Road','NightNetwork','DispatchSlips']:
 assert '/Game/Undercroft/Materials/M_'+name in seen,name
import json
for key in json.loads((p/'Art/Exchange/district.json').read_text()):
 if key in ('ShopWalk','Sprays'):continue
 assert '/Game/Undercroft/Meshes/SM_'+key in seen,key
for old in ['Mezzanine','Console','Keys','ShopWalk','Viaduct','Pier','TrackWeb','Arcade','Cutout','Servers','Receiver','Stack','Tins','Parcels','SortBins','LineCar0','LineCar1','LineCar2']:
 assert '/Game/Undercroft/Meshes/SM_'+old not in seen,old
assert '/Game/Undercroft/Textures/T_OxideField' in seen
for k in ('Steel','Skin','Rust','Metal','Dark','Concrete'):
 assert '/Game/Undercroft/Materials/M_Outside'+k in seen,k
assert not any(x.startswith('/Game/PrivateABKit/') for x in seen)
assert '/Game/Undercroft/Textures/T_BottlePrint' in seen
for k in ['BayLights', 'CabinetEnds', 'CardCart', 'HungNotice', 'JoinedBay', 'Junctions', 'LockerThrow', 'PipeBands', 'ServiceDrain', 'SlottedRack', 'StairSconce']:
 assert '/Game/Undercroft/Entry/SM_'+k in seen,k
print('GRAPH_PASS')
