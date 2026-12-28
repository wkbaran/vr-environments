from pathlib import Path
exec(Path(__file__).with_name('district_pass.py').read_text(encoding='utf-8-sig').split('# Mount the breaker')[0])
rng=random.Random(691)
def tin(k,x,y,z,r,h):round_column(k,x,y,z,r,h,n=16)
def rim(k,x,y,z,r,d):
 sweep(k,[(x+r*cos(i*tau/20),y+r*sin(i*tau/20),z) for i in range(21)],d,6)
def export(collection):
 manifest['assets'].update(stats)
 (out/'kit.json').write_text(json.dumps(manifest,indent=1))
 bpy.data.scenes.remove(bpy.data.scenes['Scene'])
 bpy.ops.wm.save_as_mainfile(filepath=str(p/('Art/'+collection+'.blend')),compress=True)
 print(collection,[(k,v['tris']) for k,v in stats.items()])

# Refit a small counter in each of three states of service. Local +X faces the customer.
def stool(x,y,z,angle,seat):
 start=mark()
 for n in range(4):
  a=n*pi/2+.785
  X,Y=cos(a),sin(a)
  pipe('Steel',(.205*X,.205*Y,.009),(.126*X,.126*Y,.62),.014,8)
  tin('Seal',.205*X,.205*Y,0,.023,.034)
  tin('Dark',.205*X,.205*Y,.0005,.046,.004)
  for h,r in [(.17,.184),(.52,.139)]:
   pipe('Skin',(X*r,Y*r,h),(-Y*r,X*r,h),.012,8)
 tin('Dark',0,0,.602,.15,.035)
 tin('Metal',0,0,.636,.176,.014)
 tube(seat,(0,0,.65),(0,0,.697),.181,.165,24)
 transform(start,lambda u,v,h:(x+cos(angle)*u-sin(angle)*v,y+sin(angle)*u+cos(angle)*v,h+z))
def bowl(x,y,z,k):
 tube(k,(x,y,z),(x,y,z+.081),.052,.113,16)
 tin('Steel',x,y,z+.08,.102,.004)
 rim(k,x,y,z+.085,.11,.007)
def lampion(x,y,z,k):
 pipe('Seal',(x,y,z),(x,y,2.594),.012)
 for i in range(5):
  tube(k,(x,y,z+i*.076),(x,y,z+(i+1)*.076),.091+.064*sin(pi*i/5),.091+.064*sin(pi*(i+1)/5),16)
 for i in [0,1,4,5]:tin('Dark' if i in [0,5] else 'Rust',x,y,z+i*.076-.01,.102 if i in [0,5] else .138,.024)
for style in range(3):
 b('Concrete',0,0,-.31,3.54,5.56,.31)
 if style!=2:
  for j in range(9):b('Steel' if j%4 else 'Skin',1.37,-2.215+.46*j,.001,.792,.446,.006)
 b('Steel',-.86,0,0,.22,5.56,3.21)
 for s in [-1,1]:
  b('Steel',.24,2.67*s,0,2.55,.16,3.21)
  b('Rust',1.542,2.67*s,0,.134,.193,2.66)
  for t in [.12,1.79,2.45]:b('Skin',1.605,2.67*s,t,.076,.217,.083)
 b('Steel',.66,0,2.53,2.41,5.5,.11)
 b('Seal',1.73,0,2.61,.21,5.46,.361)
 for s in [-1,1]:b('Metal',1.82,0,2.605 if s<0 else 2.969,.078,5.46,.026)
 label(['N I G H T    /    N O O D L E S','E A S T   /   K I T C H E N','S T A L L    0 6'][style],1.859,0,2.687,.237,['Warm','Gold','Skin'][style])
 if style==2:
  for i in range(23):
   b('Skin' if i not in [3,11,12] else 'Steel',1.433,0,.02+.108*i,.089,5.19,.1)
  b('Steel',1.5,0,.014,.149,5.17,.088)
  b('Paper',1.5,-.615,.99,.048,.83,.533)
  label('CLOSED',1.528,-.615,1.201,.142,'Dark')
  finish('ShutterBay');continue
 # Counter and foot rail. Leave the end accessible to the cook.
 b('Dark',.581,-.324,.024,.66,4.209,.909)
 for j in range(13):
  y=-2.264+.323*j
  b(['Petrol','Steel','Steel','Skin','Rust'][j%5],.939,y,.112,.065,.311,.734)
  for z in [.16,.786]:face('Metal',.972,y,z,.012,.009)
 for y in [-2.21,-.421,1.599]:pipe('Steel',(.961,y,.226),(1.172,y,.226),.024)
 pipe('Metal',(1.172,-2.26,.226),(1.172,1.7,.226),.023)
 b('Timber',.665,-.329,.92,.922,4.352,.083)
 b('Metal',1.136,-.329,.948,.028,4.329,.039)
 b('Skin',.962,-.327,.838,.109,4.255,.059)
 for j,y in enumerate([-2.02,-1.34,-.542,.195,1.215] if not style else [-1.614,-.61,.28,1.366]):
  stool([1.42,1.39,1.545,1.38,1.463][j],y,0,[.12,.5,-.36,.075,-.2][j],['Rust','Rust','Petrol','Rust','Steel'][j])
 for y in [-2.15,-.572,.591]:
  b('Dark',.74,y,1.003,.232,.324,.022)
  for i,k in enumerate(('Rust','Paper','Petrol')):
   yy=y-.106+i*.1
   tin(k,.727,yy,1.025,.039,.149 if i==2 else .102)
   if i!=2:tin('Seal',.727,yy,1.127,.028,.033)
   else:
    for j in range(4):pipe('Metal',(.727,yy,1.14),(.73+j*.009,yy+.026*j-.041,1.316+j*.008),.006,6)
 for x,y,n in [(.54,-1.29,1),(.829,1.421,3),(.85,-.265,1),(-.403,-1.87,5)]:
  for i in range(n):bowl(x,y,1.004+i*.046,'Enamel')
 for z in [1.36,1.878]:
  b('Steel',-.502,0,z,.452,4.89,.054)
  for j in range(14):
   y=-2.216+.322*j
   if rng.random()<.27:continue
   h=rng.uniform(.14,.354)
   tin(rng.choice(['Rust','Petrol','Enamel','Skin']),-.415,y,z+.054,.082,h)
   tin('Seal',-.415,y,z+.054+h,.06,.041)
   tin('Rust' if j%2 else 'Skin',-.415,y,z+.083,.084,h*.39)
 b('Skin',-.436,0,.019,.565,4.87,.985)
 for y,r,h in [(-1.06,.232,.3),(.017,.219,.21),(1.38,.279,.364)]:
  tin('Steel',-.276,y,1.004,r,h)
  tin('Skin',-.276,y,1.004+h,r+.014,.035)
  tin('Dark',-.276,y,1.037+h,.054,.032)
  pipe('Skin',(-.276,y-r-.064,.975+h),(-.276,y+r+.064,.975+h),.019)
 b('Steel',-.019,1.278,1.9,1.001,1.765,.28)
 for j in range(11):b('Seal',.49,.514+j*.15,1.94,.026,.074,.204)
 for y in [-1.38,.51]:
  b('Skin',.351,y,2.317,.23,1.599,.084)
  b('Warm',.351,y,2.286,.099,1.512,.038)
 # Faded split curtains. Each strip has a bowed hem and a folded surface.
 for i in range(8):
  y=-2.226+i*.48;k='Brick' if not style else 'Petrol'
  depth=.422+rng.uniform(-.07,.047)
  batch=batches[k];rows=[]
  for j in range(4):
   row=[]
   for q in range(10):
    row.append(batch.point((1.79+.035*sin(1.65*q+i)+.009*j*j,y+(q-4.5)*.05,2.563-depth*j/3+.018*cos(q*.81+i))))
   rows.append(row)
   if j:
    for q in range(9):batch.face(rows[j-1][q],row[q],row[q+1],rows[j-1][q+1],smooth=True)
  if i%3!=1:b('Thread',1.884,y,2.278,.077,.052,.151)
 for y in (-2.437,1.587):lampion(1.466,y,1.667 if y>0 else 1.753,'Gold' if not style else 'Warm')
 b('Steel',1.501,2.195,1.067,.113,.632,1.044)
 for z in [1.188,1.892]:b('Steel',1.476,2.56,z,.062,.326,.066)
 b('Dark',1.569,2.195,1.105,.05,.541,.963)
 for i,t in enumerate(['S O U P','MISO  6','SOBA  5','EGG   1','TEA   2']):label(t,1.6,2.195,1.866-i*.149,.087,'Paper')
 # Hood vents reach the existing steam plume above the roof.
 for y in [-.884,.208]:
  tin('Steel',1.472,y,2.631,.267,.403)
  tin('Skin',1.472,y,3.01,.293,.12)
  tin('Dark',1.472,y,3.13,.233,.014)
 finish(['NightSupper','QuaySupper'][style])
src=Path(__file__).with_name('lineworks.py').read_text(encoding='utf-8-sig')
walk=src[src.index('# Quay district retaining'):src.index('for i in range(21):',src.index('# Signal cables'))]
exec(walk.replace('for y in [-7.6,-3.8,0,3.8,7.6]:','for y in ([-7.6,-4.82,-1.91,5.08,7.6] if level==2 else [-7.6,-3.8,0,3.8,7.6]):'))
b('Steel',19.141,1.59,-7.26,.38,7.37,.315)
for y in (-1.91,5.08):
 for h in [-10.37,-7.51]:b('Rust',19.141,y,h,.474,.474,.126)
for i in range(6):
 b('Skin',17.342,-6.4+i*2.74,-10.423,.732,.095,.016)
# Short grated step bridging the difference between deck and kiosk slab.
for j in range(12):
 b('Steel',18.375,-1.49+.56*j,-10.421,.606,.547,.184)
finish('MarketDeck')
src=(p/'Tools/relay.py').read_text(encoding='utf-8-sig')
for idx,load in enumerate([[-2.13,-1.346,-.718,.51,1.47],[-.795,.18,1.46],[]]):
 exec(src[src.index('# Exterior residential add-ons'):src.index('for i in range(5):bent')])
 for side in [-1,1]:
  y=side*2.917
  pipe('Steel',(.63,y,0),(.63,y,2.39),.033)
  pipe('Steel',(.63,y,2.28),(-.809,y,2.58),.032)
  sweep('Skin',[(.187,y,.36),(.576,y,.36),(.682,y,.313),(.751,y,.191),(.751,y,-.214),(.717,y,-.314),(.585,y,-.374),(-.936,y,-.374)],.072,10)
  for z in [-.23,.124]:tin('Rust',.751,y,z,.085,.064)
  b('Rust',.418,y,.008,.24,.112,.17)
  for yy in (-.331,.331):
   b('Steel',.415,2.504*side+yy,.16,.254,.049,.056)
   pipe('Skin',(.452,2.504*side+yy,.16),(.281,2.504*side+yy,.032),.026)
 for j,y in enumerate(load):
  h=[.911,.71,1.19,.88,1.27][(j+idx)%5];w=[.49,.55,.38,.677,.505][j]
  for t in [-1,1]:b('Rust',.63,y+t*w*.354,2.218,.061,.035,.099)
  group=batches['Muslin'];rows=[]
  for a in range(11):
   v=a/10;row=[]
   for c in range(11):
    u=(c-5)/10
    breadth=w*(1.+(.38 if j%3==0 and 0<a<4 else 0)+v*.061)
    row.append(group.point((.644+.026*sin(u*24+v*2+j)+.023*sin(15*u+j+v),y+u*breadth,2.277-h*v+.023*cos(10*u+j)*v)))
   if a:
    for c in range(10):group.face(rows[-1][c],row[c],row[c+1],rows[-1][c+1],smooth=True)
   rows.append(row)
 finish('WashLine'+str(idx))
export('Counter')
