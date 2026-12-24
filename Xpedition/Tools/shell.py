def skin(axis,xyz,w,h,r=.041,material='Ivory'):
 well(axis,xyz,w,h,[('Graphite',1,1,.018,r), (material,1,1,.008,r),(material,1-.006/w,1-.006/h,.002,r-.003),(material,1-.016/w,1-.016/h,0,r-.008)],material)
def inset(axis,xyz,w,h,r,material,trim='Champagne'):
 well(axis,xyz,w,h,[(trim,1,1,.006,r),(trim,.99,.98,.001,r),(trim,1-.012/w,1-.012/h,0,r-.005),('Graphite',1-.019/w,1-.019/h,.002,r-.009)],material)

def badge(y,x,z,index):
 # Inlaid brass identifier with two small banks of engraved index marks.
 inset('X',(x,y,z),.216,.052,.019,'Champagne','Graphite')
 for k in range(5):
  B('Graphite',x+.001,y-.077+.013*k,z,.003,.005,.021 if index&(1<<k) else .009,.001,e=.0003)
 B('Glow',x+.002,y+.049,z,.004,.058,.006,.002,e=.001)
def service(y):
 for r,d,m in [(.319,.004,'Champagne'),(.305,.005,'Graphite'),(.281,.008,'Champagne'),(.275,.009,'Champagne'),(.266,.012,'Ivory')]:
  tube(m,(-3.973,y,1.585),(-3.955+d,y,1.585),r,n=128)
 for j in range(8):
  t=tau*j/8
  socket_head((-3.949,y+.293*cos(t),1.585+.293*sin(t)),(1,0,0),.006)
 inset('X',(-3.934,y,1.585),.2,.061,.03,'Graphite')
 B('Champagne',-3.932,y,1.585,.018,.14,.016,.006,e=.002)
 inset('X',(-3.947,y,.477),.982,.191,.037,'Seal')
 for j in range(12):
  B('Ivory',-3.947,y,.41+.012*j,.014,.916,.004,.002,e=.0007)
 for side in (-1,1):B('Graphite',-3.939,y+.303*side,.477,.008,.006,.171,.002,e=.001)

 for a in (-1,1):
  for z in (.411,.543):socket_head((-3.944,y+.477*a,z),(1,0,0),.004)
 # Fine witness mark for the locked position.
 for z,h in [(1.834,.026),(1.896,.013)]:B('Champagne',-3.941,y,z,.005,.008,h,.002,e=.001)
def locker(y,sign):
 inset('X',(-3.942,y,1.485),1.158,2.309,.124,'Graphite','Ivory')
 skin('X',(-3.934,y,1.485),1.115,2.266,.102)
 inset('X',(-3.925,y+sign*.405,1.28),.087,.431,.043,'Graphite')
 tube('Champagne',(-3.896,y+sign*.405,1.13),(-3.896,y+sign*.405,1.43),.011,n=28)
 for z in [1.13,1.43]:tube('Champagne',(-3.934,y+sign*.405,z),(-3.896,y+sign*.405,z),.011,n=28)

 for z in (.628,2.116):
  sy=y-sign*.524
  inset('X',(-3.929,sy,z),.032,.137,.012,'Champagne','Graphite')
  for dz in (-.045,.045):socket_head((-3.928,sy,z+dz),(1,0,0),.004)
def instrument(y):
 # The displays retain their original depth, mapping and toggle.
 well('X',(-3.955,y,1.648),1.437,2.270,[('Ivory',1,1,.012,.05),('Ivory',.993,.996,0,.045),('Ivory',.553,.348,0,.106),('Champagne',.542,.341,.004,.098),('Graphite',.527,.329,.011,.089),('Champagne',.465,.289,.052,.067),('Seal',.449,.28,.058,.059)],None)
 B('Graphite',-4.061,y,1.648,.017,.705,.702,.008)
 skin('X',(-3.955,y,.329),1.437,.338)
 B('Display',-4.042,y,1.648,.018,.595,.544)
 for k in range(7):B('Ice' if k%3 else 'Amber',-3.949,y-.247+k*.082,1.197,.018,.032,.009,.003,e=.001)
 for side in (-1,1):
  for z in (1.31,1.99):socket_head((-3.954,y+.411*side,z),(1,0,0),.005)
 inset('X',(-3.95,y,.329),.794,.043,.019,'Graphite')
 for i in range(2):B('Ivory',-3.948,y,.324+i*.01,.012,.755,.003,.001,e=.0005)
def passage(y):
 B('Ivory',-5.49,y,-.041,3.19,1.454,.082)
 B('Graphite',-5.56,y,2.87,3.12,1.45,.976)
 for side in [-1,1]:
  B('Ivory',-5.505,y+side*.77,1.249,3.151,.137,2.505)
  B('Ice',-5.449,y+.69*side,.165,3.038,.032,.019)
 for k in range(4):
  xx=-4.02-k*.824
  for side in (-1,1):
   B('Ivory',xx,y+.68*side,1.15,.092,.069,2.308,.023)
   B('Graphite',xx+.036,y+.658*side,1.25,.028,.029,1.675,.008)
  B('Ivory',xx,y,2.322,.17,1.408,.184,.035)
  B('Amber' if k==0 else 'Ice',xx,y,2.222,.062,.781,.015)
 B('Seal',-7.102,y,1.295,.178,1.588,2.68)
 for side in (-1,1):
  skin('X',(-6.84,y+.344*side,1.15),.68,2.296,.069)
 B('Glow',-6.833,y,1.296,.021,.032,.431)
 skin('X',(-3.955,y,2.602),1.437,.362)
 B('Seal',-4.08,y,3.217,.19,1.45,1.684)
 inset('X',(-3.949,y,2.6),.642,.08,.034,'Graphite','Champagne')
 for s in (-1,1): B('Glow',-3.947,y+.239*s,2.60,.006,.075,.009,.002,e=.001)
for j in range(-10,6):
 y=j*1.45-.45
 if j in (-4,2):passage(y)
 else:
  B('Seal',-4.193,y,1.95,.18,1.45,4.13)
  B('Ivory',-3.966,y,.085,.078,1.445,.147,.012)
  B('Graphite',-3.946,y,.112,.045,1.445,.049,.005)
  B('Champagne',-3.932,y,.14,.024,1.446,.008,.003,e=.001)
  B('Amber',-3.919,y,.067,.015,.767,.008,.003,e=.001)
  if j in (-9,-8,-7,-3,-2,-1,3,4):
   skin('X',(-3.955,y,1.472),1.437,2.619,.053)
   if j in (-7,-1,3):service(y)
   else:locker(y,1 if j%2 else -1)
  else:instrument(y)
  badge(y,-3.929 if j in (-9,-8,-3,-2,4) else -3.95,2.276,j+11)
 skin('X',(-3.955,y,3.118),1.437,.637,.045)
 # Thin rolled transition into the ceiling
 b=batches['Ivory'];last=None
 for step in range(33):
  a=pi*step/64
  strip=[b.point((-3.411-.544*cos(a),y+s*.719,3.449+.544*sin(a))) for s in [-1,1]]
  if last:b.face(last[0],last[1],strip[1],strip[0],smooth=True)
  last=strip
 B('Graphite',-3.941,y,2.789,.01,1.385,.014,.002,e=.001)
 B('Champagne',-3.94,y,2.79,.012,1.355,.005,.002,e=.001)
 for side in [-1,1]:
  socket_head((-3.954,y+.655*side,2.72),(1,0,0),.006)

 if j in (-7,-4,-1,2,3):
  for side in (-1,1):
   for k in range(4):
    B('Graphite',-3.954,y+side*.366,3.078+.015*k,.005,.308,.005,.002,e=.001)
# Aft bulkhead. Keep the central hatch and its twin running lights.
B('Seal',-.37,7.59,2.,7.64,.197,4.26)
# The rear glazing stop closes against the outer sweep of the last curved rib.
for mat,y,shift in [('Seal',7.58,.04),('Ivory',7.447,0.)]:
 b=batches[mat];last=None
 for x,z in [(3.255,0),(3.382,.35),(3.782,1.14),(3.913,1.60),(3.878,2.04),(3.712,2.43),(3.262,3.59),(3.0,4.01)]:
  row=[b.point((xx,y,z)) for xx in [2.97,x+shift]]
  if last:b.face(last[0],last[1],row[1],row[0])
  last=row
B('Seal',3.096,7.434,1.981,.011,.009,3.958,.002,e=.001)
B('Seal',-4.012,-4.075,3.825,.08,23.22,.782)
B('Seal',-.414,-4.075,4.235,7.68,23.22,.019)
B('Seal',3.348,-3.94,4.121,.02,22.933,.342)
for x in (-3.32,-1.98,1.085,2.425):
 for z,h in [(.452,.866),(1.867,1.939),(3.433,1.169)]:
  skin('Y',(x,7.418,z),1.326,h,.045)
 inset('Y',(x,7.412,.568),.856,.113,.032,'Graphite')
 for i in range(5):B('Ivory',x,7.408,.534+.017*i,.784,.011,.005,.002,e=.001)
 for side in (-1,1):
  for z in (1.01,2.724):socket_head((x+side*.563,7.417,z),(0,-1,0),.006)
 B('Champagne',x,7.412,2.548,.195,.019,.028,.006,e=.002)
for side in (-1,1):
 x=-.44+side*.42
 skin('Y',(x,7.412,1.30),.829,2.596,.069)
 # A darker champagne pull within the shadow line of each door.
 xx=x-side*.277
 inset('Y',(xx,7.4,1.26),.065,.381,.029,'Graphite','Champagne')
 well('Y',(xx,7.395,1.26),.041,.349,[('Bronze',1,1,.009,.020),('Bronze',1,1,.001,.020),
  ('Champagne',.92,.99,-.001,.018),('Champagne',.83,.98,-.002,.016)],'Champagne')
 # Full-height outer pulls. Match the central inlays, with a warm return at each end.
 hx=-.44+side*.743
 B('Champagne',hx,7.39,1.324,.027,.026,2.20,.012,e=.003)
 for z in (.251,2.397):
  B('Champagne',hx,7.405,z,.025,.022,.046,.009,e=.002)
skin('Y',(-.44,7.412,3.309),1.665,1.395,.045)
B('Graphite',-.44,7.392,2.767,1.15,.055,.119,.029)
B('Amber',-.44,7.36,2.767,.832,.021,.029,.009)

# Ceiling, one two-panel module per pair of frames. Leave the tapered nose solid.
B('Seal',-.365,-4.075,4.475,7.7,23.2,.12)
for k in range(9):
 y=-15.675+2.9*k
 B('Graphite',-.38,y,4.156,7.37,.034,.368,.008)
 B('Champagne',-.38,y,3.973,7.37,.029,.012,.005,e=.002)
for j in range(-10,6,2):
 Y=j*1.45+.275
 B('Graphite',-3.34,Y,4.036,.157,2.899,.088)
 B('Glow',-3.34,Y,3.994,.043,2.794,.009,.011,e=.002)
 for x1,x2 in [(-3.254,-1.32),(-.987,.72),(2.08,3.337)]:
  skin('Z',((x1+x2)/2,Y,3.993),x2-x1,2.843,.056)
 B('Graphite',-1.154,Y,4.061,.34,2.875,.128)
 for x in [-1.297,-1.011]:B('Champagne',x,Y,3.995,.012,2.835,.012,.004,e=.002)

 for dy in [-.98,-.47,.47,.98]:
  for m,r,z in [('Champagne',.078,3.988),('Seal',.066,3.984),('Champagne',.043,3.982),('Amber',.026,3.98)]:
   round_column(m,-1.154,Y+dy,z,r,.018,n=48)
 if j==-10:skin('Z',(1.4,Y,3.993),1.337,2.846,.052)
 else:
  well('Z',(1.4,Y,3.993),1.337,2.846,[('Ivory',1,1,.019,.042),('Ivory',.99,.995,0,.05),('Ivory',.829,.89,0,.246),('Ivory',.794,.872,.008,.227),('Champagne',.777,.864,.013,.217),('Graphite',.769,.86,.02,.212),('Champagne',.748,.85,.054,.20),('Seal',.728,.84,.069,.19),('Graphite',.728,.84,.222,.19)],'Ice')
  # Glazing rebate and header socket
 B('Graphite',3.316,Y,3.97,.073,2.845,.052,.012,e=.005)
 B('Champagne',3.28,Y,3.97,.012,2.84,.024,.005,e=.002)

# Trim all crossing faces, deck through roof, to the forward glazing line.
# Batch stores negative Unreal Y. Retain winding, smooth flags and UV alignment.
def trim(b):
 limit=15.018
 vertices=b.v
 d=[x+y-limit for x,y,z in vertices]
 faces,flags=b.faces,b.smooth
 b.faces=[];b.smooth=[]
 for face,flag in zip(faces,flags):
  if any(d[i]>0 for i in face):
   poly=[]
   for i,k in zip(face,face[1:]+face[:1]):
    if d[i]<=0:poly.append(i)
    if d[i]*d[k]<0:
     t=d[i]/(d[i]-d[k])
     pt=[a+t*(c-a) for a,c in zip(vertices[i],vertices[k])]
     poly.append(b.point((pt[0],-pt[1],pt[2])))
   face=tuple(poly)
  if len(face)>2:b.faces.append(face);b.smooth.append(flag)
 used=sorted({i for face in b.faces for i in face})
 if len(used)==len(vertices):return
 remap={i:k for k,i in enumerate(used)}
 b.v=[vertices[i] for i in used]
 b.uv=[b.uv[i] for i in used]
 b.authored_uv=[b.authored_uv[i] for i in used]
 b.faces=[tuple(remap[i] for i in face) for face in b.faces]
 assert all(x+y<=limit+1e-6 for x,y,z in b.v)
for b in batches.values():trim(b)
# Continuous fascia closes the trimmed ends in the same plane as the glass.
for cx,cy,length,angle in [(-2.349,-15.651,3.41,0),(1.265,-13.685,5.605,45)]:
 a=math.radians(angle)
 for m,z,w,h in [('Graphite',3.679,.355,.753),('Ivory',3.668,.392,.612),('Champagne',3.362,.395,.014),('Ivory',3.304,.372,.083),('Ivory',.394,.32,.81),('Ivory',.823,.394,.076),('Seal',.904,.23,.09)]:
  B(m,cx,cy,z,length,w,h,.022,yaw=angle)
 for side in [-1,1]:
  xx=cx+cos(a)*side*(length/2-.082);yy=cy+sin(a)*side*(length/2-.082)
  B('Graphite',xx,yy,2.078,.27,.336,2.49,.045,yaw=angle)
  B('Ivory',xx-.104*sin(a),yy+.104*cos(a),2.078,.234,.217,2.49,.049,yaw=angle)
  B('Champagne',xx-.212*sin(a),yy+.212*cos(a),2.078,.051,.015,2.29,.006,yaw=angle)
for y in [-11.66,-8.78,-5.25,4.9,7.43]:
 window_rib(y)
 for mat,x,z,dx,dy,dz,r in [('Graphite',2.989,3.986,.655,.572,.012,.078),('Champagne',2.989,3.976,.636,.55,.011,.068),('Ivory',2.994,3.951,.624,.54,.045,.065),('Graphite',3.016,3.926,.576,.473,.01,.041)]:
  B(mat,x,y,z,dx,dy,dz,r,e=.005)
 for s in [-1,1]:
  socket_head((2.743,y+s*.224,3.929),(0,0,-1),.006)
