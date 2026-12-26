"""Generate Verdant in a separate Blender scene. Dimensions in metres, +Y to viewer right."""
import bpy,math,json,random,runpy
from pathlib import Path
from math import tau,pi,sin,cos
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Exchange'
out.mkdir(exist_ok=True,parents=True)
runpy.run_path(str(root/'Tools/patina.py'))['generate'](out/'T_Patina.tga')
scene=bpy.data.scenes.new('Verdant')
rng=random.Random(2912)
rand=rng.uniform
choice=rng.choice
layout=runpy.run_path(str(root/'Tools/layout.py'))
materials=dict(Timber=(.23,.097,.037),Metal=(.23,.14,.072),Seal=(.009,.014,.015),Stone=(.048,.055,.054),Linen=(.25,.32,.31),Pillow=(.34,.39,.38),Twill=(.085,.14,.155),Pot=(.255,.48,.37),Tea=(.186,.221,.026),Pages=(.57,.42,.25),Oxide=(.24,.056,.026),Glow=(1,.42,.12),Glass=(.12,.24,.23),Pane=(.24,.37,.42),Sky=(.19,.35,.39),Core=(.016,.042,.047),Rib=(.042,.077,.079),Slab=(.095,.128,.115),Chasm=(.022,.035,.032),Leaf=(.043,.123,.045),Shade=(.016,.058,.028),Lime=(.115,.204,.065),Trunk=(.064,.047,.025),Amber=(1,.46,.14),Ivory=(.57,.78,.68),Water=(.22,.48,.49),Mist=(.3,.52,.54),Shuttle=(.19,.235,.22))
def source(file):exec((root/'Tools'/file).read_text(encoding='utf8'),globals())
materials.update(Crown=(.04,.112,.048),Suite=(.76,.31,.081),Beacon=(1,.49,.17))
materials.update(Hide=(.176,.052,.025),Thread=(.51,.34,.17),Brass=(.62,.34,.127),Creeper=(.035,.158,.048),Throw=(.25,.32,.31))
materials.update(Foothill=(.025,.056,.058),Range=(.043,.087,.093),Divide=(.061,.124,.135),Spray=(.32,.45,.46))
materials.update(Atrium=(.014,.035,.035))
materials.update(Loggia=(.035,.048,.046),Lantern=(.94,.52,.17),Lift=(.52,.29,.14))
materials.update(Porcelain=(.056,.122,.109),ReadWashi=(.82,.52,.26))
materials.update(Banyan=(.119,.085,.049),Pool=(.036,.111,.112))
materials.update(CascadeRock=(.094,.102,.074))
materials.update(CrownLight=(1,.40,.16))
materials.update(Liana=(.044,.117,.026))
materials.update(Drizzle=(.26,.44,.56))
source('vine_bend.py')
source('shapes.py')
source('lianas.py')
source('riverstones.py')
source('handcraft.py')
source('upholstery.py')
source('fig.py')
source('grove.py')
source('heavy_vines.py')
source('canopy.py')
source('terraces.py')
# Right-angle glazing with a low shoe and recessed reveal.
B('Stone',-2.225,-.4,-.17,4.6,5.03,.166)
for j in range(14):B('Timber',-2.225,-2.675+.35*j,-.031,4.45,.348,.031)
B('Stone',-2.21,-.4,3.02,4.72,5.15,.18)
for j in range(17):B('Timber',-2.23,-2.7+j*.286,2.99,4.26,.283,.03)
for x,y,w,d in [(-4.5,-.4,.1,5.1),(-2.23,-2.90,4.65,.1),(-2.83,2.10,3.46,.1)]:
 B('Stone',x,y,0,w,d,3.03)
for z,h in [(0,.096),(2.895,.119)]:
 B('Metal',-.035,-.4,z,.158,4.96,h)
 B('Metal',-.59,2.021,z,1.19,.154,h)
for x,y,w,d in [(0,2.05,.093,.093),(0,-1.19,.058,.091),(0,-2.82,.11,.12),(-1.12,2.05,.125,.12)]:
 B('Seal',x,y,.07,w,d,2.88)
 B('Metal',x-.018,y,.094,w*.87,d*.76,2.802)
for y,d in [(-2.0,1.61),(.43,3.23)]:B('Glass',.019,y,.093,.038,d,2.803)
B('Glass',-.55,2.069,.093,1.1,.038,2.803)
p=batches['Pane']
for u0,u1,side in [(-2.81,2.05,False),(-1.1,0,True)]:
 p.face(*(p.point((t,2.09,z) if side else (.040,t,z),((t-u0)/3.95,(2.9-z)/2.81)) for t,z in [(u0,2.9),(u1,2.9),(u1,.094),(u0,.094)]))
# Furniture stays below the sight line.
for x,y,z,w,d,h in layout['solids'][:3]:
 x,y,w,d,h=[a/100 for a in (x,y,w,d,h)]
 B('Seal',x,y,0,w-.09,d-.09,.17)
 B('Timber',x,y,.16,w,d,.15,.043,.009)
 B('Metal',x,y,.295,w+.003,d+.003,.012,.035,.003)
 upholstery(x,y,w,d,h)
B('Timber',-2.68,-.58,.05,.107,2.01,.84,.022)
for i in range(5):B('Metal',-2.737,-1.35+.386*i,.129,.006,.008,.68,.003,.001)
B('Twill',-2.57,-.58,.397,.09,1.99,.493,.044,.032)
oval('Pillow',0,0,0,.201,.257,.103,.51,.011)
x,y=-1.34,.03
B('Metal',x,y,0,.363,.826,.048,.11)
B('Timber',x,y,.047,.291,.724,.351,.102)
B('Stone',x,y,.393,.56,1.08,.0515,.091,.008)
B('Metal',x,y,.39,.554,1.074,.009,.089,.003)
X,Y,top=x,y-.006,.4445
source('tea.py')
# Slatted walnut entry and the warm library.
for i in range(17):
 B('Timber',-4.181,-2.745+i*.195,.007,.447,.19,2.982,.007)
 B('Metal',-3.955,-2.81+i*.195,.241,.018,.016,2.51)
B('Timber',-2.70,2.028,0,3.16,.044,2.99)
B('Timber',-2.70,1.87,0,3.16,.356,.677)
for x in [-4.24,-3.31,-2.27,-1.16]:B('Stone',x,1.87,.626,.046,.351,2.364)
for i in range(5):
 z=.68+.468*i
 B('Timber',-2.707,1.858,z,3.14,.336,.043)
 B('Glow',-2.68,1.795,z+.448,3.06,.012,.014)
 # Reserve the side of each bay for tall ceramics and the window reading light.
 for bay,mid in enumerate([-3.84,-2.923,-1.90]):
  start=(-4.147,-3.17,-2.131)[bay]
  accessory=(-3.545,-2.539,-1.50)[bay]
  for k in range(rng.randint(3,9)):
   xx=start+.046*k;h=rand(.155,.313)
   style=choice(['Metal','Twill','Oxide','Seal','Linen'])
   if bay==2 and i==0:
    if k>=5:continue
    xx=-1.772+.046*k
   depth=.156+.016*sin(k*17+mid)
   B('Pages',xx,1.789+depth*.5,z+.049,.035,depth,h-.011,.002,.001)
   for side in [-1,1]:B(style,xx+.019*side,1.784+depth*.5,z+.044,.0035,depth+.009,h,.001,.0006)
   B(style,xx,1.786,z+.044,.043,.012,h,.005,.001)
   if k%3!=1:B('Brass',xx,1.7794,z+.044+h*.60,.021,.001,.015,.0005,.0002)
   for t in [.025,.039,h-.037]:B('Brass',xx,1.779,z+.044+t,.042,.002,.002,.0006,.00035)
  if (bay==2 and i in (0,1,2,4)) or (bay==1 and i in (2,4)) or (bay==0 and i==4):continue
  if (i+int(-mid*10))%3==0:
   oval('Pot',accessory,1.85,z+.128,.078,.078,.085)
   round_column('Pot',accessory,1.85,z+.197,.033,.047,.038,24)
  elif (i+int(-mid*10))%3==1:
   for j,m in enumerate(['Oxide','Seal','Metal']):
    B(m,accessory+.009*j,1.858,z+.043+.04*j,.21,.17,.04)
B('Stone',-.73,-2.67,0,1.46,.36,.81)
source('fixtures.py')
source('details.py')
garden_points=[]
source('valley.py')
source('galleries.py')
source('rainforest.py')
source('west_court.py')
source('garden_orbs.py')
source('valley_rain.py')
print('VINE STATS',counts,'GROVE',growth)
(out/'vine_dimensions.json').write_text(json.dumps(heavy_stats))
print('MATURE VINES',len(heavy_stats))
stats={}
window=bpy.context.window
oldscene=window.scene
window.scene=scene
try:
 for name,batch in batches.items():
  if batch.v:
   ob,_=batch.object()
   export(ob,name)
 (root/'Art').mkdir(exist_ok=True)
 bpy.data.libraries.write(str(root/'Art/Verdant.blend'),{scene},fake_user=True,compress=True)
 (out/'scene.json').write_text(json.dumps(dict(materials=materials,stats=stats),indent=2))
 runpy.run_path(str(root/'Tools/bake_windows.py'),run_name='__main__')
 print('Verdant export',len(stats),sum(s['triangles'] for s in stats.values()))
finally:window.scene=oldscene
