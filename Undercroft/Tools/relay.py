"""Bay 17. Run in isolated background Blender. Metric module origins, X street, Y right."""
from pathlib import Path
p=Path(__file__).resolve().parents[1]
root=p.parent/'AssetLibrary/Meridian'
libsrc=(root/'kit.py').read_text(encoding='utf-8-sig').split("for src in ['district'")[0]
out=p/'Art/Exchange'

import json
manifest=json.loads((out/'kit.json').read_text())
exec(libsrc.replace("root=Path(__file__).resolve().parent","").replace("out=root/'Exchange'","").replace('materials={k:color(c) for k,c in materials.items()}',"materials=manifest['palette']"))
rng=random.Random(1718)
b=block
def soft(k,x,y,z,w,d,h,r=.016):box(k,x,y,z,w,d,h,r,bevel=r*.38,n=2)
def pipe(k,a,d,r,n=12):tube(k,a,d,r,n=n)
def disc(k,x,y,z,r,h):round_column(k,x,y,z,r,h,n=28)
def face(k,x,y,z,r,d):pipe(k,(x,y,z),(x+d,y,z),r,18)
def bar(k,x,y,z,w,d,h):b(k,x,y,z,w,d,h)
def bolt(x,y,z):
 face('Metal',x,y,z,.007,.005);b('Seal',x+.005,y,z-.0007,.001,.009,.0014)
def panel(x,y,z,w,h,k):
 soft(k,x,y,z,.041,w,h,.011)
 for side in (-1,1):
  for Z in (z+.026,z+h-.026):bolt(x+.021,y+side*(w/2-.024),Z)
def line(k,pts,r=.004):path_tube(k,pts,r,8)
def label(txt,x,y,z,size,k='Paper'):
 # Convert local font outlines to front plates, in the same coordinate convention as the steelwork.
 curve=bpy.data.curves.new('Letters','FONT');curve.body=txt;curve.size=size
 curve.align_x='CENTER';curve.resolution_u=3
 obj=bpy.data.objects.new('Type',curve);scene.collection.objects.link(obj);scene.view_layers[0].update()
 mesh=bpy.data.meshes.new_from_object(obj);group=batches[k]
 ids=[group.point((x,y-v.co.x,z+v.co.y)) for v in mesh.vertices]
 for t in mesh.polygons:
  if t.area>1e-10:group.face(*(ids[i] for i in reversed(t.vertices)))
 bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
def housing(x,y,z,w,d,h,k='Skin'):
 soft(k,x,y,z,w,d,h,.019);panel(x+w/2,y,z+.008,d-.016,h-.016,'Dark')
 for s in [-1,1]:
  for i in range(10):b('Seal',x-w*.33+i*w*.041,y+s*d/2,z+h*.33,.005,.003,h*.47)
def bottle(x,y,z,r,h,k):
 disc(k,x,y,z,r,h*.73);tube(k,(x,y,z+h*.73),(x,y,z+h*.9),r,r*.48,24)
 disc('Paper',x,y,z+h*.26,r+.0008,h*.31);disc('Seal',x,y,z+h*.9,r*.5,h*.1)
def cup(x,y,z,k):
 # Foot, belly, turned lip and a dark tea ring
 disc(k,x,y,z,.037,.084);disc('Tea',x,y,z+.084,.032,.001)
 hoop(k,x,y+.041,z+.048,.023,.005)
def rack(w,d,zs):
 for i in (-1,1):
  for j in (-1,1):
   b('Steel',i*(w/2-.025),j*(d/2-.025),0,.04,.04,zs[-1]+.13)
   for l in range(int(zs[-1]/.09)):b('Seal',i*w/2,j*(d/2-.025),.05+.09*l,.012,.012,.023)
 for z in zs:
  b('Timber',0,0,z-.043,w,d,.043);b('Steel',w/2,0,z-.049,.024,d,.031)
def bent(k,x,y,z,w,h,phase):
 m=batches[k];last=[]
 for i in range(19):
  row=[]
  for j in range(27):
   u=j/26;v=i/18
   a=sin(u*24+phase+.47*sin(v*3))+.4*sin(67*u+2*v)
   row.append(m.point((x+.022*a+.04*v**2,y+w*(u-.5)*(.79+.21*v),z-v*h+.022*sin(8*u+phase)*v)))
  if last:
   for j in range(26):m.face(last[j],row[j],row[j+1],last[j+1],smooth=True)
  last=row
# The stepped rear wall follows the old goods lift.
for x,y,w,d in [(-3,-.15,6,8.1),(-7.1,1.02,2.2,5.76)]:
 b('Concrete',x,y,-.24,w,d,.237);b('Concrete',x,y,4.07,w,d,.17)
for x,y,w,d in [(-4.1,3.995,8.22,.19),(-3,-4.295,6,.19),(-8.295,1.02,.19,5.78),(-6.095,-3.03,.19,2.34),(-7.1,-1.955,2.2,.19)]:
 # Close the stepped lift return against the slab behind the plank joints.
 # Leave the top of the kick plate and the ceiling datum unchanged.
 lap=.04 if y in (-1.955,-3.03) else 0.
 b('Concrete',x,y,-lap,w,d,4.07+lap)
 b('Steel',x,y,.01-lap,w+.067,d+.067,.15+lap)
 for i in range(1,4):b('Skin',x,y,i*1.01,w+.01,d+.01,.014)
for i in range(27):
 for j in range(5):
  x=-.79-1.63*j;y=-4.05+.30*i
  if j>=4 and y<-1.85:continue
  # Match the 5 mm plank joints at the lift return. Keep the wall edge at -5.998.
  short=j==3 and y<-1.85
  if short:x=(-5.998-4.8675)*.5
  b('Timber',x,y,-.003,1.1305 if short else 1.625,.297,.003)
for x,y,w,d in [(-1.99,-.55,2.43,2.99),(-5.03,1.46,1.74,1.89)]:
 soft('Rug',x,y,0,w,d,.009)
 for i in (-1,1):
  for j in [.04,.062,.12]:b('Thread',x,y+i*(d/2-j),.009,w-.09,.008,.001)
for x in [-.15,-2.17,-4.11,-6.04,-8.12]:
 y,d=(1.02,5.72) if x<-6.1 else (-.15,8.1)
 b('Steel',x,y,3.67,.115,d,.4)
 for z in [3.65,4.01]:b('Skin',x,y,z,.31,d,.046)
for x,y in [(-4.11,-1.94),(-4.96,2.75),(-.084,1.76),(-.084,-2.28)]:
 b('Steel',x,y,0,.21,.21,4.07)
 for z in [0,.14,2.92,3.57]:
  b('Skin',x,y,z,.288,.288,.096)
  for j in [-1,1]:face('Metal',x+.144,y+j*.083,z+.046,.019,.009)
 for i in range(3):pipe('Metal' if i==1 else 'Seal',(x+.12,y-.057+.053*i,.23),(x+.12,y-.057+.053*i,3.61),.019)
for j in range(7):
 y=-3.54+j*.112
 pipe(['Rust','Steel','Metal'][j%3],(-6,y,3.39),(0,y,3.39),.049)
 for x in [-5.3,-4.1,-2,-.28]:pipe('Skin',(x,y,3.39),(x+.052,y,3.39),.061)
for j in range(4):
 y=2.41+j*.22
 pipe('Skin',(-8.2,y,3.51),(0,y,3.51),.097)
 for x in range(-8,1):pipe('Steel',(x,y,3.51),(x+.047,y,3.51),.109)
for j in range(10):
 y=-2.02+j*.044
 for x in [-6,-4,-2]:cord('Seal' if j%4 else 'Rust',(x,y,3.59),(x+2,y+.04,3.59),rng.uniform(.14,.46),rng.uniform(.009,.022))
# Open bays under a deep lintel, 16 mm glass is independent from seals
b('Steel',0,-.15,3.21,.32,8.1,.86)
for y in [-4.14,-2.28,1.76,3.84]:
 b('Steel',0,y,0,.23,.13,3.27)
 b('Metal',-.121,y,.14,.018,.024,3.02)
for z,h in [(0,.15),(.149,.036),(3.12,.093),(2.77,.055)]:b('Steel',0,-.15,z,.225,8.09,h)
for y in [-3.19,-.26,2.8]:
 b('Skin',-.042,y,2.84,.14,1.47,.29)
 for j in range(5):b('Dark',-.12,y,2.86+.05*j,.02,1.34,.025)
finish('RelayShell')
for y,w in [(-3.21,1.81),(-.26,4.005),(2.8,2.06)]:b('Glass',.022,y,.155,.016,w,2.63)
finish('StormGlass')
# Bench steelwork and cork pad, pivot on floor, facing local +X.
rack(.72,3.06,[.18,.857])
b('Petrol',.127,.08,.857,.405,.87,.007)
for i in [-1,1]:
 b('Steel',-.32,1.45*i,.857,.054,.062,1.49)
 b('Steel',-.11,1.45*i,2.225,.48,.041,.054)
b('Steel',-.29,0,1.02,.042,2.88,1.15)
for n in range(11):
 for j in range(34):b('Seal',-.266,(j-16.5)*.082,1.09+n*.096,.009,.014,.019)
for z in [1.4,1.839,2.19]:b('Timber',-.145,0,z-.04,.33,2.93,.04)
b('Steel',.099,0,2.136,.195,2.86,.103)
for y in [-.72,.72]:b('Glow',.101,y,2.12,.158,1.34,.026)
finish('Trestle')
housing(0,0,.012,.255,.418,.223,'Enamel')
b('Seal',.155,-.053,.049,.022,.232,.153);b('Scope',.168,-.053,.061,.004,.214,.129)
for j in range(3):
 for i in range(2):
  y=.088+i*.047;z=.085+j*.048
  face('Skin',.15,y,z,.018,.024);face('Enamel',.174,y,z,.014,.002)
  b('Seal',.177,y,z,.001,.002,.013)
for i,k in enumerate(['Metal','Rust','Metal','Seal']):
 y=-.12+.077*i
 face(k,.15,y,.035,.012,.024)
 if i<2:line(k,[(.176,y,.035),(.24,y,.022),(.28,y+.053,.009),(.278,y+.217,.008),(.34,y+.302,.009)],.0045)
label('K-9   /   TRACE',.1486,.109,.199,.014)
finish('ScopeBox')
for j in range(4):
 for i in range(5):
  y=(i-2)*.126;z=.097*j;k=rng.choice(['Skin','Petrol','Steel','Rust'])
  x=rng.choice([0,0,0,.027,.051])
  soft(k,x,y,z,.182,.123,.094,.006)
  b('Seal',x+.094,y,z+.051,.01,.074,.014)
  b('Paper',x+.093,y,z+.016,.006,.069,.024)
  label('ABCD'[j]+' - 0'+str(i+1),x+.097,y,z+.022,.015,'Seal')
finish('SortBins')
# Open door controller. Power bus, terminal blocks, standoffs, QFP pins and cover.
soft('Steel',0,0,0,.228,.314,.021)
b('Leaf',0,0,.021,.205,.294,.004)
for y in [-.13,.13]:
 for x in [-.088,.088]:disc('Metal',x,y,.025,.006,.009)
for i in range(6):
 y=-.089+.027*i
 b('Enamel',-.078,y,.025,.028,.023,.021)
 disc('Steel',-.078,y,.046,.007,.001)
 disc('Skin',.062,y,.025,.012,.031)
 disc('Metal',.062,y,.056,.009,.001)
 for j in range(4):b('Metal',-.042,y+j*.004,.025,.041,.001,.0006)
for j in [-1,1]:
 b('Seal',.002,j*.053,.025,.052,.052,.008)
 for i in range(14):
  for s in [-1,1]:b('Metal',.002+s*.029,j*.053+(i-6.5)*.0034,.025,.009,.0018,.003)
for j in range(5):
 line(['Seal','Rust','Thread'][j%3],[(-.081,.092+.008*j,.028),(-.125,.133,.063+j*.007),(-.099,.168,.068),(-.048,.2,.024)],.003)
finish('Interlock')
# Meter lying on its boot, a probe and a bobbin
soft('Rust',0,0,0,.153,.089,.031)
b('Dark',0,0,.03,.14,.074,.004);b('Pot',-.04,0,.034,.042,.062,.003)
disc('Seal',.019,0,.034,.025,.009);soft('Skin',.019,0,.043,.039,.01,.009)
for j in range(13):disc('Paper',.019+.03*cos(j*.42),.03*sin(j*.42),.034,.0015,.001)
for i,k in enumerate(['Rust','Seal']):
 y=.015*(-1)**i;line(k,[(.06,y,.038),(.086,y,.043),(.114,y,.012),(.11,.093+i*.015,.005),(.006,.101+i*.009,.005)],.003)
 pipe(k,(.006,.101+i*.009,.006),(-.087,.103+i*.011,.006),.006);pipe('Metal',(-.087,.103+i*.011,.006),(-.119,.103+i*.012,.006),.002)
disc('Dark',.02,-.124,0,.037,.005);disc('Dark',.02,-.124,.061,.037,.005)
for j in range(14):disc('Skin',.02,-.124,.005+j*.004,.03,.0037)
finish('Meter')
housing(0,0,0,.19,.185,.112)
face('Metal',.116,.04,.059,.026,.021);b('Warm',.117,-.031,.049,.004,.062,.033)
pipe('Dark',(.11,.108,.038),(-.039,.108,.138),.017);pipe('Metal',(-.039,.108,.138),(-.119,.108,.188),.005)
cord('Seal',(.11,.108,.038),(.13,-.04,.029),.026,.005)
finish('Iron')

# A galley installed against the old lift return.
b('Steel',0,0,.059,.625,3.52,.76)
for i in range(6):
 y=(i-2.5)*.583
 soft('Enamel' if i!=2 else 'Rust',.322,y,.096,.043,.574,.697)
 b('Seal',.361,y,.712,.04,.173,.025)
b('Timber',0,0,.816,.706,3.58,.063)
for i in range(20):
 for j in range(5):
  b('Enamel' if rng.random()>.09 else 'Skin',-.315,(i-9.5)*.176,.89+j*.137,.019,.172,.132)
for i in range(4):
 b('Timber',-.17,1.29-.88*i,1.61,.36,.865,.56)
 for j in [-1,1]:
  b('Skin' if i==1 else 'Petrol',.023,1.29-.88*i+.215*j,1.63,.034,.42,.52)
  b('Metal',.047,1.29-.88*i+.039*j,1.67,.024,.015,.117)
 b('Glow',-.012,1.29-.88*i,1.59,.048,.702,.022)
soft('Skin',.029,-.16,.878,.462,.671,.022)
soft('Seal',.029,-.16,.899,.424,.622,.006)
line('Metal',[(-.24,-.19,.88),(-.24,-.19,1.138),(-.227,-.19,1.17),(-.199,-.19,1.182),(-.05,-.19,1.182),(-.031,-.19,1.153),(-.031,-.19,1.121)],.016)
soft('Dark',.02,.827,.879,.54,.69,.025)
for y in [.69,1.015]:disc('Steel',.02,y,.904,.118,.006)
disc('Rust',.02,.69,.91,.116,.122);disc('Metal',.02,.69,1.032,.119,.011);disc('Seal',.02,.69,1.043,.035,.025)
pipe('Seal',(.1,.69,.991),(.284,.79,.991),.014)
for i in range(6):disc('Paper' if i%2 else 'Pot',.132,-.756,.88+i*.016,.108,.016)
for i in range(5):bottle(-.172,-1.456+i*.153,.879,.033,rng.uniform(.14,.30),rng.choice(['Rust','Petrol','Pot']))
for i in [0,1,2]:cup(.13,-1.36+i*.16,.88,['Petrol','Pot','Paper'][i])
for j in range(5):
 y=.27+j*.145
 pipe('Metal',(-.248,y,1.464),(-.248,y,1.189),.009)
 oval('Skin',-.248,y,1.153,.016,.042,.071)
bent('Muslin',.375,-.87,.768,.38,.48,1.2)
finish('Galley')
soft('Enamel',0,0,0,.604,.727,1.701,.039)
for z,h,k in [(.067,1.12,'Enamel'),(1.2,.477,'Petrol')]:
 soft(k,.321,0,z,.074,.723,h,.022)
 b('Steel',.369,-.253,z+.103,.044,.029,.28)
for i in range(8):b('Seal',.307,0,.009+.006*i,.012,.56,.003)
for i in range(7):
 y=rng.uniform(-.16,.26);z=rng.uniform(.61,1.45)
 b('Paper',.361+i*.001,y,z,.002,.103,.135)
 face('Rust',.365+i*.001,y,z+.115,.014,.009)
 for j in range(6):b('Skin',.363+i*.001,y,z+.024+j*.011,.001,rng.uniform(.023,.083),.002)
finish('ColdStore')
rack(.52,1.96,[.12,.57,1.03,1.46,1.96,2.49])
finish('StockRack')
# A salvaged illuminated circuit diagram doubles as a memento display.
panel(0,0,0,1.54,.94,'Petrol')
label('MERIDIAN    /    NIGHT  SERVICES',.024,0,.803,.061)
for j in range(3):
 k=['Warm','Lit','Thread'][j];z=.29+.131*j
 line(k,[(.025,-.67,z),(.025,-.31,z),(.025,-.215,z+.094),(.025,.178,z+.094),(.025,.25,z+.022),(.025,.67,z+.022)],.005)
 for i in range(8):
  y=-.58+.164*i;face(k,.025,y,z+(.094 if -.26<y<.2 else .022 if y>.2 else 0),.013,.003)
for i,t in enumerate(['RELAY 17','WEST QUAY','SOLENNE   68']):label(t,.026,-.514+i*.51,.136,.041)
finish('RouteMap')
# Work order and quality labels
panel(0,0,.02,.584,.425,'Steel')
label('17',.022,-.118,.114,.311)
label('RELAY',.022,.136,.247,.063,'Warm');label('SERVICE',.022,.139,.177,.046)
finish('BayTag')
for i in range(3):
 x=.152*i
 soft(['Rust','Steel','Petrol'][i],x,0,0,.109,.091,.029)
 pipe('Seal',(x,-.038,.013),(x,-.118,.013),.012)
 for j in range(3):pipe('Metal',(x-.026+j*.025,.031,.016),(x-.026+j*.025,.069,.016),.007)
finish('Badges')
# Entry, damp coat and satchel
b('Timber',0,0,1.74,.066,1.42,.119)
for i in range(5):
 y=(i-2)*.279
 line('Metal',[(0,y,1.79),(.124,y,1.79),(.126,y,1.85)],.011)
 if i in [0,2,3]:
  k=['Petrol','Linen','Rust','Muslin'][i]
  bent(k,.19+.022*i,y,1.837,.434,1.04-.083*i,i*.98)
  for side in [-1,1]:oval(k,.151+.024*i,y+side*.181,1.473,.068,.078,.34,.76,.019)
b('Timber',.129,0,.11,.302,1.51,.053)
for j in [-.66,.66]:b('Steel',.129,j,0,.302,.052,.11)
for j in range(4):
 y=-.55+j*.174
 oval('Seal',.163,y,.19,.14,.06,.03,.6);oval('Rust' if j<2 else 'Petrol',.158,y,.232,.127,.06,.061,.68)
 for i in range(4):b('Thread',.126+.012*i,y,.292,.005,.078,.004)
soft('Petrol',.138,.433,.164,.25,.431,.29,.048)
line('Seal',[(.13,.28,.436),(.14,.42,.552),(.13,.59,.436)],.024)
finish('Hooks')
# Deployment hardware, exterior and the sheltered service stair
for y in [-3.39,3.31]:
 b('Steel',1.012,y,0,.22,.21,4.38)
 for z in [.03,.23,2.95,3.88]:b('Rust',1.012,y,z,.262,.259,.076)
b('Steel',.73,-.15,3.33,1.89,8.34,.22)
for j in range(16):
 b('Skin',.78,-3.994+.51*j,3.278,1.73,.092,.061)
pipe('Steel',(1.63,-4.17,3.29),(1.63,3.93,3.29),.079)
for i in range(6):
 cord('Seal',(1.024,-3.37,3.18+i*.071),(1.024,3.3,3.21+i*.071),.47+i*.068,.013+.002*i)
# Signal cabin at the top of the outdoor stair
b('Steel',1.15,-4.48,2.868,2.38,2.19,.107)
b('Concrete',1.15,-5.59,-18,2.38,.33,24.68)
b('Steel',2.29,-4.51,2.96,.156,2.141,2.33)
b('Skin',1.15,-4.4,5.25,2.37,2.33,.15)
for z in [3.12,3.6,4.1,4.72]:
 b('Steel',1.11,-5.34,z,2.21,.35,.06)
 for j in range(8):b(rng.choice(['Rust','Seal','Skin']),.19+j*.25,-5.34,z+.061,.241,.26,rng.uniform(.16,.36))
b('Glow',1.21,-4.86,4.77,.81,.13,.05)
finish('Canopy')
for j in range(7):
 a=tau*j/7
 tube('Skin',(0,.032*cos(a),.032*sin(a)),(.016,.227*cos(a+.29),.227*sin(a+.29)),.029,.058,9)
face('Steel',-.025,0,0,.073,.092)
finish('Impeller')
soft('Steel',0,0,0,.297,.821,.72)
face('Seal',.151,0,.36,.299,.012)
for i in range(4):hoop('Skin',.23,0,.36,.072+i*.068,.006)
for i in range(8):
 a=i*pi/4;pipe('Steel',(.229,0,.36),(.229,.287*cos(a),.36+.287*sin(a)),.006)
finish('Exhaust')
# Shop bay with scalloped fabric valance, roll shutter, deep counter and lit kitchen.
b('Concrete',0,0,-.31,3.54,5.56,.31)
b('Steel',-.86,0,0,.22,5.56,3.21)
for s in [-1,1]:b('Steel',.24,2.67*s,0,2.55,.16,3.21)
b('Timber',.61,0,.02,.74,4.9,.9);b('Rust',.64,0,.918,.89,5.04,.081)
for i in range(12):
 y=-2.11+.39*i;disc('Paper' if i%3 else 'Petrol',.61,y,1,.112,.14)
 pipe('Steel',(1.35,y,0),(1.35,y,.56),.041);disc('Rust',1.35,y,.56,.174,.083)
for z in [1.07,1.78,2.21]:
 b('Steel',-.51,0,z,.45,4.78,.065)
 for j in range(19):bottle(-.45,-2.22+j*.24,z+.066,.071,rng.uniform(.18,.38),rng.choice(['Rust','Petrol','Skin']))
b('Glow',.44,0,2.36,.086,4.63,.068);b('Brick',.66,0,2.53,2.41,5.5,.11)
for i in range(11):
 y=-2.46+.492*i;b('Brick' if i%3 else 'Petrol',1.782,y,2.04,.06,.48,.531)
 b('Paper',1.819,y,2.17,.023,.057,.201)
label('N I G H T    /    N O O D L E S',1.872,0,2.687,.242,'Warm')
b('Steel',1.73,0,2.61,.21,5.46,.361)
finish('Noodle')
# Exterior residential add-ons and brackets
b('Concrete',0,0,-.23,2.42,6,.23)
for j in [-2.82,-.12,2.82]:
 pipe('Steel',(1.08,j,-.08),(-1.08,j,-1.622),.086)
 b('Steel',1.097,j,0,.06,.055,1.12)
for z in [.23,.52,.81,1.11]:pipe('Steel',(1.097,-2.99,z),(1.097,2.99,z),.026)
for y in [-2.5,2.5]:
 b('Skin',.03,y,.046,.833,.84,.623)
 for i in range(8):b('Steel',.466,y,.111+.057*i,.082,.71,.031)
pipe('Seal',(.63,-2.97,2.27),(.63,2.97,2.27),.016)
for i in range(5):bent('Muslin',.646,-1.97+.82*i,2.27,.626,.741+rng.random()*.536,i)
finish('Laundry')
for i in range(3):
 disc('Steel',0,0,.36+i*1.06,1.33,.086)
disc('Skin',0,0,.13,1.303,2.54);disc('Seal',0,0,2.67,1.21,.11)
for i in range(4):b('Steel',.82*cos(i*pi/2),.82*sin(i*pi/2),0,.16,.16,.39)
finish('Cistern')
b('Steel',0,0,0,.31,2.82,6.17);b('Ad',.171,0,.12,.04,2.61,5.93)
for z in [.42,5.62]:b('Steel',-.7,0,z,1.14,.21,.175)
label('M I Z U',.203,0,1.01,.416,'Ice')
finish('Lightbox')
for i in range(6):
 y=i*.11-.29;b('Steam',0,y,0,.004,.134,1.72)
finish('Vapour')
exec((p/'Tools/details.py').read_text())
exec((p/'Tools/lastmile.py').read_text(encoding='utf-8-sig'))
manifest['assets'].update(stats)
(out/'kit.json').write_text(json.dumps(manifest,indent=1))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/Relay.blend'),compress=True)
print('RELAY',len(stats),sum(v['tris'] for v in stats.values()))
