"""World-space rain shells plus wind-sheared drops. Local origin Z = -126 cm."""
m=batches['Drizzle']
# Draw the far bank first. Curved geometry gives both eyes a shared physical depth.
for band,r in [(4,405.),(2,118.)]:
 old=None
 for j in range(81):
  f=j/80
  a=-1.91+f*4.91
  row=[m.point((r*cos(a),r*sin(a),1.26+r*1.76*(v-.5)),(band+f,v)) for v in (0.,1.)]
  if old:m.face(old[0],row[0],row[1],old[1])
  old=row
# UV1 stays constant across both crossed ribbons. The two far arcs use UV0 2..5.
m.paths=[(0.,0.)]*len(m.v)
def ribbon(x,y,z,tag,phase,seed):
 for axis in range(2):
  ids=[]
  for a,b in ((0,0),(1,0),(1,1),(0,1)):
   d=.002*(2*a-1)
   ids.append(m.point((x+axis*d,y+(1-axis)*d,z+1.26+(b-.5)*.05),(tag+6*axis+a,b)))
   m.paths.append((phase,seed))
  m.face(*ids)
# Near garden, midair and ravine. The side sector wraps the glazed return.
for side in (False,True):
 rng_rain=random.Random(93851+int(side)*3127)
 f=rng_rain.uniform
 for count,lo,hi in [(1700,.86,4.8),(2300,4.8,14.),(2900,14.,37.)]:
  for j in range(count):
   d=f(lo,hi)
   if side:x,y=f(-4.6-d,0.),2.05+d
   else:x,y=d,f(-3.-d*1.5,2.05+d)
   ribbon(x,y,f(-2.,5.),0,f(.001,.999),f(.001,.999))
 # Slab lip at 302 cm, deliberately confined to the two planter footprints.
 for i in range(13 if side else 19):
  x,y=(f(-.96,-.22),2.174) if side else (.149,f(-2.62,-1.58))
  phase,seed=f(.001,.999),f(.001,.999)
  for tag in (8,16):ribbon(x,y,3.02,tag,phase,seed)
