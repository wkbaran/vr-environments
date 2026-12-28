"""Import the paired skyline and sign meshes without replacing an open level's dependencies."""
from pathlib import Path
import json,unreal as u
p=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==p
ctx=(p/'Tools/import_kit.py').read_text(encoding='utf-8-sig')
ctx=ctx[:ctx.index('for f in (root')].replace("out=root/'Art/Exchange'","out=root/'Art/Outlook'").replace("data=json.loads((out/'kit.json').read_text())","data=dict(assets=json.loads((out/'district.json').read_text()))").replace("'Meshes',opts","('District/Edition' if key=='Marquee' else 'District/Media'),opts")
ns=dict(__file__=str(p/'Tools/import_kit.py'))
exec(ctx,ns)

for name,spec in ns['data']['assets'].items():
 mesh=u.load_asset('/Game/Solenne/District/'+('Edition' if name=='Marquee' else 'Media')+'/SM_'+name)
 assert mesh.get_num_triangles(0)==spec['tris'],name
