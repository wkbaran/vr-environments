from pathlib import Path
import runpy,unreal as u
p=Path(__file__).resolve().parents[1]
assert not any((p/'Content'/k).exists() for k in ('PrivateLinen','CyberpunkUrbanEssentials','CitySampleBuildings','BenchTableProps'))
runpy.run_path(str(p/'Tools/probes.py'))
runpy.run_path(str(p/'Tools/surfaces.py'),init_globals={'subset':['Glass','Tea','Lens']})
