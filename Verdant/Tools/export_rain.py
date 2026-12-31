"""Blender background export of only the two-window weather mesh."""
import bpy,random,math
from pathlib import Path
from math import sin,cos
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Exchange'
out.mkdir(exist_ok=True,parents=True)
scene=bpy.data.scenes.new('Ravine rain')
bpy.context.window.scene=scene
materials={'Drizzle':(.26,.44,.56)}
stats={}
for src in ('shapes','handcraft','valley_rain'):
 exec((root/'Tools'/(src+'.py')).read_text(encoding='utf8'),globals())
ob,info=batches['Drizzle'].object()
assert info['triangles']==55776,info
export(ob,'Drizzle')
print('VERDANT RAIN',stats)
