"""Local copy of the original Xpedition service, through the cup menisci."""
# Tea geometry from Tideglass perch.py, in the original metre coordinates.
def bead(name,x,y,z,r,s):
 path_tube(name,[(x+r*cos(tau*i/64),y+r*sin(tau*i/64),z) for i in range(64)],s,9,True)
service={k:len(b.v) for k,b in batches.items()}
# Wheel-thrown tea service. Interior walls, rolled lips, separate lids and loops.
def wheel(name,x,y,z,profile):
 b=batches[name];prior=None
 for r,h in profile:
  row=[b.point((x+r*cos(tau*j/64),y+r*sin(tau*j/64),z+h)) for j in range(64)]
  if prior:b.connect(prior,row)
  else:b.face(*row[::-1])
  prior=row
 b.face(*prior)
def loop(x,y,z,r,w,theta,mat):
 path_tube(mat,[(x+w*cos(a)*cos(theta),y+w*cos(a)*sin(theta),z+r*sin(a)) for a in [tau*j/44 for j in range(44)]],.005,10,True)
round_column('Metal',-.162,.055,.44,.193,.009,.195,96)
bead('Timber',-.162,.055,.452,.19,.005)
x,y=-.105,.077
wheel('Pot',x,y,.45,[(.046,0),(.045,.008),(.071,.022),(.083,.044),(.084,.065),(.073,.088),(.052,.101),(.049,.109)])
wheel('Metal',x,y,.559,[(.052,0),(.051,.004),(.03,.012),(.009,.014),(.012,.024),(.009,.029)])
loop(x+.075,y,.512,.043,.057,0,'Timber')
for i in range(14):
 def beak(t):return (x,y-.056-.105*t,.494+.089*t**1.58)
 tube('Pot',beak(i/14),beak((i+1)/14),.025-.012*i/14,.025-.012*(i+1)/14,24)
round_column('Seal',x,y-.161,.583,.009,.001)
for x,y in [(-.257,.118),(-.225,-.021)]:
 wheel('Timber',x,y,.449,[(.045,0),(.059,.006),(.056,.009),(.037,.005)])
 wheel('Pot',x,y,.455,[(.027,0),(.026,.005),(.038,.014),(.041,.03),(.043,.066),(.042,.069),(.039,.069),(.036,.022),(.026,.01)])
 # Open liquid surface, slightly raised meniscus at the porcelain.
 tea=batches['Tea'];last=None
 for rad,height in [(.030,.510),(.035,.5101),(.0375,.5105),(.0388,.512)]:
  ring=[tea.point((x+rad*cos(j*tau/72),y+rad*sin(j*tau/72),height),(rad/.039,j/72)) for j in range(72)]
  if last:tea.connect(ring,last)
  else:tea.face(*ring)
  last=ring
