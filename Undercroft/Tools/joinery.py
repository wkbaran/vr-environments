"""Bay 17 storage and desktop, metric. Run in a factory-startup Blender background session."""
from pathlib import Path
exec(Path(__file__).with_name('district_pass.py').read_text(encoding='utf-8-sig').split('# Mount the breaker')[0])
def plate(k,x,y,z,w,d,h,r=.003):
 box(k,x,y,z,w,d,h,r,bevel=min(.0016,h*.22),n=3)
def dot(k,x,y,z,r,h):
 round_column(k,x,y,z,r,h,n=12)
# Preserve partition and note rack. Storage top remains 2744 mm above the floor.
src=(p/'Tools/details.py').read_text(encoding='utf-8-sig')
exec(src[src.index('# Partition back'):src.index("b('Timber',-7.091")])
for y,d in [(-1.105,1.447),(.370,1.496)]:
 plate('Timber',-7.091,y,2.708,2.232,d,.036,.003)
for y in (-1.78,-.379,1.06):
 b('Steel',-7.074,y,2.635,2.254,.052,.073)
 b('Skin',-7.074,y,2.63,2.26,.079,.006)
 pipe('Steel',(-6.007,y,2.633),(-6.007,y,4.07),.025)
 for z in (2.604,2.748,4.012):dot('Skin',-6.007,y,z,.046,.05)
 for x in [-6.07,-7.12,-8.124]:
  dot('Metal',x,y,2.617,.016,.014)
  dot('Steel',x,y,2.607,.011,.014)
for x in (-8.137,-7.105,-6.083):
 for y,l in [(-1.079,1.348),(.34,1.383)]:b('Steel',x,y,2.658,.043,l,.05)
for z in [2.871,3.141,3.47]:pipe('Skin',(-5.99,-1.348,z),(-5.99,1.067,z),.019)
pipe('Steel',(-5.99,-1.348,2.741),(-5.99,-1.348,3.47),.022)
# Fixed ladder against the left partition. Return rails reach into the gap in the guard.
for y in (-1.811,-1.498):
 plate('Skin',-5.733,y,.016,.046,.031,2.744,.008)
 plate('Seal',-5.733,y,0,.058,.039,.044,.006)
 for z in (.238,1.392,2.258,2.673):
  b('Steel',-5.833,y,z,.198,.028,.038)
  b('Skin',-5.921,y,z-.03,.014,.071,.098)
  face('Metal',-5.717,y,z+.019,.008,.01)
 flex('Skin',(-5.733,y,2.754),(-5.733,y,3.545),(-6.005,y,3.506),(-6.005,y,2.741),.017)
for i in range(10):
 z=.255+i*.272
 plate('Metal',-5.728,-1.6545,z,.056,.319,.022,.003)
 for j in range(3):b('Steel',-5.749+.02*j,-1.6545,z+.021,.005,.282,.002)
finish('PlyLoft')

# Small repaired workstation. Display between existing monitors, chassis on the bottom shelf.
def front(txt,x,y,z,h,k='Paper'):
 start=mark();label(txt,0,0,0,h,k)
 transform(start,lambda u,v,w:(x+v,y-u,z+w))
def legend_top(txt,x,y,z,h,k='Paper'):
 start=mark();label(txt,0,0,0,h,k)
 transform(start,lambda u,v,w:(x+v,y+w,z+u))
def screw(x,y,z,k='Metal',r=.0026):
 pipe(k,(x,y+.002,z),(x,y-.001,z),r,12)
 b('Seal',x,y-.0012,z-.00036,r*1.33,.00045,.00072)
x=-4.093
plate('Carbon',x,3.497,.769,.22,.151,.013,.024)
plate('Skin',x,3.50,.781,.182,.112,.005,.014)
plate('Steel',x,3.549,.783,.057,.035,.223,.007)
pipe('Metal',(x-.054,3.543,.975),(x+.054,3.543,.975),.016,20)
plate('Steel',x,3.505,.852,.45,.034,.284,.013)
plate('Seal',x,3.488,.856,.446,.012,.276,.009)
# Active area faces -Y, routed to a dedicated display shader by equipment.py.
b('Panel',x,3.481,.884,.426,.003,.237)
b('Skin',x,3.484,.852,.439,.006,.022)
front('MERIDIAN   /   R19',x-.158,3.4806,.86,.007)
for i in range(4):plate('Dark',x+.136+.014*i,3.4795,.859,.010,.005,.004,.001)
pipe('Cyan',(x+.203,3.481,.862),(x+.203,3.478,.862),.0017)
for dx in [-.212,.212]:
 for z in (.878,1.127):screw(x+dx,3.481,z,r=.0018)
for i in range(23):b('Dark',x-.149+.013*i,3.512,1.1358,.005,.014,.0008)
for i in range(2):
 flex('Seal',(x+.107*i,3.517,.921),(x+.102*i,3.598,.803),(x+.121+.058*i,3.661,.772),(x+.238+.026*i,3.723,.767),.003)
# Mini tower. Two-piece front, intake slats, screws, filter, media drive and USB sockets.
x,y=-3.932,3.433
for i in (-1,1):
 for j in (-1,1):dot('Seal',x+i*.083,y+j*.127,.1602,.011,.014)
plate('Steel',x,y,.174,.212,.331,.395,.012)
plate('Skin',x,y-.167,.18,.206,.022,.385,.008)
plate('Carbon',x,y-.179,.187,.193,.005,.23,.003)
for i in range(24):
 z=.198+.0089*i
 b('Steel',x,y-.184,z,.182,.006,.0039)
for dx in [-.091,.091]:
 for z in (.195,.407,.552):screw(x+dx,y-.183,z)
for j in range(2):
 b('Dark',x,y-.18,.482+j*.037,.178,.006,.031)
 b('Metal',x,y-.184,.485+j*.037,.168,.004,.026)
 b('Seal',x-.019,y-.1865,.499+j*.037,.114,.0015,.003)
for i in range(2):
 b('Seal',x+.016+.029*i,y-.18,.445,.017,.006,.009)
 b('Petrol',x+.016+.029*i,y-.184,.447,.013,.002,.003)
pipe('Seal',(x+.077,y-.18,.45),(x+.077,y-.187,.45),.012,20)
pipe('Lit',(x+.077,y-.187,.45),(x+.077,y-.189,.45),.003,16)
front('RELAY   17',x-.051,y-.179,.446,.011)
for j in range(12):b('Seal',x+.1063,y-.048+j*.014,.244,.001,.007,.11)
# Silk legends on the face of the active panel, with a quarter millimetre of separation.
for txt,u,v,h,ink in [('WEST QUAY    /    RELAY  17',.240,.923,.0108,'Lit'),('LINE   04       LIVE',.836,.926,.0078,'Warm'),('DOOR CIRCUIT    /    RESPONSE',.194,.802,.0064,'Lit'),('0.2 s',.611,.802,.006,'Lit'),('CHANNELS',.819,.802,.0065,'Lit'),('RX   /   SPECTRUM',.128,.319,.006,'Lit'),('BAY 17     /     DIAGNOSTICS',.189,.039,.006,'Lit'),('LINK    OK',.863,.039,.006,'Cyan')]:
 front(txt,-3.88-.426*u,3.47924,.884+.237*v,h,ink)
for i,t in enumerate(['A    IN','B    OUT','C    HOLD','D    TRIP']):
 front(t,-4.202,3.47924,.884+.237*(.694-i*.153),.0066,'Lit')
finish('BenchPC')

# 65% ANSI, standard 19.05 mm centre spacing and a 6.25 unit space bar.
kx,ky,kz=-4.114,3.316,.769
pitch=.01905
rows=[
 ['ESC',*'1234567890-=',('BACK',2),'DEL'],
 [('TAB',1.5),*'QWERTYUIOP[]',('\\',1.5),'PGU'],
 [('CAPS',1.75),*"ASDFGHJKL;'",('ENTER',2.25),'PGD'],
 [('SHIFT',2.25),*'ZXCVBNM,./',('SHIFT',1.75),'^','END'],
 [('CTRL',1.25),('SYS',1.25),('ALT',1.25),('',6.25),'ALT','FN','CTRL','<','v','>']]
plate('Metal',kx,ky,kz,.32,.113,.012,.008)
plate('Seal',kx,ky,kz+.011,.31,.101,.004,.005)
for ri,row in enumerate(rows):
 units=0.
 for key in row:
  ch,w=key if isinstance(key,tuple) else (key,1.)
  x=kx+(8.-units-.5*w)*pitch;y=ky+(2-ri)*pitch;units+=w
  color='Rust' if ch in ('ESC','ENTER') else 'Enamel' if (ri<4 and w==1 and len(ch)==1 and ch!='^') or ch=='' else 'Petrol'
  if ch in ('A','S','E','T'):color='Paper'
  h=[.017,.014,.0125,.013,.014][ri]; z=kz+.015
  group=batches[color];last=None
  for dz,s,dy in [(0.,0.,0.),(.001,0.,0.),(h-.0011,.002,.0004),(h-.0003,.0024,.0004),(h,.003,.0004)]:
   ring=[group.point((x+u,y+v+dy,z+dz)) for u,v in rect(pitch*w-.0014-2*s,.0177-2*s,max(.0007,.002-s*.3),2)]
   if last:group.connect(last,ring)
   else:group.face(*ring[::-1])
   last=ring
  group.face(*last)
  if ch:
   ink='Seal' if color in ('Enamel','Paper') else 'Paper'
   legend_top(ch,x,y-.0013,z+h+.00019,.0044 if len(ch)==1 else .00285,ink)
  if ch in ('F','J'):b('Skin',x,y-.0043,z+h,.004,.0006,.00035)
 assert units==16.,(ri,units)
flex('Seal',(kx+.083,ky+.054,kz+.007),(kx+.097,3.446,.77),(-3.923,3.336,.779),(-3.92,3.506,.773),.00225)
# Symmetric wired mouse. Section rings, two separated shells and individual switches.
mx,my,mz=-4.366,3.313,kz
sections=[(-.059,.004,.001,.002),(-.058,.013,.005,.014),(-.056,.018,.009,.021),(-.049,.028,.011,.03),(-.036,.033,.012,.038),(-.022,.034,.013,.041),(-.005,.032,.012,.04),(.007,.030,.012,.038),(.022,.029,.011,.034),(.039,.030,.01,.029),(.051,.028,.009,.023),(.057,.023,.008,.018),(.059,.014,.006,.014),(.06,.004,.001,.002)]
def hull(k,points):
 g=batches[k];prev=None
 for row in points:
  ids=[g.point((mx+x,my+y,mz+z)) for x,y,z in row]
  if prev:
   for j in range(len(ids)-1):g.face(prev[j],prev[j+1],ids[j+1],ids[j],smooth=True)
  prev=ids
hull('Carbon',[[(-w*.91,y,.0002),(-w,y,h),(-w,y,h+.001),(0,y,h+.002),(w,y,h+.001),(w,y,h),(w*.91,y,.0002)] for y,w,h,t in sections])
for side in [-1,1]:
 body=[]
 for y,w,h,t in sections:
  row=[]
  for i in range(15):
   a=pi*i/28
   slit=(.00063 if y>.004 else 0.)+(.0045 if .007<=y<=.039 else 0.)
   row.append((side*(slit+(w-slit)*sin(a)),y,h+.0006+(t-h)*cos(a)))
  body.append(row if side>0 else row[::-1])
 hull('Enamel',body)
# Dark switch separator and a pocket around the scroll wheel.
hull('Seal',[[(-.005,y,t-.001),(.005,y,t-.001)] for y,w,h,t in sections if .004<y<.054])
for s in [-1,1]:
 sweep('Skin',[(mx+s*(w+.0001),my+y,mz+h) for y,w,h,t in sections[2:-2]],.00072,7)
pipe('Seal',(mx-.004,my+.022,mz+.028),(mx+.004,my+.022,mz+.028),.0107,28)
for i in range(18):
 a=2*pi*i/18
 pipe('Skin',(mx-.0036,my+.022+.0106*cos(a),mz+.028+.0106*sin(a)),(mx+.0036,my+.022+.0106*cos(a),mz+.028+.0106*sin(a)),.00058,6)
pipe('Seal',(mx,my+.055,mz+.008),(mx,my+.069,mz+.008),.0036)
flex('Seal',(mx,my+.069,mz+.008),(mx,3.407,.779),(-4.29,3.379,.774),(-4.287,3.459,.773),.00193)
flex('Seal',(-4.287,3.459,.773),(-4.284,3.581,.779),(-4.204,3.625,.774),(-4.22,3.739,.772),.00193)
flex('Seal',(-3.92,3.506,.773),(-3.92,3.561,.771),(-3.913,3.652,.768),(-3.931,3.738,.769),.00225)
finish('Peripherals')
manifest['assets'].update(stats)
(out/'kit.json').write_text(json.dumps(manifest,indent=1))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/Joinery.blend'),compress=True)
print('Fitted',[(k,v['tris']) for k,v in stats.items()])
