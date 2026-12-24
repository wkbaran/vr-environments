"""Final upholstery layer for reading.py --tailor. Dimensions in metres."""
# The tea bench remains fixed. The two original daybed pillows were joined
# to this mesh and the mattress welt respectively.
B('Throw',-2.5,2.28,.34,.813,.58,.12,.049,.024)
def pad(cx,cy,z,w,d,h,r):
 b=batches['Cushion']
 last=None
 # Ease into the crown in small steps. Keep the long front edge straight.
 for inset,dz in [(.024,0),(.011,.004),(.004,.012),(.001,.021),
                  (0,h*.46),(.001,h-.026),(.005,h-.017),(.014,h-.011),
                  (.026,h-.007),(.048,h-.003),(.069,h)]:
  pts=rect(w-2*inset,d-2*inset,max(.006,r-inset),10)
  row=[b.point((cx+u,cy+v,z+dz)) for u,v in pts]
  if last:b.connect(last,row)
  else:b.face(*row[::-1])
  if dz in (.021,h-.026):
   path_tube('Piping',[(cx+u,cy+v,z+dz) for u,v in pts],.0026,8,True)
  last=row
 b.face(*last)
pad(-.465,-.325,.371,.61,2.53,zpad-.371,.052)
# Flat timber apron behind the cloth seat. Recess under the proud rail,
# meet the pad on its rear edge and bury the upper end by 8 mm.
B('Timber',-.105,-.325,.373,.155,2.524,.217,.006,.0025)
# Tideglass lumbar pattern. Geometry carries the fold and the seam shadow.
bol=batches['Pillow']
last=None
for i in range(49):
 t=i/48;z=.32*(t-.5);row=[]
 for j in range(96):
  a=tau*j/96
  def power(v,e):return math.copysign(abs(v)**e,v)
  q=2*t-1
  k=(1-(.993*q)**4)**.31
  gather=1-.045*(q**4)*sin(19*a+4*q)**2-.042*math.exp(-((cos(a))/.085)**2)
  X=.104*power(cos(a),.73)*k*gather-.019*q
  Y=.20*power(sin(a),.73)*k**.66*gather
  # Blind stitched edge, shallow gathers toward the two end caps.
  X*=1-.053*math.exp(-((abs(sin(a))-.991)/.009)**2)
  Y*=1+.022*q*sin(5*a+1.4)
  # Two cloth panels meet on the narrow edge. Follow the rolls without
  # splitting the quilt pattern at each change of dominant face normal.
  side=abs(cos(a))**.73
  U=Y*(1+.28*(1-side)+.28*q**6)
  V=z*(1+.38*q**6*side+.18*q**4*(1-side))
  row.append(bol.point((X,Y,z),(U,-V)))
 if last:bol.connect(last,row)
 else:bol.face(*row[::-1])
 last=row
bol.face(*last)
