"""Jointed rock, discontinuous shelves, hanging roots. Anchor everything to the same outcrop."""
def escarpment(x,y,z,width,height,angle):
 g=random.Random(int(90*x-137*y))
 f=g.uniform
 b=batches['Chasm']
 for k in range(36):
  lateral=f(-.5,.5)*width
  ledge=math.sin(5.7*lateral/width+1.7)+.5*math.cos(lateral*.71)
  distance=f(.3,4.3)+2.1*ledge
  X=x+lateral*cos(angle)-distance*sin(angle)
  Y=y+lateral*sin(angle)+distance*cos(angle)
  H=z+ledge*2.4+f(-4.,1.2)
  radius=f(1.2,3.4)
  form=[radius*f(.78,1.17) for _ in range(8)]
  old=None
  # Consistent strike and tilted bedding across fractured columns.
  for j in range(14):
   dep=j*height/13
   R=(.82 if j==0 else 1.0)+.11*sin(dep*.43)+.08*sin(dep*.93)+f(-.07,.11)
   row=[]
   for i in range(8):
    a=tau*i/8+.36
    dx=cos(a)*R*form[i];dy=sin(a)*R*form[i]
    row.append(b.point((X+dx+.056*dep,Y+dy-.037*dep,H-dep+.25*dy+.11*dx+f(-.33,.33))))
   if old:b.connect(row,old,False)
   else:b.face(*row)
   old=row
  crown(X,Y,H+.45,radius*1.28,f(1.5,3.2))
  for j in range(g.randint(1,4)):
   a=angle+pi*.5+f(-1.44,1.44)
   xx=X+radius*.81*cos(a);yy=Y+radius*.81*sin(a)
   spill(xx,yy,H+.34,f(2.8,16),f(.49,1.23))
   if j==1:
    point=(xx,yy,H+.28)
    for u in range(9):
     dest=(point[0]+f(-.29,.16),point[1]+f(-.31,.29),point[2]-f(.57,1.79))
     tube('Trunk',point,dest,.102-.009*u,.093-.009*u,5)
     point=dest
# Retain a clear channel beneath the lip of the main cascade.
escarpment(65,47,7.3,5,84,1.45)
escarpment(68,64,8.7,9,72,1.84)
escarpment(42,-47,3,11,88,1.12)
escarpment(26,78,-16,29,78,2.72)
