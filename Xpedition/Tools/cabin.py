"""Xpedition authoring source. Coordinates here are metres in Unreal space."""
from pathlib import Path
import bpy, json, math, random
from math import sin,cos,pi,tau,sqrt,exp
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=root/'Art'
rng=random.Random(702)
scene=bpy.data.scenes.new('Xpedition | Cloud deck')
materials={'Red':(.43,.039,.012),'Legend':(.88,.934,.91),'Hull':(.32,.37,.42),'Bone':(.68,.69,.64),'Graphite':(.046,.056,.074),'Metal':(.21,.24,.265),'Seal':(.011,.017,.022),'Amber':(1,.57,.24),'Ice':(.32,.7,1),'Display':(.025,.16,.21),'Timber':(.142,.115,.103),'Linen':(.596,.652,.745),'Seam':(.59,.46,.33),'Sage':(.115,.163,.236),'Rug':(.075,.082,.102),'Pot':(.29,.117,.048),'Leaf':(.094,.23,.041),'Tea':(.043,.043,.038),'Water':(.025,.21,.37),'Bolster':(.115,.163,.236),'Seat':(.596,.652,.745)}
materials.update(Basin=(.027,.118,.164),Bronze=(.37,.161,.059),Celadon=(.11,.31,.23),Chart=(.05,.19,.25))
materials.update(Ivory=(.86,.696,.49),Champagne=(.75,.441,.203),Glow=(1,.8,.49))
exec((root/'Tools/shapes.py').read_text())
def B(mat,x,y,z,a,b,c,r=.024,yaw=0,e=.005):
 box(mat,x,y,z-c/2,a,b,c,r,yaw,e,2 if a+b<.35 else 4)
def window_rib(y):
 # Sweep closed sections along one centreline in final cabin space.
 # Neighbouring segments share a ring and a tangent, including the inside bend.
 nodes=[(3.18,-.09),(3.34,.35),(3.74,1.14),(3.87,1.60),
        (3.835,2.04),(3.67,2.43),(3.22,3.59),(2.83,4.20)]
 p=[Vector((x,y,z)) for x,z in nodes]
 axis=Vector((0,1,0))
 tangents=[(p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized() for i in range(len(p))]
 def sample(t):
  i=min(int(t),len(p)-2);f=t-i;a,b=p[i:i+2];s=(b-a).length
  c=a+tangents[i]*(s/3);d=b-tangents[i+1]*(s/3)
  point=a*(1-f)**3+3*c*f*(1-f)**2+3*d*f*f*(1-f)+b*f**3
  tangent=((c-a)*(1-f)**2+2*(d-c)*(1-f)*f+(b-d)*f*f).normalized()
  return point,tangent.cross(axis),tangent
 def rail(mat,u,v,width,depth,start=0,end=7,r=.006):
  batch=batches[mat];last=None
  section=rect(width,depth,r,6)
  for t in [start]+[j/5 for j in range(1,35) if start<j/5<end]+[end]:
   center,normal,_=sample(t)
   ring=[batch.point(center+axis*(u+a)+normal*(v+b)) for a,b in section]
   if last:batch.connect(last,ring,False)
   else:batch.face(*ring[::-1])
   last=ring
  batch.face(*last)
 rail('Graphite',0,0,.39,.326,r=.046)
 rail('Ivory',0,.062,.412,.221,r=.042)
 rail('Seal',0,.116,.415,.082,r=.018)
 rail('Ivory',0,.164,.402,.125,r=.042)
 for s in (-1,1):
  rail('Champagne',s*.202,.145,.009,.022,r=.004)
  rail('Ivory',s*.192,.011,.03,.165,r=.012)
  rail('Champagne',s*.209,.019,.007,.018,r=.003)
  rail('Seal',s*.21,-.02,.006,.025,r=.002)
 rail('Graphite',0,.225,.274,.006,r=.002)
 for a,b in [(0,1.9),(1.92,4.59),(4.61,7)]:
  rail('Ivory',0,.227,.265,.009,a,b,.004)
  for s in (-1,1):
   for t in (a+.09,b-.09):
    center,normal,tangent=sample(t)
    socket_head(center+s*.105*axis+.2315*normal,normal,.005)
 rail('Champagne',0,.232,.061,.003,3.08,3.39,.001)
 for a,b in [(1.28,1.73),(4.92,5.32)]:
  rail('Graphite',0,.232,.06,.003,a,b,.001)
  rail('Glow',0,.234,.016,.003,a+.025,b-.025,.001)
 for s in (-1,1):
  rail('Glow',s*.21,.077,.006,.009,1.6,5.7,.002)

def pad(mat,xyz,size,tilt=0,yaw=0,bend=.014,power=.37,N=72,seam=True):
 # Superellipsoid upholstery with gathered corners, fill compression and welt.
 from mathutils import Euler
 M=Euler((0,math.radians(tilt),math.radians(yaw))).to_matrix()
 A,Bb,C=[v/2 for v in size];O=Vector(xyz)
 def sp(a,k):return math.copysign(abs(a)**k,a)
 seed=rng.uniform(-5,5);batch=batches[mat]
 # Keep the broad sag and corner fullness, with shallow pulls at the welt.
 lounge=mat in ('Seat','Linen','Sage','Bolster') and xyz[1]>-4
 if lounge:bend*=.21
 def pt(a,t,lift=0):
  # Ease the latitude near the poles so the cap falls inside the smooth
  # centre. Keep angular samples near each axis to avoid strips across folds.
  at=abs(t)/(pi*.5)
  t=math.copysign((pi*.5)*(1-(1-at)**2.1),t)
  a=a-.174*sin(4*a)
  u,v=sp(cos(a),power),sp(sin(a),power)
  z=sp(sin(t),power+.12);h=sp(cos(t),power)
  g=(sin(33*a+seed+3*z)+.47*sin(67*a+5*z)+.25*sin(103*a-6*z))*bend
  g*=.08+.70*(abs(u*v)**4)
  h+=g*max(0,1-abs(z))**.65
  uu=(A+lift)*h*u;vv=(Bb+lift)*h*v;ww=C*z+g*.21*h**3
  if mat in ('Bolster','Sage') and xyz[1]>-4:
   # Compress the feather fill along a four-corner border. Small tucks follow the sewn corners.
   q=vv/Bb; w=ww/C
   tucks=exp(-18*(abs(q)-.79)**2)*sin(w*14+seed)+exp(-21*(abs(w)-.84)**2)*sin(q*13+seed)
   uu=uu*(1.14-.17*q*q-.25*w*w-.27*(q*w)**2)+.0024*tucks
   vv*=.95+.14*w*w
   ww=ww*(.86+.19*q*q)-.018*(1-q*q)+.013*q
   uu+=.001*sin(q*19+2.4*w+seed)*abs(w)**4+.0013*sin(w*18+3*q+seed)*abs(q)**5
   ww+=.011*sin(3*q+seed)*w*w
   ww+=.011*(1.-q*q)*cos(seed)
   vv+=.012*sin(seed*4)*w
  else:
   sx=uu/A;sy=vv/Bb
   if size[2]<.24:
    ww-=max(z,0)*(.004+.002*sin(seed))*(1-sx*sx)**2*(1-sy*sy)**2
    # Irregular, tapered gathering where fabric pulls against the side seam.
    for i,(edge,across) in enumerate(((sx,sy),(sy,sx))):
     d=1.-abs(edge)
     offset=seed+i*6.6+(3.4 if edge<0 else 0.)
     phase=across*(24+6*cos(offset))+offset+3*sin(4*across+offset+2*d)
     pull=exp(-7.5*d)*(.6+.4*cos(7*across+offset))
     ww+=(.0011 if lounge else .005)*pull*(sin(phase)+.32*sin(2*phase+offset))*max(z,0)
   else:
    ww+=(.0004 if lounge else .0016)*sin(a*19+z*3+seed)*h**4
    uu+=(.001 if lounge else .004)*sin(15*sy+3*z+seed)*abs(z)**3*h
  if mat in ('Linen','Seat','Sage','Bolster') and xyz[1]>-4:
   # Localized converging folds near seams, with varying lengths and slack.
   S=uu/A;V=vv/Bb;W=ww/C
   if size[2]<.24:
    for i,(ed,cr) in enumerate(((S,V),(V,S))):
     d=max(0.,1-abs(ed));f=seed*2+i*5.3+(2.7 if ed<0 else 0.)
     a0=cr+.28*d*sin(f+cr*4)+.047*sin(5*cr+f+4*d)
     gather=.5+.5*sin(8*cr+f)
     waves=sin(23*a0+f)+.15*sin(43*a0-f)+.07*sin(57*a0+f)
     ww+=.0017*waves*max(0,W)*exp(-d*(4.1+3.2*gather))*(.22+.78*gather)
    ww+=.0028*max(0,W)*sin(4.1*S+seed)*cos(5*V+seed)
   else:
    side=math.copysign(1,uu)
    c=V+.14*W*sin(seed+V*3)+.045*cos(W*5+seed)
    creases=(sin(19*c+seed)+.37*sin(37*c+1.8*seed))*(.6+.4*sin(7*V-seed))
    uu+=side*abs(S)**1.2*(.0028*creases*abs(W)**2+.002*sin(W*19+3*V+seed)*abs(V)**4)
    ww+=.009*sin(V*4+seed)*max(0,W)**2-.010*max(0,W)**2*(1-V*V)
    vv+=.012*sin(seed+W*2)*W
  return O+M@Vector((uu,vv,ww))
 old=None
 if mat in ('Seat','Linen','Sage','Bolster') and xyz[1]>-4:N=152
 for j in range(1,64):
  t=pi*(j/64-.5);ring=[batch.point(pt(tau*i/N,t)) for i in range(N)]
  if old:batch.connect(old,ring)
  else:batch.face(*ring[::-1],smooth=True)
  old=ring
 batch.face(*old,smooth=True)
 if mat=='Bolster' or (mat=='Sage' and xyz[1]>-4):
  pts=[]
  for side in [-1,1]:
   for i in range(1,64):
    pts.append(pt(side*pi/2,side*pi*(i/64-.5),.001))
  path_tube(mat,pts,.0019,8,True)
 elif seam:
  path_tube('Seam' if mat!='Bolster' else mat,[pt(i*tau/N,0,.001) for i in range(N)],.0025,6,True)
# Continuous pressure hull. All profiles below run from the exposed skin into the cavity.
# A negative depth protrudes into the room. Successive loops share a closed cross section.
def well(axis,c,w,h,profile,back='Seal'):
 def vertex(u,v,d):
  x,y,z=c
  return (x+u,y+v,z+d) if axis=='Z' else (x-d,y+u,z+v) if axis=='X' else (x+u,y+d,z+v)
 old=None
 for mat,sw,sh,depth,radius in profile:
  loop=[vertex(u,v,depth) for u,v in rect(w*sw,h*sh,radius,6)]
  if old is not None:
   b=batches[mat]
   a=[b.point(t) for t in old];d=[b.point(t) for t in loop]
   if axis=='Z':b.connect(d,a,False)
   else:b.connect(a,d,False)
  old=loop
 if back:
  b=batches[back];ids=[b.point(t) for t in old]
  b.face(*(ids[::-1] if axis=='Z' else ids))
def recess(axis,c,w,h,depth,back,kind=0):
 # Chamfered openings, undercut throat, reveal and inset backplate.
 R=min(w,h)
 f=.8 if kind else .68
 well(axis,c,w,h,[('Hull',1,1,.015,.036),('Metal',.992,.992,.005,.036),
  ('Hull',.973,.973,0,.042),('Hull',f+.078,f+.07,0,R*.117),
  ('Metal',f+.038,f+.035,.013,R*.10),('Graphite',f,f,.043,R*.09),
  ('Seal',f-.02,f-.018,depth*.68,R*.083),('Hull',f-.089,f-.092,depth*.87,R*.072),
  ('Metal',f-.104,f-.11,depth*.88,R*.062),('Graphite',f-.128,f-.135,depth,R*.058)],back)
def socket_head(p,axis,r):
 # Flush seat, machined shoulder and internal hex drive. Axis points out of the panel.
 c=Vector(p);n=Vector(axis).normalized();u=n.orthogonal().normalized();v=n.cross(u)
 b=batches['Metal'];prior=None
 for radius,d,hexagon in [(1.,-.18,False),(1.,.16,False),(.87,.31,False),(.44,.31,True),(.37,.23,True),(.37,.015,True)]:
  ring=[]
  for k in range(24):
   t=k*tau/24;scale=cos(pi/6)/cos((k%4-2)*pi/12) if hexagon else 1.
   ring.append(b.point(c+r*(n*d+radius*scale*(cos(t)*u+sin(t)*v))))
  if prior:b.connect(prior,ring,not hexagon)
  prior=ring
 b=batches['Graphite']
 b.face(*[b.point(c+r*(n*.015+.37*(cos(t)*u+sin(t)*v))) for t in (j*tau/6 for j in range(6))])

def louver(mat,c,axis,length,width,depth,tilt):
 # One extruded, chamfered section per blade instead of a fully rounded box.
 a,b,d=map(Vector,axis);mid=Vector(c);batch=batches[mat]
 h=width*.5;z=depth*.5;e=min(.0016,h*.3)
 profile=[(-h+e,-z),(h-e,-z),(h,-z+e),(h,z-e),(h-e,z),(-h+e,z),(-h,z-e),(-h,-z+e)]
 rings=[]
 for sign in (-1,1):
  rings.append([batch.point(mid+a*(length*.5*sign)+b*(s+t*tilt)+d*t) for s,t in profile])
 batch.connect(*rings,False);batch.face(*rings[0][::-1]);batch.face(*rings[1])

def deck_register(x,y):
 # Through-cut panel, machined rim, dark plenum and flush slats, in metres.
 prior=None
 for mat,cx,w,h,z,r in [
   ('Ivory',x,.730,.872,-.056,.032),('Ivory',x,.730,.872,-.004,.032),
   ('Ivory',x,.722,.864,0,.028),('Ivory',x+.067,.235,.544,0,.029),
   ('Graphite',x+.067,.226,.535,-.003,.025),('Champagne',x+.067,.218,.527,.0005,.023),
   ('Champagne',x+.067,.195,.498,.0005,.018),('Graphite',x+.067,.186,.488,-.005,.013),
   ('Graphite',x+.067,.186,.488,-.023,.013)]:
  loop=[(cx+u,y+v,z) for u,v in rect(w,h,r,4)]
  b=batches[mat]
  if prior:b.connect([b.point(q) for q in prior],[b.point(q) for q in loop],False)
  prior=loop
 b.face(*[b.point(q) for q in loop])
 for k in range(24):
  louver('Ivory',(x+.067,y+(k-11.5)*.020,-.005),((1,0,0),(0,1,0),(0,0,1)),.19,.008,.010,.16)
 louver('Graphite',(x+.067,y,-.011),((0,1,0),(-1,0,0),(0,0,1)),.49,.011,.006,0.)
 for s in (-1,1):
  for d in (-1,1):
   round_column('Graphite',x+.067+s*.099,y+d*.233,.00055,.0035,.0007,n=12)

# Flush deck with interrupted expansion joints and floor grilles
B('Seal',-.37,-4.08,-.105,7.63,23.51,.18)
B('Ivory',-3.99,-4.08,-.025,.36,23.51,.05)
for j in range(-17,10):
 y=j*.878-.27
 for i in range(-5,5):
  x=i*.737+.014
  if i in [-4,2]:deck_register(x,y)
  else:B('Ivory',x,y,-.028,.730,.872,.056,.032)
  for side in [-1,1]:
   for dy in [-.37,.37]:round_column('Graphite',x+side*.313,y+dy,0,.005,.001,n=14)
  if i in [-4,2]:
   B('Champagne',x+.28,y,.0004,.014,.813,.002,.003,e=.0004)
# Deep swept window hoops, continuous sill, segmented flush latches.
B('Graphite',3.32,-2.14,.105,.36,19.48,.21)
B('Ivory',3.142,-2.14,.111,.017,19.48,.159,.006,e=.002)
B('Champagne',3.135,-2.14,.182,.009,19.48,.009,.003,e=.001)
B('Ivory',3.305,-2.14,.218,.34,19.48,.04)
for i in range(-12,8):
 y=i+.29
 B('Ivory',3.252,y,.244,.21,.989,.055)
 B('Graphite',3.249,y,.273,.142,.828,.009,.014,e=.001)
 for offset in (-.047,.047):
  tube('Champagne',(3.249+offset,y-.407,.278),(3.249+offset,y+.407,.278),.006,n=12)
 for k in range(4):
  B('Ivory',3.249,y+(k-1.5)*.20,.278,.073,.194,.012,.008,e=.002)
 for s in (-1,1):
  B('Champagne',3.249,y+s*.273,.284,.126,.024,.009,.004,e=.001)
 for side in [-1,1]:
  B('Champagne',3.198,y+side*.449,.274,.085,.056,.015)
  B('Amber',3.17,y+side*.449,.283,.036,.014,.004)
# The cabin shell is authored at final height, the bridge furniture is unchanged.
exec((root/'Tools/shell.py').read_text())
# Window fan units. The lid folds down inside the grille instead of stacking plates.
def fan_unit(y):
 x=3.012
 def face(centre,normal,loops,back):
  # Millimetre-scale rim profiles measured out from a vertical face.
  n=Vector(normal);up=Vector((0,0,1));u=up.cross(n);prior=None
  for mat,w,h,r,offset in loops:
   ring=[Vector(centre)+a*u+b*up+offset*n for a,b in rect(w,h,r,7)]
   if prior:
    batch=batches[mat]
    batch.connect([batch.point(p) for p in prior],[batch.point(p) for p in ring],False)
   prior=ring
  batch=batches[back];batch.face(*[batch.point(p) for p in ring])
 # Continuous reveal at the plinth and the removable lid. The foot touches the deck.
 B('Graphite',x,y,.024,.294,.628,.048,.042,e=.004)
 B('Champagne',x,y,.043,.311,.651,.005,.046,e=.001)
 B('Ivory',x,y,.178,.329,.67,.263,.055,e=.008)
 B('Graphite',x,y,.311,.319,.66,.008,.05,e=.002)
 prior=None
 for mat,w,h,r,z in [
   ('Ivory',.320,.661,.051,.313),('Ivory',.329,.67,.055,.317),
   ('Ivory',.329,.67,.055,.336),('Ivory',.326,.667,.053,.341),
   ('Ivory',.319,.66,.05,.344),('Ivory',.308,.649,.045,.345),
   ('Ivory',.239,.526,.039,.345),('Champagne',.234,.521,.037,.344),
   ('Champagne',.214,.501,.030,.344),('Graphite',.209,.496,.028,.341),
   ('Graphite',.207,.494,.027,.317)]:
  ring=[(x+a,y+b,z) for a,b in rect(w,h,r,10)]
  if prior:
   batch=batches[mat]
   batch.connect([batch.point(p) for p in prior],[batch.point(p) for p in ring],False)
  prior=ring
 batch.face(*[batch.point(p) for p in ring])
 axes=((1,0,0),(0,1,0),(0,0,1))
 for i in range(31):
  d=(i-15)*.0156
  # Shorter blades follow the two radiused ends of the cutout.
  length=.208-2*(.027-sqrt(max(0.,.027**2-max(0.,abs(d)-.220)**2)))
  louver('Ivory',(x,y+d,.3345),axes,length,.0058,.014,.19)
 for side in (-1,1):
  louver('Graphite',(x+side*.056,y,.325),((0,1,0),(-1,0,0),(0,0,1)),.486,.006,.009,0.)
  for end in (-1,1):
   socket_head((x+side*.11,y+end*.285,.345),(0,0,1),.0045)
 # Single service door, inset warm diffuser, two miniature quarter-turn catches.
 front=x-.1645
 face((front,y,.178),(-1,0,0),[
   ('Ivory',.524,.203,.029,-.001),('Ivory',.521,.2,.028,.001),
   ('Graphite',.514,.193,.025,.001),('Ivory',.511,.190,.024,.0025),
   ('Ivory',.507,.186,.022,.003)],'Ivory')
 face((front,y,.234),(-1,0,0),[
   ('Ivory',.321,.040,.019,.002),('Champagne',.317,.036,.017,.006),
   ('Champagne',.305,.025,.012,.006),('Graphite',.299,.020,.009,.0045),
   ('Graphite',.268,.012,.006,.0045)],'Amber')
 for side in (-1,1):
  socket_head((front-.003,y+side*.226,.178),(-1,0,0),.005)
  # Air intake returns wrap onto the short ends of the units.
  face((x-.021,y+side*.335,.175),(0,side,0),[
    ('Ivory',.160,.118,.019,-.001),('Ivory',.157,.115,.018,.001),
    ('Champagne',.15,.108,.015,.0025),('Graphite',.145,.103,.013,.001)],'Graphite')
  for j in range(7):
   louver('Ivory',(x-.021,y+side*.337,.175+(j-3)*.013),((1,0,0),(0,0,-side),(0,side,0)),.139,.005,.005,-.27)
 face((front,y,.126),(-1,0,0),[
   ('Champagne',.096,.021,.006,.002),('Champagne',.093,.018,.005,.004)],'Champagne')
 for i in range(5):
  B('Graphite',front-.0045,y-.026+i*.012,.126,.0015,.004,.010 if i%2 else .006,.001,e=.00025)
for side in (-1,1):fan_unit(side*3.09)
# The measured loveseat remains its own mesh. Additional armless modules extend the run.
L=1.9304;D=.6096;H=.4953
B('Timber',-1.565,0,.178,.782,4.967,.287,.043,e=.017)
B('Graphite',-1.57,0,.049,.606,4.823,.09)
for k in range(-2,3):
 pad('Seat' if abs(k)<2 else 'Linen',(-1.4748,k*L/3,H-.092),(D,L/3,.184),power=.254,bend=.006,N=108)
 pad('Linen',(-1.898,k*L/3,.634),(.215,L/3,.652+.023*sin(k*4)),-9+2*cos(k*4),power=.34,bend=.026)
for side in [-1,1]:
 y=side*1.9965
 B('Timber',-.239,y,.18,2.611,.82,.28,.031,e=.013)
 B('Graphite',-.294,y,.056,2.56,.686,.105)
 for k in range(4):
  x=-1.515+k*.748
  pad('Linen',(x,side*1.9465,.405),(.747,.674,.187),power=.276,bend=.012)
  pad('Linen',(x,side*2.3695,.59 if side==1 else .628),(.229,.748,.574 if side==1 else .638),-12,side*-90,power=.327,bend=.03)
  # Consume the skipped seeds so the rest of the ship stays identical.
  if k in (1,2):
   rng.uniform(-5,5);continue
  pad('Sage',(x+.153,side*(2.117+.023*sin(k*4+side)),.667+.016*cos(k*4+side)),(.215,.435,.377+.035*cos(k*4+side)),-24-9*cos(4*k+side),side*-90+13*sin(4*k-side),bend=.03,power=.44)
 if side>0:
  rng.uniform(-5,5);continue
 pad('Sage',(-1.622,side*1.289,.691),(.25,.499,.41),-21,side*-12,bend=.032,power=.465)
pad('Bolster',(0,0,0),(.245,.449,.433),power=.436,bend=.033,N=96)
# Bound rug, low walnut tea table, grooved skirt and pottery.
B('Rug',-.071,0,.007,2.607,3.887,.014,.05)
for j in range(4):
 for side in [-1,1]: B('Seam',1.155-.012*j,0,.015,.003,3.72,.002,.001,e=.0004)
table_start={k:len(b.v) for k,b in batches.items()}
B('Seal',-.2,0,.055,.611,1.43,.083)
for i in range(4):
 B('Timber',-.2,0,.122+i*.071,.78,1.574,.064,.018)
 if i<3:B('Graphite',-.2,0,.159+i*.071,.718,1.498,.013)
B('Sage',-.2,0,.369,.504,1.46,.006)
# Tea geometry from Tideglass perch.py, in the original metre coordinates.
def bead(name,x,y,z,r,s):
 path_tube(name,[(x+r*cos(tau*i/64),y+r*sin(tau*i/64),z) for i in range(64)],s,9,True)
service={k:len(b.v) for k,b in batches.items()}
# Wheel-thrown tea service. Interior walls, rolled lips, separate lids and loops.
def wheel(name,x,y,z,profile):
 b=batches[name];prior=None
 for r,h in profile:
  row=[b.point((x+r*cos(tau*j/64),y+r*sin(tau*j/64),z+h)) for j in range(64)]
  if prior:b.connect(prior,row)
  else:b.face(*row[::-1])
  prior=row
 b.face(*prior)
def loop(x,y,z,r,w,theta,mat):
 path_tube(mat,[(x+w*cos(a)*cos(theta),y+w*cos(a)*sin(theta),z+r*sin(a)) for a in [tau*j/44 for j in range(44)]],.005,10,True)
round_column('Metal',-.162,.055,.44,.193,.009,.195,96)
bead('Timber',-.162,.055,.452,.19,.005)
x,y=-.105,.077
wheel('Pot',x,y,.45,[(.046,0),(.045,.008),(.071,.022),(.083,.044),(.084,.065),(.073,.088),(.052,.101),(.049,.109)])
# Fitted porcelain lid, turned edge, domed shoulder and thumb knob.
# Keep a narrow reveal above the neck while seating the inset foot.
wheel('Pot',x,y,.559,[(.046,-.0002),(.046,.0007),(.050,.0008),(.0515,.0014),
 (.052,.0024),(.0518,.0036),(.0508,.0046),(.047,.0064),(.039,.0096),
 (.03,.012),(.022,.0133),(.014,.014),(.010,.0142),(.0086,.015),
 (.0082,.016),(.0086,.018),(.011,.021),(.012,.023),(.0119,.025),
 (.011,.0268),(.009,.0282),(.006,.0289),(.003,.0292)])
loop(x+.075,y,.512,.043,.057,0,'Timber')
# Continuous outer sweep, rolled rim and interior. The old dark insert sits
# inside the bore, 16 mm below the new lip. All dimensions here are metres.
def pour_spout(x,y):
 b=batches['Pot']
 def ring(t,r):
  z=.494+.089*t**1.58
  centre=Vector((x,y-.056-.105*t,z))
  side=Vector((0,.089*1.58*t**.58,.105)).normalized()
  return [b.point(centre+r*(Vector((1,0,0))*cos(tau*j/48)+side*sin(tau*j/48))) for j in range(48)]
 def radius(t):return .012+.013*(1.-min(1.,t))**1.55
 ts=[1.09*i/42 for i in range(43)]
 rows=[ring(t,radius(t)) for t in ts]
 for j in range(1,9):
  a=pi*j/8
  rows.append(ring(1.09+.010*sin(a),.0102+.0018*cos(a)))
 rows.extend(ring(t,radius(t)-.0036) for t in ts[-2::-1])
 for a,brow in zip(rows,rows[1:]+rows[:1]):b.connect(a,brow)
pour_spout(x,y)
round_column('Seal',x,y-.161,.583,.009,.001)
for x,y in [(-.257,.118),(-.225,-.021)]:
 wheel('Timber',x,y,.449,[(.045,0),(.059,.006),(.056,.009),(.037,.005)])
 wheel('Pot',x,y,.455,[(.026,-.001),(.027,-.0006),(.027,.001),(.026,.005),(.038,.014),(.041,.03),(.043,.066),(.042,.069),(.039,.069),(.036,.022),(.026,.01)])
 # Open liquid surface, slightly raised meniscus at the porcelain.
 tea=batches['Tea'];last=None
 for rad,height in [(.030,.510),(.035,.5101),(.0375,.5105),(.0388,.512)]:
  ring=[tea.point((x+rad*cos(j*tau/72),y+rad*sin(j*tau/72),height),(rad/.039,j/72)) for j in range(72)]
  if last:tea.connect(ring,last)
  else:tea.face(*ring)
  last=ring

for n,b in batches.items():
 for idx in range(service[n],len(b.v)):
  tx,ty,tz=b.v[idx]
  b.v[idx]=(tx+.162-.224,ty+.055-.275,tz-.44+.372)
# Preserve original loop UVs and winding of the isolated Tideglass table fern and vase.
for typ in ('Vase','Fern'):
 data=json.loads((out/('Tideglass'+typ+'.json')).read_text())
 for part in (['Leaf'] if typ=='Fern' else ['Celadon','Bronze']):
  batch=batches[part];ind={}
  for face in data['f']:
   if typ=='Vase' and (data['uv'][face[0]][0]==3)!=(part=='Bronze'):continue
   for j in face:
    if j in ind:continue
    xx,yy,zz=data['v'][j];scale=3.55 if typ=='Fern' else 2.35
    foot=.372+(.124*2.35 if typ=='Fern' else 0.)
    p=(-.178+(xx-.087)*scale,-.344-(yy+.102)*scale,foot+(zz-(.564 if typ=='Fern' else .44))*scale)
    ind[j]=batch.point(p)
    if typ=='Fern':
     batch.uv[ind[j]]=data['uv'][j];batch.authored_uv[ind[j]]=True
   batch.face(*[ind[j] for j in reversed(face)],smooth=True)
for n,b in batches.items():
 for idx in range(table_start[n],len(b.v)):
  tx,ty,tz=b.v[idx];b.v[idx]=(tx+.244,ty,tz)
# Supported gallery viewpoint. Rise is 85 cm. Floor exits remain on the main deck.
B('Graphite',-1.99,4.175,.395,1.388,1.517,.79,.097)
B('Champagne',-1.99,4.175,.797,1.419,1.553,.046,.085)
B('Timber',-1.99,4.175,.834,1.406,1.54,.03,.077)
B('Rug',-1.99,4.175,.849,1.329,1.475,.002,.05,e=.0005)
for z in [.096,.318,.534,.752]:
 B('Champagne',-1.29,4.175,z,.013,1.286,.021,.005)
B('Amber',-1.28,4.175,.771,.006,1.234,.007,.002,e=.001)
# Reflecting pool with recessed waterside scuppers.
# A hollow lined basin, 12.8 cm water column with a separate air/water interface.
def basin_ring(w,l,r,z):
 return [(2.273+dx,dy,z) for dx,dy in rect(w,l,r,24)]
prior=None
for mat,w,l,r,z in [('Graphite',1.148,4.462,.246,0.),('Graphite',1.185,4.5,.26,.025),
 ('Graphite',1.185,4.5,.26,.113),('Champagne',1.178,4.493,.256,.121),('Ivory',1.16,4.475,.247,.131),
 ('Ivory',1.115,4.43,.227,.171),('Champagne',1.102,4.417,.222,.18),('Ivory',1.023,4.268,.177,.18),
 ('Graphite',1.006,4.251,.17,.175),('Basin',1.006,4.251,.17,.064),('Basin',.988,4.233,.161,.047),('Basin',.956,4.201,.145,.041)]:
 b=batches[mat];pos=basin_ring(w,l,r,z)
 ids=[b.point(p) for p in pos]
 if prior:b.connect([b.point(p) for p in prior],ids,False)
 else:b.face(*ids[::-1])
 prior=pos
b.face(*ids)
# Approximately 12 mm quads with curved ends. Waves deform the same surface that reflects the scene.
b=batches['Water'];prior=None
for row in range(361):
 y=2.126*(row/180-1)
 hw=.334+sqrt(max(0,.17**2-max(0,abs(y)-1.956)**2))
 ids=[b.point((2.273+hw*(col/44-1),y,.169)) for col in range(89)]
 if prior:
  for k in range(88):b.face(prior[k],prior[k+1],ids[k+1],ids[k],smooth=True)
 prior=ids
for side in (-1,1):
 # Flush return nozzles at the two actual ring sources in M_Water.
 jet_x=2.273+(.047 if side>0 else -.079)
 for m,r,z,h in [('Graphite',.052,.040,.004),('Metal',.046,.044,.003),('Seal',.034,.047,.001)]:
  round_column(m,jet_x,side*2.02,z,r,h,n=48)
 for k in range(-3,4):
  radius=sqrt(.034**2-(.0085*k)**2)
  louver('Champagne',(jet_x,side*2.02+.0085*k,.0485),((1,0,0),(0,1,0),(0,0,1)),2*radius,.003,.002,0.)
 B('Champagne',2.273+side*.492,0,.085,.014,3.74,.034,.006)
 B('Ice',2.273+side*.483,0,.084,.004,3.697,.008,.002,e=.001)
for side in [-1,1]:
 B('Ivory',2.273+side*.544,0,.166,.081,3.969,.074)
 B('Graphite',2.273,side*2.175,.179,.632,.081,.02,.024,e=.002)
 B('Champagne',2.273,side*2.175,.192,.613,.072,.009,.019,e=.002)
 for s in (-1,1):socket_head((2.273+s*.268,side*2.175,.1965),(0,0,1),.006)
 for j in range(3):
  yy=(j-1)*1.293
  B('Graphite',1.732,yy,.106,.011,1.166,.057,.005,e=.001)
  B('Champagne',1.726,yy,.106,.007,1.096,.032,.003,e=.001)
# A low route plotter provides a second human-scale landmark between lounge and bridge.
cx,cy=-.76,-5.29
for m,z,sx,sy,d,r in [('Graphite',.056,1.58,.61,.112,.095),('Champagne',.13,1.53,.585,.034,.046),('Ivory',.372,1.614,.682,.463,.096),('Seal',.594,1.67,.733,.054,.079),('Ivory',.652,1.876,.865,.103,.125),('Champagne',.71,1.80,.804,.022,.087),('Graphite',.729,1.754,.751,.024,.08),('Chart',.745,1.366,.634,.012,.036)]:
 B(m,cx,cy,z,sx,sy,d,r,e=min(d*.24,.018))
for sign in [-1,1]:
 B('Timber',cx,cy+sign*.345,.383,1.368,.027,.308)
 B('Ice',cx,cy+sign*.373,.588,1.21,.011,.01,e=.002)
# Flush brass line in the floor at the transition.
for yy in [-8.63,-8.71]:B('Champagne',-.36,yy,.002,6.87,.018,.003,.001,e=.0004)
glyphs={}
def lettering(text,x,y,z,size):
 if text not in glyphs:
  font=bpy.data.curves.new('Legend','FONT')
  font.body=text;font.align_x='CENTER';font.align_y='CENTER';font.resolution_u=5
  obj=bpy.data.objects.new('Legend',font);bpy.context.scene.collection.objects.link(obj)
  bpy.context.view_layer.update();mesh=obj.to_mesh()
  mesh.calc_loop_triangles()
  glyphs[text]=[(mesh.vertices[t.vertices[0]].co.copy(),mesh.vertices[t.vertices[1]].co.copy(),mesh.vertices[t.vertices[2]].co.copy()) for t in mesh.loop_triangles if t.area>1e-7 and t.normal.z>0]
  obj.to_mesh_clear();bpy.data.objects.remove(obj,do_unlink=True);bpy.data.curves.remove(font)
 batch=batches['Legend']
 for tri in glyphs[text]:
  batch.face(*[batch.point((x+c.x*size,y-c.y*size,z)) for c in reversed(tri)])
# Tapered control caps and inlaid scales. All dimensions in metres.
def index_bar(mat,x,y,z,theta,offset,length,width):
 u=sin(theta);v=-cos(theta)
 b=batches[mat]
 b.face(*[b.point((x+u*(offset+a)-v*d,y+v*(offset+a)+u*d,z)) for a,d in
  [(-length/2,-width/2),(length/2,-width/2),(length/2,width/2),(-length/2,width/2)]])
def rotary(x,y,z,r,deg,large=False):
 # A turned shoulder, scalloped grip and recessed dark face share a profile.
 last=None
 n=72 if large else 48
 for name,rad,h,f in [('Seal',1.18,-.04,0),('Seal',1.18,.035,0),('Champagne',1.10,.10,0),
   ('Graphite',.94,.10,0),('Graphite',.94,.20,0),('Champagne',1,.26,0),
   ('Champagne',1,.37,0),('Graphite',1,.39,.06),('Graphite',1,.91,.06),
   ('Champagne',1,.95,0),('Champagne',.94,1.02,0),('Champagne',.84,1.02,0),
   ('Graphite',.80,.99,0)]:
  ring=[]
  for k in range(n):
   a=tau*k/n;rr=r*(rad-f*(k%2))
   ring.append((x+rr*cos(a),y+rr*sin(a),z+h*r))
  if last:
   b=batches[name]
   b.connect([b.point(p) for p in last],[b.point(p) for p in ring],f==0)
  last=ring
 b.face(*[b.point(p) for p in last])
 index_bar('Glow' if large else 'Legend',x,y,z+r*.995,math.radians(deg),r*.46,r*.57,.003 if large else .0024)
 for j in range(13):
  major=j%3==0
  index_bar('Legend' if major else 'Champagne',x,y,z+.00045,math.radians(-120+j*20),1.42*r,(.32 if major else .20)*r,.0021 if major else .00145)

# The panel faces the lounge. Keep the screen and all control centres in their original columns.
for sign,labels,angles in [(-1,['RANGE','BEARING','TILT','ZOOM'],[-40,20,-60,60]),(1,['GAIN','FILTER','LAYER','DIM'],[20,-20,40,80])]:
 u=cx+sign*.772
 for dz in (-.325,.325):
  for dx in (-.057,.057):socket_head((u+dx,cy+dz,.741),(0,0,1),.0036)
 for j in range(4):
  v=cy-.218+.145*j
  rotary(u,v,.741,.032 if j in (0,3) else .027,angles[j],True)
  lettering(labels[j],u,v+.059,.74155,.017)
  if j!=3:
   index_bar('Champagne',u,v+.078,.7414,pi/2,0,.094,.0014)
for sg in [-1,1]:
 index_bar('Champagne',cx+sg*.699,cy,.7414,0,0,.576,.0025)
console_start={k:len(b.v) for k,b in batches.items()}
# Two empty seats, with curved banks of instruments looking forward.
B('Ivory',-.1,-6.485,.42,4.51,.225,.84)
B('Ivory',-.1,-6.411,.848,4.4,.194,.058)
for x in (-.82,.60):
 round_column('Metal',x,-4.91,.012,.263,.067)
 round_column('Graphite',x,-4.91,.075,.124,.33)
 pad('Sage',(x,-4.91,.439),(.559,.546,.136),power=.31)
 pad('Graphite',(x,-4.589,.827),(.171,.575,.816),-9,-90,power=.41)
 pad('Sage',(x,-4.653,.805),(.101,.501,.584),-9,-90,power=.46)
 pad('Sage',(x,-4.556,1.229),(.21,.388,.219),-5,-90,power=.41)
 for sign in [-1,1]:
  B('Metal',x+sign*.31,-4.91,.522,.071,.087,.32)
  B('Graphite',x+sign*.31,-4.91,.703,.116,.443,.072)
 # Coaming and footwell. Keep the old seat anchors unobstructed.
 B('Ivory',x,-6.015,.48,1.26,.392,.83,.079)
 B('Seal',x,-5.853,.856,1.389,.70,.104,.084)
 B('Champagne',x,-5.846,.889,1.375,.692,.032,.071)
 B('Ivory',x,-5.846,.906,1.361,.681,.017,.062)
 B('Ivory',x,-5.508,.867,1.18,.045,.072,.02)
 B('Seal',x,-5.478,.868,.91,.025,.041)
 B('Ice',x,-5.461,.868,.828,.011,.006)
 for sign in (-1,1):
  u=x+sign*.315
  B('Hull',u,-4.823,.658,.132,.274,.076)
  round_column('Graphite',u,-4.966,.74,.052,.025)
  if sign>0:
   # Articulated side stick with a thumb rest and hat switch.
   for k in range(7):round_column('Seal',u,-4.966,.762+.007*k,.048-.004*k,.008)
   tube('Metal',(u,-4.966,.804),(u,-4.982,.839),.016,n=24)
   tube('Graphite',(u,-4.982,.832),(u,-5.016,.934),.025,.033,n=28)
   B('Graphite',u-.009,-5.014,.939,.083,.072,.046)
   B('Red',u-.023,-4.996,.963,.031,.025,.008)
   round_column('Metal',u+.009,-5.022,.962,.013,.01)
   round_column('Seal',u+.009,-5.022,.972,.012,.008)
  else:
   B('Metal',u,-4.97,.789,.111,.228,.052)
   for dx in [-.024,.024]:
    B('Seal',u+dx,-4.97,.818,.018,.189,.01)
    tube('Metal',(u+dx,-5.03,.812),(u+dx,-5.05,.895),.009)
    tube('Graphite',(u+dx-.021,-5.05,.895),(u+dx+.021,-5.05,.895),.024,n=24)
    B('Bone',u+dx,-5.05,.918,.022,.006,.003)
   for k in range(10):B('Bone',u,-4.894-.017*k,.816,.015,.002,.002,e=.0003)
  # Upholstered seat shell with hinge, bolsters, grab bar and service fittings.
  B('Champagne',u,-4.587,.871,.052,.173,.596,.023)
  B('Ivory',u,-4.536,.844,.072,.083,.497,.031)
  tube('Seal',(u,-4.579,.667),(u+sign*.057,-4.579,.667),.079,n=40)
  tube('Metal',(u+sign*.057,-4.579,.667),(u+sign*.067,-4.579,.667),.057,n=32)
  tube('Graphite',(u+sign*.067,-4.579,.667),(u+sign*.073,-4.579,.667),.034,n=12)
  B('Sage',x+sign*.229,-4.696,.824,.092,.113,.453,.045,e=.01)
  tube('Metal',(x+sign*.141,-4.562,1.092),(x+sign*.141,-4.537,1.31),.016)
  B('Graphite',x+sign*.153,-4.447,1.028,.061,.083,.12)
 B('Ivory',x,-4.464,.86,.545,.067,.526,.033)
 B('Graphite',x,-4.425,.86,.464,.024,.359)
 for k in range(7):B('Ivory',x,-4.406,.76+.034*k,.358,.021,.012,.005)
 tube('Champagne',(x-.184,-4.39,1.045),(x+.184,-4.39,1.045),.015,n=20)
 B('Amber',x,-4.425,.641,.132,.008,.008)
 # Forward console. Recessed wells, separate radio stacks and twin instrument wings.
 for i in range(3):
  d=i-1
  xx=x+d*.44
  # Work in panel-local coordinates. Rotate complete instrument pods as units.
  start={n:len(b.v) for n,b in batches.items()}
  B('Ivory',0,-.055,0,.439,.106,.337,.021)
  B('Champagne',0,-.003,0,.436,.060,.333,.018)
  B('Graphite',0,.016,0,.429,.025,.326,.016)
  B('Champagne',0,.026,0,.401,.015,.280,.015)
  B('Seal',0,.025,0,.397,.018,.275,.013)
  B('Display',0,.034,0,.373,.005,.249,.005,e=.001)
  B('Graphite',0,-.012,.172,.445,.184,.028,.012)
  B('Seal',0,.072,.163,.422,.012,.016,.004)
  for sign in [-1,1]:
   for side in [-1,1]:
    uv=sign*.201;zz=side*.15
    socket_head((uv,.0286,zz),(0,1,0),.004)
   for k in range(6):
    B('Champagne',sign*.205,.031,-.105+.041*k,.010,.008,.022,.003,e=.001)
   for k in range(8):
    B('Hull',-.151+k*.043,.031,sign*.149,.031,.009,.016,.003,e=.001)
    B('Ice' if k!=i+2 else 'Amber',-.151+k*.043,.036,sign*.149,.011,.0015,.0024,e=.0003)
  from mathutils import Euler
  M=Euler((math.radians(11),0,math.radians(d*17))).to_matrix()
  for n,b in batches.items():
   for idx in range(start[n],len(b.v)):
    X,Y,Z=b.v[idx];pos=M@Vector((X,-Y,Z))+Vector((x+d*.438,-6.047+.067*abs(d),1.114))
    if n=='Display':
     b.uv[idx]=(X/.373+.5,.5+Z/.249);b.authored_uv[idx]=True
    b.v[idx]=(pos.x,-pos.y,pos.z)
  # Recessed avionics tray and fasteners.
  B('Seal',xx,-5.698,.918,.424,.288,.011,.016,e=.0016)
  B('Champagne',xx,-5.698,.923,.416,.281,.009,.015,e=.0015)
  B('Graphite',xx,-5.698,.929,.402,.267,.006,.01,e=.001)
  for sign in [-1,1]:
   for side in [-1,1]:
    socket_head((xx+sign*.191,-5.698+side*.12,.932),(0,0,1),.004)
  if i==1:
   # Keypad and mode annunciators.
   for row in range(4):
    for k in range(7):
     cx=xx+(k-3)*.051;cy=-5.781+.054*row
     B('Seal',cx,cy,.934,.047,.048,.005,.006,e=.001)
     B('Champagne' if row==0 or k==6 else 'Hull',cx,cy,.937,.044,.045,.004,.005,e=.0008)
     B('Red' if k==6 and row in (0,3) else 'Graphite',cx,cy,.942,.041,.042,.009,.006,e=.0018)
     if row==0:
      B('Ice' if k>=3 else 'Amber',cx,cy-.013,.9468,.013,.0024,.001,e=.00025)
     lettering(['NAV','HDG','SPD','ALT','AP','DIR','DIS'][k] if row==0 else ['1','2','3','4','5','6','7','8','9','0','ENT','CLR','F1','F2','A','B','C','D','E','F','ESC'][7*(row-1)+k],cx,cy+(.003 if row==0 else 0),.947,.016 if row==0 else .019)
   lettering('FLIGHT   DIRECTOR',xx,-5.586,.9326,.015)
  else:
   controls=['PWR','BUS','AUX','FAN','PIT','EXT'] if i==0 else ['COM','NAV','RDR','ILS','SYS','MAP']
   for k in range(6):
    cx=xx+(k-2.5)*.059;cy=-5.758
    rotary(cx,cy,.932,.017,[-40,0,20,-60,0,60][(k+i)%6])
    lettering(controls[k],cx,-5.705,.9325,.015)
    cy=-5.642
    B('Seal',cx,cy,.939,.049,.078,.014,.006)
    round_column('Champagne',cx,cy,.946,.011,.003,n=32)
    round_column('Graphite',cx,cy,.949,.008,.003,n=28)
    index_bar('Champagne',cx,cy+.029,.9465,pi/2,0,.012,.002)
    yy=cy+(.014 if (k+i)%3==0 else -.014)
    tube('Champagne',(cx,cy,.95),(cx,yy,.981),.0035,.0045,n=20)
    tube('Red' if k==5 else 'Ivory',(cx,yy,.98),(cx,yy+(yy-cy)*.35,.991),.006,n=16)
    B('Amber' if k==5 else 'Ice',cx,cy-.028,.947,.016,.004,.0016,e=.0004)
    if k in [0,5]:
     for sig in [-1,1]:
      ux=cx+sig*.021
      path_tube('Champagne',[(ux,cy-.031,.942),(ux,cy-.027,.987),(ux,cy+.027,.987),(ux,cy+.031,.942)],.003)
   lettering('ELECTRICAL    /    THERMAL' if i==0 else 'COMMUNICATIONS    /    RADAR',xx,-5.585,.9327,.013)
for n,b in batches.items():
 for idx in range(console_start[n],len(b.v)):
  cx,cy,cz=b.v[idx]
  dx,dy=rotate(cx+.11,-cy+4.91,45)
  b.v[idx]=(dx-.62,12.52-dy,cz)
# Match the central seat's actual top and perimeter to physical measurements.
b=batches['Seat']
for i,dim,center in [(0,D,-1.4748),(1,L,0),(2,.184,H-.092)]:
 vals=[v[i] for v in b.v];lo=min(vals);hi=max(vals)
 b.v=[tuple(center+dim*((a-lo)/(hi-lo)-.5) if j==i else a for j,a in enumerate(v)) for v in b.v]
assert abs(D-.6096)<1e-7 and abs(L-1.9304)<1e-7 and abs(H-.4953)<1e-7
# Attach the three new finishes as additional slots on the existing Bone actor.
b=batches['Bone']
slot_faces={}
for k in ('Champagne','Glow','Ivory'):
 part=batches.pop(k)
 idx=len(b.v)
 slot_faces[k]=(len(b.faces),len(part.faces))
 b.v.extend(part.v);b.uv.extend(part.uv);b.authored_uv.extend(part.authored_uv)
 b.faces.extend(tuple(i+idx for i in face) for face in part.faces)
 b.smooth.extend(part.smooth)
stats={}
window=bpy.context.window
oldscene=window.scene
try:
 window.scene=scene
 for name,b in batches.items():
  ob,stats[name]=b.object()
  if name=='Bone':
   for k,(first,count) in slot_faces.items():
    mat=bpy.data.materials.new('Preview_'+k)
    mat.diffuse_color=(*materials[k],1)
    ob.data.materials.append(mat)
    slot=len(ob.data.materials)-1
    for index in range(first,first+count):ob.data.polygons[index].material_index=slot
   stats[name]['slots']=['Bone',*slot_faces]
  bpy.context.view_layer.update()
  ob.select_set(True);scene.view_layers[0].objects.active=ob
  assert list(bpy.context.selected_objects)==[ob],bpy.context.selected_objects
  bpy.ops.export_scene.fbx(filepath=str(out/('SM_'+name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
  ob.select_set(False)
finally:
 window.scene=oldscene
bpy.data.libraries.write(str(out/'Xpedition.blend'),{scene},fake_user=True,compress=True)
(out/'cabin.json').write_text(json.dumps({'materials':materials,'statistics':stats},indent=1))
print('CABIN',sum(v['triangles'] for v in stats.values()),stats['Seat'])
