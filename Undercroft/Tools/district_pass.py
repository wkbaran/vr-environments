"""Undercroft local replacement modules. Run in Blender 5.3 background, factory startup."""
from pathlib import Path
exec(Path(__file__).with_name('relay.py').read_text(encoding='utf-8-sig').split('def housing(')[0])
rng=random.Random(17191)
def sweep(k,points,r,n=12):
 # Shared rings, including the bends. Transport the normal to avoid twists.
 pts=list(map(Vector,points)); group=batches[k];last=None
 for j,P in enumerate(pts):
  axis=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
  U=axis.orthogonal().normalized() if j==0 else (U-axis*axis.dot(U)).normalized()
  V=axis.cross(U)
  ring=[group.point(P+r*(U*cos(i*tau/n)+V*sin(i*tau/n))) for i in range(n)]
  if last:group.connect(last,ring)
  else:group.face(*ring[::-1])
  last=ring
 group.face(*ring)
def flex(k,a,b,c,d,r):
 a,b,c,d=map(Vector,(a,b,c,d))
 sweep(k,[a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3 for t in [i/32 for i in range(33)]],r)
def legend(txt,x,y,z,h,k='Paper'):
 start=mark();label(txt,-x,-y,z,h,k);transform(start,lambda a,b,c:(-a,-b,c))
# Mount the breaker bank and both terminal covers to the mullion.
soft('Steel',-.035,0,.085,.055,.453,.501,.022)
for z,txt in [(-.165,'RETURN'),(.804,'FEED   /   03')]:
 soft('Steel',-.009,0,z,.119,.254,.123,.022)
 soft('Skin',.05,0,z+.009,.017,.245,.105,.008)
 label(txt,.059,0,z+.051,.019)
 for side in (-1,1):
  for h in (.026,.096):bolt(.059,.102*side,z+h)
for i in range(3):
 y=(i-1)*.14;end=.056*(i-1)
 soft('Enamel',.007,y,.118,.123,.133,.429,.016)
 soft('Dark',.069,y,.169,.018,.092,.157,.009)
 soft('Seal',.079,y,.181,.012,.073,.135,.007)
 start=mark()
 soft('Rust',.09,y,.199,.041,.061,.092,.011)
 b('Paper',.111,y,.268,.002,.024,.005)
 ang=.17 if i!=1 else -.17
 transform(start,lambda x,y,z:(.09+(x-.09)*cos(ang)-(z-.245)*sin(ang),y,.245+(z-.245)*cos(ang)+(x-.09)*sin(ang)))
 for zz in (.139,.522):bolt(.069,y,zz)
 soft('Steel',.069,y,.382,.012,.113,.054,.006)
 b('Paper',.076,y,.388,.003,.101,.042)
 label('S 0'+str(i+1),.078,y,.398,.029,'Dark')
 for direction,h,to in [(1,.547,.804),(-1,.118,-.042)]:
  for x0,y0,base,sg in [(.024,y,h,direction),(.016,end,to,-direction)]:
   for dz,rad,length,mat in [(-.002,.023,.016,'Steel'),(.012,.019,.011,'Metal'),(.022,.014,.015,'Seal')]:
    pipe(mat,(x0,y0,base+sg*dz),(x0,y0,base+sg*(dz+length)),rad,16)
  flex('Seal',(.024,y,h+.033*direction),(.024,y,h+.116*direction),(.016,end,to-.103*direction),(.016,end,to-.033*direction),.0102)
finish('TerminatedBank')
# Unpowered equipment. Shallow rack ears, isolated feet, dark meters and recessed jacks.
for variant in range(2):
 for j in range(3):
  z=j*.093
  k=['Steel','Skin','Dark'][(j+variant)%3]
  for x in [-.137,.139]:
   for y in [-.203,.203]:disc('Seal',x,y,z,.023,.009)
  soft(k,-.012,0,z+.009,.352,.539,.084,.014)
  soft('Seal',.165,0,z+.011,.012,.551,.078,.006)
  soft(k,.173,0,z+.013,.013,.555,.074,.006)
  for s in [-1,1]:
   for h in [.025,.075]:bolt(.18,s*.261,z+h)
   sweep('Metal' if j==1 else 'Steel',[(.179,s*.234,z+a) if n in (0,5) else (.195+(.004 if n in (2,3) else 0),s*.234,z+a) for n,a in enumerate((.023,.023,.028,.07,.075,.075))],.004)
   for q in range(12):b('Seal',-.129+.013*q,s*.27,z+.036,.006,.002,.039)
  b('Seal',.181,-.134,z+.022,.006,.171,.055)
  for q in range(15):b(k,.185,-.213+.0113*q,z+.024,.004,.004,.052)
  if (j+variant)%2:
   for y in [.006,.067,.128,.189]:
    face('Metal',.179,y,z+.049,.018,.006);face('Seal',.184,y,z+.049,.014,.004)
    for s in [-1,1]:face('Steel',.188,y+.005*s,z+.049,.002,.002)
  else:
   soft('Seal',.181,.063,z+.025,.008,.166,.047,.006)
   b('Dark',.186,.063,z+.031,.003,.15,.032)
   label('RX   '+str(17+j),.188,.019,z+.044,.009,'Skin')
   face('Seal',.182,.189,z+.05,.024,.011);face('Skin',.193,.189,z+.05,.019,.006)
   b('Paper',.2,.185,z+.057,.002,.002,.009)
 finish('ColdRack'+str(variant))
# Restore the portable radio as a passive analogue dial.
src=(root/'service.py').read_text(encoding='utf-8-sig')
exec(src[src.index('# shortwave radio'):src.index("finish('Receiver')")].replace("'Warm' if j==6","'Rust' if j==6"))
face('Steel',-.039,-.115,.155,.014,.024)
for y in (.041,.103):
 b('Seal',.0865,y-.004,.063,.002,.003,.011)
for h in (.022,.148):
 for y in (-.134,.134):bolt(.064,y,h)
label('FM  /  SW',.063,.081,.084,.012)
finish('Portable')
# Moulded field cases with lid gasket, strap sockets, recessed bail and toggles.
for j in range(3):
 z=.286*j;k=['Steel','Rust','Skin'][j]
 soft(k,0,0,z,.399,.548,.219,.032)
 soft('Seal',0,0,z+.218,.412,.552,.012,.023)
 soft(k,0,0,z+.229,.404,.552,.057,.026)
 for side in (-1,1):
  for i in [-1,1]:
   y=.207*i
   soft('Dark',.204*side,y,z+.147,.019,.057,.113,.009)
   soft('Metal',.214*side,y,z+.171,.012,.039,.066,.006)
   pipe('Steel',(.22*side,y-.024,z+.192),(.22*side,y+.024,z+.192),.006)
   for x in [-.157,.157]:soft('Dark',x,side*.276,z+.006,.041,.015,.19,.007)
  soft('Seal',.2*side,0,z+.093,.012,.184,.083,.006)
  sweep('Skin',[(.205*side,dy,z+dz) for dy,dz in [(-.075,.158),(-.075,.122),(-.063,.111),(.063,.111),(.075,.122),(.075,.158)]],.012)
  for y in (-.156,-.122,.122,.156):soft(k,.202*side,y,z+.014,.021,.019,.184,.007)
 b('Paper',.201,.017,z+.025,.004,.094,.047)
 label('E - 0'+str(3-j),.2035,.017,z+.043,.014,'Seal')
finish('FlightCases')
# Kraft parcels with a folded lid, gummed straps and shipping docket.
for variant in range(2):
 for j in range(2):
  st=mark();z=.232*j
  k='Timber' if variant!=j else 'Thread'
  soft(k,0,0,z,.267,.346,.226,.011)
  for s in (-1,1):
   soft(k,0,s*.0875,z+.225,.268,.173,.005,.007)
   b('Seal',0,s*.107,z+.23,.269,.016,.0016)
   for t in (-1,1):b('Seal',t*.134,s*.107,z,.002,.016,.231)
  b('Paper',.134,0,z+.066,.003,.145,.102)
  label(['DEPOT   08','BAY   17'][j],.136,0,z+.137,.022,'Seal')
  for i in range(21):b('Seal',.136,-.05+i*.005,z+.086,.001,rng.uniform(.001,.004),.034)
  for i in range(3):b('Paper',.134,.137,z+.122+i*.01,.002,.03,.003)
  a=(.048 if variant else -.052)*j
  transform(st,lambda x,y,z:(x*cos(a)-y*sin(a)+.011*j,x*sin(a)+y*cos(a)-.007*j,z))
 finish('Freight'+str(variant))
# Bench parts chests, drawer pulls and label slots.
soft('Steel',-.012,0,0,.165,.626,.384,.012)
for j in range(4):
 for i in range(5):
  y=(i-2)*.124;z=.095*j+.004;k=rng.choice(['Skin','Petrol','Steel','Rust'])
  x=.069+rng.choice([0,0,0,.009,.018])
  soft(k,x-.021,y,z,.073,.12,.091,.008)
  soft('Dark',x+.017,y,z+.048,.009,.085,.033,.006)
  b('Metal',x+.026,y,z+.067,.018,.086,.008)
  b('Paper',x+.018,y,z+.011,.005,.078,.025)
  label('ABCD'[j]+' - 0'+str(i+1),x+.021,y,z+.017,.016,'Seal')
finish('PullBins')
# Refillable sprays, rolled seams, stamped collars and crimped actuators.
for j in range(8):
 x=rng.uniform(-.049,.07);y=-.291+.084*j;h=rng.uniform(.119,.184)
 k=['Petrol','Paper','Rust','Steel'][j%4]
 disc(k,x,y,0,.036,h)
 for z in [.002,h-.006]:disc('Skin',x,y,z,.038,.005)
 for z in [.018,.027]:disc('Seal',x,y,z,.0365,.004)
 tube('Skin',(x,y,h),(x,y,h+.015),.035,.02,24)
 disc('Metal',x,y,h+.015,.021,.005)
 if j%3:
  disc('Seal',x,y,h+.02,.012,.016)
  face('Skin',x+.009,y,h+.029,.005,.007)
 else:disc('Rust',x,y,h+.018,.023,.021)
 disc('Paper' if k!='Paper' else 'Petrol',x,y,.042,.0366,.062)
 label('R'+str(j+2),x+.037,y,.067,.018,'Seal')
finish('Sprays')
# The railhead stays at +120 mm. The deck stops at -60 mm and sleepers at -8 mm.
# Two levels of detail use identical silhouettes at their joins.
for near in [False,True]:
 b('Steel',0,0,-.9,3.8,24,.84)
 for s in [-1,1]:
  x=s*1.2
  b('Dark',x,0,-.008,.234,24,.032)
  b('Skin',x,0,.024,.076,24,.06)
  b('Steel',x,0,.084,.126,24,.036)
  b('Seal',s*1.81,0,-.057,.137,24,.094)
  b('Skin',s*1.81,0,.037,.158,24,.017)
 for j in range(24):
  y=j-11.5
  b('Dark',0,y,-.085,3.28,.24,.077)
  if near:
   for side in [-1,1]:
    for e in [-1,1]:
     x=side*1.2+.144*e
     b('Skin',x,y,-.008,.086,.177,.046)
     round_column('Steel',x,y,.038,.026,.019,n=6)
   if j%2:
    b('Skin',0,y-.45,-.058,1.88,.499,.022)
    for a in [-.74,.74]:b('Seal',a,y-.45,-.035,.051,.184,.012)
 finish('LocalWay' if near else 'ThroughWay')
# A single side assembly replaces three conflicting layers of thin ribs, rails and conduits.
for j in range(8):
 y=j*3-10.5
 b('Skin',-1.919,y,-.851,.066,2.946,.749)
 b('Steel',-1.965,y,-.824,.043,2.79,.686)
 for z in [-.864,-.153]:b('Skin',-1.976,y,z,.148,2.973,.067)
 for dy in [-1.411,0,1.411]:
  v=y+dy
  b('Dark',-2.019,v,-.794,.102,.107,.638)
  for z in [-.699,-.24]:pipe('Skin',(-2.1,v,z),(-2.067,v,z),.034,6)
 if j in (1,4,6):
  b('Rust',-2.011,y-.674,-.439,.061,.797,.249)
  legend('W - 0'+str(j),-2.046,y-.674,-.365,.149)
 if j%2==0:
  soft('Seal',-2.04,y+.59,-.476,.127,.315,.324,.036)
  b('Metal',-2.106,y+.59,-.441,.041,.218,.241)
  b('Gold',-2.137,y+.59,-.414,.034,.16,.181)
  b('Skin',-2.141,y+.59,-.211,.154,.308,.041)
 for dy in (-.489,.488):
  b('Skin',-2.058,y+dy,-.735,.219,.068,.212)
for z in [-.685,-.569]:pipe('Dark',(-2.102,-12,z),(-2.102,12,z),.037)
finish('LineFascia')
src=Path(__file__).with_name('lineworks.py').read_text(encoding='utf-8-sig')
exec(src[src.index('# Quay district retaining'):src.index('for i in range(21):',src.index('# Signal cables'))])
finish('ShopWalk')
# Pier lanterns had their lens and steel upright on exactly the same plane.
src=(root/'extras.py').read_text(encoding='utf-8-sig')
exec(src[:src.index("finish('Pier')")].replace(" block('Gold',s*.86,0,-3.6,.08,1.34,.12)",""))
for s in (-1,1):
 b('Dark',s*.945,0,-3.75,.136,1.6,.365)
 b('Skin',s*1.043,0,-3.706,.084,1.471,.28)
 b('Gold',s*1.116,0,-3.648,.082,1.317,.16)
 b('Steel',s*1.11,0,-3.429,.34,1.643,.074)
 for y in (-.843,.843):
  pipe('Steel',(s*.996,y,-18),(s*.996,y,-1.87),.114)
  for z in (-16,-13,-10,-7,-4.24,-2.22):
   b('Dark',s*.957,y,z,.409,.324,.14)
 for z in (-14.7,-11.3,-8.16,-5.07):
  b('Steel',.934*s,0,z,.116,1.48,.34)
  for j in range(3):b('Skin',s*1.031,0,z+.07+j*.098,.119,1.39,.044)
finish('SignalPier')
# Look up through the opening to Solenne's Oriel at 236 - 81 metres.
# Carry the lantern on a fluted drum, with intermediate plant floors and no stretched windows.
for j in range(45):
 z=-20+j*(175/45)
 r=16.73+(1.3 if j<16 else .56 if j<31 else 0)
 round_column('Panel',0,0,z,r,175/45,n=40)
 round_column('Steel',0,0,z,r+.301,.31,n=40)
 if j in [8,16,26,31,40,44]:
  round_column('Skin',0,0,z+.32,r+.723,2.54,n=40)
  round_column('Metal',0,0,z+2.86,r+.84,.67,n=40)
  for a in [i*tau/12 for i in range(12)]:
   x,y=cos(a),sin(a)
   pipe('Warm',((r+.82)*x,(r+.82)*y,z+2.93),((r+.82)*x,(r+.82)*y,z+3.41),.17,6)
for j in range(20):
 a=tau*j/20
 for r,z,h in [(18.17,-20,62.22),(17.43,42.22,58.34),(16.86,100.56,54.44)]:
  round_column('Metal' if j%5==1 else 'Skin',r*cos(a),r*sin(a),z,.233,h,n=8)
finish('OrielPlinth')
# Lower district. Shelter hoods, shade vanes, service trunks and cable brackets flanking the shops.
for side,centre,height in [(-1,-15.6,14),(1,21.7,9),(-1,-39,19),(1,43,24)]:
 x=19.32 if side<0 else (22.32 if centre==21.7 else 18.32)
 if centre==-39:x=18.32
 for i in range(3):
  y=centre+side*(5.36+i*.34)
  disc('Skin' if i!=1 else 'Rust',x+.16,y,-17.95,.145,height+18.85)
  for j in range(-4,int(height/4)+1):
   z=4*j-.37
   disc('Steel',x+.16,y,z,.181,.178)
   b('Seal',x+.45,y,z+.04,.422,.16,.111)
  pipe('Dark',(x+.16,y,height+.87),(x+2.16,y,height+.87),.144)
  disc('Dark',x+2.16,y,height-.08,.143,.95)
 for j in range(-3,int(height/4)+1):
  z=j*4-1.17;y=centre-7.404*side
  b('Steel',x+.464,y,z,.768,4.23,.157)
  for i in range(4):
   b('Skin',x+.302,y-1.71+i*1.12,z+.151,.53,.082,3.86)
  if j%3==1:
   for h in range(7):b('Skin',x+.041,y,z+.76+.31*h,.361,3.83,.079)
  elif j%2==0:
   b('Dark',x-.067,y,z+2.89,1.325,4.074,.164)
   for s in (-1,1):pipe('Steel',(x-.66,y+s*1.87,z+2.91),(x+.41,y+s*1.87,z+3.77),.037)
   b('Dim',x-.434,y,z+2.811,.091,3.202,.088)
  if j in [-2,0,2]:
   for i in range(2):
    cord('Seal',(x-1.281,centre+side*4.56,z+.191+i*.09),(x-.042,centre+side*5.71,z+.553+i*.1),.49+i*.076,.027)
 for yy in (-9.88,9.88):b('Steel',x+6.99,centre+yy,height,13.18,.245,.76)
 b('Skin',x+.746,centre,height,.364,19.61,.69)
 for j in range(10):
  b('Dark',x+.66,centre-9.2+j*2.037,height,.42,.133,.789)
finish('WardServices')
# Lower service road, platform and stalls seen in the gap below the line.
for i in range(9):
 y=-7.487+i*1.842
 b('Steel',16.732,y,-10.38,.239,1.822,.105)
 for s in [-1,1]:b('Metal',16.603,y+.68*s,-10.359,.026,.136,.069)
for y in (-6.74,-4.785,5.96):
 b('Skin',19.431,y,-7.12,2.69,1.815,.148)
 b('Dark',18.114,y,-7.27,.114,1.833,.214)
 for s in (-1,1):
  pipe('Steel',(18.179,y+s*.774,-7.101),(19.514,y+s*.774,-6.052),.041)
 b('Warm',18.404,y,-7.176,.134,1.129,.061)
for y in [-7.52,7.396]:
 for t in range(3):
  disc('Steel' if t else 'Rust',17.166,y+t*.248,-17.797,.099,14.91)
  for z in (-17,-13,-9,-5,-3.21):b('Skin',17.364,y+t*.248,z,.692,.264,.089)
for i in range(7):
 y=-19.11+i*6.37
 for s in (-1,1):
  b('Skin',29.808,y+s*2.82,-9.786,.54,.274,7.23)
  pipe('Steel',(29.563,y+s*2.82,-9.78),(29.563,y+s*2.82,-2.52),.108)
 b('Steel',29.51,y,-2.727,1.43,6.178,.191)
 for j in range(5):
  b('Skin',29.43,y-2.48+1.24*j,-2.54,.125,.089,1.05)
 b('Skin',29.43,y,-1.5,.101,5.981,.083)
finish('CanalDetails')
# Coach lamps previously stood 2 mm proud of the end panel. Nest the lenses
# in raised shells, retaining the original 17.38 m spacing and passenger openings.
src=(p/'Tools/lastmile.py').read_text(encoding='utf-8-sig')
cars=src[src.index('# Recessed car interiors'):src.index(" finish('LineCar'")]
cars=cars.replace("for version in range(3):", """src=src.replace(" for x in [-1.23,1.23]:block('Rose' if s<0 else 'Ice',x,s*8.501,.767,.22,.055,.19)","")
for version in range(3):""")
cars=cars.replace('for x in [-1.64,-1.65]:','for x in [-1.641,1.641]:').replace('x,y,.183,.026,1.46,.103','x,y,.183,.185,1.46,.103')
exec(cars+"""
 for s in (-1,1):
  for x in (-1.23,1.23):
   soft('Steel',x,s*8.482,.686,.316,.226,.349,.061)
   soft('Seal',x,s*8.598,.728,.274,.064,.263,.027)
   b('Rose' if s<0 else 'Ice',x,s*8.646,.761,.206,.052,.191)
   b('Skin',x,s*8.618,.968,.287,.122,.031)
  for i in range(3):
   y=(i-1)*3.18
   b('Dark',s*1.579,y,.341,.065,1.24,.368)
   for j in range(5):b('Steel',s*1.628,y,.371+j*.068,.068,1.173,.031)
  # Rollers under the enclosed lower valance. Lowest tangent is 20 mm below the pivot.
  for y in (-6.44,-4.86,4.86,6.44):
   pipe('Seal',(s*1.11,y,.278),(s*1.31,y,.278),.298,32)
   pipe('Skin',(s*1.31,y,.278),(s*1.401,y,.278),.211,24)
  for y in (-5.65,5.65):
   b('Dark',s*1.481,y,.089,.183,2.472,.141)
   for j in [-1,1]:pipe('Metal',(s*1.557,y+j*.793,.158),(s*1.592,y+j*.793,.158),.072,10)
 finish('ExpressCab'+str(version))
""")
manifest['assets'].update(stats)
(out/'kit.json').write_text(json.dumps(manifest,indent=1))
(out/'district.json').write_text(json.dumps(list(stats)))
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Art/District.blend'),compress=True)
print('DISTRICT',[(k,v['tris']) for k,v in stats.items()])
