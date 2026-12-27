"""Called by Blender through Tools/littoral.py -- --slope. Metres, +Y seaward.
Loft the exposed grass banks from their inland shoulder out to the intertidal bench.
"""
from mathutils import noise
from math import exp
noise.seed_set(823)
g.seed(9283)
bank=Batch('SM_Banks');bank.light=[]
rocks=Batch('SM_Talus');garden=Batch('SM_Thrift')
units=json.loads((art/'villa_layout.json').read_text())
def clear(x,y,z):
 for cx,cy,cz,az,l,d,h,style in units:
  dx=x-cx;dy=y-cy
  if cz-.95<z<cz+h+(1 if style==1 else 4.6) and abs(dx*cos(az)+dy*sin(az))<l*.5+.51 and abs(-dx*sin(az)+dy*cos(az))<d*.5+.47:return False
 return True
def n(x,y,z):return noise.noise(V((x,y,z)),noise_basis='PERLIN_NEW')
def curve1(x,controls):
 for a,b in zip(controls,controls[1:]):
  if x<=b[0]:
   t=max(0,min(1,(x-a[0])/(b[0]-a[0])))
   t=t*t*(3-2*t)
   return [u+(v-u)*t for u,v in zip(a[1:],b[1:])]
 return controls[-1][1:]
# x, shoreward back edge, elevation there, outer surf edge
points=[(9,-22,-6,-8),(16,-13,1.2,-3.42),(21,-12,1.5,1.42),(25,-11,1.86,4.21),(31,-10,1.35,4.07),(36,-10,1.17,8.61),(41,-7,.59,9.29),(48,-6,1.76,11.8),(56,-6,2.14,12.6),(61,-5,.74,11.15),(70,-2,.69,14.23),(76,-1,.59,14.19),(82,3,-.73,18.6),(92,5,-3.29,23.59),(98,3,-4.26,23.66),(108,-4,-4,13.3),(116,-13,-8.4,5)]
def meadow(x,t):
 back,z0,toe=curve1(x,points)
 # Tapered spurs carry the two low abutments down to the wave-cut bench.
 cove=exp(-((x-units[4][0])/7.8)**4)
 point=exp(-((x-93.3)/8.52)**4)
 toe+=4.57*cove+5.33*point
 ripple=n(.205*x,1.21*t,.23)+.53*n(.49*x,2.44*t,2)+.19*n(1.32*x,t*8.17,3.19)
 tooth=n(x*.92,t*4.38,.08)+.53*n(x*3.17,t*11.4,1.36)
 b=smooth(.66,.94,t)
 y=back+(toe-back)*t + (.61+1.23*t)*ripple+(1.28*tooth)*b
 z=z0+(-8.57-z0)*t-.52*t*t-4.36*smooth(.88,1.,t)+.86*ripple+.11*tooth+.79*b*tooth
 z+=(2.39*cove+1.72*point)*smooth(.16,.59,t)*(1.-smooth(.68,.935,t))
 return vector(x,y,z)
# Separate rock shoulders unite at the original cliff. The upper ledges support
# the satellite rooms. The distant promontory steps down into the Atlantic.
hill=[(18,-22,-5),(23,-15,6.6),(27,-13.1,8.12),(31,-12,8.5),(34,-9,9),(39,-8,8.52),(44,-8.1,9.58),(49,-10.7,14.68),(53,-10.3,20.53),(57,-9.6,19.45),(61,-8.43,11.21),(67,-6,5),(77,-14,-4)]
cape=[(114,-10,9),(126,8,34),(136,20,53),(146,28,66),(153,36,56),(159,44,43),(168,56,42),(179,67,44),(187,68,40),(193,58,28),(198,16,6),(201,-14,-8)]
def wall(x,t,profile,distant):
 front,top=curve1(x,profile)
 gain=2.66 if distant else .78
 z=top-(top+13.6)*t
 joint=n(.21*x,.076*z,1.15)+.42*n(x*.69,z*.09,2.28)+.16*n(x*1.7,.44*z,.47)
 cliff=n(.076*x,.059*z,1.88)
 y=front+gain*(1.01*joint+.99*cliff)+(.12 if distant else .24)*(top-z)
 y-=gain*9.8*(1-smooth(0,.27,t))
 if distant:y-=12.*smooth(184,201,x)+14.*smooth(22.,46.,z)*(1.-smooth(156,177,x))
 if distant:
  z+=4.28*exp(-((x-183)/10.4)**2)*(1.-smooth(.08,.48,t))
  # Erode the upper cliff behind the unchanged wave-cut toe. Rock scans
  # use this same function so their roots follow the new concave shoulder.
  cut=.376*max(0.,z+5.)+3.55*(1.-smooth(18.,33.,z))
  y-=smooth(144.,171.,x)*(1.-smooth(190.,198.,x))*smooth(-6.,1.,z)*cut
 return vector(x,y,z+gain*(.249*joint+.55*cliff))
def add_surface(fn,lo,hi,rows,cols,kind):
 prev=None
 for i in range(rows+1):
  row=[]
  for j in range(cols+1):
   a=i/rows;t=j/cols
   x=lo+(hi-lo)*a
   if 0<i<rows:x+=U(-.21,.21)*(hi-lo)/rows
   if 0<j<cols:t+=U(-.17,.17)/cols
   q=fn(x,t)
   # Seal the uphill seam and the two ends below the adjoining rock.
   if j==0:q.y+=13;q.z-=4.2
   if i in (0,rows):q.y+=9;q.z-=9
   row.append(bank.add(q,.36+x*.001,t*.24))
   light=.50+.15*n(.42*x,t*5.42,3.7)+.1*n(x*.89,t*13.,4)
   if kind=='grass':light+=.148-.12*t
   bank.light.append((light,.09+.11*light))
   if i and j:bank.f.append((prev[j-1],prev[j],row[j],row[j-1]))
  prev=row
add_surface(meadow,9,116,464,78,'grass')
add_surface(lambda x,t:wall(x,t,hill,False),18,77,201,77,'high')
add_surface(lambda x,t:wall(x,t,cape,True),114,201,142,96,'cape')
for j in range(426):
 x=U(17,105);t=U(.755,.997)
 a=meadow(x,t);size=U(.78,3.74)*(.72+.65*(t-.755)/.242)
 a.z-=.31
 stone(a,size,U(.44,.84),U(-.43,.36),U(-.53,.26))
for j in range(155):
 far=j%3==0
 x=U(129,186) if far else U(32,64)
 a=wall(x,U(.18,.84),cape if far else hill,far)
 if not clear(a.x,-a.y,a.z):continue
 size=U(2.8,8.4) if far else U(.72,2.32)
 stone(a,size,U(.59,1.16),U(-.55,.04),U(-.62,.12))
for j in range(1160):
 x=U(17,93)
 if j%5==0:a=wall(U(33,62),U(.21,.67),hill,False)
 else:a=meadow(x,U(.067,.829))
 if not clear(a.x,-a.y,a.z) or a.z<-8.85:continue
 a.z-=.056
 for m in range(2):
  s=U(.19,.91)*(.59+.62*smooth(-8.,-2.,a.z))
  tuft(a+V((U(-.27,.27),U(-.13,.13),0)),s,g.randint(6,10))
 if j%9==0 and a.z>-5:trail(a,U(.42,1.53),-1.5)
# Keep the established tidal contours. The spine rises inland of the inhabited
# decks, stepping seaward under the ring to conceal the base of the shaft.
spine=[(124,-29,34),(139,-11,71),(148,2,86),(157,12,108),(164,17,103),
       (171,18,99),(178,24,91),(186,28,89),(194,32,83),(201,37,78),
       (207,36,72),(216,13,52),(226,-21,19)]
def abutment(x,t):
 front,top=curve1(x,spine)
 z=top-(top-4.)*t
 # Follow the inclined bluff down from the neck. Turn the crest back
 # inland above the shaft, leaving the outer galleries cantilevered.
 buttress=exp(-((x-197.)/19.)**4)
 y=front+.34*(top-z)+buttress*(8.2+1.9*smooth(57.,70.,z))
 y+=2.7*exp(-((x-184.)/11.)**2-((z-43.)/12.)**2)
 y-=15.*(1.-smooth(0.,.12,t))+29.*smooth(.58,1.,t)
 crack=n(.34*x+.031*z,.06*z,3.27)+.44*n(.91*x,.15*z,.87)
 block=n(.095*x,.072*z,3.5)
 return vector(x,y+2.2*crack+2.94*block,z+1.95*block+.65*crack)
add_surface(abutment,124,226,203,126,'spine')
# Adjacent summits, with the nearer spur standing clear of the next saddle.
def ridge(x,t):
 front,top=curve1(x,[(81,-49,29),(94,-31,71),(101,-24,75),(106,-23,64),
                     (113,-18,66),(122,-16,86),(130,-13,83),(139,-12,69),
                     (151,-19,49),(163,-38,28)])
 z=top-(top-9.)*t
 y=front+.30*(top-z)-12.*(1.-smooth(0.,.12,t))
 p=n(.21*x,.044*z,2.3)+.32*n(.71*x,.22*z,2.8)
 return vector(x,y+2.75*p,z+2.3*n(.12*x,.065*z,4.)+.69*p)
add_surface(ridge,81,163,131,93,'ridge')
exec((root/'Tools/reach.py').read_text(encoding='utf-8-sig'))
for batch in (bank,rocks,garden):batch.save()
