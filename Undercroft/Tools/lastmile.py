"""Close finish kit. Execute through relay.py in isolated Blender only."""
# Cut the sink through both the worktop and the hollow cabinet.
src=(p/'Tools/relay.py').read_text(encoding='utf-8-sig')
gal=src[src.index("# A galley"):src.index("finish('Galley')")]
gal=gal.replace("b('Steel',0,0,.059,.625,3.52,.76)","b('Steel',0,0,.059,.625,3.52,.586)")
gal=gal.replace("b('Timber',0,0,.816,.706,3.58,.063)","""for L,R in [(-1.79,-.472),(.152,1.79)]:b('Timber',0,(L+R)*.5,.816,.706,R-L,.063)
for L,R in [(-.353,-.182),(.24,.353)]:b('Timber',(L+R)*.5,-.16,.816,R-L,.624,.063)""")
gal=gal[:gal.index("soft('Skin',.029,-.16")]+gal[gal.index("line('Metal',[(-.24,-.19"):]
gal=gal.replace("oval('Skin',-.248,y,1.153,.016,.042,.071)","if j in [1,3]:oval('Skin',-.248,y,1.153,.016,.042,.071)")
exec(gal)
for s in [-1,1]:
 for r,z in [(.018,.876),(.012,.679)]:
  soft('Metal',.029+.213*s,-.16,z,r,.643,.013,.004)
  soft('Metal',.029,-.16+.306*s,z,.423,r,.013,.004)
 b('Skin',.029+.207*s,-.16,.679,.012,.615,.207)
 b('Skin',.029,-.16+.303*s,.679,.417,.014,.207)
b('Skin',.029,-.16,.671,.415,.612,.012)
disc('Seal',.029,-.16,.684,.042,.006)
for i in range(6):b('Metal',.029,-.185+i*.01,.692,.053,.003,.002)
cup(.059,-.311,.684,'Rust')
sink=(p/'Tools/details.py').read_text(encoding='utf-8-sig')
exec(sink[sink.index("pipe('Steel',(-.242,.201"):sink.index("finish('Sinkrail')")])
for i in [0,2,4]:
 y=.27+i*.145
 for j in range(4):b('Seal',-.228,y-.024+.016*j,1.116,.005,.006,.056)
for i in range(2):
 disc('Petrol',-.156,-.326+i*.266,.88,.029,.041)
 pipe('Steel',(-.156,-.326+i*.266,.917),(-.087,-.326+i*.266,.917),.009)
finish('Scullery')
# Rolled collars, cuffs, snaps, repair patch, asymmetric zipper and pocket
for i in (0,2,3):
 k=['Petrol','Linen','Rust','Muslin'][i]
 y=(i-2)*.279;x=.19+.022*i;h=.797+.083*i
 for s in [-1,1]:
  pipe(k,(x-.03,y,1.798),(x-.02,y+.154*s,1.732),.067,18)
  line(k,[(x-.104,y+.024*s,1.865),(x-.011,y+.075*s,1.854),(x+.052,y+.081*s,1.819),(x+.06,y,1.696)],.034)
  pipe(k,(x+.043,y+.173*s,1.263),(x+.007,y+.164*s,1.128),.054)
  line('Thread',[(x+.059,y+.178*s,1.26),(x+.066,y+.156*s,1.227),(x+.061,y+.143*s,1.162)],.002)
 for j in range(5):face('Metal',x+.042,y+.008,1.68-j*.126,.008,.008)
 soft(k,x+.042,y-.092,1.422,.012,.105,.123)
 line('Thread',[(x+.05,y-.142,1.538),(x+.051,y-.104,1.501),(x+.051,y-.045,1.54)],.002)
finish('Seams')
# A half-disassembled relay, bench tools and worn braided leads
for i,k in enumerate(['Seal','Brick']):
 t=i*.11+.06
 ctl=[(.006,t,.008),(.139,t-.033,.009),(.178,t+.104,.008),(.089,t+.19,.007),(-.111,t+.226,.008),(-.131,t+.092,.008),(-.056,t+.068,.008)]
 for _ in range(3):
  ctl=[ctl[0]]+[tuple((1.-s)*a+s*b for a,b in zip(u,v)) for u,v in zip(ctl[:-1],ctl[1:]) for s in [.25,.75]]+[ctl[-1]]
 line(k,ctl,.0032)
 pipe(k,ctl[0],(-.068,t-.021,.008),.008)
 pipe('Metal',(-.068,t-.021,.008),(-.11,t-.032,.008),.002)
 pipe(k,ctl[-1],(-.014,t+.059,.008),.009)
for i in range(18):
 x=rng.uniform(-.09,.108);y=rng.uniform(-.24,-.091)
 disc('Metal',x,y,.001,.0032,.005)
 b('Seal',x,y,.006,.004,.0009,.0005)
for i in range(3):
 y=-.301-i*.031
 pipe('Rust' if i%2==0 else 'Petrol',(.102,y,.011),(.018,y-.009,.011),.011)
 pipe('Metal',(.018,y-.009,.011),(-.067,y-.018,.011),.0032)
finish('TestKit')
# Sash, rain flashing and shelter under the upper stair landing
b('Steel',1.49,-3.85,.41,1.76,.23,2.47)
for j in range(5):
 x=.8+j*.337
 b('Skin',x,-3.711,.64,.041,.119,2.14)
 for k in range(5):b(['Steel','Rust','Skin','Dark','Seal'][(k+j)%5],x+.16,-3.648,.764+k*.334,.29,.134,.282)
 for z in [.921,1.314,1.862,2.42]:b('Warm',x+.13,-3.552,z,.113,.037,.035)
b('Glow',1.59,-3.396,2.642,1.68,.117,.072)
for x in [.64,2.26]:
 pipe('Rust',(x,-3.51,.29),(x,-3.51,2.77),.079)
 b('Steel',x,-3.51,.15,.244,.28,.14)
for i in range(4):
 cord('Seal',(1.031,-3.27+i*.15,3.18),(1.096,-.36+.27*i,3.16),1.06+.084*i,.019)
for j in range(14):
 x=1.156;y=-1.411-.135*j;z=.195*j
 if j%2==1:b('Warm',x-.468,y+.076,z+.032,.145,.019,.014)
 for s in [-1,1]:
  b('Steel',x+.511*s,y,z+.053,.058,.131,.012)
finish('Understairs')
# Recessed car interiors. Keep the clear sightlines through the carriage.
src=(root/'coach.py').read_text()
for version in range(3):
 exec(src[src.index("box('Steel',0,0,.042"):src.index(" block('Lit' if j%4")]+""" b('Steel',1.19,y,1.14,.12,.054,1.18)""")
 for j in range(10):
  y=(j-4.5)*1.504
  b('Warm' if (j+version)%4 else 'Lit',1.478,y,1.182,.024,1.456,.902)
  for z in [1.358,1.937]:b('Skin',1.432,y,z,.081,1.525,.046)
  b('Steel',1.4,y-.312,1.187,.085,.051,.944)
  b('Skin',0,y,2.31,2.93,1.503,.108)
  for x in [-.92,.84]:b('Warm' if version!=1 else 'Ice',x,y,2.281,.116,1.432,.042)
  b('Glaze',-1.524,y,1.161,.022,1.386,.998)
  if j in [1,8]:
   b('Dark',-1.622,y,2.085,.054,1.094,.251)
   m=mark();label(['17   /   BAY','04    QUAY','WEST   17'][version],1.66,-y,2.147,.16,'Warm');transform(m,lambda x,y,z:(-x,-y,z))
   for s in [-1,1]:
    b('Rust',-1.628,y+.69*s,.37,.03,.049,1.82)
    b('Gold',-1.65,y+.378*s,1.171,.017,.44,.039)
  elif (j+version*3)%4 in [0,1]:
   x=[.86,-.83,.97][version]
   k=rng.choice(['Petrol','Dark','Enamel','Brick'])
   oval(k,x,y,1.462,.194,.268,.31)
   oval('Seal',x-.036,y+.045,1.819,.115,.132,.154)
   for s in [-1,1]:pipe(k,(x,y+.183*s,1.627),(x-.177,y+.259*s,1.34),.071)
  elif (j+version)%3==0:
   soft('Rust',.962,y,1.298,.34,.486,.381,.037)
   b('Seal',.962,y,1.672,.073,.28,.054)
  for x in [-1.64,-1.65]:
   b('Skin',x,y,.183,.026,1.46,.103)
 finish('LineCar'+str(version))



# A rail worker's shelf. A short section of rail with a retired articulated inspection trolley.
soft('Timber',0,0,0,.206,.515,.022,.017)
for s in (-1,1):
 b('Skin',s*.055,0,.021,.012,.494,.013)
for i in range(9):b('Seal',0,.052*(i-4),.021,.176,.012,.006)
for y in [-.148,-.08,.079,.147]:
 for x in [-.065,.04]:face('Steel',x,y,.057,.024,.023)
soft('Rust',0,0,.068,.159,.383,.079,.016)
soft('Enamel',0,-.093,.142,.146,.163,.116,.017)
soft('Dark',0,-.093,.187,.148,.168,.059,.011)
for j in [-1,1]:
 b('Rust',.074*j,-.107,.183,.005,.009,.066)
 b('Metal',.074*j,.089,.149,.007,.16,.007)
 for y in [.032,.154]:disc('Metal',.074*j,y,.09,.004,.062)
 disc('Seal',j*.049,-.121,.257,.012,.011)
for j in range(12):b('Seal',.081,.022+j*.012,.098,.002,.006,.029)
for j in range(4):disc('Metal',.047,.026+j*.039,.143,.014,.023)
label('M  6',.082,-.092,.093,.028)
b('Metal',.104,0,.002,.001,.22,.017)
label('T H E   F I R S T    /    1 7',.106,0,.005,.011,'Seal')
finish('ModelSix')
# Repaired serving shelf with a textile liner and a small assortment of pantry stores
b('Timber',0,0,.001,.282,.461,.014)
bent('Muslin',.139,-.044,.016,.322,.145,1.1)
for i in range(4):
 y=-.164+i*.096
 bottle(-.058,y,.015,.037,[.17,.113,.195,.159][i],['Rust','Brick','Steel','Petrol'][i])
for j in range(3):disc('Enamel' if j!=1 else 'Pot',.055,.095,.016+j*.023,.068+j*.003,.021)
cup(.061,-.084,.018,'Petrol')
finish('Stores')
# Attached rail and half-used tea towel on the under-sink cupboard
for y in [-.18,.18]:face('Metal',.339,y,.737,.017,.062)
pipe('Steel',(.395,-.183,.738),(.395,.181,.738),.011)
bent('Muslin',.4,-.021,.756,.261,.349,2.71)
for i in range(3):
 y=.273+.149*i
 disc('Steel',.224,y,.881,.021,.013)
 disc('Metal',.224,y,.894,.016,.008)
 b('Seal',.224,y,.902,.003,.017,.001)
finish('Handrail')
# Threshold flashing seals the exposed joint. No wet planks inside the frame.
for y,w in [(-3.19,1.68),(-.26,3.78),(2.8,1.81)]:
 b('Timber',-.183,y,.001,.159,w,.018)
 b('Steel',-.156,y,.018,.108,w,.004)
 for j in range(int(w/.061)):b('Seal',-.16,y-w*.5+.054+.061*j,.022,.073,.016,.001)
# Terminal box on the stair wall, adjacent copper runs and clipped rag light.
b('Steel',2.057,-3.115,1.411,.217,.975,1.453)
b('Rust',1.938,-3.115,1.49,.032,.906,1.319)
b('Seal',1.915,-3.115,1.723,.019,.793,.78)
for j in range(6):b('Warm',1.898,-3.115,1.77+j*.115,.019,.745,.089)
for j in range(3):
 pipe('Skin',(2.067,-3.311+j*.141,.141),(2.067,-3.311+j*.141,1.488),.039)
 disc('Rust',2.067,-3.311+j*.141,.363,.056,.145)
for z in [.659,1.063,1.291]:
 b('Steel',2.068,-3.121,z,.151,.932,.057)
 b('Steel',2.068,-3.768,z,.151,.426,.057)
finish('NightSignal')
# Hand-sewn jacket cuffs with recessed dark interior
cuff=(p/'Tools/lastmile.py').read_text(encoding='utf-8-sig')
exec(cuff[cuff.index('# Rolled collars'):cuff.index("finish('Seams')")].replace("pipe(k,(x+.043,y+.173*s,1.263),(x+.007,y+.164*s,1.128),.054)","""cx=x+.011+.009*i; cy=y+.164*s; z0=1.133+.039*s+.012*i
  tube(k,(cx,cy,z0),(x-.011,y+.166*s,1.364),.048,.059,22)
  disc('Seal',cx,cy,z0-.001,.039,.002)
  for t in [0,.006,.012]:disc(k,cx,cy,z0+t,.049,.004)
  face('Metal',cx+.047,cy,z0+.021,.006,.003)"""))
finish('Collars')
# Cable strain relief on the power supplies and dented, well-used trolley
for i in (0,1):
 for j in [-1,1]:
  x=.155*j;y=-.29+.58*i
  disc('Seal',x,y,.043,.028,.039)
  face('Steel',x-.015,y,.037,.037,.023)
  pipe('Steel',(x,y,.089),(x,y,.669),.013)
for z in [.089,.374,.631]:
 soft('Petrol',0,0,z,.361,.634,.023,.018)
 for j in [-1,1]:b('Skin',.171*j,0,z,.011,.61,.041)
for i in range(4):
 soft('Seal' if i==2 else 'Rust',0,.014,.112+.053*i,.275,.451,.051)
 b('Paper',.141,.099,.121+.053*i,.003,.127,.027)
for j in range(6):
 y=.085*j-.201
 disc('Enamel' if j%2 else 'Steel',0,y,.397,.041,.144)
 disc('Metal',0,y,.541,.037,.018)
for j in range(3):
 soft('Dark',.009,.141,.654+j*.04,.277,.201,.038)
 b('Paper',.153,.141,.655+j*.04,.001,.188,.027)
cup(.037,-.173,.655,'Enamel')
finish('PartsCart')


# Single-door mounting. Retain the original cooktop control positions.
first=cuff.index('# Attached rail and half-used')
cut=cuff.index('for i in range(3):',first)
tmp=mark()
exec(cuff[first:cut])
transform(tmp,lambda x,y,z:(x,y-.282,z))
exec(cuff[cut:cuff.index("finish('Handrail')")])
finish('GalleyHandle')
# Small varying repair plates and cast-in pier numbers below the rail deck.
for j in range(8):
 y=j*3.-10.5
 b('Skin',-1.91,y,-.862,.051,2.94,.082)
 b('Skin',-1.927,y,-.203,.077,2.934,.061)
 for k in range(3):
  v=y-1.32+k*1.002
  b('Steel',-1.962,v,-.792,.138,.091,.586)
  for z in [-.702,-.283]:pipe('Metal',(-2.054,v,z),(-2.028,v,z),.031,8)
 if j in (2,5,6):
  b('Rust',-1.95,y,-.657,.064,.637,.31)
  a=mark();label('W-0'+str(j),2.0,-y,-.565,.132,'Paper');transform(a,lambda x,y,z:(-x,-y,z))
 if j%2==0:
  b('Dim',-2.044,y+.93,-.368,.066,.557,.051)
  cord('Seal',(-2.03,y-.918,-.711),(-2.03,y+.871,-.712),.152,.021)
for z in [-.473,-.519,-.563]:
 pipe('Steel',(-2.015,-12,z),(-2.015,12,z),.021)
finish('TrackWeb')
# Thin telescopic reel cable draped into a resting curve, metal booster and crimped ends.
def rubber(k,points,r):
 for _ in range(3):points=[points[0]]+[tuple((1-s)*x+s*y for x,y in zip(a,b)) for a,b in zip(points[:-1],points[1:]) for s in [.25,.75]]+[points[-1]]
 line(k,points,r)
src=(p/'Tools/relay.py').read_text(encoding='utf-8-sig')
bench=src[src.index("housing(0,0,.012"):src.index("finish('ScopeBox')")]
exec(bench.replace('if i<2:line(k,','if i<2:rubber(k,'))
for i in range(2):
 y=-.12+.077*i
 face('Seal',.175,y,.035,.009,.029)
 face('Rust',.201,y,.035,.006,.009)
finish('TraceBench')
meter=src[src.index('# Meter lying'):src.index("finish('Meter')")]
exec(meter.replace(';line(k,',';rubber(k,'))
finish('HandMeter')
