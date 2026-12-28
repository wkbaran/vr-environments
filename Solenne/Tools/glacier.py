"""Fitted millwork, flush door, and independent shelf pieces in metres. Blender factory startup."""
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'AssetLibrary/Meridian'
src=(p/'kit.py').read_text(encoding='utf-8-sig').split("for src in ['district'")[0]
src=src.replace('root=Path(__file__).resolve().parent','root=p').replace('materials={k:color',"""materials.update(Ceramic='b0ccda',Lagoon='15445a',IceLine='78ddee',Midnight='213143',Bronze='cc8959')
materials={k:color""")
exec(src)
out=p.parents[1]/'Solenne/Art/Glacier';out.mkdir(exist_ok=True,parents=True)
def panel(mat,x,y,z,w,h,d,r,sign=1):
 # Rounded extrusion bevels in the XZ plane.
 batch=batches[mat];last=None
 for depth,inset in [(0,.002),(.003,0),(d-.003,0),(d-.001,.001),(d,.003)]:
  row=[]
  for i,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
   for j in range(7):
    a=(i+j/6)*pi*.5
    row.append(batch.point((x+sx*(w*.5-r)+(r-inset)*cos(a),y+sign*depth,z+sz*(h*.5-r)+(r-inset)*sin(a))))
  if sign>0:row.reverse()
  if last is None:batch.face(*row[::-1])
  else:batch.connect(last,row,True)
  last=row
 batch.face(*last)
# Entry, milky ceramic skin and asymmetrical inner pocket.
panel('Midnight',-1.51,-2.642,1.148,.914,2.145,.014,.061)
panel('Ceramic',-1.51,-2.634,1.153,.886,2.104,.014,.073)
panel('Lagoon',-1.151,-2.626,1.154,.109,1.949,.013,.047)
panel('Seal',-1.15,-2.618,1.129,.066,.686,.012,.032)
panel('Metal',-1.15,-2.611,1.123,.039,.509,.027,.018)
panel('IceLine',-1.15,-2.609,1.423,.018,.07,.011,.008)
panel('Lagoon',-1.802,-2.625,1.453,.19,.61,.012,.062)
for x,w in [(-2.261,.468),(-.686,.634)]:
 panel('Lagoon',x,-2.805,1.463,w,2.896,.024,.043)
 panel('Midnight',x,-2.784,1.464,w-.025,2.864,.01,.055)
panel('Lagoon',-1.51,-2.801,2.629,1.05,.585,.024,.05)
# Slim task light and twin service slots above the portal.
panel('IceLine',-1.51,-2.78,2.39,.63,.014,.011,.006)
for i in range(4):panel('Seal',-1.51,-2.781,2.59+.036*i,.75,.017,.013,.007)
# Replacement rounded cabinetry fronts with recessed edge pulls.
for j in range(6):
 x=-3.988+j*.508
 panel('Lagoon',x,1.644,.402,.505,.662,.014,.038,-1)
 panel('Ceramic' if j not in (1,2) else 'Lagoon',x,1.637,.403,.493,.639,.016,.036,-1)
 panel('Midnight',x,1.623,.607,.175,.037,.012,.016,-1)
 panel('Metal',x,1.614,.601,.13,.009,.008,.004,-1)
 if j in (1,2):
  for k in range(8):panel('Midnight',x,1.625,.245+k*.022,.328,.009,.009,.004,-1)
for i in range(3):
 box('Lagoon',-3.949,-2.21+i*1.11,.098,.033,1.085,.53,.011)
 block('Metal',-3.925,-2.21+i*1.11,.537,.022,.42,.009)
finish('Glacier')
# Mixed horizontal art folios. Covers, paper edges and spines have independent depths.
for j,(k,y,w,d,h,z,a) in enumerate([('Lagoon',0,.235,.176,.043,0,-.071),('Paper',-.014,.216,.157,.027,.043,.072),('Midnight',.018,.188,.133,.035,.07,-.15)]):
 box('Paper',0,y,z+.004,d-.008,w-.008,h-.008,.004,a,.001)
 for off in [0,h-.004]:box(k,0,y,z+off,d,w,.004,.004,a,.0007)
 box(k,d*.49,y+d*.49*sin(a),z,.009,w,h,.003,a,.001)
 box('Bronze',d*.52,y+d*.52*sin(a),z+h*.48,.005,w*.48,.003,.002,a,.0005)
finish('Octavo')
# Free-standing orbital desk calendar with enamel markers.
box('Midnight',0,0,0,.139,.196,.021,.026)
round_column('Metal',0,0,.021,.018,.049)
hoop('Metal',0,0,.159,.106,.005)
hoop('Lagoon',.004,0,.159,.085,.009)
tube('Lagoon',(-.019,0,.159),(.019,0,.159),.071,n=48)
for i in range(12):
 a=i*tau/12
 tube('Ceramic',(.018,.061*cos(a),.159+.061*sin(a)),(.021,.061*cos(a),.159+.061*sin(a)),.0034,n=8)
tube('Ceramic',(.021,0,.159),(.021,-.038,.186),.0027)
tube('Bronze',(.023,0,.159),(.023,.032,.173),.0038)
round_column('Bronze',.021,0,.153,.006,.012)
finish('Dial')
# Small lacquered keepsake case with offset brass catch.
box('Lagoon',0,0,0,.163,.223,.099,.023,.11,.008)
box('Metal',0,0,.099,.162,.22,.005,.023,.11,.001)
box('Lagoon',0,0,.104,.165,.224,.028,.023,.11,.004)
box('Bronze',.083,.009,.079,.008,.038,.033,.003,.11,.001)
finish('Coffer')
(out/'kit.json').write_text(json.dumps(stats,indent=2))
bpy.context.window.scene=scene
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Glacier.blend'),compress=True)
print(stats)
