"""Restore Bay 17 shelf, drain, service sign and conduit connections. Background Blender only."""
from pathlib import Path
import os,sys
p=Path(__file__).resolve().parents[1]
source=Path(os.getenv('BAY_KIT',str(p.parent/'AssetLibrary/Meridian')))
def script(name):return (p/'Tools'/(name+'.py')).read_text(encoding='utf-8-sig')
exec(script('relay').split('# The stepped rear wall')[0].replace("root=p.parent/'AssetLibrary/Meridian'","root=source"))
out=p/'Art/Entry'
out.mkdir(exist_ok=True)
if os.getenv('BAY_SHELL_ONLY')=='1' or not (os.getenv('BAY_FIT_ONLY')=='1' or os.getenv('BAY_DETAIL_ONLY')=='1'):
 # Retain the high bay shell except for the old loose-ended bundle.
 high=script('highbay')
 shell=script('relay').split('# The stepped rear wall')[1].split("finish('RelayShell')")[0]
 shell='# The stepped rear wall'+shell
 exec(high[high.index('for a,c in [('):high.index('exec(shell)')])
 exec(shell[:shell.index('for j in range(5):\n y=-2.02')]+shell[shell.index('# Open bays'):])
 for x in [-5.94,-4.11,-2.17,-.135]:
  soft('Steel',x,-1.53,3.786,.214,.302,.218)
  for side in [-1,1]:
   for j in range(5):
    pipe('Metal',(x+side*.097,-1.63+j*.049,3.865),(x+side*.129,-1.63+j*.049,3.865),.021)
 for j in range(5):
  y=-1.63+j*.049
  for i,(start,end) in enumerate([(-5.94,-4.11),(-4.11,-2.17),(-2.17,-.135)]):
   cord('Seal' if j%4 else 'Rust',(start+.083,y,3.865),(end-.083,y,3.865),.135+i*.021+j*.019,.0125)
 exec(high[high.index('# Closing caps'):high.index("finish('HighBay')")])
 finish('JoinedBay')
 if os.getenv('BAY_SHELL_ONLY')=='1':
  print('Completed galley return',stats['JoinedBay'])
  sys.exit(0)
# The cabinet was left open above its 645 mm carcass to clear the sink.
# Return both ends to the underside of the worktop without filling the bowl.
for side in (-1,1):
 soft('Petrol',.005,side*1.771,.059,.651,.024,.757,.004)
 b('Timber',.326,side*1.771,.081,.012,.022,.733)
finish('CabinetEnds')

# Seat the feet within the bands, away from their exposed top/bottom planes.
for j in range(3):
 y=(j-1)*.118
 radius=.028+.01*j
 disc('Rust' if j==1 else 'Skin',0,y,0,radius,2.96)
 for z in (.19,1.66,2.67):
  disc('Metal',0,y,z,radius+.009,.056)
  b('Seal',(-.098-radius)/2,y,z+.012,.098-radius,.046,.032)
finish('PipeBands')

# A continuous notched board clears all four posts. The front angle stops
# between the posts and sits under the shelf, with no common end faces.
levels=(.12,.57,1.03,1.46,1.96,2.49)
for s in (-1,1):
 for q in (-1,1):
  b('Steel',s*.235,q*.955,0,.04,.04,2.62)
  for i in range(29):
   z=.05+.09*i
   b('Seal',s*.256,q*.955,z,.006,.012,.023)
for z in levels:
 wood=batches['Timber']
 outline=[(-.26,-.933),(-.213,-.933),(-.213,-.98),(.213,-.98),(.213,-.933),(.26,-.933),
          (.26,.933),(.213,.933),(.213,.98),(-.213,.98),(-.213,.933),(-.26,.933)]
 bot,top=[[wood.point((x,y,h)) for x,y in outline] for h in (z-.043,z)]
 wood.face(*bot[::-1]);wood.connect(bot,top,False);wood.face(*top)
 b('Steel',.257,0,z-.052,.024,1.869,.009)
 b('Steel',.265,0,z-.043,.008,1.869,.025)
finish('SlottedRack')

# Keep the approved throw folds on the seat. Ease the drape over the proud
# latch plates and bolt heads, whose outermost faces are 380 mm from centre.
def g(x):return math.exp(-x*x)
rnd=random.Random(9814)
def pt(i,j,L):
 v=j/54;t=i/80
 phase=35*v+2.3*sin(11*v+4*t)+3*t+1.18*sin(7*t+5*v)
 ridge=sum(h*g((v-c-s*t-.019*sin(13*t+c*24))/w)*g((t-q)/.39) for c,s,h,w,q in
  [(.23,.29,.047,.051,.34),(.5,-.51,.037,.039,.22),(.74,-.24,.064,.062,.49),(.79,.14,.028,.038,.56),(.14,.16,.035,.054,.78)])
 Z=.009+.007*(1+cos(phase))+.0035*(1+sin(phase*1.86+4*t))+.009*L+ridge
 a=min(1,max(0,(t-.54)/.145))*pi*.5
 y=(v-.5)*(.647+.036*sin(t*5))+.169*(t-.51)+.029*sin(9*t+2*v)+.016*cos(6*v)
 x=.227-.498*min(t,.54)/.54-(.069+Z)*sin(a)+(.021*sin(9*v)+.012*cos(16*v))*max(0,1.-2*t)
 z=-.062+(.069+Z)*cos(a)-max(t-.685,0)*(.552+.43*v+.117*sin(v*12)-.045*L+.024*sin(phase))
 return (x,y,z)
original_pt=pt
def pt(i,j,L):
 x,y,z=original_pt(i,j,L)
 t=min(1.,max(0.,(-z-.038)/.132))
 return x-.044*t*t*(3-2*t),y,z
points={}
def vertex(b,i,j,L):
 key=(b.name,i,j,L)
 if key not in points:points[key]=b.point(pt(i,j,L))
 return points[key]
for L in (0,1):
 for j in range(54):
  cloth=batches['Thread' if j in [2,4,50] else 'Petrol']
  for i in range(80):
   row=[vertex(cloth,i+dx,j+dy,L) for dx,dy in [(0,0),(1,0),(1,1),(0,1)]]
   cloth.face(*row[::-1],smooth=True)
 for j in [0,54]:path_tube('Petrol',[pt(i,j,L) for i in range(81)],.0045)
 for i in [0,80]:path_tube('Petrol',[pt(i,j,L) for j in range(55)],.0045)
 for j in range(0,54,2):
  x,y,z=pt(80,j,L)
  tube('Thread',(x,y,z),(x-.008,y+.004,z-rnd.uniform(.026,.042)),.0018,n=6)
for group in (batches['Thread'],batches['Petrol']):
 assert max(x for x,y,z in group.v if z<-.17)<-.384
finish('LockerThrow')
if os.getenv('BAY_FIT_ONLY')=='1':
 print('Completed clearance meshes')
 sys.exit(0)
# Reuse the hollow galley profile. The cart mug sits on the .654 m top shelf.
helpers=script('district_pass')
exec(helpers[helpers.index('def sweep('):helpers.index(' group.face(*ring)')+len(' group.face(*ring)')])
galley=script('galley')
exec(galley[galley.index('def turned'):galley.index('def plate')])
last=script('lastmile')
cart=last.split('# Cable strain relief on the power supplies and dented, well-used trolley')[1].split("cup(.037,-.173")[0]
exec(cart.replace('.141,.099,.121','.138,.099,.121').replace('.153,.141,.655','.1476,.141,.659').replace('.001,.188,.027','.0016,.16,.023'))
mug(.037,-.173,.654,'Enamel',pi/2)
finish('CardCart')
# Centre a short enclosed sconce on the stair backsplash between the two risers.
stair=last.split('# Sash, rain flashing and shelter under the upper stair landing')[1].split("finish('Understairs')")[0]
exec(stair.replace("b('Glow',1.59,-3.396,2.642,1.68,.117,.072)",""))
for x in (1.018,1.866):
 b('Steel',x,-3.55,2.614,.058,.176,.115)
soft('Steel',1.442,-3.451,2.604,1.036,.124,.137,.012)
b('Dark',1.442,-3.384,2.619,.943,.015,.105)
soft('Glow',1.442,-3.372,2.637,.876,.023,.066,.009)
b('Skin',1.442,-3.388,2.723,1.022,.091,.016)
for x in (.974,1.91):
 pipe('Metal',(x,-3.391,2.67),(x,-3.37,2.67),.009)
finish('StairSconce')
if os.getenv('BAY_DETAIL_ONLY')=='1':
 print('Completed cart and stair meshes')
 sys.exit(0)
# Centre each clamp foot vertically and seat the hose in a compression fitting.
for z in [.24,1.33,1.46,1.58,2.04,2.61,3.44]:
 disc('Skin',0,0,z,.092,.049)
 b('Metal',0,-.124,z+.008,.085,.098,.033)
 b('Steel',0,-.167,z-.014,.137,.021,.079)
 b('Metal',.091,0,z+.006,.032,.125,.037)
 for y in [-.048,.048]:face('Seal',.106,y,z+.024,.01,.009)
disc('Rust',0,0,0,.071,3.629)
disc('Seal',0,0,1.382,.084,.157)
for x,r,w,k in [(.068,.043,.045,'Steel'),(.103,.035,.027,'Metal'),(.127,.025,.025,'Seal')]:
 face(k,x,.004,1.432,r,w)
line('Petrol',[(.139,.004,1.432),(.17,.004,1.432),(.189,.006,1.428),(.204,.009,1.416),(.214,.014,1.398),(.22,.017,1.36),(.237,.032,1.11),(.24,.047,.91),(.226,.082,.64),(.219,.104,.49),(.223,.125,.395),(.246,.151,.27),(.25,.155,.178)],.018)
disc('Steel',.272,.172,0,.153,.204)
disc('Seal',.272,.172,.204,.138,.002)
disc('Wet',.272,.172,.207,.129,.001)
path_tube('Metal',[(.272+.143*cos(i*tau/40),.172+.143*sin(i*tau/40),.208) for i in range(40)],.006,8,True)
finish('ServiceDrain')
# Separate rim returns and recess the backing plate so the diffuser has a single visible face.
exec(high[high.index('# Cross members'):high.index("finish('SalvagedLights')")].replace('s*.106,.004,.218','s*.106,.004,.179').replace('s*.093,t*.092','s*.098,t*.085').replace('0,0,.049,.088,.023','0,0,.053,.088,.019').replace('.017,.091,.003,.004','.021,.091,.005,.010'))
finish('BayLights')
# Terminate each end of the two separate exterior runs in a bus box below the canopy.
for x,y,z in [(.33,-2.235,2.82),(.33,.69,2.82),(.49,-1.043,2.99),(.49,1.888,2.99)]:
 soft('Steel',x,y,z-.07,.304,.137,.147)
 b('Skin',x,y,z+.06,.092,.087,3.345-z-.06)
 for side in [-1,1]:disc('Metal',x+side*.107,y,z-.074,.013,.013)
for x,y,z in [(.33,-2.235,2.82),(.49,-1.043,2.99)]:
 for i in range(5):
  a=x-.119+.041*i
  cord('Rust' if i==1 else 'Seal',(a,y+.045,z),(a,y+2.886,z),.241+.042*i,.012)
  for v in [y+.063,y+2.868]:pipe('Skin',(a,v-.021,z-.006),(a,v+.021,z-.006),.017)
for y in [-1.89,1.467]:
 b('Steel',.22,y,3.258,.156,.117,.082)
# Paired terminal blocks for the loose ends over the repair bench.
for x,y,z,w in [(-5.685,-4.046,2.926,.217),(-2.76,-3.919,2.901,.26)]:
 b('Steel',x,y,z-.119,w,.394,.266)
 b('Skin',x,y+.199,z-.102,w-.021,.014,.234)
for x,y in [(1.031,-3.045),(1.096,.045)]:
 b('Steel',x,y,3.098,.169,.94,.105)
 for side in [-1,1]:b('Skin',x,y+.351*side,3.196,.061,.044,.15)
# Behind the notice the steel saddles grip the central post.
for z in [.353,.866]:
 b('Steel',1.012,3.193,z,.164,.076,.037)
 for x in [.936,1.088]:pipe('Metal',(x,3.14,z+.019),(x,3.168,z+.019),.012)
finish('Junctions')
# Move only the sign, trim and lettering in front of the existing vertical column.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(p/'Art/Exchange/SM_QuayReturns.fbx'),axis_forward='-Y',axis_up='Z',use_manual_orientation=True)
o=bpy.context.selected_objects[0]
print('SIGN',o.matrix_world,[m.name for m in o.data.materials])
count=0
for v in o.data.vertices:
 x,y,z=o.matrix_world@v.co
 if .55<x<1.39 and -3.765<y<-3.68 and .26<z<.96:
  v.co+=o.matrix_world.inverted().to_3x3()@Vector((.043,.576,0));count+=1
print('SIGN MOVED',count)
assert count>100
bpy.ops.export_scene.fbx(filepath=str(out/'SM_HungNotice.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
