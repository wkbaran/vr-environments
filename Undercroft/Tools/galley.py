"""Bay 17 kitchen and rear shelving. Run in Blender background mode only."""
from pathlib import Path
import bpy
assert bpy.app.background
source=Path(__file__).with_name('mending.py').read_text(encoding='utf-8-sig')
exec(source[:source.index('# Retain intact')])
out=p/'Art/Galley'
out.mkdir(exist_ok=True)

# Dimensions are metres. Profiles go from the underside out over the lip to the inside floor.
def turned(k,x,y,z,profile,n=52):
 last=None
 for rr,h in profile:
  group=batches[k]
  row=[group.point((x+rr*cos(i*tau/n),y+rr*sin(i*tau/n),z+h)) for i in range(n)]
  if last is None:group.face(*row[::-1])
  else:group.connect(last,row)
  last=row
 group.face(*last)
def bead(k,x,y,z,r,d,n=48):
 grp=batches[k];last=None
 for j in range(9):
  t=tau*j/8
  row=[grp.point((x+(r+d*cos(t))*cos(i*tau/n),y+(r+d*cos(t))*sin(i*tau/n),z+d*sin(t))) for i in range(n)]
  if last:grp.connect(last,row)
  last=row
def mug(x,y,z,k,a=0,s=1):
 start=mark()
 turned(k,0,0,0,[(.021,.0035),(.024,.003),(.025,0),(.028,0),(.029,.003),(.031,.005),(.034,.011),(.035,.021),(.038,.083),(.038,.086),(.0375,.0875),(.036,.0882),(.0347,.0875),(.034,.086),(.031,.021),(.03,.016),(.027,.012),(.023,.010),(.016,.009)])
 band='Petrol' if k=='Enamel' else 'Paper'
 bead(band,0,0,.0855,.038,.00085)
 bead(band,0,0,.075,.03765,.00065)
 bead(band,0,0,.0718,.0375,.00042)
 bead('Thread',0,0,.0018,.02855,.00055)
 # The C-shaped handle is embedded only at the two ceramic roots.
 sweep(k,[(.033+.028*sin(t),0,.046+.025*cos(t)+.005*sin(t)) for t in [j*pi/30 for j in range(31)]],.0051,12)
 for h in (.021,.071):oval(k,.035,0,h,.005,.007,.006)
 transform(start,lambda X,Y,Z:(x+s*(X*cos(a)-Y*sin(a)),y+s*(Y*cos(a)+X*sin(a)),z+Z*s))
def plate(x,y,z,k,band='Petrol',s=1):
 start=mark()
 turned(k,0,0,0,[(.049,.002),(.054,.002),(.055,0),(.06,0),(.062,.003),(.073,.004),(.081,.006),(.093,.012),(.105,.016),(.108,.018),(.108,.020),(.106,.0215),(.101,.021),(.094,.019),(.081,.0115),(.074,.009),(.06,.0085),(.052,.0085)])
 bead(band,0,0,.0214,.103,.001)
 bead(band,0,0,.0195,.094,.00052)
 transform(start,lambda X,Y,Z:(x+s*X,y+s*Y,z+s*Z))
# All sixteen designs share one draw slot per module. The seam is behind
# the product name. Keep the sleeve concentric with the body facets.
for k,col in [('DoorPaint',(.1,.34,.29)),('Copper',(.83,.34,.14)),('TapIndex',(.26,.07,.03))]:
 materials[k]=col
 mats[k]=bpy.data.materials.new('NL_'+k)
 mats[k].diffuse_color=(*col,1)
 batches[k]=Batch(k)
materials['BottlePrint']=(.82,.72,.51)
mats['BottlePrint']=bpy.data.materials.new('NL_BottlePrint')
batches['BottlePrint']=Batch('BottlePrint')
def sleeve(x,y,z,r,h,sku,deg,n=48):
 g=batches['BottlePrint']
 back=round(n*deg/360)
 rings=[]
 for dz,v in [(0,.985),(h,.015)]:
  ring=[]
  for j in range(n+1):
   a=pi+tau*(back-j)/n
   ring.append(g.point((x+r*cos(a),y+r*sin(a),z+dz),((sku%4+.01+.98*j/n)/4,(sku//4+v)/4)))
  rings.append(ring)
 bottom,top=rings
 for j in range(n):g.face(bottom[j+1],bottom[j],top[j],top[j+1],smooth=True)

plain_finish=finish
def finish(name,plates=()):
 stock=batches['BottlePrint']
 plain_finish(name)
 if not stock.v:return
 obj=bpy.data.objects['SM_'+name]
 mesh=obj.data
 uv=mesh.uv_layers.active.data
 start=len(mesh.vertices)-len(stock.v)
 assert mesh.materials[-1]==mats['BottlePrint']
 for loop in mesh.loops:
  if loop.vertex_index>=start:
   uv[loop.index].uv=stock.uv[loop.vertex_index-start]
  elif loop.vertex_index in plates:
   u0,v0=uv[loop.index].uv
   uv[loop.index].uv=(.752+(u0-.116)*.49,.733+(v0-.754)*.49)
 mesh.update()
 layer=scene.view_layers[0]
 layer.update()
 with bpy.context.temp_override(scene=scene,view_layer=layer,active_object=obj,object=obj,selected_objects=[obj]):
  obj.select_set(True,view_layer=layer)
  layer.objects.active=obj
  assert bpy.ops.export_scene.fbx(filepath=str(out/('SM_'+name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}
  obj.select_set(False,view_layer=layer)

def condiment(x,y,z,sku,angle):
 # Glass foot, shoulder, neck, closure colour and matching tamper ring.
 h,r,k,cap,shoulder,neck=[
  (.236,.033,'Dark','Rust',.63,.42),(.184,.033,'Petrol','Thread',.68,.55),
  (.167,.036,'Rust','Seal',.73,.64),(.251,.032,'Rust','Metal',.61,.39),
  (.148,.028,'Brick','Rust',.61,.42),(.186,.033,'Petrol','Paper',.66,.46),
  (.123,.031,'Dark','Petrol',.71,.72),(.195,.033,'Rust','Metal',.65,.41)
 ][sku]
 s=h*shoulder;w=neck*r;d=h-.019
 turned(k,x,y,z,[(r*.6,.002),(r*.82,0),(r*.95,.001),(r,.006),(r,s),
  (r*.98,s+(d-s)*.14),(r*.87,s+(d-s)*.27),(w+.003,s+(d-s)*.46),
  (w+.0006,s+(d-s)*.55),(w,s+(d-s)*.66),(w,d+.003)],48)
 bead(k,x,y,z+.006,r,.00065)
 bead(cap,x,y,z+d-.002,w+.001,.0016)
 turned(cap,x,y,z+d,[(w,.0002),(w+.002,.0006),(w+.003,.002),(w+.003,.017),(w+.002,.019),(w,.019)],40)
 for j in range(30):
  a=tau*j/30
  round_column(cap,x+(w+.003)*cos(a),y+(w+.003)*sin(a),z+d+.004,.00052,.011,n=5)
 bead('Metal' if sku!=3 else 'Seal',x,y,z+d+.002,w+.003,.00045,40)
 wide=min(.10,s-.018)
 sleeve(x,y,z+.009+(s-.018-wide)*.38,r+.00045,wide,sku,angle)

def consumable(x,y,sku,angle):
 n=32
 if sku<=10:
  # Spun aluminium can, rolled seams and fitted colour cap.
  h=[.151,.143,.13][sku-8]
  r=.032
  cap=['Rust','Petrol','Skin'][sku-8]
  turned('Skin',x,y,0,[(.028,0),(.033,0),(.033,.004),(r,.006),(r,h),
         (.033,h+.002),(.033,h+.005),(.03,h+.007),(.027,h+.014),(.018,h+.019)],n)
  turned(cap,x,y,h+.006,[(.029,0),(.031,.002),(.031,.03),(.03,.033),(.028,.034),(.024,.034),(.023,.033)],n)
  round_column('Seal',x,y,h+.005,.0315,.002,n=n)
  sleeve(x,y,.011,r+.0005,h-.016,sku,angle,n)
 else:
  # Oilers, adhesive squeeze bottles and a screw-top flux jar.
  r,h,k,cap=[(.027,.105,'Steel','Rust'),(.032,.126,'Seal','Metal'),
             (.021,.064,'Paper','Rust'),(.03,.108,'Enamel','Petrol'),(.026,.089,'Rust','Seal')][sku-11]
  w=r*(.68 if sku==15 else .47)
  turned(k,x,y,0,[(r*.84,0),(r*.94,.001),(r,.005),(r,h),(r*.94,h+.006),
   (w+.002,h+.016),(w,h+.019),(w,h+.028)],n)
  sleeve(x,y,.007,r+.00055,h-.012,sku,angle,n)
  turned(cap,x,y,h+.02,[(w,0),(w+.002,.001),(w+.002,.014),(w+.001,.016),(w-.001,.016)],n)
  round_column('Skin',x,y,h+.019,w+.002,.002,n=24)
  if sku!=15:
   tip='Skin' if sku in (11,12) else 'Paper'
   turned(tip,x,y,h+.036,[(w*.74,0),(w*.65,.006),(.003,.04),(.0026,.047)],16)
   round_column(cap,x,y,h+.075,.0037,.011,n=12)

# Coordinates in metres. The rolled flange overlaps the existing 422 x 624 mm cutout.
def copper_sink():
 k='Copper'
 cx,cy=.029,-.16
 g=batches[k]
 previous=None
 # Cross section from the underside of the flange, around the roll, down the
 # inside wall, and over the fillet into the floor. Keep the mug on its flat.
 for w,d,r,z in [
  (.209,.310,.021,.878),(.225,.326,.027,.879),(.228,.329,.030,.880),
  (.229,.330,.031,.882),(.228,.329,.030,.884),(.225,.326,.028,.885),
  (.213,.314,.026,.885),(.208,.309,.026,.884),(.205,.306,.026,.882),
  (.203,.304,.027,.878),(.202,.303,.028,.871),(.196,.297,.033,.719),
  (.194,.295,.034,.707),(.189,.290,.035,.697),(.182,.283,.037,.690),
  (.172,.273,.04,.685),(.158,.259,.041,.684),(.115,.215,.042,.684)]:
  row=[]
  for j,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
   for step in range(11):
    a=(j+step/10)*pi/2
    row.append(g.point((cx+sx*(w-r)+r*cos(a),cy+sy*(d-r)+r*sin(a),z)))
  if previous:g.connect(previous,row)
  previous=row
 # Carry each corner vertex in to a circular recessed waste at the centre.
 for rad,z in [(.068,.681),(.048,.680),(.044,.678),(.043,.673)]:
  row=[g.point((cx+rad*cos((i+.5)*tau/44),cy+rad*sin((i+.5)*tau/44),z)) for i in range(44)]
  g.connect(previous,row);previous=row
 g.face(*previous)
 turned('Seal',cx,cy,.673,[(.041,0),(.042,.001),(.042,.003)],48)
 turned(k,cx,cy,.673,[(.014,.002),(.015,.003),(.014,.005),(.01,.006)],40)
 for r,h,w in [(.046,.679,.002),(.040,.677,.0017),(.028,.677,.0012),(.013,.678,.0014)]:
  bead(k,cx,cy,h,r,w)
 for j in range(18):
  a=j*tau/18
  pipe(k,(cx+.013*cos(a),cy+.013*sin(a),.6765),(cx+.041*cos(a),cy+.041*sin(a),.6765),.00175,8)
 disc('Metal',cx,cy,.679,.005,.0016)
 b('Seal',cx,cy,.6806,.001,.007,.00038)
 mug(.059,-.311,.684,'Rust',.63)
 # The mixing spout has a turned socket, a continuous neck and a threaded aerator.
 x=-.251
 def socket(y):
  disc('Seal',x,y,.879,.034,.002)
  turned(k,x,y,.880,[(.032,0),(.034,.002),(.034,.005),(.032,.007),(.028,.008),
      (.025,.011),(.022,.016),(.02,.021),(.02,.026),(.022,.028),(.022,.031),(.019,.033)],48)
  bead(k,x,y,.887,.031,.00085)
  bead('Seal',x,y,.913,.018,.00085)
 socket(cy)
 turned(k,x,cy,.912,[(.018,0),(.019,.003),(.019,.031),(.018,.033),(.016,.034)],40)
 bead(k,x,cy,.94,.019,.0012)
 neck=[(x,cy,.944),(x,cy,1.067)]
 for j in range(1,41):
  a=pi*j/40
  neck.append((x+.117*(1-cos(a)),cy,1.067+.117*sin(a)))
 neck.append((x+.234,cy,1.031))
 sweep(k,neck,.0145,32)
 tip=x+.234
 turned(k,tip,cy,1.017,[(.013,.003),(.016,0),(.017,.002),(.017,.024),(.016,.027),(.014,.028)],40)
 bead('Seal',tip,cy,1.042,.0161,.0009)
 bead(k,tip,cy,1.022,.017,.0007)
 disc('Dark',tip,cy,1.018,.014,.003)
 # Positive Y is on the left from the aisle. The inlays face straight up.
 for side,letter in [(1,'H'),(-1,'C')]:
  y=cy+side*.159
  socket(y)
  turned(k,x,y,.912,[(.017,0),(.018,.002),(.018,.009),(.015,.013),(.011,.017),
   (.01,.029),(.012,.033),(.018,.035),(.021,.038),(.021,.054),(.020,.057),(.018,.058)],44)
  for j in range(4):
   a=j*pi/2+side*.14
   dx,dy=cos(a),sin(a)
   def pt(length):return (x+length*dx,y+length*dy,.958)
   pipe(k,pt(.017),pt(.043),.0068,20)
   oval(k,*pt(.043),.0098,.0098,.0098)
  bead(k,x,y,.969,.018,.00165,44)
  turned('TapIndex',x,y,.969,[(.016,0),(.016,.001),(.015,.002),(.014,.0025)],44)
  # Text centered from its actual outline bounds, with the baseline toward the aisle.
  start=mark()
  ink='Paper'
  label(letter,0,0,0,.027,ink)
  verts=batches[ink].v[start[ink]:]
  mid=(min(v[2] for v in verts)+max(v[2] for v in verts))*.5
  transform(start,lambda X,Y,Z:(x+mid-Z,y+Y,.97185+X))

def cabinet_pull(front,y,centre):
 # A 137 mm grip on two 111 mm-centred posts. Seat the mounting plates
 # a millimetre into the door face and leave 29.5 mm behind the grip.
 for z in (centre-.0555,centre+.0555):
  face('Metal',front-.001,y,z,.010,.004)
  face('Metal',front+.0025,y,z,.0065,.033)
 soft('Metal',front+.0365,y,centre-.0685,.014,.016,.137,.006)

def lower_doors():
 # Continuous recessed plinth, then a slim walnut reveal behind the door gaps.
 b('Seal',0,0,0,.484,3.46,.059)
 b('Timber',.316,0,.08,.012,3.52,.736)
 for i in range(6):
  y=(i-2.5)*.583
  # Match the upper fronts and group the pulls at each pair's meeting stile.
  soft('DoorPaint',.332,y,.096,.023,.574,.697,.007)
  pull_y=y+(.2465 if i%2==0 else -.2465)
  # The widest rail ends 210 mm from the door centre. Leave the grip clear.
  if i in (1,2):
   assert abs(pull_y-(-.876 if i==1 else -.292))-.009 > (.210 if i==1 else .167)+.02
  cabinet_pull(.3435,pull_y,.6565)

# Keep the original upper cabinets, cutout, tiles, utensils, towels and hob.
# Build the original generator only up to its last attached galley part, with the stock props omitted.
body=source[source.index('# Retain intact'):source.index('# Replacement hinge')]
body=body.replace("gal=gal[:gal.index('for j in range(5):\\n y=.27+j*.145')]",'gal=gal[:gal.index("for i in range(6):disc(")]')
assert 'gal=gal[:gal.index("for i in range(6)' in body
# Replace the lower door assembly and old bent pipe before building the galley.
old_galley=next(line for line in body.splitlines() if line.startswith('exec(gal.replace'))
body=body.replace(old_galley,"""gal=gal[:gal.index('for i in range(6):')]+gal[gal.index('for L,R in [(-1.79,'):]
gal=gal[:gal.index("line('Metal',[(-.24,-.19")]+gal[gal.index("soft('Dark',.02,.827"):]
old_pull="b('Metal',.047,1.29-.88*i+.039*j,1.67,.024,.015,.117)"
assert gal.count(old_pull)==1
# Retain the original centres of the upper paint wear and contact marks.
exec(gal.replace(old_pull,"cabinet_pull(.040,1.29-.88*i+.039*j,1.7285)"))
lower_doors()""")
previous_sink='exec(sc[sc.index("for s in [-1,1]:"):])'
assert body.count(previous_sink)==1
body=body.replace(previous_sink,"copper_sink()\nsink=(p/'Tools/details.py').read_text(encoding='utf-8-sig')")
# Keep the utensil hanger, omit the six raised strips on the worktop.
rails="+rail[rail.index('for i in range(6):'):]"
assert body.count(rails)==1
exec(body.replace(rails,''))
stack_start=mark()
for j in range(5):
 plate(.116+.0017*sin(j*3),-.754+.0015*cos(j*2),.879+j*.0091,'Enamel' if j!=2 else 'Pot','Petrol' if j!=2 else 'Paper')
stack_end=mark()
for x,y,sku,angle in [(-.222,-1.56,0,0),(-.148,-1.445,1,24),(-.236,-1.265,2,-15),
                       (-.214,-1.072,3,0),(-.136,-1.008,4,-30)]:
 condiment(x,y,.879,sku,angle)
mug(.178,-1.598,.879,'Enamel',-1.12)
mug(.012,-1.562,.879,'Petrol',2.45,.94)
# Restrict the plate enamel to a continuous part of the painted surface.
# The default metre projection crosses a metal panel joint at U ~0.17.
offset=sum(len(batches[k].v) for k in list(batches)[:list(batches).index('Enamel')])
plates=range(offset+stack_start['Enamel'],offset+stack_end['Enamel'])
finish('GalleyFit',plates)
mug(.012,-.073,0,'Enamel',-1.17,.98)
mug(-.019,.064,0,'Pot',.98,1.10)
finish('DryMugs')
# Shallow timber tray. The old hanging liner passed through the middle shelf.
soft('Timber',0,0,0,.31,.474,.014,.012)
for s in (-1,1):
 soft('Timber',0,s*.232,.014,.306,.01,.026,.004)
 soft('Timber',s*.15,0,.014,.01,.454,.018,.004)
for x,y,sku,angle in [(-.088,-.174,5,-15),(-.062,-.085,6,38),(-.09,.050,7,-22),(-.068,.151,2,8)]:
 condiment(x,y,.014,sku,angle)
for j in range(3):plate(.058,.107,.014+j*.0064,'Enamel' if j!=1 else 'Pot',s=.695)
mug(.062,-.096,.014,'Petrol',-1.44,1.15)
finish('PantryTray')

# A hand-pleated crescent pinched along the crown. Four varied dumplings and scallion cuts.
def gyoza(x,y,rot,s,seed):
 m=mark();g=batches['Paper'];last=None
 def section(t,angle):
  width=(1-t*t)**.57
  pinch=(1+cos(angle))*.5
  pleat=.0022*sin(26*t+seed+angle*.6)*(pinch**4)
  return (.029*t,.011*(t*t-.42)+.0144*sin(angle)*width*(1-.7*pinch**3)+pleat,.00855+width*.024*pinch+.0008*width*pinch*sin(17*t))
 for i in range(41):
  t=(i-20)/20.08
  row=[g.point(section(t,-tau*j/24)) for j in range(24)]
  if last:g.connect(last,row)
  else:g.face(*row[::-1])
  last=row
 g.face(*last)
 sweep('Thread',[section((j-20)/20.05,0) for j in range(41)],.00115,8)
 for i in range(7):
  t=(i-3)/4
  sweep('Thread',[section(t+j*.009,.08+j*.13) for j in range(6)],.00058,6)
 # Toasted patches follow the dough surface.
 for j in range(14):
  t=.76*sin(7.3*j+seed)
  a=(1 if j%2 else -1)*(1.55+.24*sin(seed+3*j))
  r=.025+.018*sin(5.6*j+seed)
  pts=[]
  for l in range(9):
   X,Y,Z=section(t+r*cos(l*tau/9),a+.06*sin(l*tau/9))
   pts.append(batches['Thread'].point((X,Y+math.copysign(.00024,a),Z+.0001)))
  batches['Thread'].face(*(pts if a>0 else pts[::-1]))
 transform(m,lambda X,Y,Z:(x+s*(X*cos(rot)-Y*sin(rot)),y+s*(X*sin(rot)+Y*cos(rot)),.0085+s*(Z-.0085)))
plate(0,0,0,'Pot','Paper')
for i,(x,y,a,s) in enumerate([(-.038,-.031,-.26,.96),(.027,-.036,.27,1.04),(-.034,.014,.08,1.07),(.037,.008,-.34,1.10)]):
 gyoza(x,y,a,s,i*.77)
for j,(x,y) in enumerate([(-.023,.039),(-.014,.046),(-.006,.038),(.016,.039),(.009,.041),(.007,.05),(-.009,.051),(-.028,.046),(.052,.032),(-.043,.039),(-.003,.06),(.021,.047),(-.018,.055)]):
 bead('Leaf' if j%3 else 'Tip',x,y,.00955,.0028+.0008*sin(j),.00094,14)
for j in range(9):
 x=.031*sin(j*3.6); y=.052+.009*cos(j*4.1)
 oval('Thread',x,y,.009,.00145,.00065,.00046)
# The handles touch the counter. Support the tapered ends at the near lip of the glaze.
rest_x=-.078
soft('Petrol',rest_x,.146,0,.023,.05,.011,.006)
support_x=rest_x+.023/2-.006*.38
for i in (-1,1):
 handle=.114+i*.006
 def stick(x):
  t=(handle-x)/(handle+.114)
  radius=.0043-.0025*t
  return (x,.146+i*(.009-.003*t),radius+.011*(handle-x)/(handle-support_x))
 tube('Timber',stick(-.114),stick(handle),.0018,.0043,16)
 for offset in (.022,.028):
  x=handle-offset
  radius=.0043-.0025*offset/(handle+.114)
  pipe('Rust',stick(x),stick(x+.003),radius+.00016,14)
# Stoneware dipping bowl, glossy soy surface.
turned('Enamel',-.157,0,0,[(.018,0),(.022,0),(.032,.015),(.036,.022),(.036,.024),(.034,.025),(.032,.023),(.025,.009),(.017,.005)],44)
bead('Petrol',-.157,0,.024,.035,.0009)
disc('Dark',-.157,0,.014,.0281,.001)
for i in range(5):oval('Thread',-.157+.014*cos(i*2.8),.012*sin(i*2.8),.015,.001,.002,.00045)
finish('Gyoza')

# A shortened fifth shelf with a new steel upright at each end of the cut.
rack(.52,1.96,[.12,.57,1.03,1.46,2.49])
for side in [-1,1]:
 x=.235*side
 b('Steel',x,-.318,1.46,.035,.034,.987)
 for z in [1.485,1.877,1.984,2.415]:bolt(x+.0176,-.318,z)
b('Timber',0,.34,1.917,.52,1.28,.043)
b('Steel',.26,.34,1.911,.024,1.28,.031)
b('Steel',0,-.303,1.896,.498,.026,.021)
pipe('Steel',(-.22,-.318,1.719),(-.025,-.318,1.891),.01)
finish('GardenRack')

# Recessed distribution board. The rear flange sits against the existing wall.
def screw(x,y,z,rad=.0045):
 face('Seal',x,y,z,rad*1.25,.0018)
 face('Metal',x+.0016,y,z,rad,.0025)
 b('Dark',x+.0042,y,z-.00065,.0005,rad*1.44,.0013)
def fitting(x,y,z,d):
 for material,offset,h,r,n in [('Seal',0,.003,.018,20),('Metal',.003,.009,.016,6),('Skin',.012,.006,.014,24),('Steel',.018,.005,.013,24)]:
  pipe(material,(x,y,z+d*offset),(x,y,z+d*(offset+h)),r,n)
def housing_panel(z,h,w):
 soft('Dark',.012,0,z+.005,.025,w+.011,h-.01,.008)
 soft('Steel',.049,0,z,.077,w,h,.011)
 soft('Seal',.088,0,z+.006,.006,w-.012,h-.012,.006)
 soft('Skin',.0925,0,z+.009,.006,w-.019,h-.018,.007)
 for s in [-1,1]:
  for v in [z+.024,z+h-.024]:screw(.0955,s*(w/2-.026),v)
housing_panel(0,.542,.468)
housing_panel(1.033,.111,.422)
for s in [-1,1]:
 for h in [.128,.374]:
  soft('Steel',.088,s*.227,h,.028,.018,.051,.004)
  disc('Metal',.101,s*.23,h+.004,.006,.042)
# Every conduit meets a gland on both cabinets. Saddles have solid spacers to the wall.
for j in range(5):
 y=(j-2)*.079
 fitting(.047,y,.542,1)
 fitting(.047,y,1.033,-1)
 pipe('Skin',(.047,y,.562),(.047,y,1.013),.0105,24)
 for z in [.687,.924]:
  b('Steel',.017,y,z,.036,.058,.022)
  b('Metal',.035,y,z+.002,.006,.055,.018)
  sweep('Metal',[(.035+.025*sin(i*pi/20),y+.016*cos(i*pi/20),z+.011) for i in range(21)],.0034)
  for s in [-1,1]:screw(.038,y+s*.022,z+.011,.003)
 soft('Seal',.104,y,.161,.02,.071,.162,.005)
 soft('Enamel',.116,y,.169,.011,.063,.146,.003)
 b('Dark',.123,y,.197,.006,.056,.073)
 start=mark()
 soft('Rust' if j==0 else 'Steel',.134,y,.212,.025,.048,.051,.005)
 b('Paper',.147,y,.246,.002,.023,.0026)
 angle=-.23 if j==3 else .23
 transform(start,lambda X,Y,Z:(.134+(X-.134)*cos(angle)-(Z-.237)*sin(angle),Y,.237+(Z-.237)*cos(angle)+(X-.134)*sin(angle)))
 b('Gold' if j in (0,2) else 'Petrol' if j==4 else 'Dark',.123,y,.277,.004,.022,.006)
 label(['FEED','HOB','AIR','AUX','LAMP'][j],.1223,y,.295,.0105,'Dark')
 label(['40A','20A','16A','06A','10A'][j],.1223,y,.179,.009,'Dark')
 for s in (-1,1):screw(.122,y+s*.022,.19,.0023)
 # Short individually terminated service loops below the lever row.
 for s in (-1,1):
  yy=y+s*.018
  face('Seal',.096,yy,.119,.011,.013)
  face('Metal',.109,yy,.119,.008,.008)
  face('Dark',.117,yy,.119,.006,.004)
 flex('Rust' if j in (0,3) else 'Dark',(.119,y-.018,.119),(.156,y-.018,.051-.004*j),(.156,y+.018,.051-.004*j),(.119,y+.018,.119),.004)
# Analog load meter, arc, major and minor ticks, mechanical zero screw.
soft('Dark',.101,.096,.36,.017,.188,.127,.009)
soft('Paper',.111,.096,.38,.004,.17,.093,.006)
for i in range(31):
 a=(i-15)*.053
 r=.092 if i%5 else .085
 pipe('Dark' if i>5 else 'Rust',(.114,.096+r*sin(a),.36+r*cos(a)),(.114,.096+.098*sin(a),.36+.098*cos(a)),.00083 if i%5 else .0013,6)
for i in range(4):
 a=(i-1.5)*.53
 label(str(30-i*10),.114,.096+.074*sin(a),.355+.074*cos(a),.011,'Dark')
label('A',.114,.096,.397,.016,'Dark')
pipe('Rust',(.116,.096,.377),(.116,.059,.45),.0016)
face('Seal',.112,.096,.38,.009,.007)
screw(.111,.096,.37,.004)
soft('Steel',.099,-.099,.427,.009,.18,.06,.006)
label('BAY 17',.104,-.099,.455,.026)
label('RELAY   /   DB-04',.104,-.099,.437,.012,'Thread')
for j in range(5):
 z=.358+j*.013
 b('Seal',.096,-.099,z,.004,.14,.007)
 b('Steel',.099,-.099,z+.004,.008,.144,.003)
b('Dark',.096,0,1.064,.006,.215,.048)
label('17   /   SERVICE   BUS',.1,0,1.079,.019)
for i in (-1,1):screw(.099,.099*i,1.088,.003)
for i in range(9):b('Steel',.097,-.16+i*.04,.035,.003,.028,.005)
finish('ServicePanel')
# Two staggered ranks in the old shelf footprint. Short stock faces the room.
for variant,order in enumerate([
 (10,14,13,15,8,9,11,12),(15,13,9,14,11,12,8,10),
 (14,10,15,13,11,12,9,8),(13,15,10,9,8,12,11,14)]):
 centers=[]
 for j,sku in enumerate(order):
  x=(.039 if j<4 else -.039)+.004*sin(j*2.14+variant*1.7)
  y=(j%4-1.5)*.072+(.006 if j<4 else -.006)+.002*cos(j+variant)
  assert all((x-u)**2+(y-v)**2>.067**2 for u,v in centers)
  centers.append((x,y))
  a=[-23,15,44,-7,0,21,-58,12][(j+variant*3)%8]
  start=mark()
  consumable(0,0,sku,a)
  transform(start,lambda X,Y,Z:(2*(x+X),2*(y+Y),2*Z))
 finish('Supplies'+str(variant))
(out/'manifest.json').write_text(json.dumps(stats,indent=1))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Galley.blend'),compress=True)
print('GALLEY BUILT',[(k,v['tris']) for k,v in stats.items()])
