"""Mixed terrace plantings in metres. UV0 stores species and leaf coordinates."""
from math import sin,cos,tau,pi
from mathutils import Vector
from random import Random

def plant(batches,rect,box,path_tube):
 rng=Random(73349);u=rng.uniform
 f=batches['Fern'];pot=batches['Ceramic'];earth=batches['Charcoal']
 up=Vector((0,0,1))
 def direction(a):return Vector((cos(a),sin(a),0))
 def leaf(origin,angle,length,width,rise,bow,kind,n=8):
  # The narrow midrib and rolling edges share vertices along the entire blade.
  axis=direction(angle);side=direction(angle+pi/2);curl=u(-.19,.19);twist=u(-.6,.6);phase=u(0,tau)
  def vertex(t,s):
   mid=origin+axis*(length*t)+up*(rise*t+bow*sin(pi*t))+side*(length*curl*t*t)
   w=width*sin(pi*t)**(.61 if kind!=3 else .82)*(1.23-.48*t)
   w*=1+.046*sin(7*pi*t+phase)+.017*sin(16*pi*t+phase)
   point=mid+side*(s*w)+up*(w*(.57*s*twist+.22*abs(s)**.57+.19*sin(9*t+phase)*s-.36*s*s))
   return f.point(point,(kind+.87*t,.5+.48*s))
  prev=None;root=vertex(0,0)
  sides=(-1,-.68,-.31,-.07,0,.07,.31,.68,1) if n>=10 else (-1,-.29,0,.29,1) if n>=8 else (-1,0,1)
  for j in range(1,n):
   row=[vertex(j/n,s) for s in sides]
   for k in range(len(sides)-1):
    if prev is None:f.face(root,row[k],row[k+1],smooth=True)
    else:f.face(prev[k],row[k],row[k+1],prev[k+1],smooth=True)
   prev=row
  tip=vertex(1,0)
  for k in range(len(sides)-1):f.face(prev[k],tip,prev[k+1],smooth=True)
 def frond(o,a,L):
  v=direction(a);lean=u(.56,.88)
  def at(t):return o+v*(L*.82*t**1.42)+up*L*(t*lean+.28*sin(pi*t))
  path_tube('Fern',[at(i/12) for i in range(13)],.0026,5)
  for i in range(15):
   t=.19+.052*i
   for sign in (-1,1):
    l=L*(.035+.15*sin(t*pi)**.8)*u(.87,1.12)
    leaf(at(t+sign*.008),a+sign*(1.4-.72*t),l,.117*l,l*(.58-.82*t),l*.18,1,7)
  leaf(at(.94),a,.086*L,.011*L,-.017*L,.009*L,1,5)
 def trough(x,y,w,d,h,count,scale):
  r=min(w,d)*.34
  box('Charcoal',x,y,.045,w*.84,d*.84,.037,r,bevel=.009)
  # Curved hollow stoneware profile with a rolled inner lip.
  prev=None
  for z,k in ((.065,.81),(.071,.86),(.103,.91),(h-.04,.997),(h-.014,1),(h-.005,.99),(h,.96),(h-.003,.91),(h-.016,.89),(h-.09,.86)):
   row=[pot.point((x+k*dx,y+k*dy,z)) for dx,dy in rect(w,d,r,14)]
   if prev:pot.connect(prev,row)
   prev=row
  box('Charcoal',x,y,h-.089,.871*w,.871*d,.054,r*.90,bevel=.007)
  # Irregular mulch and small pebbles under the foliage.
  for _ in range(int(1350*w*d)):
   dx=u(-.415,.415)*w;dy=u(-.405,.405)*d
   if (dx/w)**2+(dy/d)**2>.227:continue
   a=u(0,tau);rad=u(.006,.021);o=Vector((x+dx,y+dy,h-.034))
   ids=[earth.point(o+direction(a+i*tau/6)*rad*u(.66,1.21)+up*u(-.005,.002)) for i in range(6)]
   top=earth.point(o+up*rad*u(.35,1.05))
   for i in range(6):earth.face(ids[i-1],ids[i],top,smooth=True)
  def anchor(dx,dy):return Vector((x+dx*w,y+dy*d,h-.04))
  for j in range(count):
   o=anchor(u(-.12,.12),.64*((j+.5)/count-.5))
   if j%2==0:
    for i in range(8):
     a=i*2.4+u(-.2,.2);frond(o,a,scale*u(.44,.80))
   # Broad glossy rosettes and fine strap-leaf sedges.
   for i in range(15):
    a=i*2.4+j;L=scale*u(.17,.39);rise=(.15+i*.059)*scale*.5
    leaf(o+direction(a)*.018,a,L,L*u(.16,.30),rise,L*.44,2 if j%2 else 4,18)
  for i in range(11*count):
   o=anchor(u(-.33,.33),u(-.33,.33))
   a=u(0,tau)
   for k in range(6):
    L=scale*u(.084,.26);t=a+k*2.4
    leaf(o,t,L,u(.005,.012),L*u(.3,1.62),L*.48,3,8)
  # Creeping stems run over the rim, with leaves in opposing pairs.
  for j in range(count*5):
   sign=-1 if x>0 else 1
   dy=u(-.36,.36);L=u(.11,h-.095)
   def at(t):
    return Vector((x+sign*w*(.30+.25*min(1,t*3.4))+.016*sin(7*t+j),y+dy*d+.041*sin(t*5+j),h-.039+.116*sin(pi*min(t*1.66,.65))-L*max(0,t-.32)*1.43))
   path_tube('Fern',[at(i/10) for i in range(11)],.0018,4)
   for i in range(1,10):
    for s in (-1,1):
     l=u(.036,.083)
     leaf(at(i*.10),s*1.04+(pi if sign<0 else 0)+u(-.22,.22),l,l*.43,-.42*l,l*.26,5,6)
  print('Mixed planting',x,y,w,d,'crowns',count,flush=True)
 trough(1.57,-2.075,.53,.535,.345,3,.96)
 trough(-2.682,1.87,.285,.53,.397,3,1.05)
 # Narrow planter just inside the glass, outside the walkable strip.
 trough(2.308,-1.13,.206,1.26,.236,6,.59)

 # Steer outer shoots back inward around rail glazing, timber slats and lamp shades.
 def limit(value,cap,edge=.115):
  gap=value-cap+edge
  return value if gap<=0 else cap-edge/(1.+gap/edge)
 for i,(x,ny,z) in enumerate(f.v):
  y=-ny
  if x<0:
   x=-limit(-x,2.808,.088)
   x=limit(x,-2.27,.105)
  elif x<2.01 and y< -1.70:
   x=-limit(-x,-1.20-.165*min(1,max(0,(z-.42)/.26)),.101)
  y=(1 if y>0 else -1)*limit(abs(y),2.416)
  x=limit(x,2.59-.25*(y/2.46)**2,.11)
  f.v[i]=(x,-y,z)
