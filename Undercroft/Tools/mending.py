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

# Retain intact sink, cup and hob cutouts. Replace the two intersecting towels with
# a swept fabric cross-section draped around two individual pull bars.
src=(p/'Tools/relay.py').read_text(encoding='utf-8-sig')
exec(src[src.index('def housing('):src.index('# The stepped rear wall')])
cuff=(p/'Tools/lastmile.py').read_text(encoding='utf-8-sig')
def towel(y,w,drop,phase):
 for s in [-1,1]:
  face('Skin',.339,y+s*(w*.5+.027),.723,.021,.07)
  face('Metal',.404,y+s*(w*.5+.027),.723,.013,.018)
 pipe('Steel',(.407,y-w*.5-.033,.723),(.407,y+w*.5+.033,.723),.012,18)
 profile=[(.378,.724-drop*.57),(.38,.612),(.386,.703)]
 for j in range(13):
  a=pi*j/12
  profile.append((.407-.018*cos(a),.723+.018*sin(a)))
 for j in range(1,17):profile.append((.426+.012*(j/16)**2,.723-drop*j/16))
 group=batches['Muslin'];last=None
 for j,(x,z) in enumerate(profile):
  row=[];v=max(0,(.72-z)/drop)
  for i in range(49):
   u=i/48-.5
   fold=sin(29*u+phase+.7*v)+.31*cos(54*u-.6*v)
   row.append(group.point((x+(.0015+v*.015)*fold,y+w*(u+.064*v*sin(u*6+phase)),z+v*(.014*fold+.028*u))))
  if last:
   for h in range(48):group.face(last[h],row[h],row[h+1],last[h+1],smooth=True)
  last=row
# Keep the kitchen module independent of the purchased items.
sc=cuff[:cuff.index("finish('Scullery')")]
# Reuse the sink cutout and drain while replacing the entire utensil set.
sc=sc[:sc.index('exec(gal)')]+sc[sc.index('for s in [-1,1]:'):]
sc=sc[:sc.index('exec(sink[')]+sc[sc.index("for i in range(2):\n disc('Petrol'"):]
exec(sc[:sc.index("for s in [-1,1]:")])
gal=gal[:gal.index('for j in range(5):\n y=.27+j*.145')]
exec(gal.replace(" b('Seal',.361,y,.712"," if i not in (1,2):b('Seal',.361,y,.712"))
exec(sc[sc.index("for s in [-1,1]:"):])
rail=sink[sink.index("pipe('Steel',(-.242,.201"):sink.index("finish('Sinkrail')")]
exec(rail[:rail.index('for i in range(5):')]+rail[rail.index('for i in range(6):'):])
for idx,(y,z,mat,angle) in enumerate([(.261,1.16,'Petrol',-.034),(.38,1.21,'Timber',.104),(.654,1.144,'Rust',-.055),(.847,1.196,'Seal',.034)]):
 start=mark()
 pipe('Metal',(-.242,y,1.452),(-.242,y,z+.014),.006)
 pipe(mat,(-.242,y,1.425),(-.242,y,1.306+.23*(z-1.15)),.014)
 if idx==0:
  soft('Steel',-.242,y,z-.048,.011,.079,.094,.005)
  for j in range(4):b('Seal',-.236,y-.024+.016*j,z-.029,.002,.005,.059)
 elif idx==1:oval('Timber',-.242,y,z,.012,.032,.061)
 elif idx==2:
  oval('Skin',-.242,y,z,.043,.053,.052)
  oval('Seal',-.224,y,z+.007,.029,.049,.045)
 else:
  for j in range(6):
   a=j*pi/6
   sweep('Metal',[(-.242+.034*cos(a)*sin(t*pi),y+.034*sin(a)*sin(t*pi),z+.064-.144*t) for t in [i/20 for i in range(21)]],.0019,6)
  pipe('Metal',(-.242,y,z+.067),(-.242,y,z+.014),.008)
 transform(start,lambda X,Y,Z:(X,Y+(1.452-Z)*angle,Z))
towel(-.876,.324,.444,1.6)
towel(-.292,.238,.319,2.8)
# Replacement hinge and mismatched cup pull.
for h in [.167,.651]:
 soft('Steel',.349,.564,h,.011,.076,.064,.006)
 tin('Metal',.359,.564,h-.009,.009,.082)
 for s in [-1,1]:face('Metal',.354,.564+s*.023,h+.033,.005,.003)
finish('UsedScullery')
exec(cuff[cuff.index('for i in range(3):',cuff.index('# Attached rail and half-used')):cuff.index("finish('Handrail')")])
finish('HobKnobs')
# A repair sewn across the window seat welt. Model the curved return over the seat edge.
profile=[(-.8916,.364),(-.8926,.376),(-.8924,.404),(-.8929,.426),(-.893,.431),(-.892,.449),(-.892,.46),(-.8897,.474),(-.884,.485),(-.874,.491),(-.858,.495),(-.837,.4967),(-.807,.4969)]
def patch(j,u):
 x,z=profile[j]
 return (x+.00051*sin(32*u+j),-1.802+.152*u+.0037*sin(j*.61+u*3),z+.00061*cos(u*23-j*.52))
G=batches['Petrol']
for j in range(len(profile)):
 row=[G.point(patch(j,i/16-.5)) for i in range(17)]
 if j:
  for i in range(16):G.face(last[i],row[i],row[i+1],last[i+1],smooth=True)
 last=row
for s in [-1,1]:
 for j in range(len(profile)-1):
  a=Vector(patch(j,s*.46));d=Vector(patch(j+1,s*.46))
  n=max(1,int((d-a).length/.007))
  for i in range(n):pipe('Thread',a.lerp(d,i/n),a.lerp(d,(i+.64)/n),.00082,6)
for j in [0,12]:
 for i in range(20):pipe('Thread',patch(j,i/20-.5),patch(j,(i+.61)/20-.5),.00075,6)
# An old corner cleat following the tabletop radius, set outside the original veneer.
for i in range(14):
 a=i*pi/28;d=(i+1)*pi/28
 def xy(t):return (-1.531-.0904*cos(t),.2962+.0904*sin(t))
 x,y=xy((a+d)*.5);start=mark()
 b('Rust',0,0,.401,.0038,.0108,.034)
 transform(start,lambda u,v,z:(x+u*cos((a+d)*.5)+v*sin((a+d)*.5),y-u*sin((a+d)*.5)+v*cos((a+d)*.5),z))
for s in [0,1]:
 start=mark()
 b('Rust',0,.031,.401,.0038,.063,.034)
 for v in [.015,.05]:
  face('Dark',-.004,v,.419,.005,.003)
  face('Metal',-.005,v,.419,.0033,.002)
 transform(start,lambda u,v,z:(-1.6214-u,.2962-v,z) if not s else (-1.531+v,.3866-u,z))
# Short re-bound segment of the rug. Uneven hand stitches and a few exposed warp threads.
for x,y,w,r in [(-2.803,.896,.292,1),(-1.645,-2.,.197,-1)]:
 b('Petrol',x,y,.0092,w,.041,.0034)
 for j in range(int(w/.01)):
  xx=x-w/2+.006+j*.01
  pipe('Thread',(xx,y-.013*r,.0126),(xx+.003,y+.008*r,.0129),.00085,6)
 for i in range(22):
  xx=x+w*.5+.091*rng.random()
  sweep('Thread' if i%3 else 'Rug',[(xx,y+.013*r,.009),(xx+.006,y+.025*r,.006),(xx+rng.uniform(.001,.017),y+r*rng.uniform(.029,.049),.002)],.0009,6)
# A salvaged strip along the worktop where a clamp has crushed the laminate.
b('Skin',-4.828,-3.439,.818,.332,.006,.034)
for i in range(4):
 y=-3.434;x=-4.966+.091*i
 pipe('Metal',(x,y-.004,.834),(x,y+.001,.834),.0045)
# Protect the lower halves of the posts with split steel wraps, not a continuous trim.
for x,y,height in [(-4.11,-1.94,.331),(-4.96,2.75,.216),(-.084,-2.28,.262)]:
 for side in (-1,1):
  b('Skin',x+side*.108,y,.231,.011,.217,height)
  for offset in [-.072,.072]:
   for h in [.254,.211+height]:face('Metal',x+side*.11-.005,offset+y,h,.008,.011)
 b('Steel',x,y+.111,.231,.222,.009,height)
finish('Mends')
# Keep the service board, route the leads from a terminal strip into a loose five-pin connector.
src=Path(__file__).with_name('relay.py').read_text(encoding='utf-8-sig')
exec(src[src.index('# Open door controller'):src.index('for j in range(5):',src.index('# Open door controller'))])
soft('Skin',-.085,.109,.025,.022,.046,.014,.003)
soft('Enamel',-.038,.215,0.,.047,.032,.02,.003)
b('Seal',-.038,.231,.003,.041,.002,.014)
b('Skin',-.038,.212,.019,.013,.023,.004)
for j in range(5):
 x=-.054+j*.008
 y=.093+j*.008
 pipe('Seal',(-.096,y,.032),(-.102,y,.032),.0039)
 flex(['Seal','Rust','Thread'][j%3],(-.099,y,.032),(-.158+j*.005,y+.015,.087), (x-.014,.172,.012),(x,.201,.01),.00234)
 pipe('Seal',(x,.196,.01),(x,.201,.01),.0034)
 pipe('Metal',(x,.231,.01),(x,.235,.01),.002)
# Copper paths, plated pads, a test header and printed reference designators.
def silk(txt,x,y,h=.005):
 start=mark();label(txt,0,0,0,h,'Paper')
 transform(start,lambda u,v,w:(x-w,y+v,.02543+u))
for side in [-1,1]:
 silk('U2' if side>0 else 'U1',.006,side*.053,.006)
 for j in range(7):
  x=-.045+.014*j
  y=side*.112
  for s in [-1,1]:
   b('Metal',x+.004*s,y,.025,.003,.005,.0015)
  b('Enamel' if j in (2,5) else 'Seal',x,y,.0257,.006,.004,.0027)
  b('Skin',x,y-side*.013,.025,.0011,.022,.00029)
  tin('Metal',x,y-side*.024,.025,.0019,.00062)
 silk('C17   R6   R7' if side==1 else 'R12   C4   C5',-.025,side*.121)
 for j in range(6):
  y=side*(.034+j*.0068)
  b('Skin',.042,y,.025,.022,.00095,.00036)
  tin('Metal',.051,y,.025,.00135,.00067)
 for j in range(4):
  y=side*(.018+j*.004)
  b('Skin',-.02,y,.025,.042,.00088,.00033)
  b('Skin',-.041,y+side*.009,.025,.00077,.018,.00034)
silk('B17  /  GATE   04',.022,.001,.006)
silk('J3',-.089,.068)
soft('Dark',.006,-.136,.025,.065,.012,.007,.0014)
for j in range(12):
 x=-.021+j*.0049
 b('Metal',x,-.136,.032,.0016,.0016,.006)
finish('ServiceBoard')
export('Mending')
