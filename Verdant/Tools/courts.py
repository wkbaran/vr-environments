"""Small apartment blocks in the ravine. Units are metres.
All sites share a floor height but have independent massing and plantings.
"""
def court_block(x,y,R,H,style):
 g=random.Random(71141+int(x*41+y))
 f=g.uniform
 theta=math.atan2(y,x)
 sign=g.choice([-1,1])
 def at(a,b,z):
  return x+a*cos(theta)-b*sin(theta),y+a*sin(theta)+b*cos(theta),z
 # Offset wing, floor setback, depth, frontage and orientation.
 plans=[
  [(0,-.24,0,.62,.51,.18),(-.19,.46,6,.51,.36,-.27),(-.46,.04,15,.29,.44,.12)],
  [(.03,.17,0,.72,.72,.04),(-.37,-.54,11,.37,.42,.58)],
  [(0,-.49,0,.48,.38,.08),(.09,.46,3,.54,.36,-.09),(-.32,0,12,.42,.76,.04)],
  [(.19,-.21,0,.49,.61,.42),(-.15,.16,5,.57,.61,.37),(-.45,.43,10,.43,.52,.24)],
  [(.02,.11,0,.74,.56,-.56),(-.18,-.36,5,.61,.45,-.04),(.29,.59,16,.52,.34,.27)]]
 state=plants.getstate(),architecture.getstate()
 plants.seed(8603+x);architecture.seed(4421+y)
 try:
  for wing,(a,b,steps,d,w,yaw) in enumerate(plans[style]):
   top=H-steps*3.74; a*=R;b*=R*sign;d*=R;w*=R
   n=24 if wing==0 else 16
   phase=f(0,tau)
   power=[.59,.94,.62,.76,.88][style]
   def outline(t,z,gap=0):
    def signed(v):return math.copysign(abs(v)**power,v)
    wave=(.112 if style in (1,4) else .045)*sin(3*t+phase)
    swell=1+.19*min(1,max(0,(top-z)/153))+wave
    u=signed(cos(t))*(d*swell+gap)
    v=signed(sin(t))*(w*swell+gap)
    return at(a+u*cos(yaw)-v*sin(yaw),b+v*cos(yaw)+u*sin(yaw),z)
   def belt(mat,lo,hi,r0,r1,cap=False):
    m=batches[mat]
    last=None;ring=[]
    for j in range(n+1):
     ang=tau*(j%n)/n
     u=round(pi*(w+d)/3.24)*j/n+phase
     pair=[m.point(outline(ang,z,k),(u,(z-top)/3.74)) for z,k in ((lo,r0),(hi,r1))]
     if last:m.face(last[0],pair[0],pair[1],last[1],smooth=True)
     if j<n:ring.append(pair[1])
     last=pair
    if cap:m.face(*ring)
   def trim(lo,high,gap,start,count,mode):
    m=batches['CrownLight']
    for i in range(start,start+count):
     t=tau*i/n;t1=tau*(i+1)/n
     m.face(*(m.point(outline(q,z,gap),(mode+u,v)) for q,z,u,v in
       [(t,lo,0,0),(t1,lo,1,0),(t1,high,1,1),(t,high,0,1)]))
   # Break the vertical span only at planted floors and service levels.
   levels=[top]
   while levels[-1]>-166:levels.append(levels[-1]-g.choice([4,6,8,11,13])*3.74)
   levels.append(-363.)
   for j,(hi,lo) in enumerate(zip(levels,levels[1:])):
    belt('Atrium',lo,hi,0,0)
    garden=j==0 or (j==1 and wing==0) or (j%3==2 and wing==style%2)
    gap=f(1.3,2.4) if garden else f(.46,.87)
    belt('Rib',hi-1.86 if garden else hi-.71,hi-.16,.06,gap)
    belt('Slab',hi-.16,hi+.22,gap+.07,gap+.07,True)
    if garden:
     garden_vine(outline(pi+.24*sin(wing+hi),hi,gap-.25),.69)
     belt('Rib',hi+.2,hi+.78,gap-.25,gap-.25,j==0)
     # Short glowing canopy edges, punctuated by dark stair cores.
     start=round(n*f(.29,.5))
     if g.random()<.69: trim(hi-1.04,hi-.78,gap*.73,start,g.randint(2,5),8)
     for k in range(g.randint(1,3)):
      t0=g.randrange(n//4,n*3//4)
      trim(hi-3.18,hi-1.56,.14,t0,1,6)
     for k in range(n):
      t=tau*k/n
      if sin(t*2+phase+j*.8)<-.43 or (j and cos(t)>.4):continue
      pt=outline(t,hi+.95,gap-.66)
      crown(*pt,f(1.14,2.41),f(1.79,3.52))
      if k%4==2:spill(*outline(t,hi+.78,gap),f(2.,8.),.63)
   # Shallow buttresses at garden setbacks, with short local window
   # divisions. Keep the planted roof and window lighting streams intact.
   for k in range(0,n,2 if style in (0,3) else 3):
    t=tau*k/n
    for delta in ([0,.074] if k%4==0 else [0]):
     f(.2,1.5)
    for j,(hi,lo) in enumerate(zip(levels,levels[1:-1])):
     planted=j==0 or (j==1 and wing==0) or (j%3==2 and wing==style%2)
     if planted and (k+wing+j)%3:
      tube('Rib',outline(t,hi-6.7,-.46),outline(t,hi-.57,.86),.28,.69,n=7)
     if (k+3*wing+style+2*j)%5==1 and hi-lo<32:
      tube('Rib',outline(t,lo+.13,.012),outline(t,hi-.5,.012),.16,.22,n=5)
   # Planted roof before the penthouse entrance. A dark half remains between wings.
   for j,t in enumerate((2.19,2.72,3.5,3.94)):
    if wing and j==1:continue
    garden_points.append(('court',outline(t,top+.78,-.14*min(w,d)),'normal' if j%2 else 'high'))
   # A screened penthouse, half buried in a grove or raised as a lantern.
   X,Y,Z=at(a+.12*d,b-.19*w,top+.64)
   height=f(3.4,5.4) if wing or style in (1,3) else f(6.,10.)
   rad=min(w,d)*f(.32,.56)
   round_column('Core',X,Y,Z,rad,height,n=14)
   round_column('Rib',X,Y,Z+height,rad+1,.64,n=14)
   if (wing+style)%3!=0:
    arc('Amber',X,Y,Z+height-2.17,rad+.07,1.47,theta+2.3,theta+4.1,9)
   if not wing and style in (0,4):
    for i in range(2):
     h=height+f(5,13)
     tube('Slab',(X,Y+i,Z+height),(X,Y+i,Z+h),.25,.09,6)
   for k in range(2 if wing else 4):
    t=phase+k*2.38
    P=outline(t,top+.72,-.22*min(w,d))
    if k<1+(style in (1,3)):orchard(*P,f(4.1,8.9))
    else:crown(*P,f(2,4),f(4,7))
   # Windbreaks, roof planters and asymmetric tree clumps soften the lift housings.
   grow=random.Random(313*int(x)+wing)
   old=plants.getstate()
   for j in range(11 if wing else 17):
    angle=phase+2.4*j
    gap=-min(w,d)*grow.uniform(.08,.45)
    P=outline(angle,top+1.62,gap)
    crown(*P,grow.uniform(1.5,2.69),grow.uniform(2.5,5.5))
    if j<6:
     t=angle
     crown(X+.84*rad*cos(t),Y+.84*rad*sin(t),Z+height+1.,1.88,2.67)
   plants.setstate(old)
   for i in range(4):
    A=theta+1.76+.71*i
    tube('Rib',(X+rad*cos(A),Y+rad*sin(A),Z),(X+rad*cos(A),Y+rad*sin(A),Z+height+.64),.24,n=6)
  if style==2:
   # A narrow planted bridge between the two separate crowns.
   for drop in (6,10):
    z=H-3.74*drop
    for mat,h,r in [('Rib',0,1.9),('Core',1.72,1.52),('Slab',3.18,1.76)]:
     tube(mat,at(0,-.46*R,z+h),at(0,.46*R,z+h),r,n=8)
    for i in range(5):crown(*at(0,R*(i-2)*.114,z+4.95),1.5,2.54)
 finally:
  plants.setstate(state[0]);architecture.setstate(state[1])

# Curved cloud banks pass behind the courts and in front of the ridgeline.
# Two UV units per band reserve 0..1 for the original low fog.
def drift_banks():
 m=batches['Mist']
 for band,(radius,h,half,lo,hi) in enumerate([(223,28,18,-1.05,1.26),(411,74,48,-1.27,1.54),(657,157,79,-1.49,1.82)]):
  for j in range(45):
   u=j/44
   a=lo+(hi-lo)*u
   d=radius*(1.+.084*sin(3*a+band*1.8))
   z=h+.22*half*sin(4*a-band)
   pair=[m.point((d*cos(a),d*sin(a),z+s*half),(2*(band+1)+u,.5+.5*s)) for s in (-1,1)]
   if j:m.face(prev[0],pair[0],pair[1],prev[1])
   prev=pair
drift_banks()
