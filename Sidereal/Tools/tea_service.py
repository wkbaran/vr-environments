"""Celadon service. Lathe profiles in mm, translated into berth coordinates."""
def make_service():
 def lathe(key,x,y,z,profile,n=112,passes=2):
  # Corner cutting on a closed-ended section. Planar end rings keep the
  # broad tray and lid surfaces free of interpolation across a fan.
  for _ in range(passes):
   profile=[profile[0]]+[(r*.75+s*.25,h*.75+t*.25) for a,b in zip(profile,profile[1:]) for (r,h),(s,t) in ((a,b),(b,a))]+[profile[-1]]
  mesh=batches[key]
  prior=None
  for r,h in profile:
   row=[mesh.point((x+r*.001*cos(tau*i/n),y+r*.001*sin(tau*i/n),z+h*.001)) for i in range(n)]
   if prior is None:mesh.face(*row[::-1])
   else:mesh.connect(prior,row)
   prior=row
  mesh.face(*prior)
 def pinstripe(x,y,z,r,thickness,n=180):
  b=batches['Inlay'];prev=None
  for i in range(11):
   q=tau*i/10
   row=[b.point((x+(r+thickness*cos(q))*cos(j*tau/n),y+(r+thickness*cos(q))*sin(j*tau/n),z+thickness*sin(q))) for j in range(n)]
   if prev:b.connect(prev,row)
   prev=row
 # Satin, turned walnut. Single flush inlay at the rise of the rim.
 lathe('Tray',-.162,.055,.44,[(140,0),(173,0),(187,2),(194,8),(195,14),(194,16),(190,17),(186,15),(184,9),(179,9),(163,9)],192)
 pinstripe(-.162,.055,.449,.177,.00048)
 x,y=-.105,.077
 lathe('Pot',x,y,.449,[(33,0),(45,0),(45,6),(48,9),(65,16),(79,31),(85,49),(84,65),(76,80),(66,91),(52,99),(49,104),(50,109),(47,110),(42,110)],144,3)
 # Copper lid and knob share the Pot slot. The shader masks them by position.
 lathe('Pot',x,y,.558,[(40,0),(47,0),(51,1),(51,3),(47,5),(35,10),(21,13),(10,14),(7,16),(7,19),(12,22),(12,25),(8,28),(3,28)],112,2)
 pinstripe(x,y,.5596,.0509,.00072,128)
 # A continuous elliptical swept handle, with both ends set into the body.
 b=batches['Tray'];prev=None
 for i in range(85):
  a=-2.23+4.46*i/84
  pos=Vector((x+.069+.062*cos(a),y,.510+.044*sin(a)))
  N=Vector((.044*cos(a),0,.062*sin(a))).normalized()
  w=.0055+.002*(abs(a)/2.23)**5
  row=[b.point(pos+w*(N*cos(tau*j/28)+Vector((0,1,0))*sin(tau*j/28))) for j in range(28)]
  if prev:b.connect(prev,row)
  prev=row
 sp=batches['Pot'];last=None
 # Round the pouring lip over the edge, then carry the bore inside.
 for i in range(66):
  t=min(i,56)/56
  if i>61:t=1-(i-61)*.016
  # Broader foot with a continuous taper through the shoulder. Turn the lip up.
  center=Vector((x,y-.056-.090*t,.494+.083*t**1.62))
  axis=Vector((0,-.090,.13446*t**.62)).normalized()
  v=Vector((1,0,0));w=axis.cross(v)
  r=.0116+.0164*(1-t)**1.14
  if i>56:
   a=min(i-56,5)*pi/5
   center+=axis*(.00145*sin(a))
   r=.01015+.00145*cos(a)
  row=[sp.point(center+r*(v*cos(j*tau/72)+w*sin(j*tau/72))) for j in range(72)]
  if last:sp.connect(last,row)
  last=row
 tube('Seal',center-axis*.003,center,.00875,.00875,n=64)
 for x,y in [(-.257,.118),(-.225,-.021)]:
  lathe('Tray',x,y,.449,[(37,0),(47,0),(56,3),(59,7),(58,9),(54,10),(43,6),(32,5),(24,5)],96)
  lathe('Pot',x,y,.454,[(19,0),(26,0),(26,5),(30,8),(37,13),(40,21),(41.5,34),(43,66),(42.7,69),(41.3,70),(39.7,69.5),(39,68),(38.55,56),(37,32),(35,20),(29,12),(23,10),(16,10)],120)
  # Contact angle at the wet rim. Ring winding faces up, including the outer lip.
  b=batches['Tea'];prev=None
  for rad,h in [(26,0),(32,0),(35,0),(36,.036),(37,.145),(37.65,.34),(38.16,.66),(38.51,1.03),(38.86,1.58)]:
   row=[b.point((x+.001*rad*cos(tau*i/120),y+.001*rad*sin(tau*i/120),.510+.001*h)) for i in range(120)]
   if prev:b.connect(row,prev)
   else:b.face(*row)
   prev=row
make_service()
