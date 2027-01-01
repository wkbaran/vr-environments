"""Blender background job. Build the floor 68 profiles and storm mesh from the original Meridian sources."""
from pathlib import Path
import sys
args=sys.argv[sys.argv.index('--')+1:]
source=Path(args[0]) if args else Path(__file__).resolve().parents[2]/'AssetLibrary/Meridian'
dest=Path(args[1]) if len(args)>1 else Path(__file__).resolve().parents[1]/'Art/Exchange'
dest.mkdir(parents=True,exist_ok=True)
def read(name):return (source/name).read_text(encoding='utf-8-sig')
kit=read('kit.py').split("for src in ['district'")[0]
kit=kit.replace('root=Path(__file__).resolve().parent','root=source').replace("out=root/'Exchange'","out=dest")
kit=kit.replace('materials={k:color',"materials.update(Midnight='0a0c23')\nmaterials={k:color")
# Tag guard vertices in UV0, leaving the material slot order unchanged.
kit=kit.replace(' m.calc_loop_triangles()', ''' if name=='Soffit':
  start=sum(len(batches[k].v) for k in slots[:slots.index('Glow')])
  for li,l in enumerate(m.loops):
   if l.vertex_index-start in copper:uv.data[li].uv.x+=32.
 if name=='CrossRain':
  assert len(vv)==len(rain_uv)
  for li,l in enumerate(m.loops):uv.data[li].uv=rain_uv[l.vertex_index]
 m.calc_loop_triangles()''')
kit=kit.replace(' m.calc_loop_triangles()', ''' if name=='Deck':
  for poly in m.polygons:
   if slots[poly.material_index]=='Rust':
    for li in poly.loop_indices:
     x,y,z=vv[m.loops[li].vertex_index]
     uv.data[li].uv=(.5+x/.304,.5+(y-.049)/.304)
 m.calc_loop_triangles()''')
exec(kit)
# Split the metal extrusion at its front. The cyan sector and metal share edges,
# so no emitter intersects a tube or sits tangent to the outer surface.
def rail(y):
 for k,lo,hi in [('Metal',-12,12),('Cyan',12,20)]:
  b=batches[k]
  rings=[]
  for z in (.49,2.42):
   rings.append([b.point((-.104+.018*cos(i*tau/32),y+.018*sin(i*tau/32),z)) for i in range(lo,hi+1)])
  a,c=rings
  for i in range(hi-lo):b.face(a[i],a[i+1],c[i+1],c[i],smooth=True)
path=[(-.29,0),(-.29,.119),(-.096,.34),(-.055,.49),(-.055,2.42)]
suite=read('suite.py')
for y in [-2.81,-.775,1.985]:
 path_tube('Steel',[(x,y,z) for x,z in path],.056,16)
 path_tube('Metal',[(x-.049,y,z) for x,z in path[:4]],.018,16)
 rail(y)
exec(suite[suite.index('for z in [.04,.27,'):suite.index("finish('Reveal')")])
finish('Reveal')
trim=read('lantern.py')
trim=trim[trim.index('# Concealed perimeter'):trim.index("finish('Moulding')")]
# The jamb and its warm return finish at a deliberate shadow gap below the cans.
exec(trim.replace('.049,2.94)', '.049,2.733)').replace('.016,2.851)', '.016,2.676)'))
finish('Moulding')
loft=read('loft.py')

# Sweep one continuous rounded structural section from the sill column to
# a bolted ceiling shoe. Each curved segment shares a ring with its neighbour.
def sweep(k,points,r,axis,n):
 b=batches[k]
 points=list(map(Vector,points))
 prev=None
 for i,pt in enumerate(points):
  tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
  u=Vector(axis)
  v=tangent.cross(u).normalized()
  u=v.cross(tangent)
  radius=r[i] if isinstance(r,list) else r
  ring=[b.point(pt+radius*(u*cos(j*tau/n)+v*sin(j*tau/n))) for j in range(n)]
  if prev is None:b.face(*ring[::-1])
  else:b.connect(prev,ring)
  prev=ring
 b.face(*ring)
for y in [-2.81,-.775,1.985]:
 # Vertical socket and two narrow machined lands.
 tube('Midnight',(-.061,y,2.394),(-.061,y,2.461),.067,n=40)
 for z in (2.399,2.449):tube('Metal',(-.061,y,z),(-.061,y,z+.006),.068,n=40)
 curve=[(-.061-.435*(1.-cos(j*pi/56)),y,2.455+.44*sin(j*pi/56)) for j in range(29)]
 # The side soffits are already structural anchors. Bring the return
 # into the middle of each beam with a smooth lateral offset.
 if y!=-.775:
  landing=-2.699 if y<0 else 1.921
  curve=[(x,y+(landing-y)*(.5-.5*cos(pi*i/28)),z) for i,(x,y,z) in enumerate(curve)]
  sweep('Midnight',curve,[.060-.024*i/28 for i in range(29)],(0,1,0),32)
  continue
 curve += [(-.64,y,2.895),(-1.47,y,2.895),(-1.545,y,2.895)]
 sweep('Midnight',curve,[.060-.012*j/28 for j in range(29)]+[.046,.04,.04],(0,1,0),32)
 box('Midnight',-1.607,y,2.842,.213,.165,.181,.032,bevel=.009,n=5)
 tube('Metal',(-1.515,y,2.895),(-1.488,y,2.895),.049,n=36)
 for side in [-1,1]:
  tube('Metal',(-1.65,y+side*.049,2.839),(-1.65,y+side*.049,2.844),.009,n=16)
copper=set()
# Center the left fixture on the exposed soffit, clear of the door fascia.
exec(loft[loft.index('for i in range(13):',loft.index('# A double return')):loft.index('for y in [-2.745,1.921]:')])
block('Midnight',-2.209,-2.699,2.843,4.1,.142,.079)
block('Midnight',-2.209,1.921,2.843,4.1,.172,.079)
def lathe(k,x,y,profile,n=56):
 b=batches[k];rows=[]
 for rad,z in profile:
  rows.append([b.point((x+rad*cos(a*tau/n),y+rad*sin(a*tau/n),z)) for a in range(n)])
 for a,c in zip(rows,rows[1:]):b.connect(a,c)
 return rows
for y in (-2.699,1.921):
 for j in range(8):
  x=-.651-j*.479
  # Turned brass rim, dark regressed baffle and satin inner reveal.
  lathe('Metal',x,y,[(.0404,2.812),(.0404,2.8075),(.0417,2.806),(.0473,2.806),(.049,2.8077),(.049,2.811),(.0473,2.8122),(.0473,2.838),(.046,2.84)])
  lathe('Midnight',x,y,[(.046,2.84),(.047,2.841),(.047,2.845)])
  lathe('Midnight',x,y,[(.038,2.813),(.038,2.8095),(.0394,2.8075),(.0404,2.8075)])
  lathe('Metal',x,y,[(.0363,2.8135),(.037,2.8103),(.038,2.8095)])
  # Pressed glass with a broad crown and a rolled perimeter.
  disk=lathe('Glow',x,y,[(.009,2.792),(.018,2.7929),(.023,2.7941),(.027,2.7957),(.031,2.7983),(.034,2.8016),(.0356,2.805),(.0369,2.8131)])
  batches['Glow'].face(*disk[0][::-1])
  # Two formed pairs, one wire diameter apart at the welds.
  start=len(batches['Glow'].v)
  for cross in (0,1):
   for offset in (-.014,.014):
    points=[]
    for j in range(-12,13):
     u=j/12
     t=.041*u
     z=2.7884-.0034*cross+.008*u*u+(.0114+.0034*cross)*u**8
     points.append((x+(offset if cross else t),y+(t if cross else offset),z))
    for xx,yy,_ in [points[0],points[-1]]:
     tube('Glow',(xx,yy,2.8047),(xx,yy,2.8072),.0026,.0031,n=12)
    sweep('Glow',points,.00175,(1,0,0) if cross else (0,1,0),10)
  copper.update(range(start,len(batches['Glow'].v)))
exec(loft[loft.index('for z in [.12,.148,.176]'):loft.index("finish('Soffit')")])
finish('Soffit')
# Columns 0-95 retain all original IDs. 96-119 only activate above 100%.
rain_uv=[]
rnd=random.Random(46239)
b=batches['Rain']
for j in range(7680):
 col,row=(j%96,j//96) if j<6144 else (96+j%24,(j-6144)//24)
 x=rnd.uniform(.68,20.7)
 y=rnd.uniform(-15.,15.)
 z=rnd.uniform(-5.8,8.5)
 ids=[]
 for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
  ids.append(b.point((x,y+.002*u,z+.071*v)))
  rain_uv.append((col+u*.25,row+v*.25))
 b.face(*ids)
assert len(set((round(u),round(v)) for u,v in rain_uv))==7680
finish('CrossRain')

# GalleryShell is also produced by loft.py. Keep the full cabinet, but
# terminate the Deco ribs beside the soffit with a continuous shadow joint.
gallery=loft[loft.index('# Asymmetric gallery'):loft.index('# A double return')]
gallery=gallery.replace("exec(s[:s.index('# illuminated right')])", "exec(enter)")
enter=suite[:suite.index('# illuminated right')]
a=enter.index('for j in range(13):')
b=enter.index('for j in range(24):',a)
enter=enter[:a]+'''# Six deep flutes inboard, a short upper band behind the light rail.
for j in range(6):
 block('Timber',-2.894,1.816-j*.026,2.842,2.72,.018,.176)
for j in range(7):
 block('Timber',-2.894,2.028-j*.026,2.936,2.72,.018,.082)
block('Midnight',-2.894,1.837,2.93,2.72,.046,.088)
''' +enter[b:]
exec(gallery)

# Separate top rails and ladder tapes on the two main panes and return.
# Dimensions refer to the clear bay between the supports, not glass size.
def shade(a,b,depth,top,count,side=False):
 mid=(a+b)/2
 w=b-a-.216
 def bar(k,y,z,d,width,h):
  if side:box(k,y,depth,z,width,d,h,.003,bevel=.0012,n=2)
  else:box(k,depth,y,z,d,width,h,.003,bevel=.0012,n=2)
 bar('Steel',mid,top-.047,.072,w+.008,.047)
 bar('Seal',mid,top-.048,.061,w,.004)
 for j in range(count):
  bar('Skin',mid,top-.080-.048*j,.061,w,.008)
 foot=top-.080-.048*(count-1)
 bar('Steel',mid,foot-.012,.064,w,.012)
 for pos in [mid-w*.406,mid+w*.406]:
  bar('Seal',pos,foot-.008,.008,.009,top-foot-.024)
shade(-2.81,-.775,-.059,2.828,10)
shade(-.775,1.985,-.059,2.828,10)
shade(-1.39,-.055,2.005,2.849,7,True)
finish('Shutter')

# Original lacquered turntable footprint, 304 mm LP and suspended chassis.
for x in [-.134,.134]:
 for y in [-.194,.194]:
  round_column('Seal',x,y,0,.022,.009,n=32)
  round_column('Metal',x,y,.009,.021,.004,.019,32)
  round_column('Steel',x,y,.013,.017,.007,n=32)
box('Seal',0,0,.019,.352,.478,.021,.022,bevel=.004)
box('Metal',0,0,.038,.363,.487,.004,.025,bevel=.001)
box('Petrol',0,0,.042,.364,.488,.042,.025,bevel=.005,n=6)
box('Metal',0,0,.083,.355,.479,.002,.021,bevel=.0006)
box('Petrol',0,0,.085,.351,.475,.004,.020,bevel=.001)
# Isolator, machined platter, alternating polished and recessed bands, mat.
z=.089
for k,r,h in [('Seal',.141,.004),('Steel',.159,.004),('Metal',.161,.002),
              ('Steel',.161,.009),('Metal',.161,.002),('Seal',.159,.0015),
              ('Metal',.16,.0025),('Seal',.154,.002),('Rust',.152,.002)]:
 round_column(k,0,-.049,z,r,h,n=128)
 z+=h
for j in range(96):
 a=tau*j/96
 x,y=.161*cos(a),-.049+.161*sin(a)
 box('Metal',x,y,.100,.0014,.004,.003,.0005,math.degrees(a),.00025,1)
round_column('Metal',0,-.049,z,.0036,.009,.0032,28)
round_column('Steel',0,-.049,z+.009,.0029,.0006,n=24)
# Broad tracking arc, counterweight, lock collar, trunnion and lift lever.
px,py=-.086,.155
for k,zz,r,h in [('Seal',.089,.035,.003),('Metal',.092,.032,.004),('Steel',.096,.03,.017),('Metal',.113,.026,.003),('Seal',.116,.022,.014),('Metal',.130,.014,.006)]:
 round_column(k,px,py,zz,r,h,n=40)
for sign in [-1,1]:
 yy=py+sign*.015
 box('Steel',px,yy,.126,.022,.009,.033,.004,bevel=.002)
 tube('Metal',(px,yy,.147),(px,yy+sign*.006,.147),.005,n=20)
tube('Steel',(px,py-.014,.147),(px,py+.014,.147),.009,n=28)
arm=[(-.154,.174,.147),(px,py,.147),(-.006,.132,.144),(.014,.124,.143),(.032,.112,.142),(.077,.071,.141)]
sweep('Metal',arm,.0048,(0,0,1),18)
for a,b,k,r in [(-.153,-.149,'Metal',.015),(-.149,-.123,'Steel',.018),(-.123,-.12,'Metal',.0185),(-.12,-.115,'Seal',.017)]:
 def cw(xx):return (xx,py-(xx-px)*.28,.147)
 tube(k,cw(a),cw(b),r,n=36)
round_column('Steel',-.025,.14,.089,.008,.042,n=18)
tube('Metal',(-.025,.14,.131),(-.024,.183,.14),.002,n=12)
tube('Seal',(-.024,.183,.14),(-.024,.196,.142),.004,n=16)
# Headshell at the tangent, fasteners, finger lift, cartridge and cantilever.
box('Steel',.084,.064,.134,.038,.017,.008,.003,-43,.001)
box('Petrol',.089,.059,.122,.022,.013,.012,.002,-43,.001)
for x,y in [(.080,.062),(.087,.069)]:round_column('Metal',x,y,.142,.0017,.001,n=12)
tube('Metal',(.087,.069,.14),(.103,.087,.146),.0015,n=12)
tube('Seal',(.103,.087,.146),(.109,.093,.148),.0021,n=12)
tube('Metal',(.088,.060,.123),(.094,.055,z),.0008,n=10)
# Knurled speed selectors, engraved index lines and a small amber pilot.
for x,y,r in [(.128,.192,.018),(.078,.192,.012)]:
 round_column('Seal',x,y,.089,r+.005,.002,n=48)
 round_column('Metal',x,y,.091,r,.012,n=48)
 round_column('Steel',x,y,.103,r-.001,.001,n=48)
 for j in range(30):
  a=tau*j/30
  round_column('Metal',x+r*cos(a),y+r*sin(a),.092,.00055,.009,n=6)
 block('Metal',x,y+r*.55,.104,.0016,r*.68,.0007)
 for j in range(9):
  a=j*.392699
  box('Metal',x-(r+.008)*sin(a),y+(r+.008)*cos(a),.089,.001,.003,.0005,.0002,math.degrees(a),.0001,1)
round_column('Seal',.039,.192,.089,.004,.0015,n=24)
round_column('Gold',.039,.192,.0905,.0022,.001,n=20)
box('Steel',.171,.133,.053,.023,.132,.022,.003,bevel=.002)
for j in range(6):
 block('Metal',.1828,.175-.012*j,.059,.0006,.005,.009 if j%2 else .006)
finish('Deck')
print('FIXTURES',stats)
(dest/'fixtures.json').write_text(json.dumps(stats,indent=1))
