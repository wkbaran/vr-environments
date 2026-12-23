"""Blender 5.0, metre units. +X looks down the coast, +Y toward open water in Unreal."""
import bpy,math,random,sys
from pathlib import Path
from math import sin,cos,pi,exp,sqrt,tau
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
HQ='--hq' in sys.argv
REFINED='--refined-foliage' in sys.argv
assert not REFINED or HQ,'Refined foliage must target the V3 sources'
d=Path(__file__).resolve().parent/('SourcesV3' if HQ else 'Sources'); d.mkdir(exist_ok=True)
random.seed(427);rand=random.random;U=random.uniform
sys.path.insert(0,str(Path(__file__).resolve().parent))
import storm_geometry as storm
bake=storm.Bake()
v=[];f=[];uv=[]
def pt(x,y,z,m=0,w=1):
 v.append((x,-y,z));uv.append((m,1-w));return len(v)-1
def face(*ids): f.append(ids[::-1])
def save(name):
 if REFINED and name not in ('SM_Canopy','SM_Headland','SM_Habitat','SM_Glazing','SM_Spindrift'):
  v.clear();f.clear();uv.clear();return
 if '--detail' in sys.argv and name not in ('SM_Habitat','SM_Glazing','SM_Canopy'):
  v.clear();f.clear();uv.clear();return
 if HQ:name+='HQ'
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
 o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 layer=mesh.uv_layers.new()
 for l in mesh.loops:layer.data[l.index].uv=uv[l.vertex_index]
 if REFINED:bake.project(mesh,name,v,f)
 if name=='SM_HeadlandHQ':
  import numpy as np
  # Interpolate normals across the continuous slope. Blur the sparse ray bake
  # over connected neighbours only so adjacent boulders stay independent.
  for poly in mesh.polygons:poly.use_smooth=True
  indices=np.empty(len(mesh.loops),dtype=np.int32)
  mesh.loops.foreach_get('vertex_index',indices)
  sample=np.empty(len(indices)*2,dtype=np.float32)
  mesh.uv_layers[1].data.foreach_get('uv',sample)
  values=np.zeros((len(v),2),dtype=np.float32)
  values[indices]=sample.reshape(-1,2)
  edges=np.empty(2*len(mesh.edges),dtype=np.int32)
  mesh.edges.foreach_get('vertices',edges)
  adjacent=edges.reshape(-1,2)[:,::-1].ravel()
  degree=np.maximum(1,np.bincount(edges,minlength=len(v)))[:,None]
  for i in range(3):
   accum=np.zeros_like(values)
   np.add.at(accum,edges,values[adjacent])
   values=.53*values+.47*accum/degree
  mesh.uv_layers[1].data.foreach_set('uv',values[indices].astype('f').ravel())
 mesh.materials.append(bpy.data.materials.new(name))
 bpy.ops.export_scene.fbx(filepath=str(d/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
 print(name,len(v),len(f),flush=True);v.clear();f.clear();uv.clear()
def bridge(a,b):
 for j in range(len(a)):face(a[j-1],a[j],b[j],b[j-1])
def rod(a,b,r,m,w=1,r2=None,n=5):
 if HQ and not REFINED:n=max(n,8)
 a=Vector(a);b=Vector(b);z=(b-a).normalized();x=z.orthogonal().normalized();y=z.cross(x)
 def ring(p,R):return [pt(*(p+R*(cos(t*tau/n)*x+sin(t*tau/n)*y)),m,w) for t in range(n)]
 l=ring(a,r);h=ring(b,r if r2==None else r2);bridge(l,h);face(*h);face(*l[::-1])
def mass(x,y,z,rx,ry,h,m=0,n=16,k=9,w=1):
 if HQ and x<100 and x>-45 and m==0:n=max(n,24);k=max(k,15)
 seed=U(-20,20)
 for i in range(k+1):
  a=-1.52+3.04*i/k
  ring=[]
  for j in range(n):
   t=tau*j/n
   rr=cos(a)**.57*(1+.13*sin(t*3+seed+a)+.08*cos(t*7+seed)+U(-.081,.081))
   zz=z+h*(sin(a)+U(-.095,.095)*cos(a))
   ring.append(pt(x+rx*(rr*cos(t)+.18*sin(a)),y+ry*rr*sin(t),zz,m,w*(.68+.29*sin(a)+U(-.12,.12))))
  if i:bridge(last,ring)
  last=ring
 face(*last)
def coast(x):return -5+.173*x+1.6*sin(.19*x)-5.3*exp(-((x-25)/16)**2)
def ground(x,s):
 return -10.8+min(1,s/6)**.59*(10.1+2.7*sin(.17*x)+1.9*cos(.47*x)+2.5*sin(.31*s+.24*x))+max(0,s-6)*(.96+.27*sin(.17*x))+.006*s*s
# Parallel stone ribs, broken by gullies and broad planted shelves
for i in range(352 if HQ else 234):
 x=-90+i*(1.03 if HQ else 1.55)
 row=[]
 for j in range(76 if HQ else 48):
  s=j*(.82 if HQ else 1.31)
  X=x+U(-.35 if HQ else -.53,.35 if HQ else .53);Z=ground(X,s)+U(-.75 if HQ else -.92,.75 if HQ else .92)
  row.append(pt(X,coast(X)-s+U(-.43 if HQ else -.68,.43 if HQ else .68),Z if j else -16,0,U(.5,1.1)))
  if i and j:face(prev[j-1],row[j-1],row[j],prev[j])
 prev=row
for i in range(250 if HQ else 182):
 x=U(-48,153);s=U(2.7,43);y=coast(x)-s;h=U(3,10)
 mass(x,y,ground(x,s)-h*.76,U(2,7),U(2,5),h,0,12,8)
for x,y,r,h in [(10,6,2.35,3.5),(12,8,1.2,1.6),(25,1,3.9,4.3),(30,3,1.3,1.7),(43,16,4,5),(47,17,2,2.4),(70,11,5,4),(76,12,3,3),(96,31,6,6),(-8,9,3,4),(-24,22,5,5)]:
 mass(x,y,-11.8,r,r*.82,h,0,22,12)
 for j in range(7):
  a=U(0,tau);mass(x+cos(a)*r*1.12,y+sin(a)*r,-11.95,r*U(.21,.63),r*.4,h*U(.21,.54),0,9,6)
for i in range(165 if HQ else 100):
 x=U(-38,160);mass(x,coast(x)+U(-1.3,1.3),-10.8,U(.7,3),U(1,3),U(.6,4),0,10,6)
for x,y,h in [(97,-29,61),(132,-20,77),(177,-8,89),(202,8,99),(249,14,104),(-62,-25,56),(-121,20,76),(-156,58,53),(-186,93,35)]:
 mass(x,y,-12,36,26,h,0,36,24)
if HQ:
 # Fractured volcanic plug. Offset rings share fractures along the bedding dip.
 R=random.Random(671);uniform=R.uniform
 def stack(x,y,rx,ry,h,n=10):
  x=82+1.5*(x-41);y=141+1.5*(y-21);rx*=1.5;ry*=1.5;h*=1.5
  angles=[tau*(j+uniform(-.27,.27))/n for j in range(n)]
  plan=[(rx*cos(a)*uniform(.76,1.14),ry*sin(a)*uniform(.84,1.11),uniform(-.09,.09)) for a in angles]
  for i,(t,r) in enumerate([(-.65,1.3),(.06,1),(.32,.83),(.38,.78),(.82,.72),(.965,.57),(1,.43)]):
   ring=[]
   for dx,dy,dz in plan:
    k=r*uniform(.94,1.05)
    ring.append(pt(x+dx*k+.12*t*h,y+dy*k-.065*t*h,-11+h*(t+dz)+.28*dx-.37*dy,12,uniform(.63,.87)))
   if i:bridge(last,ring)
   last=ring
  face(*last)
 stack(41,21,4.8,4.1,14.8,17)
 stack(40,24.6,3,2.8,8.6)
 stack(42,16.7,2.5,2.2,10.3)
 stack(39,29,1.7,1.65,3.9)
 for j in range(68):
  a=tau*j/68;r=uniform(.68,1.42)
  stack(41+4.6*r*cos(a),21+5.2*r*sin(a),uniform(.65,1.57),uniform(.58,1.36),max(1.,(1.5-r)*uniform(9,18)),7)
 # Fractured stone spur continuous with the land, broad enough for the station.
 def spur(x,y,rx,ry,top):
  sectors=52
  offsets=[uniform(.91,1.09) for j in range(sectors)]
  for i,(z,r) in enumerate([(-18,1.43),(-8,1.31),(-4,1.17),(1,1.14),(8,1.01),(11,.97),(12,.91),(18,.86),(top-1,.80),(top,.72)]):
   ring=[]
   for j in range(sectors):
    a=tau*j/sectors;k=r*offsets[j]*(1+.068*sin(5*a+.16*i)+.032*cos(9*a+.12*i))
    ring.append(pt(x+rx*k*cos(a)+.09*(top-z),y+ry*k*sin(a)-.18*(top-z),z+uniform(-.58,.58),0,uniform(.61,.87)))
   if i:bridge(last,ring)
   last=ring
  face(*last)
 spur(151,14,19,17,24.4);spur(158,-4,21,24,22.7)
 from mathutils.bvhtree import BVHTree
 if REFINED:
  storm.basalt(pt,face,bridge,coast,ground)

 surface=BVHTree.FromPolygons(v,f)
 def summit(x,y):
  hit=surface.ray_cast(Vector((x,-y,120)),Vector((0,0,-1)))[0]
  return hit.z if hit else -100
save('SM_Headland')
if '--rocks-only' in sys.argv:sys.exit(0)
# Squircle decks with rolled rims, setback glass, and amber interiors.
def xy(x,y,a,b,t):
 return (x+a*math.copysign(abs(cos(t))**.56,cos(t)),y+b*math.copysign(abs(sin(t))**.56,sin(t)))
def shell(x,y,z,a,b,h,m,w=1,bev=.12,n=48):
 if HQ:n=max(n,72)
 for i,(offset,dz,g) in enumerate([(bev,0,.36),(bev*.23,bev*.35,.6),(0,bev,.88),(0,h-bev,1),(bev*.23,h-bev*.3,1.08),(bev,h,1.12)]):
  ring=[pt(*xy(x,y,a-offset,b-offset,tau*j/n),z+dz,m,w*g) for j in range(n)]
  if i:bridge(last,ring)
  else:face(*ring[::-1])
  last=ring
 face(*last)
panes=[]
def room(x,y,z,a,b,h):
 # Give the glazing a real setback and furnish the seaward arc. All details
 # batch with the building, so there are no individual furniture actors.
 state=random.getstate()
 random.seed(round(137*x+93*y+617*z))
 shell(x,y,z+.79,a-2.3,b-2.25,h-1,9,U(.72,1.25),.06)
 shell(x,y,z+.79,a-.36,b-.36,.046,10,.64,.009)
 shell(x,y,z+h-.27,a-.39,b-.39,.04,10,1.2,.01)
 for i in range(12):
  t=(i+.5)*tau/12
  if sin(t)<-.5:continue
  def pos(side,depth,up):
   X,Y=xy(x,y,a-depth,b-depth,t)
   return (X-sin(t)*side,Y+cos(t)*side,z+up)
  def post(s,d,lo,hi,r,k,w=1,r2=None):
   rod(pos(s,d,lo),pos(s,d,hi),r,k,w,r2,10)
  def furniture(s,d,up,l,breadth,height,k,w=1):
   q=[]
   for Z in [up,up+height]:
    R=[pt(*pos(s+ds,d+dd,Z),k,w) for ds,dd in [(-l,-breadth),(l,-breadth),(l,breadth),(-l,breadth)]]
    if q:bridge(q,R)
    else:face(*R[::-1])
    q=R
   face(*q)
  if i%3!=0:
   # Handblown pendant, drop cable and brass collar.
   height=U(2.31,2.88)
   post(.27,1.24,height,h-.26,.015,2)
   post(.27,1.24,height-.04,height+.04,.074,10)
   post(.27,1.24,height-.18,height,.212,11,U(.68,1.28),.087)
   post(.27,1.24,height-.225,height-.18,.146,5)
  k=(i+int(x+z))%4
  if k==0:
   for j in range(4):
    furniture(0,1.68,1.02+j*.4,.77,.15,.038,10)
    for b0 in range(7):
     furniture(-.59+.19*b0,1.68,1.06+j*.4,.075,.103,U(.14,.32),12,U(.19,1.3))
   for sign in [-1,1]:post(sign*.76,1.68,.83,2.4,.029,2)
  elif k==1:
   furniture(0,1.48,.84,.79,.36,.36,12,.88)
   furniture(0,1.78,1.16,.79,.09,.43,12,.6)
   for j in [-1,1]:furniture(.43*j,1.61,1.19,.18,.12,.26,13,U(.65,1.28))
  elif k==2:
   post(0,1.21,.84,1.49,.07,2);post(0,1.21,1.49,1.55,.47,10)
   post(.14,1.22,1.55,1.71,.084,13,1,.057)
   post(-.18,1.21,1.55,1.69,.048,11)
  else:
   post(0,1.31,.84,1.32,.17,10,1,.265)
   for j in range(10):
    top=pos(U(-.46,.46),U(1.,1.56),U(1.55,2.42))
    rod(pos(0,1.31,1.23),top,.032,3,.6,.014,4)
    mass(*top,.109,.117,.21,3,5,3)
 random.setstate(state)
def pod(x,y,z,a,b,h=3.55,far=False):
 shell(x,y,z-.77,a*.72,b*.72,.91,2)
 if not HQ:shell(x,y,z-.42,a*.85,b*.85,.10,6,.67,.03)
 shell(x,y,z,a,b,.68,1,1,.23)
 shell(x,y,z+.68,a-.24,b-.24,.13,2,1,.04)
 shell(x,y,z+h-.24,a,b,.5,1,1,.19)
 shell(x,y,z+h+.24,a*.95,b*.95,.17,2,1,.05)
 shell(x,y,z+h+.33,a*.92,b*.92,.17,3,1,.04)
 # Irregularly lit bays behind exposed structural fins
 n=72 if HQ and not far else 48
 for i in range(n):
  t=tau*i/n;dx,dy=xy(x,y,a-.42,b-.42,t);ex,ey=xy(x,y,a-.42,b-.42,t+tau/n)
  bright=(.46+.54*rand()) if not far else U(.1,.68)
  if rand()<.22:bright*=.135
  if sin(t)<-.43 or (i//4+int(x))%9==1: m=1
  else:m=4
  corners=[(dx,dy,z+.8),(ex,ey,z+.8),(ex,ey,z+h-.24),(dx,dy,z+h-.24)]
  if m==4 and not far and bright>.15 and x<61:
   panes.append(corners)
  else:
   face(*[pt(X,Y,Z,m,bright if m==4 else .93) for X,Y,Z in corners])
  rod((dx,dy,z+.73),(dx,dy,z+h-.22),.047 if i%4 else .094,2)
  if m==4:
   rod((dx,dy,z+h-.34),(ex,ey,z+h-.34),.024,5,bright)
   rod((dx,dy,z+1.05),(ex,ey,z+1.05),.028,2)
  if not HQ and i%3==0:rod((dx,dy,z-.12),(dx,dy,z-.02),.079,5,1)
 if not far and x<61:room(x,y,z,a,b,h)
 if far:return
 for t in [1.28,2.13,2.76]:
  dx,dy=xy(x,y,a*.78,b*.72,t);rod((dx,dy,z-.4),(dx+1,dy-b-2,z-5.3),.32,2)
homes=[(17,-12.3,-1.9,5.4,4.6),(17.8,-13.2,1.96,5.5,4.55),(11,-16,6.6,4.2,3.8),(28,-12.6,6,6.6,5.4),(33,-14.2,10.1,5,4),(38,-5.7,-4.3,5,4.4),(47,-4.8,-1,5,4),(53,-1,-5,4,4),(59,-7,5,5,4),(70,2,-3,4,4),(80,3,-6,4,4),(-16,-11,1.2,6,5),(-25,-9,-4,5,4)]
for args in homes:pod(*args)
# Projecting bays. A sweep in the vertical plane gives the continuous
# rounded frame, shadow reveal, return wall and inset window surround.
def bay(x,y,z,az,width,h,depth,kind):
 u=(sin(az),-cos(az));v0=(cos(az),sin(az))
 def at(s,d,t):return (x+s*u[0]+d*v0[0],y+s*u[1]+d*v0[1],z+t)
 def rim(d,inset,m,w):
  ids=[];r=.56-inset*.74
  for sign,up,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
   for i in range(13):
    a=math.radians(angle+90*i/12)
    ids.append(pt(*at(sign*(width/2-inset-r)+r*cos(a),d,up*(h/2-inset-r)+r*sin(a)),m,w))
  return ids
 def band(m,profile):
  last=None
  for d,b,g in profile:
   row=rim(d,b,m,g)
   if last:bridge(last,row)
   last=row
  return last
 band(1 if kind!=2 else 10,[(-1.6,.04,.55),(depth-.17,0,.86),(depth-.06,.035,1),(depth,.134,1.15),(depth,.23,1),(depth-.04,.29,.74)])
 pane=band(2,[(depth-.04,.29,.85),(depth-.25,.31,.72),(depth-.27,.355,.6)])
 # Recessed glass, individual blind divisions, walnut screens and a sill strip.
 # Depth behind the glass gives changing parallax along the coast.
 reveal=band(10,[(depth-.27,.355,.59),(depth-.44,.355,1.05),(.27,.355,.43)])
 face(*rim(.265,.355,9,[.80,.54,.40][kind]))
 def panel(s,d,t,ds,dd,dt,m,g):
  for level in [t-dt,t+dt]:
   row=[pt(*at(s+a,d+b,level),m,g) for a,b in [(-ds,-dd),(ds,-dd),(ds,dd),(-ds,dd)]]
   if level<t:face(*row[::-1]);base=row
   else:bridge(base,row);face(*row)
 bottom=-h*.5+.36;top=-bottom
 panel(-.06*width,.57,bottom+.30,width*.32,.22,.30,10,.52)
 panel(-.06*width,.58,bottom+.63,width*.33,.24,.03,1,.54)
 for j in range(2+kind):
  s=width*(-.32+j*.155)
  drop=top-.68-.24*sin(2.43*j+az)
  rod(at(s,.79,drop),at(s,.79,top),.013,2)
  rod(at(s,.79,drop-.115),at(s,.79,drop+.054),.177,10,1.5,.069,20)
  rod(at(s,.79,drop-.14),at(s,.79,drop-.11),.147,11,.84,None,20)
 for j in range(3):
  panel(width*.21,.53,bottom+1.07+.38*j,.47,.15,.029,10,.49)
  for l in range(7):
   ht=.058+.073*(.5+.5*sin(l*22+j*13))
   panel(width*.21-.36+.093*l,.54,bottom+1.1+.38*j+ht,.039,.088,ht,12,.29+.19*sin(l*4+j))
 for i in range(3):
  s=-.31*width+i*.31*width
  panes.append([at(S,depth-.295,H) for S,H in [(s-.155*width,bottom+.075),(s+.155*width,bottom+.075),(s+.155*width,top-.075),(s-.155*width,top-.075)]])
 n=max(3,round(width/1.28))
 for i in range(1,n):
  s=(i/n-.5)*(width-.73)
  rod(at(s,depth-.24,-h/2+.31),at(s,depth-.24,h/2-.31),.044,2,1,None,12)
 for j in range(6+kind*3):
  s=.5*width-.59-j*.115
  rod(at(s,depth-.16,-h/2+.36),at(s,depth-.16,h/2-.36),.035,10,.78,None,10)
 for side in (-1,1):
  rod(at(-width/2+.56,depth-.14,side*(h/2-.345)),at(width/2-.56,depth-.14,side*(h/2-.345)),.018,5,.78,None,10)
 # Alternate inhabited curtain walls with insulated, deeply recessed ribbon windows.
 if kind==1:
  for side in (-1,1):
   panel(0,depth-.088,side*(top-.31),width*.5-.32,.14,.32,1,.84)
   panel(0,depth+.058,side*(top-.58),width*.5-.33,.028,.034,2,.72)
  for i in (-1,0,1):
   panel(i*width*.286,depth-.04,0,.102,.097,top-.57,1,.91)
 if kind==2:
  for j in range(10):
   panel(-width*.5+.42+j*.091,depth+.05,0,.021,.135,top,10,.76)
 if kind!=1:
  for j in range(4):
   rod(at(-width/2+.32,depth-.28-j*.28,h/2+.025),at(width/2-.32,depth-.28-j*.28,h/2+.025),.038,2,.85,None,10)
if HQ:
 for i,angle,width,depth,k in [(0,2.48,6.3,1.93,1),(1,1.72,6.9,1.66,0),(2,2.65,3.9,1.54,2),(3,2.19,7.5,2.55,1),(5,2.81,5.6,1.64,1),(7,2.19,4.8,1.61,2),(8,2.98,5.1,1.44,0),(10,2.47,4.6,1.9,1)]:
  x,y,z,a,b=homes[i];X,Y=xy(x,y,a-.66,b-.66,angle)
  bay(X,Y,z+1.82,angle,width,3.22 if k==1 else 3.42,depth,k)
# The observatory sits on a stone headland. Offset levels form garden terraces.
for i,(x,y,a,b) in enumerate([(150,18,25,20),(152,16,22,19),(149,14,16,15),(155,11,12,10)]):
 pod(x,y,26+4.15*i,a,b,4.05,True)
shell(150,17,22.7,17,14,3.32,1,.78,.88)
shell(151,13,42.65,7.5,6.8,1.18,2,.76,.33)
if HQ:
 for j,(x,y,z,w,h) in enumerate([(128,16,28,14,4.1),(132,25,32.2,11,3.99),(136,10,36.2,10,4.05),(145,14,40.35,9,3.95)]):
  bay(x,y,z,3.06,w,h,4.5,j%3)
 for i in range(3):
  shell(148+i*6,14-i*2,43.1,2.55,3,2.1+i*.67,1,.81,.31)
  shell(148+i*6,14-i*2,45+i*.67,2.63,3.1,.45,2,1,.12)
# Waterproof dark backing below gaps between deck planks.
if not HQ:face(*[pt(X,Y,-.02,2,.15) for X,Y in [(-3,-2.3),(2.26,-2.3),(2.26,2.3),(-3,2.3)]])
save('SM_Habitat')
for corners in panes:
 face(*[pt(*co,u,w) for co,(u,w) in zip(corners,[(0,0),(1,0),(1,1),(0,1)])])
save('SM_Glazing')

# Foliage. Folded leaves catch skylight along their central vein.
if REFINED:
 sys.path.insert(0,str(Path(__file__).resolve().parent))
 from coastal_foliage import grow
 counts=grow(pt,face,rod,coast,summit,xy,homes,surface)
 import json
 (d/'foliage_stats.json').write_text(json.dumps(counts,indent=2))
 save('SM_Canopy')
 from shorebreak import mesh
 mesh(pt,face)
 save('SM_Spindrift')
 # Other HQ meshes have not changed; preserve their exact existing exports.
 sys.exit(0)
def leaf(x,y,z,t,L,W,h,m,w):
 def p(d,b,r):
  return pt(x+cos(t)*L*d-sin(t)*b*W,y+sin(t)*L*d+cos(t)*b*W,z+h*d+L*.21*sin(pi*d)-abs(b)*W*.34,m,w*r)
 if HQ and L>.31:
  a=p(0,0,.39);prior=None
  for i in range(1,7):
   d=i/7; breadth=sin(pi*d)**.64*(1+.08*sin(4*pi*d)); row=[p(d,-breadth,.66),p(d,0,1.12),p(d,breadth,.83)]
   if prior is None:face(a,*row[:2]);face(a,*row[1:])
   else:
    face(prior[0],row[0],row[1],prior[1]);face(prior[1],row[1],row[2],prior[2])
   prior=row
  e=p(1,0,.78);face(prior[0],e,prior[1]);face(prior[1],e,prior[2]);return
 a=p(0,0,.39);l=p(.32,-.91,.65);b=p(.33,0,1);r=p(.32,.91,.78);e=p(1,0,.78)
 if L>.46:
  j=p(.72,-.68,.71);k=p(.73,0,1.11);q=p(.72,.68,.9)
  face(a,l,b);face(a,b,r);face(l,j,k,b);face(b,k,q,r);face(j,e,k);face(k,e,q)
 else:
  face(a,l,b);face(a,b,r);face(l,e,b);face(b,e,r)
def clump(x,y,z,size,k=11):
 for i in range(k):
  t=i*2.4+U(-.3,.3);L=size*U(.54,1.11)
  leaf(x,y,z,t,L,L*U(.095,.26),L*(.09+1.53*i/k),7 if i%4 else 8,U(.49,1.21))
def vine(x,y,z,L):
 a=(x,y,z)
 for i in range(int(L*5)):
  b=(x+.11*sin(i*.6),y+.13*cos(i*.37),z-(i+1)*.2)
  rod(a,b,.019,3,.9,n=3);a=b
  for side in [-1,1]:leaf(*b,side*1.27+U(-1,1),U(.13,.34),.115,-.24,7,U(.4,1))
for x,y,z,a,b in homes:
 for j in range(45):
  t=U(0,tau);dx,dy=xy(x,y,a*.87,b*.87,t);clump(dx,dy,z+3.96,U(.24,1.06),8)
 for j in range(12):
  t=U(.24,3.18);dx,dy=xy(x,y,a+.07,b+.07,t);vine(dx,dy,z+.6,U(.65,4.6))
 for j in range(5):
  t=U(.54,2.7);dx,dy=xy(x,y,a*.83,b*.83,t)
  rod((dx,dy,z+4),(dx,dy,z+4.8),.34,3,1,.12)
  mass(dx,dy,z+4.68,.94,.91,.68,7,8,5)
for i in range(1130 if HQ else 910):
 x=U(-36,99);s=U(2,27);y=coast(x)-s;z=ground(x,s)
 if abs(x)<4 and y>-5: continue
 size=U(.69,2.36)
 if i%3==0:mass(x,y,z,size,size*.84,size,7,8,5)
 clump(x,y,z+.26,size,7)
 if i%13==0:
  h=U(3.5,9);a=(x,y,z-.7);b=(x+U(-1.4,1.4),y+.67,z+h)
  rod(a,b,.21,3,1,.085);clump(*b,2.3,16)
  for j in range(6):
   t=tau*j/6;leaf(*b,t,2.1,.28,-1.38,7,.75)
for i in range(95):
 x=U(-5,9);y=-U(3.31,5.2);z=U(-1.62,.21)
 clump(x,y,z,U(.41,1.49),14)
 if i%3==0:vine(x,y,z+1,U(2,6))
for i in range(0 if HQ else 36):
 x=U(-2.95,1.75);y=U(-2.94,-2.57);clump(x,y,2.98,U(.2,.62))
 if i%3==0:vine(x,y,3.07,U(.5,2.01))
# Layer trailing tendrils and pinnate fronds over roof edges, breaking
# up the smooth silhouette of the planted roofs closest to the terrace.
state=random.getstate()
for x,y,z,a,b in homes[:8]:
 for j in range(16):
  t=U(.26,3.61)
  X,Y=xy(x,y,a+.03,b+.03,t)
  vine(X,Y,z+3.94,U(.35,1.62))
  X,Y=xy(x,y,a-.5,b-.5,t)
  for side in [-1,1]:
   theta=t+side*.58;L=U(.98,1.84)
   def stem(q):
    return (X+cos(theta)*q*L,Y+sin(theta)*q*L,z+4.04+L*(1.62*q-1.32*q*q))
   for i in range(1,10):
    q=i/9
    rod(stem(q-.111),stem(q),.015,3,.88,n=3)
    for s in [-1,1]:leaf(*stem(q),theta+s*1.12,L*(.31-.21*q),.043,-.085,8 if j%4==0 else 7,U(.86,1.38))
random.setstate(state)
save('SM_Canopy')
# Exponentially graded sea grid. 0.24 m spacing directly below the balcony.
def axis(n):
 return [math.sinh(4.18*i/n)*14.8 for i in range(-n,n+1)]
for i,x in enumerate(axis(319 if HQ else 223)):
 row=[]
 for j,y in enumerate(axis(247 if HQ else 186)):
  row.append(pt(x,y,-11))
  if i and j:face(prev[j-1],row[j-1],row[j],prev[j])
 prev=row
save('SM_Sound')
if HQ:
 from shorebreak import mesh
 mesh(pt,face)
else:
 # Transparent, individually phased plumes and cliff wisps
 for i,(x,y,w,h) in enumerate([(9,5,5,3.7),(24,3,9,4.4),(40,10,11,4.6),(46,17,8,3.7),(69,12,16,5),(-7,8,8,4),(21,-4,13,5)]):
  for j in range(3):
   X=x+U(-1,1);Y=y+U(-1,1);t=U(-.7,.7)
   face(*[pt(X+(u-.5)*w*sin(t),Y+(u-.5)*w*cos(t),-11.96+h*v*1.59,u,v) for u,v in [(0,0),(1,0),(1,1),(0,1)]])
save('SM_Spindrift')
for i in range(32):
 x=U(23,192);y=coast(x)+U(-14,18);z=U(-14,25)
 face(*[pt(x,y+(u-.5)*54,z+v*17,u,v) for u,v in [(0,0),(1,0),(1,1),(0,1)]])
save('SM_SeaFret')

