"""Independent cliff residences in deck metres, designed for the 18 degree daybed view.
Blender 5.3 --background --factory-startup --python Tools/villas.py
"""
import bpy,random,math,sys
from math import sin,cos,pi,tau
from mathutils import Vector as V
from pathlib import Path
assert bpy.app.background
bpy.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).resolve().parents[1]
out=root/'Art'
rng=random.Random(8087)
U=rng.uniform
objects={'Residences':[],'LanternGlass':[],'Skyport':[],'Buttresses':[]}
class Batch:
 def __init__(self):self.v=[];self.f=[];self.uv=[];self.sm=[];self.flex=[];self.blade=[]
 def face(self,pts,k,w=1,smooth=False):
  i=len(self.v)
  self.v.extend((x,-y,z) for x,y,z in pts)
  self.f.append(tuple(reversed(range(i,i+len(pts)))))
  self.uv.extend([(k,1-w)]*len(pts) if k!=99 else [(0,0),(1,0),(1,1),(0,1)])
  self.sm.append(smooth)
  self.flex.extend([(0.,1.)]*len(pts))
  self.blade.extend([(0.,1.)]*len(pts))
 def bind(self,reach,phase,coords=None):
  self.flex[-len(reach):]=[(a,1.-phase) for a in reach]
  if coords:self.blade[-len(reach):]=[(u,1.-v) for u,v in coords]
 def save(self,label,key):
  if not self.v:return
  m=bpy.data.meshes.new(label);m.from_pydata(self.v,[],self.f);m.update()
  assert not m.validate()
  layer=m.uv_layers.new(name='Finish')
  for loop in m.loops:layer.data[loop.index].uv=self.uv[loop.vertex_index]
  if key in ('Residences','Buttresses'):
   # The shader rounds the first component to a finish ID. Keep that ID
   # and the mean luminance, but give each face UV area for tangent import.
   for face in m.polygons:
    count=len(face.loop_indices)
    for j,idx in enumerate(face.loop_indices):
     angle=tau*j/count
     layer.data[idx].uv.x+=.125*cos(angle)
     layer.data[idx].uv.y+=.003*sin(angle)
  if key in ('Residences','Buttresses'):
   for tag,values in [('Bend',self.flex),('Leaf',self.blade)]:
    extra=m.uv_layers.new(name=tag)
    for loop in m.loops:extra.data[loop.index].uv=values[loop.vertex_index]
   m.uv_layers.active_index=0
  o=bpy.data.objects.new(label,m);bpy.context.collection.objects.link(o)
  objects[key].append(o)
  print(label,len(m.polygons),flush=True)
def start(x,y,z,a=0):
 global O,X,Y,Z,B,G
 O=V((x,y,z));X=V((cos(a),sin(a),0));Y=V((-sin(a),cos(a),0));Z=V((0,0,1))
 B=Batch();G=Batch()
def end(label,group='Residences',scale=1.):
 # Scale the complete unit about its rock anchor, including the glazing and roof planting.
 if scale!=1.:
  for batch in (B,G):
   batch.v=[(O.x+scale*(x-O.x),-O.y+scale*(y+O.y),O.z+scale*(z-O.z)) for x,y,z in batch.v]
 B.save(label,group);G.save(label+' | glass','LanternGlass')
def p(x,y,z):return O+x*X+y*Y+z*Z
def rect(a,b,r,n=6):
 r=min(r,a,b)
 for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
  for i in range(n+1):
   t=(j+i/n)*pi*.5
   yield sx*(a-r)+r*cos(t),sy*(b-r)+r*sin(t)
def join(r,s,k,w=1):
 for i in range(len(r)):B.face((r[i-1],r[i],s[i],s[i-1]),k,w)
def slab(x,y,z,l,d,h,k,r=.34,b=.045,w=1,n=6):
 b=min(b,.46*h,.82*r)
 prev=None
 for dz,cut,shade in [(0,b,.61),(.3*b,.29*b,.8),(b,0,1),(h-b,0,1),(h-.3*b,.29*b,1.09),(h,b,1.14)]:
  ring=[p(x+u,y+v,z+dz) for u,v in rect(l*.5-cut,d*.5-cut,r-cut,n)]
  if prev:join(prev,ring,k,shade*w)
  else:B.face(ring[::-1],k,.37*w)
  prev=ring
 B.face(ring,k,w)
def block(c,a,b,d,k,w=1):
 r=[c+sx*a*.5+sy*b*.5-d*.5 for sx,sy in [(1,1),(-1,1),(-1,-1),(1,-1)]]
 s=[v+d for v in r]
 join(r,s,k,w);B.face(r[::-1],k,w*.56);B.face(s,k,w)
def box(x,y,z,l,d,h,k,w=1):block(p(x,y,z+h*.5),X*l,Y*d,Z*h,k,w)
def post(A,C,r,k,w=1,taper=1,n=7):
 axis=(C-A).normalized();u=axis.orthogonal().normalized()*r;v=axis.cross(u)
 ring=[u*cos(t*tau/n)+v*sin(t*tau/n) for t in range(n)]
 join([A+i for i in ring],[C+taper*i for i in ring],k,w)
 B.face([C+taper*i for i in ring],k,w)
# A separate stream keeps the original architecture, window choices and
# colony locations stable. Neighbouring leaves share the parent's bend.
bot=random.Random(31292).uniform
def branch(a,b,r,tip,wind0,wind1,phase,k=8,n=5):
 axis=(b-a).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
 rim=[u*cos(t*tau/n)+v*sin(t*tau/n) for t in range(n)]
 for i in range(n):
  B.face([a+rim[i-1]*r,a+rim[i]*r,b+rim[i]*tip,b+rim[i-1]*tip],k,.49)
  B.bind([wind0,wind0,wind1,wind1],phase)
def blade(a,m,b,side,fold,w,base,tip,phase,steps=4):
 # Pin the midrib, roll the lamina around it and taper its tip.
 for j in range(steps+1):
  t=j/steps
  c=a*(1-t)**2+2*m*t*(1-t)+b*t*t
  breadth=.032+sin(pi*t)**.76*(1.18-.46*t)
  mid=c+Z*(fold*breadth)
  reach=base+(tip-base)*t*t
  row=[c-side*breadth+Z*(fold*.31*t),mid,c+side*breadth-Z*(fold*.31*t)]
  if j:
   for i in (0,1):
    B.face([prev[i],prev[i+1],row[i+1],row[i]],8,w)
    B.bind([last,last,reach,reach],phase,[((j-1)/steps,i*.5),((j-1)/steps,(i+1)*.5),(t,(i+1)*.5),(t,i*.5)])
  prev=row;last=reach
def garden(x,y,z,l,d,s,trees=0):
 # Irregular mounds and folded leaves sit behind the edge flashing.
 for i in range(max(6,int(l*4))):
  q=p(x+U(-.49,.49)*l,y+U(-.49,.49)*d,z)
  h=s*U(.42,1.33)
  phase=bot(.03,.96)
  for j in range(14):
   a=U(0,tau);u=cos(a)*X+sin(a)*Y;v=sin(a)*X-cos(a)*Y
   length=U(.24,.68)*h;rise=U(.13,.7)*h
   m=q+u*length*.53+Z*rise
   f=q+u*length+Z*rise*U(.34,1.52)
   hue=.5*(U(.45,1.52)+U(.45,1.52))
   blade(q,m+Z*(rise*.44),f,v*length*bot(.10,.24),.026*h,hue,0.,bot(1.6,5.2)*h,phase,4 if O.x<40 else 3)
  if i%3==0 and y>0:
   a=p((q-O).dot(X),y+d*.5+.19,z)
   post(q,a,.022,8)
   count=int(U(5,26)*s)
   prevWind=0.
   for j in range(count):
    b=a+V((.04*sin(i+.72*j)+U(-.043,.043),U(-.036,.032),-.116))
    flex=(j+1)/count
    b+=X*(.029*cos(.43*j+i))+Y*(.023*sin(.61*j))
    currWind=flex**1.6*min(17.,count*.66)
    branch(a,b,.014-.007*flex,.013-.007*flex,prevWind,currWind,phase,n=4)
    leaf=X*cos(i+2.4*j)+Y*sin(i+2.4*j)
    span=Z.cross(leaf).normalized()
    size=bot(.12,.24)*(1.-.28*flex)
    blade(a,a+leaf*size*.79+Z*.026,b+leaf*size-Z*.064,span*size*.41,.019,U(.52,1.42),prevWind,currWind+1.2,phase)
    a=b;prevWind=currWind
 for i in range(trees):
  a=p(x+U(-.4,.4)*l,y,z);h=U(2.4,4.9)*s
  b=a+Z*h+X*.39
  phase=bot(2.01,2.97)
  branch(a,b,.091,.029,0.,9.,phase,2,7)
  for j in range(12):
   ang=U(0,tau);u=X*cos(ang)+Y*sin(ang)
   c=a.lerp(b,U(.52,.95));e=b+u*U(.45,1.25)+Z*U(-.93,.65)
   rootWind=9*(c.z-a.z)/h
   branch(c,e,.037,.011,rootWind,15.,phase,2)
   for m in range(26):
    v=e+X*U(-.51,.51)+Y*U(-.46,.46)+Z*U(-.24,.24)
    branch(e,v,.012,.006,15.,18.,phase,2,4)
    shade=U(.48,1.38)
    for k in range(4):
     angle=1.571*k+bot(-.54,.54)
     u=X*cos(angle)+Y*sin(angle)
     blade(v,v+u*.17+Z*bot(.08,.27),v+u*bot(.18,.39)+Z*bot(-.15,.14),Z.cross(u)*bot(.063,.118),.022,shade,18.,bot(20.,25.),phase,3)
# Ribbed ceramic hull, with actual apertures in both exposed elevations.
def cabin(l,d,h,pattern):
 r=min(1.7,.207*d);zt=.5*h;hh=.5*h-.38
 slab(0,0,.02,l,d,.41,1,r,.164)
 slab(0,0,h-.41,l,d,.41,1,r,.174)
 slab(0,0,-.12,l-.61,d-.61,.19,2,r-.17,.076)
 slab(0,0,-.27,l-1.15,d-1.15,.16,3,r-.28,.055)
 slab(0,0,h-.03,l-.34,d-.34,.13,3,r-.16,.05)
 slab(0,0,h+.066,l-.49,d-.49,.092,9,r-.2,.036)
 for j in range(4):
  a=j*pi/2
  c=p((l*.5-r)*(cos(a)-sin(a)),(d*.5-r)*(sin(a)+cos(a)),zt)
  row=[c+r*(cos(a+i*pi/32)*X+sin(a+i*pi/32)*Y) for i in range(17)]
  for f,g in zip(row,row[1:]):
   B.face([f-Z*hh,g-Z*hh,g+Z*hh,f+Z*hh],1)
 for j,(axis,n,span,dep) in enumerate([(X,Y,l,d),(-Y,-X,d,l),(-X,-Y,l,d),(Y,X,d,l)]):
  center=p(0,0,zt)+n*dep*.5
  m=span*.5-r
  if j>1:
   block(center-n*.1,axis*m*2,n*.2,Z*hh*2,1);continue
  count=1 if pattern==1 and j==1 else max(1,round(m*2/4.9))
  for i in range(count):
   width=m/count
   c=center+axis*((2*i+1-count)*width)
   tall=pattern==1 and j==1
   a= min(width-.23,.73 if tall else width*U(.68,.98))
   b=hh*(.87 if tall or pattern==1 and j==0 else U(.43,.54))
   radius=min(a*.7,b*.78)
   def ring(w,t,r,depth):return [c+axis*xx+Z*yy+n*depth for xx,yy in rect(w,t,r,9)]
   surround=ring(a,b,radius,0)
   # Each square corner meets the nine segments of the rounded opening
   # with a triangle fan. A second tiny arc here collapses in FBX.
   corners=[c+axis*width*sx+Z*hh*sy for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1))]
   for corner,v in enumerate(corners):
    first=10*corner
    B.face([corners[corner-1],v,surround[first],surround[first-1]],1)
    for edge in range(first,first+9):
     B.face([v,surround[edge+1],surround[edge]],1)
   for inset,off,k in [(.046,-.034,1),(.094,-.051,2),(.152,-.06,3),(.175,-.22,2),(.205,-.25,2)]:
    rr=ring(a-inset,b-inset,radius-inset,off);join(surround,rr,k);surround=rr
   G.face([c+axis*xx*a+yy*Z*b-n*.233 for xx,yy in ((-1,-1),(1,-1),(1,1),(-1,1))],99)
   # Inside a deep opening, stops and a shaded warm room beyond.
   block(c-n*1.52,axis*width*2,n*.15,Z*2*hh,6,U(.18,1.13))
   for sign in [-1,1]:
    block(c+axis*sign*(width-.035)-n*.8,axis*.07,n*1.48,Z*2*hh,5)
    block(c+Z*sign*(b-.13)-n*.85,axis*width*2,n*1.27,Z*.06,5)
   if a>1.6:
    for f in (-.44,.37):block(c+axis*f*a-n*.265,axis*.055,n*.083,Z*2*b,2)
   block(c-n*.88-Z*b*.68,axis*a*1.55,n*.49,Z*.4,4)
   block(c-n*1.21+Z*b*.61,axis*a*1.38,n*.064,Z*.041,7)
   if i>0:block(c-axis*(width-.014)+n*.004,axis*.024,n*.012,Z*hh*2,3)
 for side in [-1,1]:
  a=p(l*.31*side,d*.28,-.16);b=p(l*.31*side,-d*.59,-3.45)
  post(a,b,.26,3,taper=1.64,n=12)
  post(a-X*.34,b-X*.34,.061,2)
  box(l*.31*side,-d*.35,-1.1,.64,d*.88,.94,3)
  box(l*.31*side,.031,-.34,.21,d*.53,.074,0)
def pavilion(x,y,z,l,d,h,bright):
 slab(x,y,z-.2,l,d,.24,1,1.22,.095)
 slab(x,y,z,l-.47,d-.47,.12,5,.87,.04)
 slab(x,y,z+h-.14,l+.14,d+.14,.18,3,1.23,.062)
 slab(x,y,z+h,l+.44,d+.44,.448,1,1.49,.187)
 slab(x,y,z+h+.31,l-.37,d-.37,.17,9,1.08,.066)
 garden(x,y+d*.5-.89,z+h+.46,l-1.6,1,.89)
 garden(x-l*.5+.72,y,z+h+.46,.87,d-1.55,1.26)
 # Stepped ceiling coves, warm timber soffit, internal roller blinds.
 a=l*.5-.64;b=d*.5-.61
 box(x,y,z+h-.18,2*a+.6,2*b+.6,.06,5,1.1)
 for i in range(12):
  yy=y-b+.21+i*(2*b-.36)/11
  box(x,yy,z+h-.225,2*a-.28,.095,.049,7,bright*(.85 if i%3==2 else .36))
  box(x,yy+.082,z+h-.24,2*a,.054,.066,5)
 for side in (1,-1):
  box(x+side*(a-.06),y-b*.59,z+.09,.16,b*.86,h-.24,5)
 box(x,y-.64,z+.09,2*a,.17,h-.24,6,bright*.69)
 for i in range(13):
  box(x-a+.22+i*(a-.25)/6,y-.53,z+.1,.082,.17,h-.3,4)
 for axis,n,length,offset in [(X,Y,2*a,b),(-Y,-X,2*b,a),(Y,X,2*b,a)]:
  c=p(x,y,z)+n*offset
  num=round(length/1.46)
  for j in range(num):
   k=c+axis*length*(j/num-.5)
   step=axis*(length/num)
   G.face([k,k+step,k+step+Z*h,k+Z*h],99)
   block(k+Z*h*.5,axis*.064,n*.127,Z*h,2)
   block(k+n*.066+Z*h*.5,axis*.022,n*.021,Z*h,4)
   block(k+step*.5+Z*(h-.29),step,n*.088,Z*.084,3)
   if j in (1,num-2):
    for m in range(5):
     block(k+step*(m+.35)/5-n*.26+Z*h*.5,axis*.095+n*.053,n*.039,Z*(h-.39),5,1.14)
  for zz in [.15,h-.205]:
   block(c+Z*zz,axis*length,n*.13,Z*.056,4)
 # Occupied living space, library, suspended pendants and potted trees.
 for j in range(5):
  box(x-1.66+j*.88,y+.59,z+.14,.84,1.24,.46,10,.84)
  box(x-1.66+j*.88,y+.17,z+.51,.85,.22,.6,10)
 slab(x+.08,y+1.56,z+.36,2.05,.86,.13,5,.36,.05)
 box(x,y+1.56,z+.09,1.06,.61,.28,3)
 for i in range(5):
  box(x+a-.44,y+.13,z+.46+i*.45,.66,b*1.53,.054,5)
  for j in range(14):
   box(x+a-.51,y-b*.62+j*b*.088,z+.516+i*.45,.27,.14,U(.17,.38),rng.choice([4,10,5,2]))
 for i in range(3):
  xx=x-a*.56+i*a*.49;zz=z+h-U(1.14,1.53)
  post(p(xx,y+1.52,zz),p(xx,y+1.22,z+h),.015,2)
  slab(xx,y+1.22,zz,.45,.45,.19,7,.22,.077,bright*1.8)
  slab(xx,y+1.22,zz+.14,.59,.59,.094,4,.29,.04)
 for direction in (-1,1):
  # A recessed linear fixture over the glazed wall, plus a table lamp on each return.
  box(x,y+direction*(b-.18),z+h-.326,2*a-.67,.081,.047,7,bright*.76)
  tx=x+direction*a*.6
  slab(tx,y+b*.64,z+.1,.76,.76,.62,5,.37,.043)
  post(p(tx,y+b*.64,z+.72),p(tx,y+b*.64,z+1.12),.046,4)
  slab(tx,y+b*.64,z+1.09,.4,.4,.32,7,.198,.14,1.65)
 for side in [-1,1]:
  xx=x+side*(a-.69);yy=y+b-.64
  slab(xx,yy,z+.11,.65,.65,.6,10,.31,.06)
  garden(xx,yy,z+.68,.44,.41,1.5)
footprints=[]
def villa(name,x,y,z,az,l,d,h,style,bright,scale=1.):
 footprints.append((x,y,z,az,l*scale,d*scale,h*scale,style))
 start(x,y,z,az)
 cabin(l,d,h,style)
 garden(0,d*.5-.79,h+.15,l-1.92,1.27,1.12,1 if style==2 else 0)
 garden(-l*.5+.79,0,h+.15,.98,d-1.46,1.16)
 garden(0,d*.5-.54,h+.17,l-2,.58,.86)
 if style!=1:
  pavilion(-l*.118,-d*.25,h+.215,l*.851,d*.734,3.14,bright)
  garden(l*.385,d*.13,h+.14,2,3,.86,1)
 if style==1:
  # Tapered foot and a short, covered hillside link.
  slab(0,-d*.67,.23,l*.52,d*.96,2.52,1,.49,.078)
  for j in range(3):slab(0,.12,-.32-j*.23,l-.74-j*.84,d-.67-j*.89,.25,3,.62,.076)
  box(0,.14,-1.56,.56,.66,1.32,2)
  for j in range(4):box(0,d*.38-j*.31,-.51,1.54,.115,.088,0)
 if z<-3:
  # Abutment embedded in the uphill end of the grassy shelf.
  for i in range(3):
   slab(0,-d*(.28+.068*i),-.65-i*.81,l*(.66-.068*i),d*.69,.86,3,.83,.09)
  for xx in (-l*.278,l*.278):
   post(p(xx,d*.24,-.33),p(xx,-d*.67,-3.39),.24,3,taper=1.69)
 # Long consoles disappear inside the slope. Recessed beam ends with dark underside trim.
 for side in (-1,1):
  x0=side*l*.233
  box(x0,-d*.57,-.93,.54,d*1.63,.74,3)
  box(x0,-d*.57,-.98,.32,d*1.58,.06,4)
  post(p(x0,d*.19,-.48),p(x0,-d*1.06,-4.8),.29,2,taper=1.52)
  for m in range(5):
   box(x0,d*(.11-.13*m),-.999,.24,.41,.061,0)
  for m in range(4):
   post(p(x0+.19*m,d*.34,-.13),p(x0+.19*m,-d*.49,-.13),.064,3)
 if style==2:
  for xx in [-l*.26,l*.26]:
   post(p(xx,d*.16,-.53),p(xx,-d*.95,-12.7),.31,3,taper=2.13)
   post(p(xx,-d*.23,-.73),p(xx,-d*.85,-12.26),.33,2,taper=1.28)
 end(name,scale=scale)
 start(x,y,z,az)
 # The outer plantings bridge the old rock and each new foundation.
 garden(-l*.38,-d*.12,.22,3.9,d*.69,1.56,1)
 garden(-l*.53,-d*.28,-.58,3.52,d*.56,1.19)
 garden(-l*.42,d*.15,-.29,2.1,d*.6,1.39)
 for j in range(21):
  xx=U(-l*.49,-l*.29);yy=U(-d*.43,d*.22)
  a=p(xx,yy,.12);b=p(xx+U(-.57,.71),yy-.2,-U(.71,2.89))
  # Tuck the planter back into the hillside. Taper the hanging growth at the tip.
  post(a,b+Y*(-.34*d)+Z*.46,U(.12,.26),8,U(.5,1.56),.19)
 end(name+' | rooted edge','Buttresses',scale)
# Four sites follow the shore. The two upper suites own compact satellite rooms.
# The study sits on the near (camera-left) shoulder. The lookout crowns the high suite.
villa('01 | Long garden',31.8,-6.99,-1.14,.408,14.45,11.04,3.02,0,1.03)
villa('01a | Garden study',26.8,-13.1,7.04,.355,5.64,6.74,3.39,1,.76)
villa('02 | Upper terrace',54.2,-3.18,11.68,.475,16.28,13.41,3.29,2,1.09)
villa('02a | Lookout',54.9,-5.74,19.64,.368,6.79,7.83,3.46,1,.84)
villa('03 | Cove',74.2,12.82,-3.57,.325,11.92,10.7,2.92,0,.84,.78)
villa('04 | Last light',93.3,25.92,-6.41,.211,12.72,10.18,2.91,0,.87,.70)
# Raised cape. The conical braces disappear inside the outer basalt shoulder.
start(201,58.5,56,.07)
def disc(x,y,z,a,b,h,k,w=1):
 slab(x,y,z,a*2,b*2,h,k,min(a,b)*.98,min(.59,h*.26),w,34)
def drum(x,y,z,r,h,num,level):
 disc(x,y,z,r-1.18,r-1.18,h,2)
 disc(x,y,z-.05,r,r,.59,1)
 disc(x,y,z+h-.56,r+.08,r+.08,.66,1)
 disc(x,y,z+.61,r-.16,r-.16,.24,3)
 for j in range(num):
  t=tau*j/num
  n=X*cos(t)+Y*sin(t);s=X*sin(t)-Y*cos(t);c=p(x,y,z)+n*(r-.66)
  width=2*(r-.66)*math.tan(pi/num)
  if j%12 in [3,4,9]:
   block(c+Z*h*.5,s*width,n*1.05,Z*(h-.66),1,U(.6,.97))
   for i in [-1,0,1]:
    block(c+Z*h*.5+n*.58+s*i*width*.28,s*.111,n*.29,Z*(h-.74),3)
  else:
   block(c+Z*h*.51,s*width,n*.32,Z*(h-1.34),2)
   m=U(.35,1.31) if rng.random()<level else U(.009,.053)
   for i in [-1,1]:
    block(c+Z*h*.51+n*.179+s*i*width*.238,s*width*.36,n*.054,Z*(h-2.53),6,m)
   block(c+Z*h*.5+s*width*.49,s*.12,n*.81,Z*(h-.49),3)
  if j%3==0:post(c+Z*.52+n*.86,c+Z*.79+n*.86,.155,7,1.55)
# Preserve the sequence of lights in the occupied drums.
for _ in range(64):U(.22,1.5)
drum(0,0,25.7,32.8,5.41,55,.41)
drum(.8,-1.4,31.16,30.1,4.68,50,.28)
drum(3,-2.6,35.86,25.72,5.02,46,.33)
disc(3,-2.6,40.78,26.37,26.37,.69,3)
for x,y,r,count in [(-7,3,9.4,3),(10,11,7.48,3),(13,-9,8.43,3),(-4,-14,5.9,2)]:
 for i in range(count):drum(x,y,41.38+4.36*i,r-i*.31,4.36,22,.32)
 disc(x,y,41.38+4.36*count,r-.71,r-.71,.84,1)
 post(p(x,y,41),p(x,y,45.6+4.36*count),.123,3)
 post(p(x,y,45.6+4.36*count),p(x,y,45.9+4.36*count),.18,7)
# Four full-height transfer floors, progressively narrower towards the cliff.
# Outer fascias throw a deep shadow over the inset machinery bays.
tiers=[(21.,33.45,96),(16.25,27.8,80),(11.5,21.45,64),(6.75,15.7,48)]
for level,(z,r,count) in enumerate(tiers):
 y=-level*.46
 disc(0,y,z,r,r,1.06,3,1.48)
 disc(0,y,z+.88,r-.49,r-.49,3.9,2)
 disc(0,y,z+3.93,r+.04,r+.04,.81,3,2.12)
 disc(0,y,z+3.85,r-.11,r-.11,.19,1,.55)
 for j in range(count):
  t=tau*(j+.17*level)/count
  n=X*cos(t)+Y*sin(t);s=X*sin(t)-Y*cos(t)
  c=p(0,y,z+2.46)+n*(r-.43)
  width=2*(r-.43)*math.tan(pi/count)
  # Mix service shutters, glazed bays and pairs of structural fins.
  shutter=(j+level*3)%11 in (0,1,5)
  block(c,s*(width-.06),n*.27,Z*2.98,3 if shutter else 2,1.62 if shutter else .76)
  block(c+s*width*.46+n*.12,s*.19,n*.81,Z*3.15,3,1.6)
  if shutter:
   for k in (-1,0,1):block(c+s*k*.49+n*.22,s*.13,n*.23,Z*2.75,2)
  else:
   lit=(j*7+j//3+level*9)%23
   warm=lit in (1,4,6,7,13,19) and level<3
   block(c+n*.16,s*(width-.37),n*.08,Z*1.68,7 if warm else 1,
         .082+.032*(lit%5) if warm else .39+.21*(j%4))
  if j%4==0:
   # Radial webs bridge the soffit to the top of the next drum.
   lower=tiers[level+1][1] if level<3 else 10.
   block(p(0,y,z-.055)+n*((r+lower)*.5-.34),s*.36,n*(r-lower+.46),Z*.39,3,1.12)
# A swept concrete bearing flares out beneath the last floor. Overlapping
# landward foot and return wall bury the spring of the curve inside the rock.
def bearing(z,y,rx,ry):
 return [p(rx*cos(tau*i/96),y+ry*sin(tau*i/96),z) for i in range(96)]
profile=[(-15,-14.,8.,6.),(-10,-10.5,8.,7.),(-6,-8.,8.2,7.9),
         (-3,-6.7,8.35,8.45),(0,-5.9,8.8,9.35),(2,-5.,9.25,10.15),
         (3.75,-4.1,10.,11.2),(5,-3.25,11.1,12.2),(6.86,-2.6,13.2,13.2)]
for i,row in enumerate(profile):
 rim=bearing(*row)
 if i:join(prev,rim,3,2.13-.14*i)
 else:B.face(rim[::-1],3)
 prev=rim
B.face(prev,3)
for j in range(20):
 t=tau*j/20
 line=[p(rx*cos(t),y+ry*sin(t),z) for z,y,rx,ry in profile]
 for i in range(1,len(line)):
  post(line[i-1],line[i],.38 if j%4==0 else .135,2,.95,n=8)
disc(0,-2.65,5.71,13.18,13.18,1.12,3,1.42)
disc(0,-2.65,6.49,13.86,13.86,.42,2)
slab(0,-14.3,-12,15,19,18.91,3,3,.69,1.19)
slab(0,-14.5,-15,13.8,18,8,3,3,.71,1.)
end('Cape | Skyport','Skyport')
for key,group in objects.items():
 if '--cape' in sys.argv and key!='Skyport':continue
 if '--gardens' in sys.argv and key not in ('Residences','Buttresses'):continue
 bpy.ops.object.select_all(action='DESELECT')
 for o in group:o.select_set(True)
 bpy.context.view_layer.objects.active=group[0]
 # Triangulate only the FBX, retaining editable n-gons in Villas.blend.
 if key in ('Residences','Buttresses'):
  for o in group:o.modifiers.new('Export triangles','TRIANGULATE')
 bpy.ops.export_scene.fbx(use_tspace=False,filepath=str(out/('SM_'+key+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
 if key in ('Residences','Buttresses'):
  for o in group:o.modifiers.remove(o.modifiers['Export triangles'])
# Individual objects, named by site, retained for editing in Blender.
palette=[('Shadow',(.04,.055,.06)),('Ceramic',(.63,.74,.76)),('Seal',(.02,.04,.05)),('Frame',(.12,.17,.19)),('Bronze',(.37,.146,.05)),('Cedar',(.34,.13,.052)),('Room',(1,.32,.069)),('Lamp',(1,.61,.2)),('Leaves',(.048,.195,.082)),('Soil',(.04,.05,.023)),('Seat',(.48,.145,.055)),('Glass',(.083,.205,.28))]
materials=[]
for name,color in palette:
 m=bpy.data.materials.new(name);m.use_nodes=True
 shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 shader.inputs['Base Color'].default_value=(*color,1)
 if name in ['Lamp','Room']:
  shader.inputs['Emission Color'].default_value=(*color,1);shader.inputs['Emission Strength'].default_value=3
 if name=='Glass':shader.inputs['Transmission Weight'].default_value=.94
 materials.append(m)
for g,group in objects.items():
 for o in group:
  for m in materials:o.data.materials.append(m)
  uv=o.data.uv_layers[0].data
  for f in o.data.polygons:f.material_index=11 if g=='LanternGlass' else round(uv[f.loop_start].uv.x)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Villas.blend'),compress=True)
import json
if '--cape' in sys.argv or '--gardens' in sys.argv:
 assert json.loads((out/'villa_layout.json').read_text())==json.loads(json.dumps(footprints))
else:
 (out/'villa_layout.json').write_text(json.dumps(footprints,indent=1))
