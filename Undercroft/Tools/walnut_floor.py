"""Refresh the floor assembly without regenerating other HighBay pieces."""
from pathlib import Path
import bpy
assert bpy.app.background
shell=Path(__file__).with_name('highbay.py').read_text(encoding='utf-8-sig')
exec(shell[:shell.index('# Cross members')])
assert set(stats)=={'HighBay'}
old=manifest['assets']['HighBay']
rec=stats['HighBay']
assert rec['slots']==old['slots'] and rec['tris']==old['tris']
assert max(abs(x-y) for x,y in zip(old['size'],rec['size']))<.0001
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/Galley/WalnutFloor.blend'),compress=True)
print('FLOOR_BUILT',rec)
