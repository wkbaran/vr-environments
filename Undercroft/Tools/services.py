"""Bay 17 service runs. Isolated metric Blender asset file with wall and beam attachment points."""
from pathlib import Path
exec(Path(__file__).with_name('relay.py').read_text(encoding='utf-8-sig').split('def housing(')[0])
def rim(x,y,z,w,h):
 for s in [-1,1]:
  b('Steel',x,y+s*(w/2+.008),z-.02,.026,.022,h+.04)
  b('Steel',x,y,z-.024 if s<0 else z+h,.026,w+.066,.024)
  for j in [-1,1]:face('Metal',x-.017,y+s*(w/2+.009),z+h/2+j*(h/2-.032),.011,.036)
def diffuser(x,y,z,w=.57,d=.361):
 soft('Enamel',x,y,z-.034,w+.06,d+.061,.039,.015)
 b('Seal',x,y,z-.038,w,d,.012)
 for i in range(16):
  m=mark()
  b('Skin',0,0,-.018,.008,d-.007,.034)
  a=.51 if i<8 else -.51
  transform(m,lambda u,v,t:(x+(i-7.5)*w/16+u*cos(a)+t*sin(a),y+v,z-.049+t*cos(a)-u*sin(a)))
 for k in (-1,1):
  b('Steel',x,y+k*d*.235,z-.071,w,.01,.01)
  for j in (-1,1):disc('Steel',x+k*(w/2+.012),y+j*(d/2+.013),z-.038,.007,.006)
def hanger(x,y,z,w,roof=3.665):
 b('Steel',x,y,z-.047,.058,w+.121,.032)
 for s in [-1,1]:
  t=y+s*(w/2+.037)
  disc('Metal',x,t,z-.068,.007,roof-z+.066)
  disc('Steel',x,t,z-.064,.017,.018)
  b('Skin',x,t,roof-.042,.095,.075,.043)
# Folded galvanized trunk, gasketed flanges, register inserts and riveted access panels.
y=.49;z=3.139
for i,(a,c) in enumerate(zip([-6.00,-5.076,-4.112,-3.12,-2.17,-1.30],[-5.076,-4.112,-3.12,-2.17,-1.30,-.127])):
 x=(a+c)/2
 b('Skin' if i!=4 else 'Enamel',x,y,z,c-a-.009,.552,.366)
 for s in [-1,1]:
  b('Steel',x,y+s*.264,z-.006,c-a-.015,.013,.016)
  for k in [-1,1]:
   pipe('Steel',(a+.045,y+s*.275,z+.183+.136*k),(c-.045,y+s*.275,z+.183-.136*k),.0036)
 rim(a,y,z,.552,.366)
 if i in [0,3,5]:diffuser(x,y,z)
 else:
  soft('Steel',x,y,z-.012,.409,.318,.016,.012)
  soft('Skin',x,y,z-.018,.367,.276,.01,.01)
  for s in [-1,1]:
   for j in [-1,1]:disc('Metal',x+s*.17,y+j*.116,z-.021,.006,.005)
for x in [-5.977,-4.11,-2.17,-.194]:hanger(x,.49,z,.552)
b('Steel',-.163,.49,2.919,.16,.712,.632)
diffuser(-.292,.49,2.921,.246,.492)
for x in [-5.566,-2.664]:
 b('Petrol',x,.21,3.235,.471,.016,.15)
 a=mark();label('17   /   RETURN',0,0,0,.047)
 transform(a,lambda u,v,t:(x+v,.199-u,3.291+t))
finish('ReturnDuct')
# Extract stub and a spiral-metal branch turning down above the solder bench.
x=-3.31;z=3.011
b('Steel',x,.052,2.857,.413,.349,.513)
b('Skin',x,.072,2.848,.365,.276,.016)
pipe('Skin',(x,-.101,z),(x,-3.471,z),.137,32)
for i in range(39):
 t=-.167-.085*i
 pipe('Steel',(x,t,z),(x,t-.006,z),.14,28)
for t in [-.14,-1.18,-2.23,-3.38]:
 pipe('Steel',(x,t+.041,z),(x,t-.041,z),.148,32)
 pipe('Metal',(x,t+.01,z),(x,t-.01,z),.149,32)
 if t in [-1.18,-3.38]:
  for k in [-1,1]:
   # Side rail to beam leaves the cross pipes free.
   pipe('Steel',(x+.149*k,t,z),(x+.19*k,t,3.625),.009)
  b('Steel',x-.476,t,3.61,1.395,.042,.034)
path_tube('Skin',[(x,-3.47-.226*sin(i*pi/32),z-.226*(1-cos(i*pi/32))) for i in range(17)],.137,28)
disc('Steel',x,-3.696,2.741,.149,.049)
tube('Enamel',(x,-3.696,2.578),(x,-3.696,2.749),.23,.135,32)
disc('Seal',x,-3.696,2.57,.219,.011)
for i in range(-6,7):
 off=i*.03;h=(.214**2-off**2)**.5
 pipe('Skin',(x+off,-3.696-h,2.563),(x+off,-3.696+h,2.563),.005)
finish('BenchExtract')
# A return and a hot feed, plus smaller copper instrument line.
for i,(y,z,r,k) in enumerate([(-.424,3.419,.079,'Rust'),(-.689,3.418,.092,'Steel'),(-1.214,3.396,.047,'Metal')]):
 pipe(k,(-5.976,y,z),(-.135,y,z),r,28)
 for x in [-5.913,-5.014,-4.106,-3.034,-2.161,-1.021,-.206]:
  pipe('Skin',(x-.038,y,z),(x+.038,y,z),r+.008,22)
  for s in [-1,1]:
   pipe('Steel',(x+s*.029-.004,y,z),(x+s*.029+.004,y,z),r+.012,22)
 for x in [-5.936,-.224]:
  pipe('Steel',(x-.058,y,z),(x+.058,y,z),r+.055,24)
  for j in range(8):face('Metal',x-.067,y+(r+.031)*sin(tau*j/8),z+(r+.031)*cos(tau*j/8),.009,.134)
 for j in range(3):
  xx=-4.854+.024*j
  pipe(['Thread','Rust','Thread'][j],(xx,y,z),(xx+.016,y,z),r+.002)
for x in [-5.991,-4.11,-2.17,-.195]:
 hanger(x,-.82,3.322,1.035)
for x,y in [(-2.675,-.424),(-3.83,-.689)]:
 pipe('Steel',(x-.126,y,3.418),(x+.126,y,3.418),.114,24)
 for j in [-1,1]:pipe('Metal',(x+.102*j,y,3.418),(x+.116*j,y,3.418),.128,22)
 disc('Metal',x,y,3.161,.019,.192)
 disc('Steel',x,y,3.239,.055,.058)
 path_tube('Rust',[(x+.12*cos(tau*j/36),y+.12*sin(tau*j/36),3.174) for j in range(36)],.012,10,True)
 for j in range(5):pipe('Rust',(x,y,3.174),(x+.12*cos(tau*j/5),y+.12*sin(tau*j/5),3.174),.007)
 disc('Skin',x,y,3.155,.03,.028)
finish('FeedLines')
# Insulated feed pipe with two swept elbows to bypass the pendant suspension.
for i in range(2):
 y=1.97+i*.202;z=3.264+i*.049
 pts=[(-8.2,y,z),(-1.068,y,z)]
 pts.extend([(-1.068+.266*sin(j*pi/24),y,z-.266*(1-cos(j*pi/24))) for j in range(1,13)])
 pts.extend([(-.536-.266*cos(j*pi/24),y,z-.266-.266*sin(j*pi/24)) for j in range(1,13)])
 pts.append((-.062,y,z-.532))
 path_tube('Petrol' if i else 'Skin',pts,.075,24)
 for x in [-7.982,-6.044,-5.139,-4.111,-3.28,-2.174,-1.137]:
  pipe('Steel',(x-.037,y,z),(x+.037,y,z),.084,24)
  b('Metal',x,y,z-.097,.057,.039,.026)
 for x in [-.511,-.204]:pipe('Steel',(x-.028,y,z-.532),(x+.028,y,z-.532),.086,24)
for x in [-8.112,-6.041,-4.11,-2.17]:hanger(x,2.071,3.187,.399)
b('Steel',-.127,2.073,2.571,.207,.445,.355)
finish('Dogleg')
manifest['assets'].update(stats)
(out/'kit.json').write_text(json.dumps(manifest,indent=1))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/ServiceRuns.blend'),compress=True)
print('BAY SERVICES',stats)
