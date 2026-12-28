"""Blender 5.3. Separate generated collection for the railing, street canyon and station displays."""
from pathlib import Path
exec(Path(__file__).with_name('relay.py').read_text(encoding='utf-8-sig').split('def housing(')[0])
rng=random.Random(7117)
# Keep a separate mesh and mount for the middle section of the guard. All coordinates in metres.
b('Steel',1.057,-.40,-.18,2.32,4.95,.149)
for j in range(26):
 y=-2.76+j*.189
 soft('Wet',1.06,y,-.028,2.309,.183,.028,.005)
 for x in (.272,1.789):
  disc('Seal',x,y,-.001,.015,.002)
  disc('Skin',x,y,.0007,.010,.0024)
  b('Steel',x,y,.0029,.012,.0024,.0009)
for i in range(5):
 y=-2.797+1.2*i
 soft('Steel',2.102,y,.007,.192,.179,.014,.009)
 soft('Rust',2.102,y,.02,.133,.128,.114,.012)
 soft('Skin',2.102,y,.13,.087,.075,.94,.009)
 for dx in [-.074,.074]:
  for dy in [-.068,.068]:
   disc('Dark',2.102+dx,y+dy,.021,.014,.003)
   pipe('Metal',(2.102+dx,y+dy,.024),(2.102+dx,y+dy,.035),.01,6)
 for z in [.15,.36,.57,.78]:
  pipe('Steel',(2.102,y-.058,z),(2.102,y+.058,z),.024,18)
  for d in [-1,1]:pipe('Steel',(2.054,y+.023*d,z),(2.066,y+.023*d,z),.008,6)
 soft('Steel',2.102,y,1.02,.115,.112,.061,.012)
 for k in [-1,1]:
  pipe('Metal',(2.04,y+.031*k,1.044),(2.052,y+.031*k,1.044),.009,6)
 pipe('Steel',(2.102,y-.063,1.09),(2.102,y+.063,1.09),.044,32)
 for d in [-1,1]:
  yy=y+.054*d
  pipe('Metal',(2.102,yy-.002,1.09),(2.102,yy+.002,1.09),.0447,32)
for z in [.15,.36,.57,.78,1.09]:
 pipe('Steel',(2.102,-2.885,z),(2.102,2.085,z),.039 if z>1 else .014,48 if z>1 else 16)
# Enamel number plates face the person at the rail.
for y in [-1.597,.803]:
 soft('Enamel',2.048,y,.838,.015,.146,.12,.009)
 m=mark();label('B  /  17',0,0,0,.032,'Paper')
 transform(m,lambda u,v,t:(2.039-u,y-v,.89+t))
 for d in (-1,1):face('Metal',2.036,y+d*.056,.942,.006,.009)

finish('BayGuard')
# Working junction below the viewer. Recessed road, kerbs, rails, grates and a wet loading apron.
b('Concrete',8.2,0,-18.015,17.24,55,.039)
for x in (5.27,10.31,14.88):
 for i in range(-8,9):
  y=2.81*i
  b('Thread',x,y,-17.976,.079,1.67,.006)
for x in [3.44,15.93]:
 b('Skin',x,0,-17.977,1.43,37,.165)
 for i in range(-15,16):
  y=i*1.164
  b('Concrete',x,y,-17.81,1.411,1.149,.026)
  if i%3==0:
   for n in range(7):b('Seal',x,y+n*.046,-17.783,.49,.022,.006)
for i in range(10):
 b('Thread',4.61+i*1.045,4.48,-17.973,.473,2.068,.008)
for side in (-1,1):
 y=side*6.61
 for j in range(5):
  x=4.74+j*2.36
  b('Steel',x,y,-17.975,.162,.162,2.74)
  b('Skin',x,y,-15.24,.71,.313,.137)
  b('Warm' if side<0 else 'Lit',x,y,-15.111,.48,.164,.016)
# Lower levels on the same side as the apartment.
b('Concrete',.092,0,-18,2.608,16.2,17.789)
for level in range(5):
 z=-17.815+3.493*level
 b('Skin',1.88,0,z,2.76,15.6,.205)
 for i in range(-2,3):
  y=i*3.01
  b('Panel',1.36,y,z+.226,.257,2.833,2.863)
  b('Steel',1.529,y+1.462,z,.31,.213,3.509)
  b('Steel',2.912,y,z+.181,.067,.067,1.071)
  if (i+level)%3==0:
   soft('Enamel',2.048,y,z+.211,1.08,1.381,.721,.052)
   disc('Seal',2.048,y,z+.933,.443,.021)
   for j in range(12):b('Skin',2.048,y+(j-5.5)*.064,z+.955,.731,.021,.014)
  else:
   b('Gold' if (i+level)%2 else 'Lit',1.68,y,z+2.851,.073,1.279,.05)
   for j in range(3):
    b(rng.choice(['Rust','Petrol','Skin','Dark']),2.05,y-.64+.561*j,z+.209,.612,.51,rng.uniform(.41,1.182))
 for z1 in [.58,1.23]:pipe('Steel',(2.913,-7.56,z+z1),(2.913,7.56,z+z1),.037)
 for y in [-6,-3,0,3,6]:pipe('Steel',(1.319,y,z-1.15),(3.131,y,z-.018),.085,8)
# Narrow delivery carts seen from above with skylights, cooling fins and lamps.
for i,(x,y) in enumerate([(6.33,-2.61),(12.32,8.7),(8.98,-11.33)]):
 z=-17.977
 soft('Seal',x,y,z,1.738,3.584,.37,.22)
 soft(['Rust','Petrol','Skin'][i],x,y,z+.322,1.811,3.99,1.24,.153)
 soft('Dark',x,y+1.164,z+1.425,1.698,1.102,.301,.118)
 soft('Skin',x,y-.57,z+1.548,1.671,2.301,.293,.059)
 for j in range(6):b('Steel',x-.56+j*.224,y-.56,z+1.842,.045,1.96,.033)
 for s in [-1,1]:
  b('Rose',x+.653*s,y-1.999,z+.605,.286,.031,.136)
  b('Ice',x+.642*s,y+1.997,z+.614,.343,.039,.164)
  for k in [-1,1]:face('Seal',x+.837*s-.112,y+k*1.252,z+.362,.349,.218)
finish('LowerWard')

# Quay district retaining walls, lower shopping arcade, external lift stacks, stair landings.
for s in (-1,1):
 y=s*17.6
 b('Panel',9.6,y,-18,18.6,3.02,20.68)
 for level in range(5):
  z=-17.9+level*3.36
  b('Steel',9.6,y-s*1.59,z,18.9,1.54,.26)
  for x in [2.7,5.8,9.36,13.1,16.32]:
   b('Concrete',x,y-s*1.784,z,.196,.214,3.38)
   if rng.random()>.31:b('Lit' if x<9 else 'Warm',x+.82,y-s*1.862,z+2.736,1.19,.06,.068)
 for y0 in [s*10.17,s*14.32]:
  b('Panel',19.77,y0,-17.991,3.59,5.38,14.96)
  for j in range(5):b('Skin',17.952,y0,-17.865+j*3.07,.776,5.51,.216)
# Back the floating counters with a service street and segmented floor.
for level,z in enumerate([-17.98,-14.01,-10.55]):
 b('Steel',18.93,.21,z-.109,4.091,16.64,.236)
 for i in range(10):
  y=-7.146+i*1.621
  b('Skin',16.891,y,z-.116,.144,1.585,.204)
  if i%3==level:b('Lit' if i%2 else 'Gold',16.805,y,z-.061,.033,.892,.064)
  b('Steel',16.93,y,z+.1,.062,.062,1.041)
 for t in [.42,1.12]:pipe('Steel',(16.945,-7.88,z+t),(16.945,8.31,z+t),.031)
 for y in [-7.6,-3.8,0,3.8,7.6]:
  b('Steel',19.141,y,z-.15,.34,.34,3.53)
  pipe('Skin',(19.081,y,z-1.62),(16.988,y,z-.082),.109,8)
for y in [-7.45,7.26]:
 for x in [17.585,19.72]:
  b('Concrete',x,y,-18,.46,.46,16.44)
 for j in range(16):b('Skin',18.65,y,-17.71+.964*j,2.22,.16,.121)
 for i in range(4):
  z=-16.91+3.807*i
  pipe('Steel',(17.565,y,z),(19.711,y,z+2.651),.084)
  pipe('Steel',(19.711,y,z),(17.565,y,z+2.651),.084)
# Signal cables and conduits disappearing under the rails.
for x,z in [(6.17,-6.9),(8.148,-12.12),(9.318,-3.46)]:
 for i in range(3):cord('Seal',(x,-16.33,z+.16*i),(x,16.33,z+.16*i),1.2+.09*i,.035)
for i in range(21):
 y=-14.23+1.42*i
 b('Skin',10.068,y,-1.389,.268,1.36,.16)
 b('Dark',9.876,y,-1.27,.142,.12,.756)
 for z in [-1.224,-.592]:face('Metal',9.794,y,z,.037,.022)
 if i%4==1:b('Gold',9.79,y,-.86,.054,.089,.176)
 for z in [-1.133,-1.041]:pipe('Steel',(9.817,y-.716,z),(9.817,y+.716,z),.031)
finish('Arcade')
# Rain shelters below the landing, patched outer return walls, taped utility conduits.
for s in [-1,1]:
 y=4.096*s
 b('Concrete',-.17,y+s*.936,-18,.516,2.109,32.33)
 for j in range(5):
  z=.09+3.624*j
  b('Skin',.236,y+s*.9,z,.38,2.024,.201)
  b('Panel',.111,y+s*.896,z+.38,.068,1.62,2.714)
 for j in range(3):
  yy=s*(4.36+j*.156)
  disc('Rust' if j==1 else 'Skin',.287,yy,-4.6,.063,18.81)
  for z in [-.68,1.124,2.815,4.891,7.1,9.187,11.2]:
   disc('Metal',.287,yy,z,.071,.061)
# Drain rail and downturned lips. Fittings stay out of the eye and first reach.
for j in range(12):
 y=-3.867+.675*j
 b('Skin',1.664,y,3.166,.133,.058,.187)
 b('Dark',1.74,y,3.18,.022,.087,.121)
 face('Metal',1.752,y,3.24,.012,.012)
for z in [3.176,3.213]:pipe('Steel',(1.649,-4.119,z),(1.649,3.92,z),.016)
for y in [-2.17,2.44]:
 soft('Steel',1.651,y,3.068,.183,.586,.143,.018)
 b('Warm' if y<0 else 'Lit',1.646,y,3.059,.15,.538,.016)
 for j in range(6):b('Skin',1.646,y-.224+.09*j,3.048,.176,.009,.018)
for y in [-2.891,2.054]:
 for z in [.15,.36,.57,.78,1.09]:pipe('Steel',(2.102,y,z),(2.102,y+.071,z),.046 if z>1 else .02)
# Protect the drooping loom where its weight is taken by the soffit.
for y in [-1.89,1.467]:
 for j in range(3):
  cord('Steel' if j==1 else 'Seal',(.22,y,3.32),(1.621,y+.165,3.304),.272+j*.059,.013)
finish('Apron')

# Boxed viaduct abutments and suspended utility decks close the side sightlines.
for s in [-1,1]:
 y=s*10.71
 b('Concrete',11.81,y,-18,3.08,1.323,16.44)
 b('Skin',11.85,y,-1.71,4.424,1.46,.408)
 for z in [-15.54,-12.11,-8.697,-5.33,-2.126]:
  b('Steel',11.749,y,z,4.044,1.698,.261)
  b('Rust',9.711,y,z+.002,.124,1.686,.246)
  for j in range(4):b('Thread',9.645,y-.619+.412*j,z+.069,.019,.176,.088)
 for x in [10.52,11.17,12.91]:
  disc('Steel' if x>11 else 'Rust',x,y-s*.91,-17.91,.123,16.294)
  for j in range(6):disc('Skin',x,y-s*.91,-17.02+j*2.81,.157,.142)
 for j in range(5):
  z=-17.69+j*3.211
  b('Steel',11.27,y-s*.697,z,.744,.148,2.816)
  for n in range(11):
   b('Skin',11.27,y-s*.788,z+.16+n*.236,.658,.081,.081)
  b('Lit' if j%2 else 'Warm',12.35,y-s*.764,z+2.18,.68,.17,.095)
 for j in [-1,1]:
  x=11.827+j*1.22
  pipe('Steel',(x,y-s*.818,-4.191),(x+j*1.36,y-s*.818,-1.589),.142)
 # Adjacent structure carried down to the road, with a lit maintenance walk.
 for j in range(4):
  z=-16.68+j*3.66
  b('Panel',18.61,s*13.612,z,6.089,6.43,3.648)
  b('Steel',15.44,s*13.572,z-.12,.563,6.524,.294)
  for k in [-1,1]:
   yy=s*13.66+k*2.481
   b('Skin',15.302,yy,z,.168,.165,3.682)
   b('Steel',15.181,yy,z+.746,.491,1.146,1.136)
   for i in range(7):b('Skin',14.92,yy,z+.84+i*.146,.042,1.044,.058)
  b('Dim' if j%2 else 'Lit',15.23,s*13.75,z+.337,.041,1.39,.067)
for y in [3.77,-3.777]:
 b('Skin',1.117,y,-.169,2.19,.192,.152)
 for j in range(5):
  x=.231+j*.44
  b('Steel',x,y,.001,.058,.058,1.061)
 for z in [.15,.36,.57,.78,1.09]:pipe('Steel',(.15,y,z),(2.104,y,z),.027 if z>1 else .013)
# Service placard, clips and insulated risers at the end of the right landing.
b('Petrol',.969,3.737,.279,.779,.044,.666)
for z in [.301,.917]:b('Metal',.969,3.709,z,.766,.011,.012)
for j in range(3):
 m=mark();label(['SERVICE','17  /  B','KEEP CLEAR'][j],0,0,0,[.109,.145,.081][j])
 transform(m,lambda u,v,t:(.969+v,3.71-u,.774-.184*j+t))
for x in [.231,1.991]:
 pipe('Steel',(x,3.77,-.028),(x,3.77,3.31),.056)
 for z in [.085,1.009,2.986]:disc('Metal',x,3.77,z,.061,.083)
finish('QuayReturns')
# Keep the shared planar projection on hardware but use explicit print coordinates on paper.
finish_src=libsrc[libsrc.index('def finish('):libsrc.index('def init(')]
finish_src=finish_src.replace('slots=[];vv=[]','print_uv=[];slots=[];vv=[]').replace('vv.extend(b.v);','print_uv.extend(zip(b.authored_uv,b.uv));vv.extend(b.v);')
finish_src=finish_src.replace('   x,y,z=vv[m.loops[li].vertex_index]',"""   idx=m.loops[li].vertex_index
   if print_uv[idx][0]:
    uv.data[li].uv=print_uv[idx][1]
    continue
   x,y,z=vv[idx]""")
exec(finish_src)
def printsheet(x,y,z,w,h,angle,uv,fold=0):
 group=batches['Paper'];rows=[]
 for i in range(8):
  t=i/7;row=[]
  for j in range(7):
   s=j/6
   u=(.5-s)*w;v=(.5-t)*h
   d=fold*(.17*t*t+.93*t**5*s**3+.31*t*s**4)
   row.append(group.point((x+d,y+u*cos(angle)-v*sin(angle),z+v*cos(angle)+u*sin(angle)),(uv[0]+s*uv[2],uv[1]+t*uv[3])))
  rows.append(row)
  if i:
   for j in range(6):group.face(rows[i-1][j],rows[i-1][j+1],row[j+1],row[j],smooth=True)
# +X face is seen from the room. The left side of the printed sheet is world +Y.
soft('Dark',0,0,0,.041,1.546,.952,.014)
for s in [-1,1]:
 soft('Steel',.024,s*.761,.001,.029,.028,.947,.006)
 soft('Steel',.025,0,.008 if s<0 else .926,.03,1.518,.023,.005)
 for t in [-1,1]:
  face('Metal',.039,s*.752,.475+t*.448,.008,.006)
  b('Seal',.0455,s*.752,.474+t*.448,.001,.009,.0015)
b('Seal',.022,0,.027,.006,1.496,.902)
printsheet(.0267,0,.477,1.487,.888,0,(.002,.002,.835,.996))
b('Skin',.046,0,.949,.097,1.569,.027)
b('Warm',.081,0,.945,.019,1.437,.005)
finish('NightNetwork')
# Worn board and steel edge strip. Pinned slips are independently curved.
soft('Dark',0,0,0,.052,1.082,1.237,.011)
b('Timber',.027,0,.014,.006,1.054,1.209)
for s in [-1,1]:
 b('Skin',.031,s*.532,.004,.028,.019,1.229)
 for z in [.016,1.204]:face('Metal',.045,s*.532,z,.006,.003)
for z in [.004,1.214]:b('Steel',.033,0,z,.026,1.073,.021)
for i in range(20):
 row,col=divmod(i,5)
 y=.411-col*.204+rng.uniform(-.012,.012);z=1.089-row*.28+rng.uniform(-.023,.018)
 if row>=2 and col in (1,2,3):continue
 if row==1 and col in (1,2,3):z+=.049
 a=rng.uniform(-.151,.15);w=rng.uniform(.147,.184);h=w*1.24
 printsheet(.032,y,z,w,h,a,((i%4)/4+.004,(i//4)/5+.004,.242,.192),rng.uniform(.004,.019))
 px=y-.398*h*sin(a);pz=z+.398*h*cos(a)
 face('Steel',.03,px,pz,.003,.01)
 face(['Rust','Petrol','Metal'][i%3],.038,px,pz,.008,.008)
# Keep the cable between the two columns of notes. A canvas tie binds the
# coils opposite the free end, which terminates in a brass service plug.
for i in range(5):hoop('Rust' if i==0 else 'Seal',.113+.014*i,0,.485,.175+i*.009,.013)
tube('Metal',(.036,0,.679),(.196,0,.679),.019)
face('Steel',.196,0,.679,.024,.007)
soft('Rust',.141,.194,.464,.088,.071,.045,.007)
b('Metal',.186,.194,.473,.004,.03,.026)
b('Rust',.189,.194,.477,.004,.02,.018)
path_tube('Seal',[(.158,-.201,.505),(.164,-.219,.284),(.159,-.216,.128),(.155,-.245,.041)],.011)
tube('Rust',(.155,-.245,.041),(.155,-.262,-.010),.016)
tube('Metal',(.155,-.262,-.010),(.155,-.271,-.037),.009)
finish('DispatchSlips')
for name in ['NightNetwork','DispatchSlips']:
 mesh=bpy.data.objects['SM_'+name].data
 print(name,min(f.normal.x for f in mesh.polygons if f.material_index==stats[name]['slots'].index('Paper')))
 assert all(f.normal.x>.55 for f in mesh.polygons if f.material_index==stats[name]['slots'].index('Paper'))
manifest['assets'].update(stats)
(out/'kit.json').write_text(json.dumps(manifest,indent=1))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/Lineworks.blend'),compress=True)
print('LINEWORKS',[(k,v['tris']) for k,v in stats.items()])
