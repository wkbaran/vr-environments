"""Deterministic botanical growth for Tideglass's forward-rendered VR coast.

The coast provides the terrain and batched FBX writer. Roots, tapered stems,
forked crowns, pinnate fronds, and curved individual leaves are grown at fixed
seeds. Near plants have true serrated leaf profiles; distant plants use fewer
segments, avoiding giant polygonal rosettes and green rock-shaped proxy crowns.
UV0 encodes species, position along a leaf, and across its blade for the shader.
"""
from math import sin, cos, pi, tau, sqrt
import random
from mathutils import Vector


def grow(pt,face,rod,coast,summit,xy,homes,surface):
 rng=random.Random(832941);U=rng.uniform
 statistics={'trees':0,'shrubs':0,'fronds':0,'vines':0,'leaves':0}
 def blade(origin,theta,length,width,rise,species,detail):
  """Curved, slightly asymmetrical blade with an actual palmate/elliptic outline."""
  statistics['leaves']+=1
  x,y,z=origin; bend=U(-.14,.14)*length; phase=U(0,tau)
  def vertex(t,s):
   outline=sin(pi*t)**(.65 if species==7 else .91)
   if detail:outline*=1+.055*sin(12*pi*t+phase)
   w=width*outline*(1+.09*s*sin(4*t+phase));off=s*w+bend*t*t
   h=rise*t+length*.22*sin(pi*t)-abs(s)*w*.25+.06*w*sin(phase+8*t)*s
   return pt(x+cos(theta)*length*t-sin(theta)*off,y+sin(theta)*length*t+cos(theta)*off,z+h,species+.92*t,.5+.47*s)
  # Fine curvature only where it resolves spatially in the headset; tiny
  # leaflets and distant blades retain a central fold with fewer vertices.
  n=7 if detail and length>.28 else 5 if detail else 3
  sides=(-1,-.5,0,.5,1) if detail and length>.28 else (-1,0,1)
  start=vertex(0,0);last=None
  for i in range(1,n):
   t=i/n;row=[vertex(t,s) for s in sides]
   if last is None:
    for j in range(len(row)-1):face(start,row[j],row[j+1])
   else:
    for j in range(len(row)-1):face(last[j],row[j],row[j+1],last[j+1])
   last=row
  end=vertex(1,0)
  for j in range(len(last)-1):face(last[j],end,last[j+1])

 def stem(a,b,r1,r2,near):
  rod(a,b,r1,3,U(.65,1.),r2,8 if r1>.07 else 6 if near else 5)

 def twig(origin,theta,size,rise,near,species=7,pairs=4):
  """Alternate pairs on tapered woody shoots; leaf tips never share a single hub."""
  p=Vector(origin);d=Vector((cos(theta),sin(theta),0));prev=p
  for i in range(1,pairs+1):
   t=i/pairs;cur=p+d*(size*t)+Vector((0,0,rise*(t+.25*sin(pi*t))))
   stem(prev,cur,max(.005,.028*size*(1-.75*t)),max(.003,.013*size*(1-t)),near);prev=cur
   for sign in [-1,1]:
    L=size*U(.57,.88)*(1-.24*t);a=theta+sign*U(.62,1.55)
    blade(cur,a,L,L*U(.26,.41),L*U(-.35,.57),species,near)
  blade(prev,theta,size*.62,size*.20,size*.12,species,near)

 def shrub(x,y,z,size,near):
  statistics['shrubs']+=1
  for i in range(4 if near else 3):
   theta=i*2.399+U(-.4,.4);base=(x,y,z-.025*size)
   twig(base,theta,size*U(.53,.85),size*U(.44,.84),near,7+i%2,4 if near else 3)

 def fern(x,y,z,size,near):
  statistics['fronds']+=1
  for k in range(7 if near else 5):
   theta=k*2.399+U(-.24,.24);L=size*U(.73,1.16);prev=(x,y,z);n=8 if near else 5
   for i in range(1,n+1):
    t=i/n;cur=(x+cos(theta)*L*t,y+sin(theta)*L*t,z+L*(1.52*t-1.22*t*t));stem(prev,cur,.012*L*(1-.66*t),.006*L,near);prev=cur
    for side in [-1,1]:
     s=L*(.31-.24*t);blade(cur,theta+side*1.25,s,s*.18,-s*.21,8,near)

 def vine(x,y,z,L,near):
  statistics['vines']+=1;prev=(x,y,z);theta=U(0,tau);n=max(4,int(L*7))
  for i in range(1,n+1):
   t=i/n;cur=(x+.12*sin(t*8+theta),y+.12*cos(t*7+theta),z-L*t);stem(prev,cur,.011,.008,near);prev=cur
   for side in [-1,1]:
    l=U(.13,.25);blade(cur,theta+side*1.35+.4*sin(i),l,l*.37,-l*.60,7,near)

 def tree(x,y,z,h,near,palm=False):
  statistics['trees']+=1;az=U(0,tau);lean=Vector((cos(az)*h*.15,sin(az)*h*.15,0));root=Vector((x,y,z-.35));branches=[];prev=root
  steps=7 if near else 5
  for i in range(1,steps+1):
   t=i/steps;p=root+Vector((0,0,h*t))+lean*t*t
   stem(prev,p,.031*h*(1-.8*(i-1)/steps),.031*h*(1-.8*t),near);prev=p;branches.append(p)
  if palm:
   fern(*branches[-1],h*.52,near);return
  for bi in range(12 if near else 9):
   t=.19+.74*bi/(11 if near else 8);start=branches[min(steps-1,int(t*steps))];a=az+bi*2.399+U(-.4,.4)
   length=h*(.21+.11*sin(pi*t))*U(.78,1.16);D=Vector((cos(a),sin(a),0));mid=start+D*length*.52+Vector((0,0,length*.23));end=start+D*length+Vector((0,0,length*.48));stem(start,mid,h*.013,h*.007,near);stem(mid,end,h*.007,h*.0035,near)
   for j in range(3 if near else 2):
    scale=length*U(.65,.94);anchor=mid.lerp(end,1-j*.35);twig(anchor,a+(-1 if j%2 else 1)*U(.4,1.2),scale,scale*U(.02,.57),False,7,4)
  top=branches[-1]
  for j in range(4):twig(top,az+j*1.57,h*.22,h*.105,near,8,3)

 # Roof gardens: smaller understory and individually branched ornamental trees.
 for x,y,z,a,b in homes:
  near=abs(x)<50
  for j in range(30 if near else 18):
   angle=U(0,tau);X,Y=xy(x,y,a*.87,b*.87,angle);size=U(.32,.80)
   (fern if j%4==0 else shrub)(X,Y,z+3.97,size,near)
  for j in range(10 if near else 6):
   angle=U(.24,3.18);X,Y=xy(x,y,a+.04,b+.04,angle);vine(X,Y,z+3.95,U(.60,2.9),near)
  for j in range(3):
   angle=U(.4,2.9);X,Y=xy(x,y,a*.70,b*.69,angle);tree(X,Y,z+4.,U(1.45,2.4),near,j==2)

 # Coast-adapted wind-shaped trees and varied scrub. Do not plant inside the
 # built residences or on the perch. Sparse distant plants use lower leaf detail.
 for i in range(760):
  x=U(-36,99);s=U(2.3,25);y=coast(x)-s;z=summit(x,y)
  if z < -7:continue
  if abs(x)<4 and y>-5.9:continue
  if any(((x-X)/(a+.8))**2+((y-Y)/(b+.8))**2<1 and Z-1<z<Z+4.1 for X,Y,Z,a,b in homes):continue
  near=abs(x)<32 and abs(y)<24;size=U(.56,1.65)
  (fern if i%4==0 else shrub)(x,y,z-.04,size,near)
  if i%9==0:tree(x,y,z,U(3.1,6.4),near,i%4==0)

 # Close to the viewer: little plants, not metre-wide leaves occupying the rail.
 for i in range(42):
  x=U(-5,9);y=-U(3.55,5.35);z=summit(x,y)
  if z < -7:continue
  size=U(.27,.65) if abs(x)<3.4 else U(.44,.98)
  (fern if i%3==0 else shrub)(x,y,z,size,True)
  if i%7==0:vine(x,y,z+.25,U(1.6,3.7),True)
 # Clusters on the lip of the ravine and hanging gardens beneath the villas.
 for j in range(170):
  x=U(2,53);y=coast(x)-U(.7,6.7);z=summit(x,y)
  if z< -8 or any(((x-X)/a)**2+((y-Y)/b)**2<1.05 and Z-1<z<Z+4 for X,Y,Z,a,b in homes):continue
  shrub(x,y,z-.08,U(.78,1.55),False)
  if j%4==0:vine(x,y+.14,z,U(.7,2.9),False)
 for x,y,z,a,b in homes:
  if x>60:continue
  for i in range(12):
   t=U(.35,2.7);X,Y=xy(x,y,a+.06,b+.06,t)
   vine(X,Y,z+4.01,U(.48,2.2),False)
   shrub(*xy(x,y,a-.24,b-.24,t),z+4.02,U(.49,1.14),False)
 for i in range(110):
  x=U(74.5,89.5);y=U(133.5,148.5);z=summit(x,y)
  if z>4.3:shrub(x,y,z-.06,U(.36,.79),False)
 for x,y in [(83.65,139.35),(85,140.7)]:
  z=summit(x,y)
  if z>0:tree(x,y,z,3.525,False)
 # Sample the actual seaward face at several heights, including shelves
 # hidden below the highest point of a vertical terrain query.
 rng.seed(74219)

 statistics['understory']=0
 def carpet(x,y,z,size):
  statistics['understory']+=1
  o=(x,y,z-.028)
  for j in range(10):
   a=j*2.4+U(-.26,.26);L=size*U(.42,1.13)
   blade(o,a,L,L*U(.11,.28),L*U(-.34,1.4),7+j%2,False)
 for i in range(920):
  x=U(-9,40) if i<610 else U(-5,14)
  z=U(-8.55,10.8)
  hit=surface.ray_cast(Vector((x,-5,z)),Vector((0,1,0)),40)[0]
  if hit is None:continue
  y=-hit.y
  if -4.6<x<4.1 and y>-3.45 and -.9<z<4:continue
  if any(abs(x-X)<a+.25 and abs(y-Y)<b+.38 and Z-.6<z<Z+4.3 for X,Y,Z,a,b in homes):continue
  r=U(.24,.78)
  if i%9==0:fern(x,y-.035,z,r,False)
  elif i%5==0:shrub(x,y-.04,z,r,False)
  else:carpet(x,y-.045,z,r)
  if i%14==0:vine(x,y,z,U(.64,2.28),False)
 for i in range(620):
  x=U(-12,42);y=coast(x)-U(.3,17);z=summit(x,y)
  if z< -8.6 or z>18:continue
  if any(abs(x-X)<a+.1 and abs(y-Y)<b+.1 and Z-.6<z<Z+4.3 for X,Y,Z,a,b in homes):continue
  carpet(x,y,z,U(.25,.88))
 for x,y,z,a,b in homes:
  if x>55:continue
  for j in range(8):
   t=U(.17,3.15);L=U(.68,2.6)
   for k in range(3):
    X,Y=xy(x,y,a+.06,b+.06,t+.024*k)
    vine(X,Y,z+3.97,L*(1-.23*k),False)
 print('Botanical growth:',statistics,flush=True)
 return statistics
