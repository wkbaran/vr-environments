"""Run with Blender in background, factory startup and auto-execution disabled."""
from pathlib import Path
import bpy, json, random, math, sys
from math import sin,cos,tau,pi
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Exchange'
out.mkdir(parents=True,exist_ok=True)
source=root/'Saved/SourceReview'
layout=json.loads((root/'Planning/layout.json').read_text(encoding='utf8'))
rng=random.Random(421)
scene=bpy.data.scenes.new('Amayadori')
materials=dict(Timber=(.15,.071,.034),Ebony=(.028,.016,.01),Linen=(.074,.092,.114),
               Seam=(.22,.231,.24),Throw=(.156,.19,.173),Paper=(.59,.39,.2),Glow=(1,.47,.135),
               Moss=(.045,.083,.047),Bark=(.072,.06,.041),Ceramic=(.14,.22,.2),Wall=(.146,.123,.092),
               Pages=(.4,.31,.23),Sky=(.062,.14,.185),Crown=(.021,.054,.043))
exec((root/'Tools/shapes.py').read_text(encoding='utf8'))
def B(m,x,y,z,w,d,h,r=.006,e=.002):
 box(m,x,y,z,w,d,h,r,0,e,2)
def oval(m,x,y,z,a,b,c,power=1,fold=0):
 batch=batches[m]
 def f(q):return math.copysign(abs(q)**power,q)
 last=None
 for j in range(19):
  t=(j/18-.5)*3.06
  ring=[]
  for k in range(40):
   q=k*tau/40
   ring.append(batch.point((x+a*f(cos(q)*cos(t)),y+b*f(sin(q)*cos(t)),z+c*f(sin(t))+fold*sin(7*q+2*t)*cos(t)**2)))
  if last:batch.connect(last,ring)
  else:batch.face(*ring[::-1])
  last=ring
 batch.face(*last)
# Interior planking, plaster infill, opening and narrow transom.
for i in range(28):
 B('Timber',-2.3,-2.7+i*.2,-.052,4.6,.199,.052)
 B('Ebony',-2.3,-2.7+i*.2,2.65,4.6,.199,.045)
# Continuous backing behind the ceiling joints and a lapped perimeter fillet.
B('Ebony',-2.30,0,2.683,4.80,5.85,.033)
for y in (-2.796,2.796):B('Ebony',-2.30,y,2.614,4.68,.082,.057,.005,.002)
B('Ebony',-4.596,0,2.611,.084,5.69,.055,.005,.002)
for y in (-2.84,2.84):
 B('Wall',-2.3,y,0,4.6,.08,2.65)
 for x in (-4.55,-3.25,-1.55,-.055):
  B('Timber',x,y*.978,0,.108,.09,2.65)
B('Wall',-4.65,0,0,.1,5.6,2.65)
# Stop the wall panels 40 mm inside the posts. The two opening-facing
# returns used to be coincident from x=-1 to +70 mm.
for y,w in [(-2.57,.46),(2.245,1.11)]:B('Timber',.044,y,0,.09,w,2.65)
B('Timber',.044,-.325,0,.09,3.95,.61)
for y in (-2.34,1.69):B('Ebony',-.025,y,0,.19,.08,2.65)
# Proud sill cap. Seat ends finish at 640 mm, glass starts at 638 mm.
B('Ebony',-.043,-.325,.582,.326,3.95,.070,.005,.0035)
for z,h in [(2.28,.068),(2.56,.09)]:B('Ebony',-.03,-.325,z,.30,3.95,h)
for i in range(1,10):B('Timber',-.011,-2.3+.395*i,2.348,.045,.022,.212)
B('Timber',.55,-.32,2.645,1.1,5.75,.095)
# Couch measurements refer to usable cushion, with a separate low back.
seat=layout['daybed']
x,y=[v/100 for v in seat['center_xy']]
a,b,c,d=seat['cushion_xyxy']
depth,length=(c-a)/100,(d-b)/100
top=seat['top_cm']/100
B('Ebony',x-.035,y,.04,.616,1.86,.225,.024)
B('Timber',x-.068,y,.265,.736,2.02,.082,.021)
B('Linen',x,y,.347,depth,length,top-.347,.058,.033)
B('Linen',-3.13,y,.33,.153,1.985,.44,.054,.026)
for z in (.369,.474):
 path_tube('Seam',[(x+u,y+v,z) for u,v in rect(depth,length,.059,7)],.0028,6,True)
oval('Throw',-2.84,-1.283,.59,.219,.268,.109,.61,.018)
oval('Seam',-2.931,-1.128,.70,.115,.249,.205,.57,.017)
# Throw follows the edge over the front with folded ridges.
last=None
for j in range(61):
 t=j/60
 ring=[]
 for k in range(49):
  u=k/48
  fold=.019*sin(u*26+t*3)+.012*sin(u*48-3*t)
  px=min(-2.405,-3.02+t*.925)
  z=.521-max(0,t-.655)*.91
  ang=min(1,max(0,(t-.59)*10))*pi/2
  ring.append(batches['Throw'].point((px+fold*sin(ang),-.152+u*.51+.015*sin(t*11),z+fold*cos(ang)+.021*sin(6*u+t*4))))
 if last:
  for k in range(48): batches['Throw'].face(last[k],ring[k],ring[k+1],last[k+1],smooth=True)
 last=ring
# Tea seat, trestle, tray, footed bowl.
B('Timber',-2.5,2.28,.08,.84,.61,.26)
B('Throw',-2.5,2.28,.34,.813,.58,.12,.049,.024)
B('Timber',-2.5,2.548,.33,.8,.08,.49)
for xx in (-1.72,-1.18):
 for yy in (.95,1.47):B('Ebony',xx,yy,0,.046,.046,.343)
B('Timber',-1.45,1.21,.343,.7,.7,.045,.022)
B('Ebony',-1.51,1.25,.388,.22,.31,.014,.026)
round_column('Ceramic',-1.51,1.25,.402,.033,.068,.057)
round_column('Ebony',-1.51,1.25,.47,.052,.001)
# Shelf with staggered books, shoji rails and ribbed paper lantern.
for x0 in (-1.265,-.71,-.155):B('Ebony',x0,2.59,0,.027,.411,.76)
for z in (.05,.398,.76):B('Timber',-.71,2.59,z,1.14,.42,.032)
for z in (.083,.431):
 for start in (-1.23,-.671):
  x0=start
  for n in range(rng.randint(6,11)):
   w=rng.uniform(.022,.043)
   B(rng.choice(['Pages','Ceramic','Linen','Timber']),x0+w/2,2.553,z,w,.235,rng.uniform(.194,.291))
   x0+=w+.004
B('Paper',-.82,2.776,.818,1.4,.021,1.68)
for i in range(9):B('Timber',-1.52+i*.175,2.746,.815,.018,.04,1.684)
for i in range(9):B('Timber',-.82,2.745,.818+i*.208,1.4,.044,.013)
round_column('Ebony',-.798,2.552,.792,.10,.078)
oval('Glow',-.798,2.552,1.025,.173,.173,.173)
for i in range(-6,7):
 z=.024*i
 r=math.sqrt(.173**2-z*z)
 path_tube('Pages',[(-.798+r*cos(t*tau/48),2.552+r*sin(t*tau/48),1.025+z) for t in range(48)],.0013,5,True)
B('Glow',-.104,-2.07,.662,.119,.159,.235)
for z in (.64,.897):B('Ebony',-.104,-2.07,z,.158,.19,.022)
for xx in (-.174,-.034):
 for yy in (-2.155,-1.985):B('Ebony',xx,yy,.66,.012,.012,.24)
# The forest runs down a wet bank from the outside of the sill.
B('Moss',18,0,-.7,35.8,54,.83)
B('Sky',35,0,-8,.2,68,45)
for y0 in (-26,26):B('Sky',17,y0,-1,36,.22,32)
light=Vector(layout['forest']['shelter_light_xyz'])/100
B('Ebony',light.x+.88,light.y,.13,1.7,3.4,3.15)
B('Ebony',light.x+.65,light.y,3.28,3.1,4.15,.19)
B('Glow',light.x,light.y,1.84,.06,1.54,1.05)
for i in range(-3,4):B('Ebony',light.x-.045,light.y+i*.213,1.83,.07,.038,1.09)
def clear(x,y,r):
 for v in layout['views'].values():
  if 'support' in v:
   a,b,_=Vector(v['eye'])/100
   if abs(y-(b+(light.y-b)*(x-a)/(light.x-a)))<r+.14:return False
 return True
trees=[]
for i in range(590):
 x0=rng.uniform(3.6,32)
 y0=rng.uniform(-min(24,x0*1.13+2),min(24,x0*1.13+2))
 r=rng.uniform(.082,.308)
 if not clear(x0,y0,r+.12) or any((x0-a)**2+(y0-b)**2<1.22 for a,b in trees):continue
 trees.append((x0,y0))
 h=rng.uniform(9,20)
 dx=rng.uniform(-.45,.45)
 tube('Bark',(x0,y0,.06),(x0+dx,y0,h),r,r*.32,13)
 tube('Bark',(x0,y0,.09),(x0+dx*.04,y0,.73),r*1.48,r*.98,13)
 for j in range(6):
  t=j*2.4+x0
  z=rng.uniform(2.36,7.4)
  p=Vector((x0+dx*z/h,y0,z))
  q=p+Vector((cos(t),sin(t),rng.uniform(-.32,.5)))*rng.uniform(.54,1.89)
  tube('Bark',p,q,.024+r*.12,.01,6)
  # Sweeping small sprays of needles with uneven gaps, no solid crowns.
  if z<5.9 and j%2==0:
   side=Vector((-sin(t),cos(t),0))
   bch=batches['Crown']
   for k in range(13):
    tip=p.lerp(q,.3+.055*k)
    sgn=(-1)**k
    twig=side*sgn*(.47-.024*k)+Vector((.19*cos(t),.19*sin(t),-.12+.085*sin(k)))
    for ii in range(7):
     base=tip+twig*(ii*.119)
     end=base+twig*.33+Vector((.17*cos(t),.17*sin(t),.031*sin(ii+k)))
     w=side*.065
     pts=(base-w*.44,base+w*.44,end+w*.18,end+Vector((.025,0,-.04)),end-w*.18)
     bch.face(*(bch.point(pt) for pt in pts))
# Export one mesh per finish, and each reusable plant just once.
stats={}
window=bpy.context.window
oldscene=window.scene
window.scene=scene
def export(o,key):
 bpy.context.view_layer.update()
 o.select_set(True)
 bpy.context.view_layer.objects.active=o
 assert list(bpy.context.selected_objects)==[o]
 assert bpy.ops.export_scene.fbx(filepath=str(out/('SM_'+key+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}
 o.select_set(False)
 o.data.calc_loop_triangles()
 stats[key]=dict(triangles=len(o.data.loop_triangles),size_m=list(o.dimensions))
plants=[]
try:
 for name,batch in batches.items():
  if batch.v and name!="Bark":
   ob,_=batch.object()
   export(ob,name)
 for code,tag in [('shrub_04','Shrub'),('fern_02','Fern')]:
  p=next(source.rglob(code+'_4k.blend'))
  with bpy.data.libraries.load(str(p),link=False) as (src,dst):
   dst.objects=[n for n in src.objects if 'LOD' not in n or n.endswith('LOD0')]
  assert len(dst.objects)==4
  for ob in dst.objects:
   key=tag+ob.name.split('_')[2][0].upper()
   ob.name='SM_'+key
   ob.location=(0,0,0)
   scene.collection.objects.link(ob)
   assert ob.data.uv_layers and len(ob.material_slots)==1
   export(ob,key)
   scene.collection.objects.unlink(ob)
 def plant(kind,x,y,z,yaw,s):
  key=kind+rng.choice('ABCD')
  ob=bpy.data.objects['SM_'+key].copy()
  ob.location=(x,-y,z)
  ob.rotation_euler.z=-math.radians(yaw)
  ob.scale=tuple(a*s for a in ob.scale)
  scene.collection.objects.link(ob)
  plants.append([key,round(x*100,3),round(y*100,3),round(z*100,3),yaw,s])
 for i in range(56):
  x0=rng.uniform(.51,3.84)
  y0=rng.uniform(-4.6,4.6)
  plant('Fern',x0,y0,.13,rng.randrange(360),rng.uniform(.78,1.33))
 for x0,y0,h in [(.71,1.14,1.28),(1.17,1.55,1.23),(.92,-1.92,1.01),(1.8,-.47,.73),(1.65,-1.64,.59),(.84,.57,.59),(2.37,.28,1.07),(2.33,-2.58,1.51),(2.72,2.05,1.82)]:
  tube('Bark',(x0,y0,.13),(x0,y0,h),.025,.009,9)
  for j in range(19):
   th=j*2.4
   z=h*(.29+.037*j)
   reach=.47*(1-j/23)
   p=(x0+reach*cos(th),y0+reach*sin(th),z+.093)
   tube('Bark',(x0,y0,z),p,.009,.004,7)
   plant('Shrub',*p,rng.randrange(360),rng.uniform(1.24,1.72))
 # Include the shrub stems in the final bark mesh.
 ob,_=batches['Bark'].object()
 export(ob,'Bark')
 bpy.data.libraries.write(str(out/'Amayadori.blend'),{scene},fake_user=True,compress=True)
 (out/'scene.json').write_text(json.dumps(dict(materials=materials,stats=stats,plants=plants,trees=len(trees)),indent=2))
 print('EXCHANGE OK',len(stats),len(plants),len(trees))
finally:
 window.scene=oldscene
