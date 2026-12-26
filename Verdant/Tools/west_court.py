"""A compact residential court between the low orchard and the western spire."""
def west_court():
 angle=math.radians(-49.2)
 distance=149.
 def at(a,b,z):
  return ((distance+a)*cos(angle)-b*sin(angle),(distance+a)*sin(angle)+b*cos(angle),z)
 def band(mat,a,b,z,w,d,h,scale=1.):
  m=batches[mat]
  points=rect(w,d,.32*min(w,d),5)
  prev=None;along=0;cap=[]
  for i,(x,y) in enumerate(points+[points[0]]):
   if i:along+=math.dist(points[i-1],(x,y))
   pair=[m.point(at(a+x*t,b+y*t,z+u),(along/3.21+.13*b,(z+u)/3.74)) for u,t in ((0,scale),(h,1))]
   if prev:m.face(prev[0],pair[0],pair[1],prev[1],smooth=True)
   if i<len(points):cap.append(pair[1])
   prev=pair
  if mat!='Atrium':m.face(*cap)
 g=random.Random(9057)
 def court(a,b,z,w,d,tall=False):
  band('Rib',a,b,z-2.6,w,d,2.24,.69)
  band('Slab',a,b,z-.36,w+.32,d+.32,.63)
  band('Rib',a,b,z+.27,w-.71,d-.71,.63)
  for i,(x,y) in enumerate(rect(w*.91,d*.92,min(w,d)*.3,6)):
   pt=at(a+x,b+y,z+1.18)
   crown(*pt,g.uniform(1.4,2.4),g.uniform(1.38,3.2))
   if i%4==1:spill(*pt,g.uniform(1.3,5.2),g.uniform(.31,.92))
  for u,v in ((-.39,-.22),(-.37,.17),(.2,.31)):
   garden_points.append(('west',at(a+w*u,b+d*v,z+.9),'normal'))
  if tall:
   for tip in (-.28,.19):orchard(*at(a,b+d*tip,z+.59),g.uniform(4.6,7.8))
 # Interlocking wings step away from the high side of the crown. One floor every 3.74 m.
 for a,b,w,d,stories in [(2,-3,16,15,9),(-3,6,14,11,7),(1,-11,11,8,5),(-6,-3,12,14,3),(4,11,14,11,0)]:
  roof=stories*3.74
  band('Atrium',a,b,-351.56,w,d,roof+351.56)
  for i in range(stories-1,-92,-1):
   if i<-17 and i%5:continue
   band('Slab' if i%5==0 else 'Rib',a,b,i*3.74-.31,w+.83,d+.83,.43 if i%5 else .71)
  for side in (-1,1):
   band('Rib',a-.495*w,b+d*.197*side,-345,.68,.58,roof+345.35)
  court(a,b,roof,w+1.8,d+2.3,stories in (9,5))
 for a,b,floor in [(-7,10,2),(-7,-10,-2),(-9,2,-7),(-5,9,-13),(-6,-9,-18)]:
  court(a,b,3.74*floor,15,16,True)
  for v in (-4,4):
   tube('Rib',at(a+5,b+v*.58,3.74*floor-15),at(a-5,b+v,3.74*floor-1.4),1.15,.65,8)
 # Recessed rooms on the exposed flats, set just clear of the dark glazing.
 for a,b,w,storeys in [(2,-3,16,[(8,-1.5),(7,1.7),(5,-1.6),(4,1.8)]),
                       (-3,6,14,[(6,.9),(5,-1.1),(4,.85),(2,-.77)]),
                       (1,-11,11,[(4,-.34),(3,.23)]),(-6,-3,12,[(2,.57),(1,-.91)])]:
  m=batches['Suite']
  for floor,offset in storeys:
   z=floor*3.74+.68
   row=[m.point(at(a-w*.5-.06,b+offset+(u-.5)*1.97,z+v*2.36),(u,v))
        for u,v in [(0,0),(0,1),(1,1),(1,0)]]
   m.face(*row)
west_court()
