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
# Short narrow streaks with a proper unwrap, kept entirely outside the room.
rng_rain=random.Random(93851)
for j in range(6600):
 f=rng_rain.uniform
 x=f(1.06,10.5);y=f(-10.6,10.6)
 z=f(0,5.5)
 w=f(.0011,.00245)*(1.+.21*x/10.)
 across=Vector((-y,x+1.25,0)).normalized()
 center=Vector((x,y,z))
 m.face(*(m.point(center+across*(2.*u-1.)*w+Vector((0,0,(v-.5)*.145)),(u,v))
          for u,v in [(0.,0.),(1.,0.),(1.,1.),(0.,1.)]))
