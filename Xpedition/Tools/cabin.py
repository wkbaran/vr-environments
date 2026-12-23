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
exec((root/'Tools/shapes.py').read_text())
def B(mat,x,y,z,a,b,c,r=.024,yaw=0,e=.005):
 box(mat,x,y,z-c/2,a,b,c,r,yaw,e,2 if a+b<.35 else 4)
def beam(mat,p,q,w,d,rad=.012):
 a,b=Vector(p),Vector(q)
 D=(b-a).normalized();U=Vector((0,1,0));V=D.cross(U).normalized()
 if not V.length: return
 batch=batches[mat];old=None
 for P in (a,b):
  ring=[batch.point(P+U*x+V*y) for x,y in rect(w,d,rad,4)]
  if old:batch.connect(old,ring);batch.face(*ring)
  else:batch.face(*ring[::-1])
  old=ring
def pad(mat,xyz,size,tilt=0,yaw=0,bend=.014,power=.37,N=72,seam=True):
 # Superellipsoid upholstery with gathered corners, fill compression and welt.
 from mathutils import Euler
 M=Euler((0,math.radians(tilt),math.radians(yaw))).to_matrix()
 A,Bb,C=[v/2 for v in size];O=Vector(xyz)
 def sp(a,k):return math.copysign(abs(a)**k,a)
 seed=rng.uniform(-5,5);batch=batches[mat]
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
   # Compress the feather fill along a four-corner border. Deep creases start at the corners.
   q=vv/Bb; w=ww/C
   tucks=exp(-18*(abs(q)-.79)**2)*sin(w*14+seed)+exp(-21*(abs(w)-.84)**2)*sin(q*13+seed)
   uu=uu*(1.14-.17*q*q-.25*w*w-.27*(q*w)**2)+.009*tucks
   vv*=.95+.14*w*w
   ww=ww*(.86+.19*q*q)-.018*(1-q*q)+.013*q
   uu+=.004*sin(q*23+2.4*w+seed)*abs(w)**4+.005*sin(w*22+3*q+seed)*abs(q)**5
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
     ww+=.005*pull*(sin(phase)+.32*sin(2*phase+offset))*max(z,0)
   else:
    ww+=.0016*sin(a*19+z*3+seed)*h**4
    uu+=.004*sin(15*sy+3*z+seed)*abs(z)**3*h
  if mat in ('Linen','Seat','Sage','Bolster') and xyz[1]>-4:
   # Localized converging folds near seams, with varying lengths and slack.
   S=uu/A;V=vv/Bb;W=ww/C
   if size[2]<.24:
    for i,(ed,cr) in enumerate(((S,V),(V,S))):
     d=max(0.,1-abs(ed));f=seed*2+i*5.3+(2.7 if ed<0 else 0.)
     a0=cr+.28*d*sin(f+cr*4)+.047*sin(5*cr+f+4*d)
     gather=.5+.5*sin(8*cr+f)
     waves=sin(31*a0+f)+.34*sin(51*a0-f)+.22*sin(69*a0+f)
     ww+=.0085*waves*max(0,W)*exp(-d*(4.1+3.2*gather))*(.22+.78*gather)
    ww+=.0028*max(0,W)*sin(4.1*S+seed)*cos(5*V+seed)
   else:
    side=math.copysign(1,uu)
    c=V+.14*W*sin(seed+V*3)+.045*cos(W*5+seed)
    creases=(sin(19*c+seed)+.37*sin(37*c+1.8*seed))*(.6+.4*sin(7*V-seed))
    uu+=side*abs(S)**1.2*(.012*creases*abs(W)**2+.009*sin(W*24+3*V+seed)*abs(V)**4)
    ww+=.016*sin(V*4+seed)*max(0,W)**2-.016*max(0,W)**2*(1-V*V)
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
# Flush deck with interrupted expansion joints and floor grilles
B('Seal',-.37,-4.08,-.105,7.63,23.51,.18)
B('Hull',-3.99,-4.08,-.025,.36,23.51,.05)
for j in range(-17,10):
 y=j*.878-.27
 for i in range(-5,5):
  x=i*.737+.014
  B('Hull',x,y,-.028,.730,.872,.056,.032)
  for side in [-1,1]:
   for dy in [-.37,.37]:round_column('Graphite',x+side*.313,y+dy,0,.009,.0016,n=8)
  if i in [-4,2]:
   B('Metal',x+.28,y,.0004,.014,.813,.002,.003,e=.0004)
   for k in range(6):B('Graphite',x+.08,y-.081+.032*k,.001,.147,.014,.002,.005,e=.0005)
# Deep swept window hoops, continuous sill, segmented flush latches.
B('Graphite',3.32,-2.14,.105,.36,19.48,.21)
B('Bone',3.305,-2.14,.218,.34,19.48,.04)
for y in [-11.66,-8.78,-5.25,4.9,7.43]:
 points=[(3.19,y,.07),(3.33,y,.34),(3.79,y,1.16),(3.88,y,1.55),(3.86,y,1.91),(3.68,y,2.34),(3.19,y,3.06),(2.89,y,3.33)]
 for a,b in zip(points,points[1:]):
  for m,offset,w,d in [('Graphite',0,.666,.532),('Hull',-.084,.693,.396),('Bone',-.256,.461,.155),('Metal',-.343,.17,.039)]:
   beam(m,(a[0]+offset,y,a[2]),(b[0]+offset,y,b[2]),w,d)
  for side in [-1,1]:
   tube('Metal',(a[0]-.046,y+.352*side,a[2]),(b[0]-.046,y+.352*side,b[2]),.024,n=12)
 for x,_,z in points[1:-1]:
  B('Graphite',x-.067,y,z,.543,.708,.125)
  for side in [-1,1]:tube('Metal',(x-.09,y,z),(x-.09,y+.37*side,z),.034,n=8)
for i in range(-12,8):
 y=i+.29
 B('Hull',3.252,y,.244,.21,.989,.055)
 B('Seal',3.221,y,.273,.058,.753,.009)
 for side in [-1,1]:
  B('Metal',3.198,y+side*.449,.274,.085,.056,.015)
  B('Amber',3.17,y+side*.449,.283,.036,.014,.004)
# Ceiling skin, raised spars and deep inset optical panels.
B('Seal',-.43,-4.075,3.782,7.69,23.65,.143)
edges=[-4.12,-2.84,-1.52,-.79,.74,2.06,3.24]
for i,x in enumerate(edges):
 B('Graphite',x,-4.075,3.36,.095,23.24,.22)
 for dx in [-.058,.058]:tube('Metal',(x+dx,-15.72,3.278),(x+dx,7.55,3.278),.018)
 if i in (1,3,5):
  B('Seal',x,-4.075,3.25,.038,23.2,.029)
  for k in range(-10,6):
   B('Hull',x,k*1.45+.251,3.259,.209,.23,.144,.039)
   for side in [-1,1]:round_column('Metal',x+.068*side,k*1.45+.25,3.177,.018,.02,n=8)
# Vary the coffer lengths and profiles by function. Some bays span three frames.
runs=[[2,1,3,2,2,1,2,3],[3,2,1,3,2,2,1,2],[1]*16,[2,2,3,1,2,3,2,1],[2,2,2,2,2,2,2,2],[1,3,2,2,3,1,3,1]]
for i,(a,b) in enumerate(zip(edges,edges[1:])):
 j=-10
 for idx,span in enumerate(runs[i]):
  x=(a+b)/2;w=b-a-.078;h=1.45*span-.018;y=(j+(span-1)/2)*1.45-.45
  if i==2:
   recess('Z',(x,y,3.31),w,h,.21,'Graphite')
   for dy in [-.256,.256]:
    round_column('Metal',x,y+dy,3.423,.162,.12,n=36)
    round_column('Seal',x,y+dy,3.41,.142,.025,n=36)
    round_column('Amber',x,y+dy,3.407,.089,.015,n=36)
  elif i==4:
   # Long celestial light apertures with narrow transverse mullions.
   recess('Z',(x,y,3.31),w,h,.165,'Ice',1)
   for side in [-1,1]:
    B('Metal',x+.506*side,y,3.304,.048,1.932,.064,.017)
    for k in [-1,0,1]:B('Bone',x+.513*side,y+k*.763,3.26,.097,.254,.094,.018)
   B('Graphite',x,y+.512,3.404,1.03,.045,.075)
  elif (idx+i)%4==0 or i==5 and span==1:
   recess('Z',(x,y,3.31),w,h,.28,'Seal',1)
   count=int(h*7)
   for k in range(count):
    B('Metal' if k%6==0 else 'Graphite',x,y+(k-(count-1)*.5)*.084,3.453,w*.62,.037,.131,.009)
   for side in [-1,1]:B('Ice',x+side*w*.31,y,3.374,.009,h*.48,.016,.003)
  elif span==3 or (i==3 and span==2 and idx%2):
   # Open service troughs with different conduit gauges, couplers and cross braces.
   recess('Z',(x,y,3.31),w,h,.307,'Graphite',1)
   for k in range(5):
    xx=x+(k-2)*w*.116;r=[.038,.056,.073,.023,.032][k]
    tube(['Metal','Hull','Bone','Bronze','Metal'][k],(xx,y-h*.348,3.48),(xx,y+h*.348,3.48),r,n=20)
    for dy in [-.22,.058,.26]:
     tube('Graphite',(xx,y+dy*h,3.48),(xx,y+dy*h+.073,3.48),r+.017,n=20)
   for dy in [-.246,.258]:B('Bone',x,y+dy*h,3.307,w*.86,.128,.129,.026)
  else:
   well('Z',(x,y,3.31),w,h,[('Bone',1,1,.01,.045),('Hull',.95,.974,0,.06),('Graphite',.79,.851,.068,.165),('Seal',.747,.815,.09,.155),('Metal',.689,.782,.073,.15),('Bone',.637,.736,-.07,.12),('Hull',.60,.704,-.087,.11)],'Bone' if idx%2 else 'Hull')
   for side in (-1,1):
    B('Graphite',x+side*w*.205,y,3.218,.019,h*.525,.016,.008)
    for dy in [-.422,.422]:round_column('Metal',x+w*.405*side,y+dy*h,3.293,.016,.019,n=8)
  j+=span
 assert j==6
# Cross frames align with the heavier glazing ribs.
for yy in (-11.66,-8.78,-5.25,4.90):
 B('Graphite',-.40,yy,3.164,7.08,.268,.116,.044)
 for x,w in [(-3.277,1.512),(-1.841,.776),(.144,1.638),(2.374,1.32)]:
  B('Hull',x,yy,3.105,w,.342,.134,.046)
  B('Metal',x,yy,3.034,w*.82,.151,.028,.011)
 for x in [-3.53,-.39,2.62]:B('Amber',x,yy,3.015,.213,.058,.013,.005)
# Two open, floored side galleries set deep into the ship.
B('Seal',-4.175,-4.075,3.371,.56,23.34,.26)
for j in range(-10,6):
 y=j*1.45-.45
 if j in [-4,2]:
  # Flush threshold, hard deck and repeated pressure ribs lead to a dogged hatch.
  B('Hull',-5.49,y,-.041,3.19,1.454,.082)
  B('Graphite',-5.49,y,2.87,3.2,1.45,.976)
  for side in [-1,1]:
   B('Hull',-5.505,y+side*.77,1.249,3.151,.137,2.505)
   B('Ice',-5.449,y+.69*side,.165,3.038,.032,.019)
  for k in range(4):
   xx=-4.02-k*.824
   for side in [-1,1]:
    B('Metal',xx,y+.657*side,1.15,.162,.109,2.308,.036)
    B('Graphite',xx+.064,y+.67*side,1.25,.064,.133,1.675,.02)
   B('Metal',xx,y,2.322,.17,1.408,.184)
   B('Amber' if k==0 else 'Ice',xx,y,2.222,.087,.781,.022)
  B('Seal',-7.102,y,1.295,.178,1.588,2.68)
  for side in [-1,1]:
   recess('X',(-6.84,y+.344*side,1.15),.68,2.296,.164,'Hull',1)
  B('Amber',-6.833,y,1.296,.021,.071,.431)
  recess('X',(-3.931,y,2.85),1.421,.808,.13,'Seal',1)
  continue
 B('Seal',-4.36,y,1.663,.205,1.46,3.41)
 if j in (-9,-8,-3,-2,4):
  # Tall radiused locker fronts, inset latch pockets and offset hinges.
  well('X',(-3.956,y,1.651),1.426,3.26,[('Hull',1,1,0,.045),('Metal',.93,.96,.015,.084),('Graphite',.84,.89,.145,.185),('Seal',.8,.86,.156,.162),('Hull',.733,.81,.071,.146),('Bone',.68,.79,.046,.122)],'Bone')
  s=1 if j%2 else -1
  B('Graphite',-3.993,y+s*.307,1.295,.028,.141,.39,.02)
  tube('Metal',(-3.945,y+s*.305,1.16),(-3.945,y+s*.305,1.422),.023)
  for z in (1.16,1.422):B('Metal',-3.966,y+s*.305,z,.079,.049,.051)
  for z in (.62,2.23):B('Metal',-3.99,y-s*.474,z,.096,.081,.211)
  B('Bronze',-3.993,y,2.276,.026,.253,.061)
 elif j in (-7,-1,3):
  # Circular utility ports and a short band of lower air returns.
  recess('X',(-3.956,y,1.914),1.42,2.73,.293,'Seal',1)
  for r,xx,m in [(.475,-4.13,'Metal'),(.451,-4.096,'Hull'),(.402,-4.071,'Graphite'),(.377,-4.054,'Seal'),(.32,-4.045,'Bone')]:
   tube(m,(-4.21,y,1.62),(xx,y,1.62),r,n=72)
  for k in range(12):
   t=tau*k/12
   tube('Metal',(-4.098,y+.426*cos(t),1.62+.426*sin(t)),(-4.064,y+.426*cos(t),1.62+.426*sin(t)),.019,n=8)
  for k in range(7):B('Hull',-4.118,y,.827+.048*k,.114,.817,.026,.009)
  recess('X',(-3.956,y,.263),1.425,.504,.151,'Graphite',1)
 else:
  for z,h in [(.374,.703),(1.619,1.758),(2.93,.827)]:
   recess('X',(-3.956,y,z),1.428,h,.264 if z>1 else .151,'Bone' if z<2 else 'Graphite',int(z<2))
  B('Graphite',-4.123,y,1.60,.146,.715,.895)
  B('Display',-4.042,y,1.648,.018,.595,.544)
  for k in range(7):B('Ice' if k%3 else 'Amber',-4.034,y-.247+k*.082,1.268,.024,.056,.031)
 B('Amber',-3.95,y,.069,.019,.91,.019)
 for side in [-1,1]:
  B('Metal',-3.92,y+.699*side,1.66,.153,.041,3.33)
# Aft bulkhead with inset equipment bays and a full-depth central hatch.
B('Seal',-.37,7.863,1.726,7.61,.19,3.57)
for x in (-3.32,-1.98,1.085,2.425):
 for z,h in [(.577,1.113),(2.21,2.114)]:
  recess('Y',(x,7.418,z),1.326,h,.302,'Hull',1)
for side in [-1,1]:
 x=-.44+side*.42
 recess('Y',(x,7.412,1.30),.829,2.596,.197,'Bone',1)
 B('Ice',-.44+side*.743,7.39,1.324,.041,.026,2.20)
B('Graphite',-.444,7.519,2.994,1.697,.215,.786)
B('Amber',-.44,7.39,2.767,.832,.041,.053)
# Faceted flight-deck glass. The starboard facet runs along y=x-14.95.
for cx,cy,length,angle in [(-2.349,-15.651,3.41,0),(1.265,-13.685,5.605,45)]:
 for m,z,w,h in [('Graphite',3.045,.45,.608),('Metal',2.715,.28,.13),('Hull',.394,.32,.81),('Bone',.823,.394,.076),('Seal',.904,.23,.09)]:
  B(m,cx,cy,z,length,w,h,.039,yaw=angle)
 for s in [-1,1]:
  a=math.radians(angle);xx=cx+cos(a)*s*(length/2-.082);yy=cy+sin(a)*s*(length/2-.082)
  B('Hull',xx,yy,1.775,.373,.476,2.184,.078,yaw=angle)
  B('Metal',xx-.211*sin(a),yy+.211*cos(a),1.766,.141,.082,1.865,.033,yaw=angle)
# Raise the shell above the door heads, leaving the door openings and deck unchanged.
for b in batches.values():
 b.v=[(x,y,z+.74*min(1,max(0,(z-2.42)/.6))) for x,y,z in b.v]
for side in [-1,1]:
 B('Hull',3.012,side*3.09,.19,.329,.67,.298,.055)
 B('Metal',3.009,side*3.09,.343,.274,.534,.046,.047)
 B('Graphite',3.017,side*3.09,.373,.192,.392,.022,.028)
 for i in range(9):B('Hull',3.016,side*3.09-.15+i*.038,.386,.141,.014,.012,.003)
 B('Amber',2.839,side*3.09,.247,.022,.233,.023)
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
  pad('Sage',(x+.153,side*(2.117+.023*sin(k*4+side)),.667+.016*cos(k*4+side)),(.215,.435,.377+.035*cos(k*4+side)),-24-9*cos(4*k+side),side*-90+13*sin(4*k-side),bend=.03,power=.44)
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
wheel('Metal',x,y,.559,[(.052,0),(.051,.004),(.03,.012),(.009,.014),(.012,.024),(.009,.029)])
loop(x+.075,y,.512,.043,.057,0,'Timber')
for i in range(14):
 def beak(t):return (x,y-.056-.105*t,.494+.089*t**1.58)
 tube('Pot',beak(i/14),beak((i+1)/14),.025-.012*i/14,.025-.012*(i+1)/14,24)
round_column('Seal',x,y-.161,.583,.009,.001)
for x,y in [(-.257,.118),(-.225,-.021)]:
 wheel('Timber',x,y,.449,[(.045,0),(.059,.006),(.056,.009),(.037,.005)])
 wheel('Pot',x,y,.455,[(.027,0),(.026,.005),(.038,.014),(.041,.03),(.043,.066),(.042,.069),(.039,.069),(.036,.022),(.026,.01)])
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
B('Metal',-1.99,4.175,.797,1.419,1.553,.046,.085)
B('Timber',-1.99,4.175,.834,1.406,1.54,.03,.077)
B('Rug',-1.99,4.175,.849,1.329,1.475,.002,.05,e=.0005)
for z in [.096,.318,.534,.752]:
 B('Metal',-1.29,4.175,z,.013,1.286,.021,.005)
B('Amber',-1.28,4.175,.771,.006,1.234,.007,.002,e=.001)
# Reflecting pool with recessed waterside scuppers.
# A hollow lined basin, 12.8 cm water column with a separate air/water interface.
def basin_ring(w,l,r,z):
 return [(2.273+dx,dy,z) for dx,dy in rect(w,l,r,24)]
prior=None
for mat,w,l,r,z in [('Graphite',1.148,4.462,.246,0.),('Graphite',1.185,4.5,.26,.025),
 ('Graphite',1.185,4.5,.26,.113),('Metal',1.178,4.493,.256,.121),('Bone',1.16,4.475,.247,.131),
 ('Bone',1.115,4.43,.227,.171),('Metal',1.102,4.417,.222,.18),('Metal',1.023,4.268,.177,.18),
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
 for j in range(13):
  B('Seal',2.273+(j-6)*.038,side*2.017,.044,.018,.061,.004,.006,e=.0008)
 B('Metal',2.273+side*.492,0,.085,.014,3.74,.034,.006)
 B('Ice',2.273+side*.483,0,.084,.004,3.697,.008,.002,e=.001)
for side in [-1,1]:
 B('Bone',2.273+side*.544,0,.166,.081,3.969,.074)
 B('Metal',2.273,side*2.175,.166,.61,.083,.084)
 for i in range(11):B('Seal',2.013+.052*i,side*2.176,.211,.026,.063,.008,.005)
# A low route plotter provides a second human-scale landmark between lounge and bridge.
cx,cy=-.76,-5.29
for m,z,sx,sy,d,r in [('Graphite',.056,1.58,.61,.112,.095),('Bronze',.13,1.53,.585,.034,.046),('Hull',.372,1.614,.682,.463,.096),('Seal',.594,1.67,.733,.054,.079),('Bone',.652,1.876,.865,.103,.125),('Metal',.71,1.80,.804,.022,.087),('Graphite',.729,1.754,.751,.024,.08),('Chart',.745,1.366,.634,.012,.036)]:
 B(m,cx,cy,z,sx,sy,d,r,e=min(d*.24,.018))
for sign in [-1,1]:
 B('Timber',cx,cy+sign*.345,.383,1.368,.027,.308)
 B('Ice',cx,cy+sign*.373,.588,1.21,.011,.01,e=.002)
 for i in range(4):
  round_column('Metal',cx+sign*.772,cy-.218+.145*i,.742,.043,.036,n=32)
  round_column('Graphite',cx+sign*.772,cy-.218+.145*i,.777,.036,.005,n=32)
  B('Amber',cx+sign*.772,cy-.195+.145*i,.784,.003,.023,.003,e=.0005)
# Flush brass line in the floor at the transition.
for yy in [-8.63,-8.71]:B('Bronze',-.36,yy,.002,6.87,.018,.003,.001,e=.0004)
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
console_start={k:len(b.v) for k,b in batches.items()}
# Two empty seats, with curved banks of instruments looking forward.
B('Graphite',-.1,-6.485,.42,4.51,.225,.84)
B('Metal',-.1,-6.411,.848,4.4,.194,.058)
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
 B('Graphite',x,-6.015,.48,1.26,.392,.83,.079)
 B('Seal',x,-5.853,.856,1.389,.70,.104,.084)
 B('Metal',x,-5.846,.889,1.375,.692,.032,.071)
 B('Graphite',x,-5.846,.906,1.361,.681,.017,.062)
 B('Hull',x,-5.508,.867,1.18,.045,.072,.02)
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
  B('Metal',u,-4.587,.871,.052,.173,.596,.023)
  B('Hull',u,-4.536,.844,.072,.083,.497,.031)
  tube('Seal',(u,-4.579,.667),(u+sign*.057,-4.579,.667),.079,n=40)
  tube('Metal',(u+sign*.057,-4.579,.667),(u+sign*.067,-4.579,.667),.057,n=32)
  tube('Graphite',(u+sign*.067,-4.579,.667),(u+sign*.073,-4.579,.667),.034,n=12)
  B('Sage',x+sign*.229,-4.696,.824,.092,.113,.453,.045,e=.01)
  tube('Metal',(x+sign*.141,-4.562,1.092),(x+sign*.141,-4.537,1.31),.016)
  B('Graphite',x+sign*.153,-4.447,1.028,.061,.083,.12)
 B('Hull',x,-4.464,.86,.545,.067,.526,.033)
 B('Graphite',x,-4.425,.86,.464,.024,.359)
 for k in range(7):B('Metal',x,-4.406,.76+.034*k,.358,.021,.012,.005)
 tube('Metal',(x-.184,-4.39,1.045),(x+.184,-4.39,1.045),.015,n=20)
 B('Amber',x,-4.425,.641,.132,.008,.008)
 # Forward console. Recessed wells, separate radio stacks and twin instrument wings.
 for i in range(3):
  d=i-1
  xx=x+d*.44
  # Work in panel-local coordinates. Rotate complete instrument pods as units.
  start={n:len(b.v) for n,b in batches.items()}
  B('Metal',0,-.055,0,.439,.106,.337,.021)
  B('Graphite',0,-.003,0,.435,.062,.332,.018)
  B('Seal',0,.025,0,.397,.018,.275,.013)
  B('Display',0,.034,0,.373,.005,.249,.005,e=.001)
  B('Graphite',0,-.012,.172,.445,.184,.028,.012)
  B('Seal',0,.072,.163,.422,.012,.016,.004)
  for sign in [-1,1]:
   for side in [-1,1]:
    uv=sign*.201;zz=side*.15
    tube('Metal',(uv,.028,zz),(uv,.035,zz),.006,n=12)
    tube('Seal',(uv,.035,zz),(uv,.036,zz),.003,n=6)
   for k in range(6):
    B('Metal',sign*.207,.034,-.105+.041*k,.012,.012,.026,.003,e=.001)
   for k in range(8):
    B('Hull',-.153+k*.043,.033,sign*.149,.033,.011,.019,.003,e=.001)
    B('Ice' if k!=i+2 else 'Amber',-.153+k*.043,.039,sign*.149,.014,.002,.003,e=.0003)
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
  B('Hull',xx,-5.698,.923,.416,.281,.009,.015,e=.0015)
  B('Graphite',xx,-5.698,.929,.402,.267,.006,.01,e=.001)
  for sign in [-1,1]:
   for side in [-1,1]:
    round_column('Metal',xx+sign*.191,-5.698+side*.12,.932,.005,.002,n=16)
    round_column('Seal',xx+sign*.191,-5.698+side*.12,.934,.0024,.001,n=6)
  if i==1:
   # Keypad and mode annunciators.
   for row in range(4):
    for k in range(7):
     cx=xx+(k-3)*.051;cy=-5.781+.054*row
     B('Seal',cx,cy,.937,.048,.05,.01,.006)
     B('Hull' if k<6 else 'Red',cx,cy,.945,.043,.044,.014,.005,e=.002)
     B('Ice' if row!=0 or k>2 else 'Amber',cx,cy-.014,.953,.016,.003,.002,e=.0003)
     lettering(['NAV','HDG','SPD','ALT','AP','DIR','DIS'][k] if row==0 else ['1','2','3','4','5','6','7','8','9','0','ENT','CLR','F1','F2','A','B','C','D','E','F','ESC'][7*(row-1)+k],cx,cy+.004,.9526,.013)
   lettering('FLIGHT   DIRECTOR',xx,-5.586,.9326,.014)
  else:
   controls=['PWR','BUS','AUX','FAN','PIT','EXT'] if i==0 else ['COM','NAV','RDR','ILS','SYS','MAP']
   for k in range(6):
    cx=xx+(k-2.5)*.059;cy=-5.758
    for z,r,h,m in [(.933,.026,.006,'Seal'),(.939,.021,.011,'Metal'),(.95,.018,.024,'Graphite'),(.974,.016,.004,'Hull')]:
     round_column(m,cx,cy,z,r,h,n=24)
    for j in range(14):
     t=tau*j/14
     round_column('Metal',cx+.017*cos(t),cy+.017*sin(t),.952,.0014,.019,n=6)
    for j in range(11):
     t=-.66*pi+j*.132*pi
     B('Bone',cx+.027*sin(t),cy-.027*cos(t),.933,.0018,.005,.001,.0003,yaw=math.degrees(t),e=.0002)
    B('Ice',cx,cy-.01,.979,.002,.011,.002,e=.0003)
    lettering(controls[k],cx,-5.704,.933,.013)
    cy=-5.642
    B('Seal',cx,cy,.939,.049,.078,.014,.006)
    round_column('Metal',cx,cy,.946,.012,.006,n=8)
    yy=cy+(.014 if (k+i)%3==0 else -.014)
    tube('Metal',(cx,cy,.95),(cx,yy,.981),.0038,.0055)
    tube('Red' if k==5 else 'Bone',(cx,yy,.98),(cx,yy+(yy-cy)*.35,.991),.006,n=16)
    B('Amber' if k==5 else 'Ice',cx,cy-.028,.948,.021,.007,.003,e=.0004)
    if k in [0,5]:
     for sig in [-1,1]:
      ux=cx+sig*.021
      path_tube('Metal',[(ux,cy-.031,.942),(ux,cy-.027,.987),(ux,cy+.027,.987),(ux,cy+.031,.942)],.003)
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
stats={}
window=bpy.context.window
oldscene=window.scene
try:
 window.scene=scene
 for name,b in batches.items():
  ob,stats[name]=b.object()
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
