"""Ravine habitat. The tall buildings grow in linked vertical neighbourhoods.
Each drum widens in unequal steps below a shared roof garden. Metres.
"""
def habitat(x,y,r,top):
 g=random.Random(x*5341+y)
 f=g.uniform
 bearing=math.atan2(y,x)
 # Each shoulder is a complete stack reaching down to the gorge floor.
 # Tangential offsets preserve recesses and slices of sky from both panes.
 floors=3.74
 major=(x==318)
 sections=[(0,0,.52,0),(-.07,-.44,.348,7),(.14,.52,.31,12),
           (-.24,.75,.285,23),(-.38,-.71,.33,31),(-.52,.11,.319,17),
           (-.78,-.34,.253,42),(-.13,1.03,.291,51)]
 if not major:sections=sections[:g.randint(4,7)]
 mirror=g.choice([-1,1])
 for idx,(rad,side,w,offset) in enumerate(sections):
  a=bearing+f(-.13,.13)
  X=x+r*(rad*cos(a)-mirror*side*sin(a))
  Y=y+r*(rad*sin(a)+mirror*side*cos(a))
  H=top-floors*round(offset*f(.71,1.14))
  radius=r*w*f(.9,1.08)
  phase=f(0,tau)
  n=32 if idx==0 else 22
  steps=[0]
  while H-steps[-1]*floors>-205:steps.append(steps[-1]+g.randint(5,13))
  depth=f(.08,.168)
  def profile(j,level,extension=0):
   t=tau*j/n
   rr=level*(1+depth*sin(3*t+phase)+.044*sin(5*t-phase)+.06*cos(t+phase))+extension
   return (X+rr*cos(t),Y+rr*sin(t))
  def strip(mat,z1,z2,d1,d2,offset=0,span=0):
   b=batches[mat];prior=None
   for i in range(n+1):
    j=(offset+i)%n
    uv=i*round(tau*d2/3.5)/n
    pair=[b.point((*profile(j,d),z),(uv,v)) for z,d,v in ((z1,d1,0),(z2,d2,span))]
    if prior:b.face(prior[0],*pair,prior[1],smooth=True)
    prior=pair
  # Thin fluted crown and the exposed service masts.
  for k in range(3 if idx==0 else 1):
   round_column('Rib',X,Y,H+5*k,radius*(.61-.13*k),5.17,radius*(.56-.13*k),12)
  if idx<=2:
   for j in range(6 if idx==0 else 3):
    t=2.4*j
    X0=X+radius*.27*cos(t);Y0=Y+radius*.27*sin(t)
    end=H+f(15,43)+7*(idx==0)
    tube('Slab',(X0,Y0,H),(X0,Y0,end),.56,.17,7)
    if j%3==0:round_column('Amber',X0,Y0,end,.32,.71,n=6)
  prev=radius*.52
  for j,num in enumerate(steps):
   z=H-num*floors
   bottom=H-steps[j+1]*floors if j+1<len(steps) else -355.
   # Middle storeys fan out toward light. Recessed service floors form dark necks.
   d=radius*(.72+.21*min(3,j)+.095*sin(phase+j*1.46)+.08*math.sin(j*.7))
   if idx==0 and j==0:d*=.87
   strip('Atrium',bottom,z-.78,d*1.014,d,idx,round((z-bottom)/floors))
   strip('Rib',z-.78,z-.13,d,d+.49)
   strip('Slab',z-.13,z,d+.49,d+.49)
   strip('Rib',z,z,d+.49,max(.5,min(prev,d)*.68))
   # Real intermediate balcony slabs, local vertical piers and shadow gaps.
   if z>-132:
    for k in range(2,round((z-bottom)/floors)-1,3 if idx==0 else 4):
     dz=z-k*floors
     strip('Rib',dz-.57,dz,d+.63,d+.81)
    for k in range(0,n,4 if idx==0 else 5):
     px,py=profile(k,d,.17)
     qx,qy=profile(k,d*1.014,.17)
     tube('Slab',(px,py,z),(qx,qy,bottom),.39,.58,6)
   # Projecting skygardens on one flank, with tapered load-bearing struts.
   if z>-127 and (j==0 or g.random()<.59):
    angle=bearing+pi+f(-1.41,1.41)
    reach=d*f(.74,1.04)
    tx=X+cos(angle)*reach;ty=Y+sin(angle)*reach
    rr=d*f(.39,.83)
    round_column('Rib',tx,ty,z-3.66,rr*.69,3.6,rr,18)
    round_column('Shade',tx,ty,z-.14,rr,.62,rr*1.009,18)
    for k in range(3):
     t=angle+(k-1)*.82
     tube('Slab',(X+.7*d*cos(angle),Y+.7*d*sin(angle),z-11.6),(tx+.87*rr*cos(t),ty+.87*rr*sin(t),z-1),.59,1.17,6)
    for k in range(14):
     t=angle+f(-1.56,1.56)
     px=tx+rr*.94*cos(t);py=ty+rr*.94*sin(t)
     crown(px,py,z+1.2,f(1.4,3.25),f(2,4.4))
     if k%4==0:spill(px,py,z+1,f(4,13),f(.55,1.41))
     if k%6==0 and rr>5:orchard(px,py,z+.31,f(4,8))
   prev=d*1.014
