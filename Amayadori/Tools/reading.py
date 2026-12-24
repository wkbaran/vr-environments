"""Reading room layer. Run in a clean Blender process after prepare.py --stage."""
from pathlib import Path
import sys
import bpy,json,struct,random,math
from math import sin,cos,pi,tau
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Reading' if '--detail' not in sys.argv else root/'Saved/Detail'
tailor="--tailor" in sys.argv
if tailor:out=root/"Saved/Tailor"
out.mkdir(parents=True,exist_ok=True)
scene=bpy.data.scenes.new('Amayadori reading room')
layout=json.loads((root/'Planning/layout.json').read_text())
room=(root/'Tools/room.py').read_text(encoding='utf-8-sig')
def block(a,b):return room[room.index(a):room.index(b,room.index(a)+len(a))]
rng=random.Random(1224)
pine=['Trunk','Glaze','Lichen','Pine','PineShade','Humus','Pebble']
dyes=['Russet','Bottle','Ink','Claret','Ochre','Indigo']
keys='Timber Ebony Linen Seam Throw Pages Glow Ceramic Wall Pot Tea Metal Seal Brass Wicker Lamp Washi Cushion Piping Pillow Table Pen Notebook Edge Stone Needles'.split()+dyes+pine
materials={k:(.21,.17,.09) for k in keys}
exec((root/'Tools/shapes.py').read_text(encoding='utf8'))
exec(block('def B(','# Interior'))
# Replay the original hand-built shell without the old table, scattered book boxes or lights.
exec(block('# Interior',"oval('Throw'" if tailor else '# Throw follows'))
exec(block('# Tea seat','for xx in (-1.72'))
exec(block('for x0 in (-1.265','for z in (.083'))
exec(block("B('Paper'","round_column('Ebony',-.798").replace("B('Paper'","B('Wall'"))
exec(block("light=Vector(","def clear("))
def mark():return {k:len(b.v) for k,b in batches.items()}
def transform(first,f):
 for key,b in batches.items():
  for i in range(first[key],len(b.v)):
   x,y,z=b.v[i];X,Y,Z=f(x,-y,z)
   b.v[i]=X,-Y,Z
def bead(name,x,y,z,r,s):
 path_tube(name,[(x+r*cos(tau*i/64),y+r*sin(tau*i/64),z) for i in range(64)],s,8,True)
def lathe(k,x,y,z,profile,n=72):
 b=batches[k]
 last=None
 for r,dz in profile:
  ring=[b.point((x+r*cos(tau*i/n),y+r*sin(tau*i/n),z+dz),(i/n,dz)) for i in range(n)]
  if last:b.connect(last,ring)
  else:b.face(*ring[::-1])
  last=ring
 b.face(*last)
# Recessed plinth, cabinet doors and paired end ledges built into the long sill.
B('Ebony',-.405,-.325,0,.59,3.83,.118,.015)
B('Timber',-.422,-.325,.092,.66,3.947,.235,.009)
B('Ebony',-.43,-.325,.327,.7,3.95,.023,.009)
for i in range(6):
 yy=-2.30+(i+.5)*3.95/6
 B('Timber',-.76,yy,.105,.024,.652,.214,.007,.003)
 B('Ebony',-.774,yy,.258,.008,.114,.018,.003)
 B('Brass',-.779,yy,.267,.003,.108,.003,.001,.0006)
for yy,w in [(-1.95,.70),(1.30,.7)]:
 B('Timber',-.39,yy,.35,.744,w,.246,.009)
 B('Ebony',-.39,yy,.596,.78,w,.018,.012)
 B('Timber',-.485,yy,.614,.590,w,.026,.014)
B('Timber',-.405,-.325,.35,.75,2.50,.021,.014)
# A long sitting pad with piping, a low back strip and loose side cushions.
x1,y1,x2,y2=[v/100 for v in layout['window_seat']['cushion_xyxy']]
zpad=layout['window_seat']['top_cm']/100
if tailor:
 exec((root/'Tools/soft_goods.py').read_text(encoding='utf-8-sig'))
else:
 B('Cushion',(x1+x2)/2,(y1+y2)/2,.371,x2-x1,y2-y1,zpad-.371,.044,.024)
 for z in [.392,.474]:
  path_tube('Piping',[(u+(x1+x2)/2,v+(y1+y2)/2,z) for u,v in rect(x2-x1,y2-y1,.044,8)],.00235,8,True)
 B('Cushion',-.105,-.325,.376,.155,2.524,.213,.029,.024)
 for yy,sgn in [(-1.465,-1),(.804,1)]:
  start=mark()
  oval('Pillow',0,0,0,.23,.095,.181,.61,.009)
  transform(start,lambda x,y,z:(x-.455,yy+y*.967+sgn*z*.24,.6771+z*.967-sgn*y*.24))
# Coffee table with recessed shadow line, chamfered edge and through stretcher.
t=layout['coffee_table']
X,Y=(q/100 for q in t['center_xy'])
w,l=(q/100 for q in t['size_xy'])
top=t['top_cm']/100
assert math.isclose(top,.4445)
B('Table',X,Y,top-.036,w,l,.036,.044,.006)
B('Ebony',X,Y,top-.046,w-.034,l-.034,.010,.032)
B('Timber',X,Y,top-.071,w-.069,l-.067,.025,.024)
for j in (-1,1):
 yy=Y+j*.46
 for k in (-1,1):
  tube('Timber',(X+k*.214,yy+j*.035,.009),(X+k*.176,yy,.38),.021,.031,32)
  round_column('Brass',X+k*.214,yy+j*.035,0,.021,.012)
 B('Timber',X,yy,.125,.427,.038,.047,.009)
B('Ebony',X,Y,.137,.05,.995,.042,.006)
for j in [-1,1]:B('Brass',X,Y+j*.499,.146,.033,.003,.021,.001,.0008)
# Original Xpedition assembly with a rigid shift onto the new table.
before=mark()
service_src=(root/'Tools/tea_service.py').read_text(encoding='utf8')
exec(service_src[:service_src.index('for i in range(14):')])
# Use one continuous skinned tube through the service's original beak path.
b=batches['Pot']
last=None
for j in range(49):
 f=j/48
 radius=.025-.012*f
 center=Vector((x,y-.056-.105*f,.494+.089*f**1.58))
 slope=Vector((0,-.105,.089*1.58*f**.58)).normalized()
 U=Vector((1,0,0));V=slope.cross(U)
 ring=[b.point(center+radius*(U*cos(i*tau/40)+V*sin(i*tau/40))) for i in range(40)]
 if last:b.connect(last,ring)
 last=ring
for r,d in [(.0124,.0006),(.010,.0006),(.0096,-.0001),(.0096,-.012)]:
 ring=[b.point(center+d*slope+r*(U*cos(i*tau/40)+V*sin(i*tau/40))) for i in range(40)]
 b.connect(last,ring)
 last=ring
tube('Seal',center-.012*slope,center-.0118*slope,.00965,n=40)
exec(service_src[service_src.index('for x,y in [(-.257'):])
transform(before,lambda x,y,z:(x+.162+X,y-.055+Y-.244,z-.44+top))
# Open clothbound journal, squared signatures, pen with cap, clip and gold rings.
start=mark()
for s in [-1,1]:
 B('Notebook',0,.074*s,0,.216,.15,.003,.008,.001)
 B('Pages',0,.073*s,.003,.209,.14,.009,.005,.001)
 for z in [.012,.01275,.0135]:B('Pages',0,.073*s,z,.209,.14,.00072,.003,.00017)
 for i in range(21):
  B('Edge',-.081+i*.0084,.073*s,.01423,.00031,.116,.00011,.00005,.00003)
B('Claret',-.019,.001,.0144,.201,.004,.0009,.0005,.0002)
B('Claret',-.121,.001,.006,.004,.004,.018,.0005,.0002)
tube('Pen',(-.077,.095,.0204),(.064,.061,.0204),.006,.0052,28)
tube('Pen',(.025,.070,.0204),(.069,.0595,.0204),.0069,.0068,28)
for x in [.024,.028,.067,-.076]:
 y=.0765-.24*x
 tube('Brass',(x,y,.0204),(x+.0017,y-.0004,.0204),.007,n=26)
tube('Brass',(.066,.060,.026),(.036,.067,.028),.0014,n=12)
transform(start,lambda x,y,z:(X-.047+.99*x+.14*y,Y+.262-.14*x+.99*y,top+z))
# Leather boards, rounded spine, raised bands and gilt rules. Book local axes
# run across the spine, toward the fore edge, and from tail to head.
def volume(key,w,d,h,place):
 first=mark()
 B('Pages',0,(d+.004)/2,.003,w-.005,d-.012,h-.006,.0015,.0007)
 for s in [-1,1]:
  B(key,s*(w/2-.0012),d/2,0,.0024,d,h,.0011,.00065)
 B(key,0,.004,0,w,.013,h,.005,.001)
 for i in [.084,.19,.795,.907]:
  z=h*i
  B(key,0,-.002,z,w+.0005,.0045,.005,.0016,.001)
  B('Brass',0,-.00442,z+.002,w-.004,.00053,.00084,.00024,.00018)
 for z in [.25,.697]:B('Brass',0,-.00268,z*h,w-.006,.0007,.0011,.00026,.00021)
 # Small foil lozenge.
 for s in [-1,1]:
  for sign in [-1,1]:tube('Brass',(0,-.00295,.55*h+s*.009),(.005*sign,-.00295,.55*h),.00052,n=5)
 transform(first,place)
for z in [.082,.43]:
 for x0 in [-1.244,-.687]:
  xx=x0
  while xx<x0+.457:
   w=rng.uniform(.024,.052)
   if xx+w>x0+.50:break
   h=rng.uniform(.185,.296)
   d=rng.uniform(.159,.213)
   front=2.415+rng.uniform(0,.021)
   volume(rng.choice(dyes),w,d,h,lambda x,y,v:(xx+w/2+x,front+y,z+v))
   xx+=w+.002
# Standing against the screen, a tall stack and a flat folio closer to the viewer.
# Local +X maps upward, +Z toward the left along the shelf.
z=.792
for j,(w,d,h,rot) in enumerate([(.043,.182,.296,.015),(.035,.166,.27,-.075),(.031,.157,.244,.054),(.042,.144,.219,-.019),(.027,.133,.213,.097)]):
 def horizontal(x,y,v):
  a=h/2-v
  return -.345+a*cos(rot)-y*sin(rot),2.529+j*.011+y*cos(rot)+a*sin(rot),z+w/2+x
 volume(dyes[(j+1)%6],w,d,h,horizontal)
 z+=w+.0006
for j in range(2):
 volume(['Ink','Ochre'][j],.022,.13,.314,lambda x,y,v:(-.212-v,2.389+y,.803+j*.0226+x))
for j in range(3):
 volume(['Russet','Bottle','Ink'][j],.034,.17,.211+j*.022,lambda x,y,v:(-1.208+j*.036+x,2.47+y,.792+v))
# Brass hurricane lantern. A curved bail and separate pierced gallery sit above frosted glass.
X,Y,Z=[v/100 for v in layout['window']['lantern_xyz']]
Z=.64
lathe('Metal',X,Y,Z,[(.086,0),(.091,.006),(.091,.015),(.083,.022),(.074,.026),(.067,.052),(.065,.057),(.079,.066),(.077,.074)])
for z,r in [(.012,.091),(.026,.075),(.062,.075),(.074,.076),(.255,.064),(.266,.065),(.298,.039)]:bead('Brass',X,Y,Z+z,r,.0019)
lathe('Lamp',X,Y,Z,[(.065,.074),(.078,.087),(.082,.117),(.078,.177),(.067,.233),(.060,.252)])
lathe('Metal',X,Y,Z,[(.066,.248),(.073,.251),(.073,.258),(.06,.266),(.044,.275),(.043,.295),(.049,.299),(.048,.304),(.025,.312)])
for i in range(20):
 a=tau*i/20
 xx=X+.043*cos(a);yy=Y+.043*sin(a)
 round_column('Brass',xx,yy,Z+.275,.0023,.021,n=10)
for s in [-1,1]:
 tube('Brass',(X,Y+s*.082,Z+.056),(X,Y+s*.088,Z+.26),.0035,n=18)
 tube('Metal',(X,Y+s*.06,Z+.25),(X,Y+s*.093,Z+.25),.007,n=18)
path_tube('Brass',[(X,Y+.09*cos(j*pi/38),Z+.25+.112*sin(j*pi/38)) for j in range(39)],.0036,12)
# Paper lantern with a wooden foot, bamboo ribs, equatorial ring and warm core.
X,Y,Z=-.797,2.556,.792
lathe('Ebony',X,Y,Z,[(.139,0),(.143,.007),(.143,.021),(.136,.03),(.115,.032),(.108,.053),(.098,.061),(.078,.079)])
for z,r in [(.012,.143),(.036,.114),(.064,.096)]:bead('Brass',X,Y,Z+z,r,.002)
cz=Z+.207
def shade(a):return .163*cos(a)**.82,.144*sin(a)
lathe('Washi',X,Y,cz,[shade(-1.23+j*2.46/40) for j in range(41)],96)
for i in range(14):
 a=tau*i/14
 points=[]
 for j in range(37):
  r,h=shade(-1.23+j*2.46/36)
  points.append((X+(r+.001)*cos(a),Y+(r+.001)*sin(a),cz+h))
 path_tube('Wicker',points,.00175,7)
for j in range(-8,9):
 r,h=shade(j*.14)
 bead('Wicker',X,Y,cz+h,r+.0003,.00068 if j else .003)
round_column('Ebony',X,Y,cz+.134,.074,.012)
round_column('Brass',X,Y,cz+.146,.032,.009)
bead('Brass',X,Y,cz+.143,.074,.0017)
if tailor:
 stats={}
 bpy.context.window.scene=scene
 exec(block('def export(','plants=[]'))
 for key in ('Ebony','Timber','Seam','Throw','Cushion','Piping','Pillow'):
  b=batches[key]
  b.name={'Seam':'Seam','Throw':'Bolsters'}.get(key,'Read'+key)
  materials[b.name]=materials[key]
  ob=b.object()[0]
  if key=='Pillow':
   uv=ob.data.uv_layers.active
   for face in ob.data.polygons:
    if len(face.vertices)<6:continue
    for li in face.loop_indices:
     v=ob.data.vertices[ob.data.loops[li].vertex_index].co
     uv.data[li].uv=(-v.y,v.x+.22*(1 if v.z>0 else -1))
  export(ob,b.name)
 print('TAILOR',stats)
 (out/'tailor.json').write_text(json.dumps(stats))
 sys.exit(0)
# Mossy stones and staggered grasses fill the sides of the wider window view.
for side in (-1,1):
 for j in range(21):
  x=rng.uniform(.44,4.05);y=side*rng.uniform(2.45,6.15)
  s=rng.uniform(.12,.52)
  oval('Stone',x,y,.112,s,.85*s,.79*s,.81,.03)
# Potted pine. Copy original embedded PNGs without resampling. glTF +Y up, +Z toward the room.
raw=next((root/'Saved/SourceReview').rglob('bonsai-pine-informal-upright.glb')).read_bytes()
assert raw[:4]==b'glTF'
length=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+length])
data=raw[28+length:]
def chunk(i):
 o=g['bufferViews'][i];start=o.get('byteOffset',0)
 return data[start:start+o['byteLength']]
def values(i,fmt):
 a=g['accessors'][i]
 assert a.get('byteOffset',0)==0
 return list(struct.iter_unpack('<'+fmt,chunk(a['bufferView'])))
for mesh in g['meshes']:
 part=mesh['primitives'][0]
 idx=part['material'];k=pine[idx];batch=batches[k]
 image=g['textures'][g['materials'][idx]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
 (out/('T_Reading'+k+'.png')).write_bytes(chunk(g['images'][image]['bufferView']))
 points=values(part['attributes']['POSITION'],'fff')
 uvs=values(part['attributes']['TEXCOORD_0'],'ff')
 for (x,y,z),uv in zip(points,uvs):
  batch.point((-.384-z*.88,1.284-x*.88,.64+(y-.000007141)*.88),uv)
 ids=values(part['indices'],'H')
 for i in range(0,len(ids),3):
  q=[j[0] for j in ids[i:i+3]]
  a,b,c=[Vector(batch.v[j]) for j in q]
  if (b-a).cross(c-a).length>2.5e-12:batch.face(*q,smooth=True)
# Break up the smooth foliage pads with needle sprays on their actual surfaces.
needles=batches['Needles']
rnd=random.Random(702)
for key in ('Pine','PineShade'):
 b=batches[key]
 for face in b.faces:
  a,c,d=[Vector(b.v[i]) for i in face]
  n=(c-a).cross(d-a)
  count=int(n.length*15800+rnd.random())
  n.normalize()
  if n.z<-.55:continue
  for j in range(count):
   t,s=rnd.random(),rnd.random()
   if t+s>1:t,s=1-t,1-s
   p=a+(c-a)*t+(d-a)*s-.002*n
   length=rnd.uniform(.008,.024)
   main=(n+Vector((rnd.uniform(-.6,.6),rnd.uniform(-.6,.6),.48))).normalized()
   for h in range(6):
    q=h*2.4+s*17
    direction=main+Vector((cos(q),sin(q),rnd.uniform(-.45,.4)))*.71
    width=direction.cross(Vector((0,0,1))).normalized()*.00145
    tip=p+direction*(length*rnd.uniform(.65,1.27))
    shade=rnd.random()
    def pt(v,h):return needles.point((v.x,-v.y,v.z),(shade,h))
    needles.face(pt(p-width,0),pt(p+width,0),pt(tip,1))
# Check physical contacts against generated geometry before export.
assert abs(min(v[2] for v in batches['Pillow'].v)-zpad)<.0005
assert abs(max(v[2] for v in batches['Table'].v)-top)<.00001
print('CONTACTS',min(v[2] for v in batches['Pillow'].v),zpad,top)
stats={}
window=bpy.context.window
window.scene=scene
exec(block('def export(','plants=[]'))
for k,b in batches.items():
 if out.name=='Detail' and k!='Timber':continue
 if k in ['Throw','Seam','Wall'] or not b.v:continue
 b.name='Read'+k
 materials[b.name]=materials[k]
 ob,_=b.object()
 export(ob,b.name)
 print(b.name,stats[b.name]['triangles'])
(out/'reading.json').write_text(json.dumps(dict(stats=stats,pine=pine,dyes=dyes)))
print('READING COMPLETE',len(stats))
