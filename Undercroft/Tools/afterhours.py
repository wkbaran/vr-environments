"""Generate just the three new modules. Keep the original imports available."""
from pathlib import Path
exec(Path(__file__).with_name('district_pass.py').read_text(encoding='utf-8-sig').split('# Mount the breaker')[0])
def source(name):return (p/'Tools'/(name+'.py')).read_text(encoding='utf-8-sig')
desk=source('joinery')
exec(desk[desk.index('def plate('):desk.index('# Preserve partition')])
exec(desk[desk.index('# Small repaired workstation'):desk.index('# Silk legends')])
finish('TradingPC')
# Match the existing door profiles. Use the six unused dispatch slips and one shopping list.
fridge=source('relay')
exec(fridge[fridge.index("soft('Enamel',0,0,0,.604"):fridge.index('for i in range(7):',fridge.index("soft('Enamel',0,0,0,.604"))])
paper=source('lineworks')
exec(paper[paper.index('# Keep the shared planar'):paper.index('# +X face')])
for j,(idx,y,z,w,a) in enumerate([(12,.196,1.491,.128,.096),(13,.023,1.355,.131,-.11),(11,-.130,1.522,.114,-.055),(2,.201,1.044,.147,-.069),(17,.007,.976,.135,.105),(16,-.132,.763,.115,-.136),(18,.134,.66,.125,.032)]):
 h=w*1.24
 printsheet(.3586,y,z,w,h,a,((idx%4)/4+.004,(idx//4)/5+.004,.242,.192),.006+.0012*j)
 py=y-.412*h*sin(a);pz=z+.412*h*cos(a)
 face('Steel',.3577,py,pz,.010,.0034)
 face(['Rust','Petrol','Metal'][j%3],.361,py,pz,.0095,.005)
finish('ColdLetters')
# Short, hooded marine wall lamp. Backplate sits at x=0, shade opens towards -X.
soft('Steel',0,0,-.078,.036,.119,.196,.011)
for z in [-.05,.089]:face('Metal',-.026,0,z,.007,.011)
sweep('Steel',[(0,0,.046),(-.128,0,.046),(-.16,0,.037),(-.177,0,.014),(-.18,0,-.03)],.017)
disc('Metal',-.18,0,-.058,.036,.047)
round_column('Steel',-.18,0,-.111,.144,.06,.048,24)
disc('Steel',-.18,0,-.12,.148,.012)
disc('Metal',-.18,0,-.125,.134,.006)
disc('Warm',-.18,0,-.277,.088,.155)
disc('Steel',-.18,0,-.283,.096,.015)
disc('Metal',-.18,0,-.208,.091,.006)
for j in range(4):
 a=j*pi/2+.7854
 disc('Steel',-.18+.088*cos(a),.088*sin(a),-.269,.005,.15)
finish('PorchLamp')
manifest['assets'].update(stats)
(out/'kit.json').write_text(json.dumps(manifest,indent=1))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/AfterHours.blend'),compress=True)
print('AFTER_HOURS',stats)
