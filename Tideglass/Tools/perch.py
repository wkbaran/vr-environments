"""Original Tideglass cantilever retreat; Blender 5 background asset generator.

Run: blender --background --python Tools/perch.py -- [--preview]
Coordinates are metres in the same local Unreal terrace frame as the coast.
No source assets from RainCity are used by this generator.
"""
from pathlib import Path
import bpy, json, math, random, sys
from math import sin, cos, pi, tau, sqrt
from mathutils import Vector

root=Path(__file__).resolve().parent.parent
out=root/'Tools'/'SourcesV3';out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(1683)

# Sofa and chair footprints, used both for meshes and generated VR collision.
# Each seat faces the local positive X axis, rotated into its own view.
seats=[(-1.95,.05,18,1.16,1.72,'Linen'),(.06,-1.94,90,.92,.86,'Sage'),(-.57,1.94,-90,.92,.88,'Sage')]
views=[(-183,11,18,-80,78),(6,-186,90,65,-92),(188,38,18,188,38),(-57,186,-90,-57,103)]
floor=.04
materials={
 'Stone':(.48,.52,.49), 'Timber':(.27,.164,.082), 'Metal':(.052,.065,.070),
 'Linen':(.58,.13,.06), 'Sage':(.46,.114,.057), 'Seam':(.145,.17,.135),
 'Tea':(.34,.47,.08), 'Charcoal':(.067,.035,.021), 'Ember':(.83,.19,.025), 'Glow':(.98,.66,.29),
 'Flame':(1.,.31,.04), 'Glass':(.53,.69,.73), 'Fern':(.16,.31,.16),
 'GutterWater':(.21,.36,.42), 'Ceramic':(.34,.37,.34), 'Rug':(.31,.36,.29), 'Throw':(.37,.29,.19),
}

class Batch:
 def __init__(self,name):self.name=name;self.v=[];self.faces=[];self.uv=[];self.smooth=[];self.authored_uv=[]
 def point(self,p,uv=None):
  self.v.append((p[0],-p[1],p[2]));self.uv.append((uv[0],1-uv[1]) if uv is not None else (p[0],p[1]));self.authored_uv.append(uv is not None);return len(self.v)-1
 def face(self,*ids,smooth=False):self.faces.append(ids[::-1]);self.smooth.append(smooth)
 def connect(self,a,b,smooth=True):
  for i in range(len(a)):
   j=(i+1)%len(a);self.face(a[i],a[j],b[j],b[i],smooth=smooth)
 def object(self):
  name='SM_Perch'+self.name
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.faces);mesh.update()
  layer=mesh.uv_layers.new(name='UVMap')
  # Face-projected, metre-scaled UVs. Unlike the previous horizontal-only
  # projection, timber walls, cushion sides and hearth stone receive texture detail.
  tex_scale={'Stone':.95,'Timber':.72,'Linen':.43,'Sage':.43,'Rug':.65,'Throw':.52,'Seam':.30,'Charcoal':.36,'Ceramic':.28}.get(self.name,1.)
  for poly in mesh.polygons:
   axis=max(range(3),key=lambda i:abs(poly.normal[i]))
   for li in poly.loop_indices:
    idx=mesh.loops[li].vertex_index;X,Y,Z=self.v[idx]
    if self.authored_uv[idx]:uv=self.uv[idx]
    elif self.name=='Timber':uv=((Y if axis==0 else X)/tex_scale,(-Z if axis!=2 else Y)/tex_scale)
    else:uv=((Y if axis==0 else X)/tex_scale,(-Z if axis!=2 else Y)/tex_scale)
    layer.data[li].uv=uv
  for p,sm in zip(mesh.polygons,self.smooth):p.use_smooth=sm
  # Flat caps, smoothly shaded radiused edges and cylinder surfaces.
  mesh.calc_loop_triangles();areas=[t.area for t in mesh.loop_triangles]
  assert all(a>1e-12 for a in areas),(name,min(areas),sum(a<=1e-12 for a in areas))
  perch_shade.bake(shade_tree,mesh,self)
  obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
  mat=bpy.data.materials.new('Preview_'+self.name);mat.diffuse_color=(*materials[self.name],1)
  mat.use_nodes=True
  bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*materials[self.name],1)
  bs.inputs['Roughness'].default_value=.85 if self.name in ('Linen','Sage','Seam','Stone') else .32
  if self.name=='Metal':bs.inputs['Metallic'].default_value=.76
  if self.name in ('Flame','Glow','Ember'):
   bs.inputs['Emission Color'].default_value=(*materials[self.name],1);bs.inputs['Emission Strength'].default_value=2.7 if self.name!='Ember' else .6
  if self.name=='Glass':
   bs.inputs['Transmission Weight'].default_value=1.;bs.inputs['Alpha'].default_value=.19;bs.inputs['Roughness'].default_value=.08
  obj.data.materials.append(mat)
  return obj,dict(vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),min_triangle_area=min(areas),bounds=[list(obj.dimensions)])

batches={name:Batch(name) for name in materials}
def rotate(x,y,yaw):
 t=math.radians(yaw);return (x*cos(t)-y*sin(t),x*sin(t)+y*cos(t))
def rect(dx,dy,r,n=10):
 hx=dx/2;hy=dy/2;r=min(r,hx*.94,hy*.94)
 pts=[]
 for x,y,a in [(hx-r,hy-r,0),(-hx+r,hy-r,90),(-hx+r,-hy+r,180),(hx-r,-hy+r,270)]:
  for j in range(n+1):
   t=math.radians(a+90*j/n);pts.append((x+r*cos(t),y+r*sin(t)))
 return pts

def box(name,x,y,z,dx,dy,h,r=.04,yaw=0,bevel=.012,n=9):
 """Bevelled upholstered or architectural solid; z is bottom."""
 batch=batches[name];bevel=min(bevel,dx*.12,dy*.12,h*.44)
 levels=[(0,bevel),(bevel*.076,bevel*.617),(bevel*.293,bevel*.293),(bevel*.617,bevel*.076),(bevel,0),
         (h-bevel,0),(h-bevel*.617,bevel*.076),(h-bevel*.293,bevel*.293),(h-bevel*.076,bevel*.617),(h,bevel)]
 prior=None
 for dz,shrink in levels:
  ring=[]
  for X,Y in rect(dx-2*shrink,dy-2*shrink,max(.005,r-shrink),n):
   a,b=rotate(X,Y,yaw);ring.append(batch.point((x+a,y+b,z+dz)))
  if prior is None:batch.face(*ring[::-1])
  else:batch.connect(prior,ring)
  prior=ring
 batch.face(*prior)

def tube(name,a,b,r,r2=None,n=12):
 A=Vector(a);B=Vector(b);axis=(B-A).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
 batch=batches[name];r2=r if r2 is None else r2
 rings=[]
 for P,R in ((A,r),(B,r2)):
  rings.append([batch.point(P+R*(cos(i*tau/n)*u+sin(i*tau/n)*v)) for i in range(n)])
 batch.connect(*rings);batch.face(*rings[0][::-1]);batch.face(*rings[1])

def round_column(name,x,y,z,r,h,r2=None,n=64):tube(name,(x,y,z),(x,y,z+h),r,r2,n)
def path_tube(name,points,r,n=8,closed=False):
 for i in range(len(points) if closed else len(points)-1):tube(name,points[i],points[(i+1)%len(points)],r,n=n)

def plate(name,outline,levels):
 """Layered solid boundary. levels: (height function or z, inset scale)."""
 batch=batches[name];prior=None
 for z,scale in levels:
  ring=[]
  for x,y in outline:
   x*=scale;y*=scale;Z=z(x,y) if callable(z) else z;ring.append(batch.point((x,y,Z)))
  if prior is None:batch.face(*ring[::-1])
  else:batch.connect(prior,ring)
  prior=ring
 batch.face(*prior)

# Sculpted, bowed cantilever deck. Walking uses the conservative rectangular
# interior region, entirely inside this outer polygon, not its artistic overhang.
front=[(2.72-.25*(y/2.52)**2,y) for y in [-2.52+5.04*i/100 for i in range(101)]]
outline=front+[(-3.04,2.52)]+[(-3.04-.28*sin(i*pi/24),2.24+.28*cos(i*pi/24)) for i in range(1,13)]+[(-3.32,-2.24)]+[(-3.04-.28*cos(i*pi/24),-2.24-.28*sin(i*pi/24)) for i in range(1,13)]
plate('Stone',outline,[(-.49,.94),(-.42,1),(-.03,1),(.015,.995),(.04,.985)])
plate('Metal',outline,[(-.32,1.001),(-.295,1.002)])
# Staggered narrow oiled boards terminate at the curved stone edge.
for j in range(34):
 y=(j-16.5)*.143; end=2.72-.25*((abs(y)+.072)/2.52)**2-.19
 x=-3.14
 while x<end-.03:
  nx=min(end,x+(1.02+(j%3)*.59 if x==-3.14 else 2.04))
  if end-nx<.32:nx=end
  box('Timber',(x+nx)/2,y,.031,nx-x-.004,.139,.014,.004,bevel=.002,n=3)
  x=nx
# Underside rib and long cantilever anchors, seen looking down at the water.
for y in [-1.73,0,1.73]:
 tube('Metal',(-3.18,y,-.43),(.98,y,-.74),.095,.066,16)
 tube('Stone',(-3.32,y,-.68),(-1.1,y,-1.42),.23,.11,24)
# Landward structural spine extends beneath the sheltered side into the cliff;
# no walkable bridge or opening is introduced beyond the guarded deck.
for x in [-2.54,-1.18,.18]:
 tube('Stone',(x,-2.41,-.33),(x-.45,-8.35,-5.35),.25,.43,32)
 tube('Metal',(x,-2.43,-.26),(x-.45,-7.20,-3.05),.075,.15,20)

# Roof shell with gently vaulted soffit; the drip edge aligns to the existing rain mix.
roof=[(2.88-.30*(y/3.12)**2,y) for y in [-3.12+6.24*i/100 for i in range(101)]]+[(-3.44,3.12),(-3.58,2.90),(-3.58,-2.90),(-3.44,-3.12)]
def vault(x,y):return 3.06+.30*(1-(y/3.12)**2)+.045*sin(x*.65)
plate('Stone',roof,[(lambda x,y:vault(x,y)+.13,.994),(lambda x,y:vault(x,y)+.31,1),(lambda x,y:vault(x,y)+.35,.992)])
plate('Timber',roof,[(lambda x,y:vault(x,y),.982),(lambda x,y:vault(x,y)+.124,.986)])
for i in range(45):
 y=-2.94+i*.133; xend=2.88-.30*(y/3.12)**2-.14
 pts=[(-3.41+(xend+3.41)*j/18,y,vault(-3.41+(xend+3.41)*j/18,y)-.015) for j in range(19)]
 path_tube('Timber',pts,.017,8)
# Stoneware lamps with ribbed opal shades, dark rim and turned neck.
fixtures=[]
def lamp(name,x,y,base,z,r,lumens):
 h=z-base
 fixtures.append(dict(name=name,location=[round(v*100) for v in (x,y,z)],lumens=lumens,radius=485 if r>.15 else 315,type='floor' if h>1 else 'table'))
 def turned(mat,profile,flute=0):
  b=batches[mat];last=None
  for i,(height,width) in enumerate(profile):
   ring=[]
   for j in range(96):
    a=tau*j/96;rad=r*width*(1+flute*(j%2))
    ring.append(b.point((x+rad*cos(a),y+rad*sin(a),height),(j/96,i/(len(profile)-1))))
   if last:b.connect(last,ring,smooth=not flute)
   last=ring
 round_column('Metal',x,y,base,.74*r,.018,.68*r)
 turned('Ceramic',[(base+.016,.66),(base+.18*r,.69),(base+.46*r,.58),(base+.64*r,.32),(base+.73*r,.24)])
 round_column('Metal',x,y,base+.71*r,.245*r,.08*r)
 round_column('Timber',x,y,base+.78*r,.13*r,h-1.27*r,.095*r)
 # Ribbed rice-paper lanterns with turned collars and fine hoops.
 ratio=.72 if name=='Tea lamp' else (1.38 if name=='Coast lantern' else .83)
 def radius(t):
  shape=max(0,cos(t*pi/2))
  if name=='Coast lantern':return .28+.47*shape**.31
  if name=='Lounge lamp':return .28+.72*shape**.57*(1-.32*t)
  return .28+.73*shape**.83*(1-.09*t)
 turned('Glow',[(z+r*ratio*t,radius(t)) for t in [(i-20)/20 for i in range(41)]])
 for i in range(-8,9):
  t=i/9
  path_tube('Timber' if i%4==0 else 'Seam',[(x+radius(t)*r*cos(tau*j/64),y+radius(t)*r*sin(tau*j/64),z+t*ratio*r) for j in range(64)],r*(.012 if i%4==0 else .006),6,True)
 for sign in [-1,1]:round_column('Metal',x,y,z+sign*r*ratio-.026*r,.30*r,.052*r,n=96)
 round_column('Timber',x,y,z+r*ratio,.17*r,.092*r,.135*r)
# Slatted low sideboard along landward rail
for x in [-2.79,-1.58]:
 for y in [-2.31,-2.02]:round_column('Metal',x,y,.045,.026,.15)
box('Timber',-2.18,-2.16,.18,1.51,.46,.47,.04,bevel=.02)
for i in range(38):box('Timber',-2.88+i*.038,-1.925,.21,.025,.034,.41,.009,bevel=.006,n=4)
box('Stone',-2.18,-2.16,.65,1.55,.50,.04,.048,bevel=.011)
lamp('Sideboard lamp',-1.72,-2.16,.69,1.24,.195,680)

lamp('Tea lamp',-.285,.30,.44,.665,.089,48)
lamp('Coast lantern',1.16,-2.18,.045,.92,.17,580)
lamp('Lounge lamp',-1.64,2.14,.045,1.18,.185,625)
# Rear stone volume, vertical timber rain screen, and slender structural uprights.
box('Stone',-3.18,0,.04,.29,5.04,2.97,.09,bevel=.055,n=18)
for y in [-2.45,2.45]:
 box('Timber',-2.93,y,.07,.19,.19,2.96,.06,bevel=.02)
 box('Metal',1.32,y,.04,.09,.09,3.00,.028,bevel=.012,n=8)
for j in range(32):
 y=-2.42+.156*j;box('Timber',-2.99,y,.115,.105,.086,2.77,.015,bevel=.012,n=5)
# Delicate railing and clear infill. Keep the horizon free of thick mullions.
rail=front[::10]
rail=[(x-.075,y*.978) for x,y in rail]
whole=[(-3.02,2.465),(-2.20,2.465),(-1.2,2.465),(-.2,2.465),(.86,2.465),(1.82,2.465)]+list(reversed(rail))+[(1.79,-2.465),(.8,-2.465),(-.23,-2.465),(-1.25,-2.465),(-2.20,-2.465),(-3.02,-2.465)]
path_tube('Metal',[(x,y,1.08) for x,y in whole],.021,16)
for x,y in whole:tube('Metal',(x,y,.06),(x,y,1.08),.018,.015,12)
for (x,y),(X,Y) in zip(whole,whole[1:]):
 batch=batches['Glass'];batch.face(*[batch.point(p,uv) for p,uv in [((x,y,.10),(0,0)),((X,Y,.10),(1,0)),((X,Y,1.05),(1,1)),((x,y,1.05),(0,1))]])
 tube('Metal',(x,y,.09),(X,Y,.09),.015,n=12)

# Furniture. Separately radiused, seam-detailed cushions rather than reused lounge assets.
def seat(x,y,yaw,depth,width,cloth):
 def at(X,Y):a,b=rotate(X,Y,yaw);return x+a,y+b
 def b(name,X,Y,z,dx,dy,h,r,bev):a,b0=at(X,Y);box(name,a,b0,z,dx,dy,h,r,yaw,bev,n=15)
 def pt(X,Y,z):return (*at(X,Y),z)
 rail=width/2-.048
 # A low recessed plinth on four splayed, tapered feet.
 b('Timber',-.005,0,.192,depth*.91,width-.111,.068,.059,.019)
 b('Metal',-.005,0,.251,depth*.86,width-.14,.016,.058,.006)
 for side in (-1,1):
  Y=side*rail
  for end in (-1,1):
   a=pt(end*.411*depth,Y*.967,.053)
   foot=pt(end*.31*depth,Y*.87,.219)
   tube('Metal',pt(end*.411*depth,Y*.967,.042),a,.022,.024,n=32)
   tube('Timber',a,foot,.024,.046,n=40)
  # Swept side shells widen into the back. Sculpt each section along a spine.
  def spine(t):
   return (-.46*depth+depth*(.77 if width>1 else .84)*t,Y-side*(.017*sin(pi*t)+.028*(1-t)**4),.844-.23*(1-(1-t)**4)+.063*sin(pi*t)-.035*t)
  batch=batches['Timber' if width<1 else cloth]
  last=None
  for j in range(73):
   t=(1-cos(pi*j/72))/2
   X,yy,top=spine(t);bottom=.216+.015*sin(pi*t)
   k=(1-.9999*abs(2*t-1)**16)**.41
   row=[]
   for i in range(48):
    a=tau*i/48
    def sq(v):return math.copysign(abs(v)**.52,v)
    v=.055*sq(cos(a))*k
    z=(top+bottom)/2+sq(sin(a))*(top-bottom)*.5*k
    row.append(batch.point(pt(X,yy+v+side*.023*(z-.4),z)))
   if last:batch.connect(last,row)
   else:batch.face(*row[::-1])
   last=row
  batch.face(*last)
  for t in (.13,.82):
   X,yy,top=spine(t)
   tube('Metal',pt(X,yy+side*.05,.304),pt(X,yy+side*.058,.304),.011,n=24)
  if width<1:
   path_tube('Seam',[pt(X,yy,top+.002) for X,yy,top in (spine(i/80) for i in range(5,76))],.005,10)
 # Crown and welt each cushion separately. Recede the backrest at shoulder height.
 def cushion(X,Y,z,d,w,h,back=False):
  batch=batches[cloth];first=len(batch.v)
  if cloth in ("Sage","Linen"):
   def sp(a,e):return math.copysign(abs(a)**e,a)
   def upholstered(a,q):
    k=max(.00001,1-abs(q)**4)**.25
    rad=k/(abs(cos(a))**5.55+abs(sin(a))**5.55)**(1/5.55);u=.5*d*cos(a)*rad
    v=.5*w*sin(a)*rad
    ripple=.0016*sin(25*a+3*q)*abs(q)**3*k**6
    if back:
     u+=-.093*(q+1)/2+.021*(2*v/w)**2+ripple
     # Shallow vertical tailoring channels, fading near the welt.
     u-=.009*math.exp(-28*sin((v/w+.5)*pi*(6 if width>1 else 3))**2)*max(0,cos(a))*(1-q*q)
    else:u+=.003*sin(a*7)*q*q*k**5
    return pt(X+u,Y+v,z+h*(1+q)/2+(0 if back else ripple-.0026*q*q))
   last=None
   for i in range(57):
    q=.99999*sin(pi*(i/56-.5))
    row=[batch.point(upholstered(tau*j/128,q)) for j in range(128)]
    if last:batch.connect(last,row)
    else:
     center=batch.point(pt(X,Y,z+.0026 if not back else z))
     for j in range(128):batch.face(center,row[j],row[j-1],smooth=True)
    last=row
   center=batch.point(pt(X-.093 if back else X,Y,z+h-(0 if back else .0026)))
   for j in range(128):batch.face(center,last[j-1],last[j],smooth=True)
   for q in (-.78,.78):path_tube('Seam',[upholstered(tau*j/128,q) for j in range(128)],.0031,9,True)
   return
 count=2 if width>1 else 1
 W=(width-.194)/count
 for j in range(count):
  cushion(.019,(j-(count-1)*.5)*W,.26,depth*.91,W-.006,.275)
 cushion(-depth*.343,0,.533,depth*.205,width-.175,.472 if width>1 else .411,True)
 b('Timber',-depth*.458,0,.24,.052,width-.105,.364,.023,.009)
 for j in range(9 if width<1 else 19):
  Y=(j/(8 if width<1 else 18)-.5)*(width-.208)
  tube('Timber',pt(-depth*.46,Y,.56),pt(-depth*.46-.069,Y,.833),.014,.011,n=16)
for desc in seats:seat(*desc)

# One independent, grabbable lumbar cushion, with a compressed sole,
# soft rolled edges, a pinched seam and shallow gathering at the corners.
materials['Bolster']=(.46,.24,.11)
bol=batches['Bolster']=Batch('Bolster')
last=None
for i in range(49):
 t=i/48;z=.32*(t-.5);row=[]
 for j in range(96):
  a=tau*j/96
  def power(v,e):return math.copysign(abs(v)**e,v)
  q=2*t-1
  k=(1-(.993*q)**4)**.31
  gather=1-.045*(q**4)*sin(19*a+4*q)**2-.042*math.exp(-((cos(a))/.085)**2)
  X=.104*power(cos(a),.73)*k*gather-.019*q
  Y=.20*power(sin(a),.73)*k**.66*gather
  row.append(bol.point((X,Y,z)))
 if last:bol.connect(last,row)
 else:bol.face(*row[::-1])
 last=row
bol.face(*last)
pillows=[]
for i,(x,y,yaw,d,w,cloth) in enumerate(seats):
 for Y in ([-.070,.44] if i==0 else [.059 if i==1 else -.059]):
  a,b=rotate(-d*.2175+.115,Y,yaw)
  pillows.append([round(100*(x+a),3),round(100*(y+b),3),69.65,yaw])
# Test all initial pillow placements before exporting any mesh.
from mathutils.bvhtree import BVHTree
for x,y,z,angle in pillows:
 points=[(x/100+a,-y/100-b,z/100+Z) for X,Y,Z in bol.v for a,b in [rotate(X,-Y,angle)]]
 tree=BVHTree.FromPolygons(points,bol.faces)
 for material in ['Sage','Linen','Timber']:
  target=batches[material]
  assert not tree.overlap(BVHTree.FromPolygons(target.v,target.faces)),(material,x,y)
# Low-profile elliptical natural-fibre rug, fine concentric binding, and a
# draped blanket with individually tessellated folds and tassels.
batch=batches['Rug'];x0=-.87;y0=.21;rx=1.30;ry=.99
center=batch.point((x0,y0,.045));prior=None
for k in range(1,15):
 q=k/14;ring=[batch.point((x0+rx*q*cos(j*tau/128),y0+ry*q*sin(j*tau/128),.046+.0012*sin(38*q))) for j in range(128)]
 if prior is None:
  for j in range(128):batch.face(center,ring[j],ring[(j+1)%128])
 else:batch.connect(prior,ring,False)
 prior=ring
pts=[(x0+rx*cos(j*tau/128),y0+ry*sin(j*tau/128),.049) for j in range(128)];path_tube('Seam',pts,.0055,7,True)
batch=batches['Throw'];x,y,yaw,d,w,_=seats[0]
rows=[]
def blanket_point(t,v):
 # The cushion top is .535 m, and the timber base front ends at X=.58.
 # First follow the top at a safe clearance, then round the front well outside
 # the solid furniture, then continue downward. Folds are always outward.
 Y=-.635+.33*v+.016*sin(9*t+3*v)
 fold=.008*(1+cos(32*v+5*t))+.005*(1+sin(17*t+4*v))
 if t<=.60:
  X=-.175+.70*t/.60;Z=.551+fold
 elif t<=.80:
  a=(t-.60)/.20*pi/2;X=.525+.115*sin(a)+fold*.35;Z=.445+.106*cos(a)+fold
 else:
  a=(t-.80)/.20;X=.640+.024*a+fold*.7;Z=.445-.270*a+fold*.25
 A,B=rotate(X,Y,yaw);return (x+A,y+B,Z)
for i in range(65):
 t=i/64;row=[]
 for j in range(41):
  v=j/40;P=blanket_point(t,v);row.append(batch.point(P,(v*.64,t*2.05)))
 if rows:
  for j in range(40):batch.face(rows[-1][j],rows[-1][j+1],row[j+1],row[j],smooth=True)
 rows.append(row)
# Bound edge and separated tassels reinforce the draping silhouette.
for v in [0,1]:path_tube('Throw',[blanket_point(i/64,v) for i in range(65)],.0037,7)
for j in range(41):
 v=j/40;P=blanket_point(1,v);tube('Throw',P,(P[0]+.005,P[1]+.003,P[2]-.038-.009*sin(j)),.0019,n=6)

# Assert the exported cloth does not intersect the actual couch meshes.
from mathutils.bvhtree import BVHTree
def bvh(b):return BVHTree.FromPolygons(b.v,b.faces,all_triangles=False)
cloth_tree=bvh(batch)
for key in ('Linen','Timber','Seam'):
 assert not cloth_tree.overlap(bvh(batches[key])),f'Blanket intersects {key}'

# Low round walnut table with a recessed apron, tripod and bronze edge.
cx,cy=-.12,.15
for j in range(3):
 a=tau*j/3+.4
 tube('Timber',(cx+.254*cos(a),cy+.254*sin(a),.047),(cx+.15*cos(a),cy+.15*sin(a),.394),.026,.043,32)
 round_column('Metal',cx+.254*cos(a),cy+.254*sin(a),.046,.027,.019)
round_column('Timber',cx,cy,.36,.215,.038,.236)
round_column('Timber',cx,cy,.398,.34,.042,.351,96)
def bead(name,x,y,z,r,s):
 path_tube(name,[(x+r*cos(tau*i/64),y+r*sin(tau*i/64),z) for i in range(64)],s,9,True)
bead('Metal',cx,cy,.425,.349,.004)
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
wheel('Ceramic',x,y,.45,[(.046,0),(.045,.008),(.071,.022),(.083,.044),(.084,.065),(.073,.088),(.052,.101),(.049,.109)])
wheel('Metal',x,y,.559,[(.052,0),(.051,.004),(.03,.012),(.009,.014),(.012,.024),(.009,.029)])
loop(x+.075,y,.512,.043,.057,0,'Timber')
for i in range(14):
 def beak(t):return (x,y-.056-.105*t,.494+.089*t**1.58)
 tube('Ceramic',beak(i/14),beak((i+1)/14),.025-.012*i/14,.025-.012*(i+1)/14,24)
round_column('Charcoal',x,y-.161,.583,.009,.001)
for x,y in [(-.257,.118),(-.225,-.021)]:
 wheel('Timber',x,y,.449,[(.045,0),(.059,.006),(.056,.009),(.037,.005)])
 wheel('Ceramic',x,y,.455,[(.027,0),(.026,.005),(.038,.014),(.041,.03),(.043,.066),(.042,.069),(.039,.069),(.036,.022),(.026,.01)])
 # Open liquid surface, slightly raised meniscus at the porcelain.
 tea=batches['Tea'];last=None
 for rad,height in [(.030,.510),(.035,.5101),(.0375,.5105),(.0388,.512)]:
  ring=[tea.point((x+rad*cos(j*tau/72),y+rad*sin(j*tau/72),height),(rad/.039,j/72)) for j in range(72)]
  if last:tea.connect(ring,last)
  else:tea.face(*ring)
  last=ring
# Hardback field journal and brass pen.
for z in [.44,.462]:box('Sage',.022,.272,z,.173,.124,.004,.006,yaw=-14,bevel=.001,n=4)
box('Ceramic',.022,.272,.444,.168,.117,.018,.005,yaw=-14,bevel=.002,n=4)
tube('Metal',(-.037,.291,.472),(.086,.264,.472),.005,n=18)
tube('Timber',(.086,.264,.472),(.098,.261,.472),.005,.001,n=12)

# Low rail-side fire bowl, dish flaring out from a recessed plinth.
fx,fy=.79,1.89
round_column('Stone',fx,fy,.045,.38,.16,.345,96)
round_column('Metal',fx,fy,.205,.33,.045,.35,96)
round_column('Stone',fx,fy,.25,.35,.14,.53,96)
round_column('Charcoal',fx,fy,.39,.51,.014,.505,96)
for r,z,w in [(.39,.262,.015),(.522,.402,.022)]:
 path_tube('Metal',[(fx+r*cos(tau*i/96),fy+r*sin(tau*i/96),z) for i in range(96)],w,14,True)
# Charred split billets, uneven clinker and a closed fire volume.
R=random.Random(82312)
for j in range(174):
 a=j*2.4;r=.451*sqrt(j/174);x=fx+r*cos(a);y=fy+r*sin(a)
 b=batches['Ember' if j%4 else 'Charcoal'];size=R.uniform(.024,.060)
 plan=[(cos(tau*k/10)*R.uniform(.77,1.22),sin(tau*k/10)*R.uniform(.65,.98)) for k in range(10)]
 for m,(radius,z) in enumerate([(.65,-.18),(1,.22),(.87,.53),(.51,.76),(.18,.9)]):
  row=[b.point((x+size*dx*radius,y+size*dy*radius,.409+size*(z+R.uniform(-.07,.07)))) for dx,dy in plan]
  if m:b.connect(last,row,False)
  last=row
 b.face(*row)
for i in range(5):
 a=i*tau/5;dx=.29*cos(a);dy=.29*sin(a)
 A=Vector((fx+dx-dy*.49,fy+dy+dx*.49,.456));B=Vector((fx-dx-dy*.49,fy-dy+dx*.49,.52))
 axis=(B-A).normalized();u=axis.orthogonal().normalized();v0=axis.cross(u)
 b=batches['Charcoal'];grooves=[R.uniform(.8,1.14) for j in range(36)]
 for k in range(12):
  t=k/11;row=[]
  for j,radius in enumerate(grooves):
   d=tau*j/36;off=(u*cos(d)+v0*sin(d))*radius*(.048-.01*t)*R.uniform(.96,1.04)
   row.append(b.point(A.lerp(B,t)+off+axis*(R.uniform(-.008,.008) if k in (0,11) else 0)))
  if k:b.connect(last,row,False)
  else:b.face(*row[::-1])
  last=row
 b.face(*last)
 for j in range(9):
  d=R.uniform(0,tau);t=R.uniform(.04,.77);off=(u*cos(d)+v0*sin(d))*(.048-.01*t)
  tube('Ember',A.lerp(B,t)+off,A.lerp(B,t+R.uniform(.04,.19))+off,.0018,.00045,6)
round_column('Flame',fx,fy,.403,.473,.76,.473,80)
sys.path.insert(0,str(Path(__file__).parent))
from planters import plant
plant(batches,rect,box,path_tube)

# A narrow drainage channel at the exposed edge, below the deck top; rain effect
# uses the known catchment material so the existing rain toggle still controls it.
batch=batches['GutterWater']
for i in range(len(front)-1):
 (x,y),(X,Y)=front[i:i+2];batch.face(*[batch.point(p,uv) for p,uv in [((x-.17,y,.045),(i/100,0)),((X-.17,Y,.045),((i+1)/100,0)),((X-.085,Y,.045),((i+1)/100,1)),((x-.085,y,.045),(i/100,1))]])

# Conservative centimetre collision zones generated alongside the FBX geometry.
def extent(x,y,yaw,d,w,top):
 pts=[rotate(X,Y,yaw) for X in [-d/2,d/2] for Y in [-w/2,w/2]]
 return [math.floor(100*(x+min(a for a,b in pts))),math.ceil(100*(x+max(a for a,b in pts))),math.floor(100*(y+min(b for a,b in pts))),math.ceil(100*(y+max(b for a,b in pts))),top]
zones=[extent(x,y,yaw,d,w,100) for x,y,yaw,d,w,_ in seats]
zones += [[-47,24,-20,50,55],[-297,-138,-252,-189,157],[-310,-254,159,215,120],[129,185,-235,-180,120],[-333,-302,-251,251,312],[24,134,134,244,90],[98,134,-236,-200,109],[-184,-144,194,234,136]]
limits=dict(xmin=-300,xmax=220,ymax=226,head_xmin=-294,head_xmax=230,head_ymax=234,ceiling=294,floor=4)
def is_free(x,y,r=15.5):
 return limits['xmin']+r<=x<=limits['xmax']-r and abs(y)<=limits['ymax']-r and not any(a-r<=x<=b+r and c-r<=y<=d+r for a,b,c,d,_ in zones)
assert all(is_free(v[3],v[4]) for v in views),[(v,is_free(v[3],v[4])) for v in views]
layout=dict(seats=seats,views=views,zones=zones,limits=limits,fire_light=[79,189,68],fire_audio=[79,189,48],pillows=pillows,fixtures=fixtures)
(out/'perch_layout.json').write_text(json.dumps(layout,indent=2))
cpp=root/'Plugins'/'TerraceMotion'/'Source'/'TerraceMotion'/'Private'/'TideglassPerch.generated.inl'
def crows(rows):return ',\n    '.join('{'+','.join(map(str,v))+'}' for v in rows)
supports=[[(-300+220)/2,0,-2,520,460,12]]
seat_supports=[]
for x,y,yaw,d,w,cloth in seats:
 def support(X,Y,Z,D,W,H):
  a,b=rotate(X,Y,yaw)
  seat_supports.append([round(v*100,4) for v in (x+a,y+b,Z,D,W,H)]+[yaw])
 support(.015,0,.29,d*.923,w-.172,.49)
 support(-d*.32,0,.755,d*.205,w-.172,.44)
 for sign in [-1,1]:support(-.028,sign*(w/2-.043),.47,d*.84,.081,.342)
supports += [[-12,15,22,70,70,44],[-218,-216,35,155,50,68],[79,189,23,94,94,41]]
cpp.write_text('// Generated by Tools/perch.py. Dimensions in cm, do not hand-edit.\n'
 'inline constexpr FZone PerchObstacles[] = {\n    '+crows(zones)+'\n};\n'
 'inline constexpr FView PerchViews[] = {\n    '+crows(views)+'\n};\n'
 'inline constexpr double SeatSupports[][7] = {\n    '+crows(seat_supports)+'\n};\n'
 'inline constexpr double PerchSupports[][6] = {\n    '+crows(supports)+'\n};\n'
 'inline constexpr double PerchXMin=-300,PerchXMax=220,PerchYMax=226,PerchFloor=4,PerchCeiling=294;\n')

manifest={}
# Hanging plants spill over the outer corners, framing the distant coast.
rng=random.Random(3415)
for sx,sy in [(1.70,-2.39),(2.23,2.32),(-2.86,2.01),(-2.79,-1.99)]:
 for j in range(29):
  x=sx+rng.uniform(-.43,.36);y=sy+rng.uniform(-.19,.19);length=rng.uniform(.28,1.32)
  drift=rng.uniform(-.17,.17)
  def point(t):return Vector((x+.036*sin(t*7+j)+drift*t,y+.064*cos(6*t+j),2.99-length*t))
  path_tube('Fern',[point(i/16) for i in range(17)],.0034,5)
  for i in range(1,int(17*length)+1):
   t=i/(17*length);theta=i*2.4+j;L=(1.16-.58*t)*rng.uniform(.103,.201)
   o=point(t);d=Vector((cos(theta),sin(theta),rng.uniform(-1.18,-.46)));w=Vector((-sin(theta),cos(theta),rng.uniform(-.48,.48)))
   b=batches['Fern'];base_id=b.point(o,(2,.5))
   for k in range(1,8):
    q=k/8;span=.46*sin(pi*q)**.68*(1.45-.93*q)
    row=[b.point(o+L*(q*d+span*v*w+Vector((0,0,.24*sin(pi*q)-.32*span*abs(v)))),(2+.87*q,.5+.48*v)) for v in (-1,0,1)]
    for m in (0,1):
     if k==1:b.face(base_id,row[m],row[m+1],smooth=True)
     else:b.face(prev[m],row[m],row[m+1],prev[m+1],smooth=True)
    prev=row
   tip=b.point(o+L*d,(2.87,.5));b.face(prev[0],tip,prev[1],smooth=True);b.face(prev[1],tip,prev[2],smooth=True)
sys.path.insert(0,str(Path(__file__).parent))
import perch_shade
shade_tree=perch_shade.prepare(batches)
for name,batch in batches.items():
 if '--atelier' in sys.argv and name not in ('Sage','Linen','Timber','Seam','Metal','Glow'):continue
 if not batch.faces:continue
 obj,stats=batch.object();bpy.context.view_layer.objects.active=obj
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True)
 bpy.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
 manifest[obj.name]=stats;print(obj.name,stats,flush=True)
(out/'perch_meshes.json').write_text(json.dumps(manifest,indent=2))
print('Perch total triangles',sum(v['triangles'] for v in manifest.values()),flush=True)

if '--atelier' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=str(out/'Joinery.blend'))
if '--preview' in sys.argv:
 template=bpy.data.objects['SM_PerchBolster']
 for i,(x,y,z,yaw) in enumerate(layout['pillows']):
  obj=template.copy();bpy.context.collection.objects.link(obj)
  obj.location=(x*.01,-y*.01,z*.01);obj.rotation_euler.z=-math.radians(yaw)
 template.hide_render=True
 # These are geometry previews in Blender, not the final Unreal lighting/materials.
 # A neutral ocean/horizon backdrop helps judge the layout without pretending to
 # be an Unreal or reference-video render.
 for mat in bpy.data.materials:
  if mat.name=='Preview_Flame':
   for o in bpy.context.scene.objects:
    if o.name=='SM_PerchFlame':o.hide_render=True # final effect is Unreal animated material
 bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-11));sea=bpy.context.object
 mat=bpy.data.materials.new('Preview sea');mat.diffuse_color=(.10,.24,.29,1);mat.use_nodes=True
 mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.10,.24,.29,1);mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.23;sea.data.materials.append(mat)
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
 scene.render.resolution_x=1920;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
 scene.world=bpy.data.worlds.new('Preview sky');scene.world.use_nodes=True
 scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.31,.39,.44,1)
 scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.65
 scene.view_settings.view_transform='AgX'
 def light(name,loc,energy,color,size):
  d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.color=color;d.shape='DISK';d.size=size
  o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,.5))-o.location).to_track_quat('-Z','Y').to_euler()
 light('Sky aperture',(5,-4,6),1500,(.79,.9,1),8);light('Fire bowl',(.79,-1.89,.69),28,(1,.38,.12),.7)
 for f in fixtures:
  x,y,z=f['location'];light(f['name'],(x/100,-y/100,z/100),f['lumens']*.06,(1,.74,.47),.4)
 cam=bpy.data.objects.new('Preview camera',bpy.data.cameras.new('Camera'));bpy.context.collection.objects.link(cam);scene.camera=cam
 cam.data.lens=24;review=root/'Review';review.mkdir(exist_ok=True)
 for name,loc,look in [('PerchV3-Seat',(-1.83,-.11,1.35),(5.6,-2.52,.91)),('PerchV3-Architecture',(5.4,-5.9,3.65),(-.55,.1,1.3))]:
  cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(review/(name+'.png'));bpy.ops.render.render(write_still=True)
