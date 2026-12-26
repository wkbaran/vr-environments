"""Verdant interdistrict sky ferry. Metres. The bow points along +Y.
UV0 channels index finishes in shuttle_surface.py. Keep width below 21 m.
"""
def sky_ferry():
 m=batches['Shuttle']
 def skin(a,b,part,count=64,lo=0.,hi=tau):
  prev=None
  for j in range(count+1):
   t=lo+(hi-lo)*j/count
   pair=[m.point(fn(t),(part+.06+.88*j/count,v)) for fn,v in ((a,0),(b,1))]
   if prev:m.face(prev[0],pair[0],pair[1],prev[1],smooth=True)
   prev=pair
 def rod(p,q,r,s,part,n=8):
  A=Vector(p);B=Vector(q);axis=(B-A).normalized()
  u=axis.orthogonal().normalized();v=axis.cross(u)
  skin(lambda t:A+r*(u*cos(t)+v*sin(t)),lambda t:B+s*(u*cos(t)+v*sin(t)),part,n)
 def dome(p,w,d,h,part):
  x,y,z=p
  def ring(a):return lambda t:(x+w*cos(a)*cos(t),y+d*cos(a)*sin(t),z+h*sin(a))
  for a,b in zip((-1.54,-.67,.05,.68),(-.67,.05,.68,1.54)):skin(ring(a),ring(b),part,14)
 def light(p,r,part):
  dome(p,r,r*1.3,r*.72,part)
 def oval(row,x=0):
  z,w,d,y=row[:4]
  return lambda t:Vector((x+w*cos(t)*(1+.16*sin(t)),y+d*sin(t),z))
 def deck(rows,count=64,x=0):
  for A,B in zip(rows,rows[1:]):
   skin(oval(A,x),oval(B,x),B[4],count)
 # Distinct profiles by floor. The sheer line swells at the observation
 # end and a projecting brow shelters the two recessed passenger galleries.
 hull=[(-5.76,.08,.16,-1.,2),(-5.65,1.65,10.6,-1.,2),(-5.37,3.51,15.34,-.9,12),
  (-4.95,4.46,17.44,-.32,1),(-4.74,4.88,18.27,-.12,1),(-4.68,4.92,18.36,-.12,3),
  (-4.51,5.03,18.55,-.08,0),(-4.39,5.04,18.57,-.08,2),(-4.11,4.72,18.11,-.04,1),
  (-3.92,4.62,17.86,0.,2),(-2.28,5.17,18.62,.18,5),(-2.13,5.6,19.2,.28,2),
  (-2.08,5.84,19.54,.3,4),(-1.76,6.06,19.96,.31,1),(-1.59,6.19,20.09,.33,3),
  (-1.19,6.26,20.28,.35,0),(-1.04,6.22,20.27,.35,12),(-.91,5.86,19.74,.33,2),
  (-.74,5.69,19.58,.34,1),(1.16,5.94,19.91,.43,6),(1.27,6.18,20.32,.44,2),
  (1.41,6.64,20.76,.42,1),(1.49,6.71,20.82,.42,4),(1.65,6.74,20.84,.42,3),
  (2.17,6.72,20.74,.43,0),(2.4,6.53,20.56,.46,0),(2.59,6.11,19.88,.5,1),
  (2.71,5.9,19.56,.5,2),(4.53,5.39,18.22,.84,7),(4.65,5.7,18.59,.86,2),
  (4.72,5.92,18.9,.91,4),(4.84,5.93,18.92,.91,3),(5.08,5.86,18.8,.91,1),
  (5.29,5.71,18.37,.86,1),(5.77,5.22,17.21,.81,0),(6.28,4.29,14.7,.79,0),
  (6.65,3.17,12.56,.77,0),(6.78,2.1,10.87,.77,1),(6.83,.03,.1,.77,2)]
 deck(hull,80)
 # Recessed frames, metal boarding jambs and narrow projecting sills.
 for A,B in zip(hull,hull[1:]):
  if B[4] not in (5,6,7):continue
  a,b=oval(A),oval(B)
  for j in range(40):
   t=j*tau/40
   direction=Vector((cos(t),.35*sin(t),0)).normalized()
   wide=j%5==0 or j in (24,36)
   r=.133 if wide else .044
   p=a(t)+direction*(r*.53);q=b(t)+direction*(r*.57)
   rod(p,q,r,r*.93,1 if wide else 12,6)
   if wide:rod(p+direction*r,q+direction*r,.025,.024,3,5)
  # Return glazing to the deck. Narrow external rail segments along the two lounges.
  if B[4]!=5:
   for s in (0,pi):
    for start,end in [(-.53,.15),(.21,.82)]:
     old=None
     for j in range(13):
      t=s+start+(end-start)*j/12
      outward=Vector((cos(t),.36*sin(t),0)).normalized()
      foot=a(t)+outward*.24
      top=foot.lerp(b(t)+outward*.31,.32)
      if j%3==0:rod(foot-Vector((0,0,.17)),top,.046,.031,12,5)
      if old:rod(old,top,.034,.034,3,5)
      old=top
 # The bridge and a recessed observation gondola under the bow.
 bridge=[(5.65,2.32,5.4,10,1),(6.39,2.93,5.76,9.9,1),(6.52,2.92,5.8,9.9,3),
         (6.62,2.75,5.52,9.9,2),(7.52,2.39,4.97,9.8,8),(7.62,2.51,5.12,9.84,1),
         (7.78,2.4,4.97,9.8,0),(8.02,1.27,2.88,9.1,0),(8.08,.1,.19,9.1,1)]
 deck(bridge,40)
 for j in range(14):
  t=j*tau/14
  rod(oval(bridge[3])(t),oval(bridge[4])(t),.064,.072,12,6)
 deck([(-6.81,.08,.12,7.,2),(-6.51,1.45,3.47,7.,0),(-6.43,1.6,3.76,7.,3),
       (-5.82,1.92,4.23,7.,8),(-5.59,2.2,4.57,7.,1),(-5.14,2.51,5.17,7.,2)],36)
 # Dorsal heat exchangers, radomes and two swept communications blades.
 deck([(6.48,1.82,6.37,-2.8,2),(6.94,1.66,5.98,-2.8,1),
       (7.04,1.55,5.85,-2.8,12),(7.06,.08,.1,-2.8,2)],36)
 for j in range(14):
  y=-7.49+.7*j;w=1.41*math.sqrt(1-((y+2.8)/5.85)**2)
  rod((-w,y,7.02),(w,y,7.02),.127,.127,12 if j%4 else 3,6)
 for y,h in [(-9.,8.61),(2.95,8.14)]:
  dome((0,y,6.7),.59,1.26,.58,0)
  rod((0,y,6.93),(0,y-.79,h),.22,.063,12)
  light((0,y-.79,h),.145,9)
 dome((0,9.7,8.02),.5,.9,.34,0)
 for side in (-1,1):
  # Strongly tapered, canted stabilisers. Bronze leading strip and split rudder.
  for z0,z1,x1,cy in [(3.35,9.61,5.44,-20.15),(-3.5,-6.95,4.28,-18.76)]:
   def fin(k):
    w=.75-.61*k;d=5.61-3.95*k
    cx=side*(2.63+(x1-2.63)*k)
    y=-12.53+(cy+12.53)*(1-(1-k)**1.33)
    return lambda t:(cx+w*cos(t)*(1+.29*sin(t)),y+d*sin(t),z0+(z1-z0)*k)
   last=0
   for t,part in [(.18,12),(.23,3),(.42,1),(.6,1),(.77,1),(.8,3),(.9,0),(.94,1),(1.,12)]:
    skin(fin(last),fin(t),part,24)
    last=t
   skin(fin(1.),lambda t:(side*x1+.015*cos(t),cy+.1*sin(t),z1+.018),12,24)
   light((x1*side,cy+.38,z1),.174,9 if side<0 else 10)
  # Faired keel rails, maintenance lockers and landing skids.
  for y in (-9.,-.84,12.):
   x=side*(2.74 if y<9 else 1.96)
   deck([(-6.11,.14,1.87,y,2),(-5.94,.44,2.41,y,12),
         (-5.83,.47,2.43,y,3),(-5.03,.69,2.71,y,1)],20,x)
   for s in (-1,1):rod((x,y+s*1.09,-5.93),(x*.86,y+s*1.39,-6.37),.09,.07,3)
   rod((x*.86,y-1.62,-6.37),(x*.86,y+1.62,-6.37),.119,.119,12)
  rod((side*1.26,-12.8,-5.43),(side*1.26,3.6,-5.7),.135,.16,3)
  # Two sizes of ducted drive. Swept turbine blades behind inlet lips, external
  # strakes, annular exhaust, acoustic liner, service lines and a tapered spinner.
  for aft,cy,length,rad,cx,z in [(True,-11.72,10.1,2.04,7.27,-.66),(False,8.91,5.38,1.32,6.48,-2.58)]:
   x=side*cx
   for h in (-1,1):
    rod((side*3.8,cy+length*.28,z+.73+h*.88),(x,cy+length*.03,z+h*.41),.74,.45,1)
   def at(y,r,t):return Vector((x+rad*r*cos(t),cy+y*length,z-rad*r*sin(t)))
   def loop(y,r):return lambda t:at(y,r,t)
   profile=[(-.55,.54,2),(-.55,.64,12),(-.53,.70,3),(-.46,.73,12),(-.45,.77,3),
            (-.34,.78,2),(-.31,.84,1),(-.28,.88,4),(-.23,.92,1),(-.18,.955,12),
            (-.14,.99,0),(.12,1,0),(.16,1.,3),(.31,.97,1),(.36,.941,12),
            (.4,.925,3),(.46,.891,1),(.49,.85,0),(.50,.75,0),(.46,.71,12),
            (.34,.688,2),(.28,.67,3),(.11,.66,2),(-.51,.53,2),(-.55,.54,3)]
   for a,b in zip(profile,profile[1:]):skin(loop(*a[:2]),loop(*b[:2]),b[2],32)
   for j in range(16):
    t=tau*j/16
    rod(at(-.45,.75,t),at(-.296,.829,t+.035),.047,.076,12,5)
    if j%2==0:
     rod(at(-.18,.97,t),at(.377,.94,t),.086,.046,1,6)
   for y,sign in ((.25,1),(-.43,-1)):
    def blades(t,k):
     r=.17+k*(.518 if sign>0 else .39)
     a=t+sign*.31*k*k
     return (at(y-.021,r,a-.13),at(y+.021,r,a+.12))
    for j in range(13):
     last=None
     for k in (0,.51,1.):
      pts=[m.point(v,(12.13+.6*i,k)) for i,v in enumerate(blades(tau*j/13,k))]
      if last:m.face(*last,*pts[::-1])
      last=pts
    for a,b,c,d,part in [(0,.24,.052,.22,12),(.052,.22,.068,.209,3),(.068,.209,.145,.025,1)]:
     skin(loop(y+a*sign,b),loop(y+c*sign,d),part,16)
   if aft:
    for h in (-1,1):
     t=(0 if side>0 else pi)+h*.45
     rod(at(-.26,.92,t),at(-.13,1.05,t),.07,.09,3)
     rod(at(-.13,1.05,t),at(.12,1.05,t),.09,.09,3)
     rod(at(.12,1.05,t),at(.31,.96,t),.09,.07,3)
    dome((side*9.29,cy,z),.25,.79,.27,12)
    light((side*9.47,cy+.25,z),.163,9 if side<0 else 10)
  for z,y,width in [(1.71,21.03,1.0),(-4.53,17.49,1.42)]:
   dome((side*width,y,z),.34,.56,.255,12)
   light((side*width,y+.415,z),.19,11)
sky_ferry()
