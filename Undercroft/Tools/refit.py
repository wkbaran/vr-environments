# Run in clean background Blender, preserving all other exchange files.
from pathlib import Path
tools=Path(__file__).parent
shell=(tools/'highbay.py').read_text(encoding='utf-8-sig')
exec(shell[:shell.index('# Cross members')])
source=(tools/'lastmile.py').read_text(encoding='utf-8-sig')
exec(source[source.index('def rubber('):source.index('meter=src[')])
assert set(stats)=={'HighBay','TraceBench'}
for name,rec in stats.items():
 old=manifest['assets'][name]
 assert rec['slots']==old['slots'] and rec['tris']==old['tris'],(name,old,rec)
 assert max(abs(x-y) for x,y in zip(old['size'],rec['size']))<.0001
manifest['assets'].update(stats)
(out/'kit.json').write_text(json.dumps(manifest,indent=1))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/Refit.blend'),compress=True)
print('REFIT_OK',stats)
