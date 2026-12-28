"""Raise the structural shell, retaining sill, glazing, floor, trim and furniture datums."""
from pathlib import Path
bay_source=Path(__file__).with_name('relay.py').read_text(encoding='utf-8-sig')
exec(bay_source.split('# The stepped rear wall')[0])
shell=bay_source[bay_source.index('# The stepped rear wall'):bay_source.index("finish('RelayShell')")]
for a,c in [('4.07','4.39'),('3.67','3.99'),('3.65','3.97'),('4.01','4.33'),('3.57','3.89'),('3.61','3.93'),('3.39','3.71'),('3.51','3.83'),('3.59','3.91'),('3.21,.32,8.1,.86','3.21,.32,8.1,1.18'),('for j in range(10):','for j in range(5):'),('rng.uniform(.14,.46)','rng.uniform(.105,.31)')]:
 assert a in shell,a
 shell=shell.replace(a,c)
exec(shell)
# Closing caps for the shortened mezzanine uprights, ferrules for pendant stems.
for y in [-1.828,-.081]:b('Skin',-5.951,y,4.068,.152,.122,.319)
for y in [-1.78,-.379,1.06]:disc('Steel',-6.007,y,4.067,.041,.315)
for x,y,z in [(-4.966,1.463,2.545),(-1.778,-.878,2.565),(-6.413,2.924,2.551)]:
 disc('Steel',x,y,z+1.47,.031,4.39-z-1.466)
 disc('Skin',x,y,z+1.478,.04,.066)
 disc('Steel',x,y,4.348,.112,.044)
# Termination box for the two swept feeds on the right side of the lintel.
b('Steel',-.127,2.073,3.22,.202,.441,.111)
finish('HighBay')
# Cross members and recovered gimbal lamps in steel pockets.
def ring(k,x,y,z,r,w):
 path_tube(k,[(x+r*cos(i*tau/32),y+r*sin(i*tau/32),z) for i in range(32)],w,8,True)
def task(x,y,z,rot):
 m=mark()
 # Hollow bezel and case. Recess the emitting lens by 14 mm behind the rim.
 soft('Steel',0,0,.062,.218,.244,.05,.018)
 for s in [-1,1]:
  b('Skin',s*.1,0,.004,.02,.206,.072)
  b('Skin',0,s*.106,.004,.218,.02,.072)
  for t in [-1,1]:
   disc('Metal',s*.093,t*.092,.000,.008,.005)
  face('Metal',s*.078-.019,0,.037,.016,.038)
  b('Seal',s*.11,0,.036,.006,.068,.033)
 disc('Seal',0,0,.049,.088,.023)
 ring('Steel',0,0,.037,.073,.016)
 ring('Metal',0,0,.025,.066,.005)
 disc('Ice',0,0,.029,.061,.021)
 ring('Skin',0,0,.015,.073,.009)
 for j in [-1,1]:b('Steel',0,j*.044,.017,.091,.003,.004)
 transform(m,lambda u,v,t:(x+u*cos(rot)-v*sin(rot),y+u*sin(rot)+v*cos(rot),z+t))
# Lens height stays below the pipes but above the cable swags.
for x,y1,y2 in [(-1.076,-3.75,-2.078),(-2.656,-3.896,-2.086),(-5.186,.98,1.847)]:
 z=3.468 if y1<0 else 3.71
 b('Steel',x,(y1+y2)/2,z+.109,.157,y2-y1,.074)
 for s in [-1,1]: b('Skin',x+s*.073,(y1+y2)/2,z+.096,.019,y2-y1,.106)
 for y in [y1+.052,y2-.052]:
  disc('Skin',x,y,z+.171,.015,4.391-z-.171)
  disc('Steel',x,y,4.348,.07,.045)
  disc('Metal',x,y,z+.094,.022,.018)
  disc('Steel',x,y,z+.175,.038,.04)
for x,y,r in [(-1.076,-2.325,.05),(-1.076,-3.38,-.081),(-2.656,-2.906,.19),(-5.186,1.188,.09)]:
 task(x,y,3.468 if y<0 else 3.71,r)
finish('SalvagedLights')

# Sagging flexible leads with paired run, independent slack, pressed boots and banding.
from math import cosh
def span(a,d,drop,side,phase,pair=True):
 a=Vector(a);d=Vector(d)
 vec=d-a
 normal=Vector((-vec.y,vec.x,0)).normalized()
 def pos(t):
  sag=(cosh(1.48)-cosh(2.96*(t-.5)))/(cosh(1.48)-1.)
  return a.lerp(d,t)+normal*(side*sin(pi*t)+.022*sin(t*tau+phase)*sin(pi*t))+Vector((0,0,-drop*sag))
 for idx in range(2 if pair else 1):
  def pt(t):return pos(t)+idx*(normal*(.026+.014*sin(phase+t*tau))+Vector((0,0,-.017-.016*sin(pi*t))))
  path_tube('Seal' if idx==0 else ('Petrol' if phase<1.1 else 'Dark'),[pt(i/42) for i in range(43)],.014 if idx==0 else .0095,10)
  for t in [.029,.98]:
   pipe('Steel',pt(t-.011),pt(t+.011),.019 if idx==0 else .013)
 if pair:
  for t in [.22,.698,.842]:
   p0=pos(t);p1=pt(t)
   axis=(pos(t+.01)-pos(t-.01)).normalized()
   c=(p0+p1)*.5
   pipe('Skin' if t!=.842 else 'Metal',c-axis*.009,c+axis*.009,(p1-p0).length/2+.013)
def boxfeed(x,y,z):
 soft('Steel',x,y,z-.054,.169,.151,.106,.013)
 disc('Metal',x,y,z-.062,.019,.011)
 for s in [-1,1]:b('Seal',x+s*.078,y,z-.051,.011,.142,.091)
for a in [(-4.108,-2.061,3.431),(-2.656,-2.137,3.601),(-1.076,-3.696,3.601),(-1.076,-2.13,3.601),(-.216,-2.271,3.308),(-.214,.485,3.187),(-.209,1.716,3.326),(-2.17,.497,3.407),(-4.11,.498,3.415),(-5.186,1.796,3.856)]:boxfeed(*a)
span((-4.108,-2.061,3.431),(-2.656,-2.137,3.601),.684,-.299,1.5)
span((-4.108,-2.061,3.431),(-2.656,-2.137,3.601),.561,-.218,.42,False)
span((-2.656,-2.137,3.601),(-1.076,-3.696,3.601),.624,.02,.48)
span((-2.65,-3.827,3.599),(-1.076,-2.13,3.601),.414,.093,1.98)
span((-1.076,-2.13,3.601),(-.216,-2.271,3.308),.519,-.066,1.2)
span((-.216,-2.271,3.308),(-.214,.485,3.187),.515,.192,1.84)
span((-.216,-2.271,3.308),(-.214,.485,3.187),.333,.144,1.58,False)
span((-.214,.485,3.187),(-.209,1.716,3.326),.347,.112,.57)
span((-.214,.485,3.187),(-2.17,.497,3.407),.409,-.18,.8)
span((-2.17,.497,3.407),(-4.11,.498,3.415),.581,-.315,.71)
span((-2.17,.497,3.407),(-4.11,.498,3.415),.423,-.289,1.31,False)
span((-4.11,.498,3.415),(-5.186,1.796,3.856),.569,-.101,1.86)
finish('CableSwags')
# Extend the existing downpipe, risers and wall looms through the new headroom.
disc('Rust',-1.45,-4.031,3.639,.071,.766)
for z in [3.591,4.297]:
 disc('Steel',-1.45,-4.031,z,.087,.068)
 b('Steel',-1.45,-4.153,z+.011,.083,.147,.046)
disc('Skin',-1.45,-4.031,4.357,.126,.036)
for j in range(3):
 x=-1.106+j*.118-.118;r=.028+.01*j
 disc('Skin' if j!=1 else 'Rust',x,3.729,2.957,r,1.45)
 for z in [2.921,3.871,4.287]:
  disc('Metal',x,3.729,z,r+.009,.056)
  b('Steel',x,3.844,z+.01,.042,.164,.034)
soft('Steel',-1.106,3.783,4.283,.468,.267,.114)
for x,w in [(-2.746,.257),(-5.662,.217)]:
 soft('Skin',x,-4.029,2.798,w,.367,.259)
 b('Steel',x,-3.838,2.819,w-.023,.024,.204)
 for s in [-1,1]:
  for z in [2.849,2.997]:pipe('Metal',(x+s*.067,-3.826,z),(x+s*.067,-3.818,z),.009)
 for j in [-1,1]:pipe('Seal',(x+j*.028,-4.014,3.044),(x+j*.028,-4.014,4.397),.017)
for y in [-1.18,-3.38]:
 b('Steel',-4.11,y,3.938,.124,.075,.051)
finish('RiserCaps')
manifest['assets'].update(stats)
(out/'kit.json').write_text(json.dumps(manifest,indent=1))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/HighBay.blend'),compress=True)
print('HIGH_BAY',stats)
