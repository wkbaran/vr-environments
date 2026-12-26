"""Local pendant, reading lamps and two planted stone window reveals. Metres."""
def turn(key,x,y,z,profile,count=72,folds=0):
 m=batches[key]
 last=None
 for height,radius,amplitude in profile:
  ring=[]
  for j in range(count+1):
   t=tau*j/count
   r=radius+amplitude*cos(folds*t)
   ring.append(m.point((x+r*cos(t),y+r*sin(t),z+height),(j/count,height*3.6)))
  if last:
   for j in range(count):m.face(last[j],last[j+1],ring[j+1],ring[j],smooth=(key=="Porcelain" or not folds))
  last=ring

def shade(x,y,z,r,h,pendant=False):
 # Bound folded linen with a recessed, internally lit bottom diffuser.
 k=.94 if pendant else .78
 turn('ReadWashi',x,y,z,[(0,r-.003,0),(.006,r,.002),(.026,r*.992,.004),(h-.018,r*k+.002,.004),(h-.005,r*k,.002),(h,r*k,0)],216,54)
 for offset,R in [(0,r),(h-.005,r*k)]:
  round_column('Brass',x,y,z+offset,R+.002,.005,n=96)
 round_column('Glow',x,y,z-.0006,r*.944,.001,n=96)
 round_column('Brass',x,y,z-.002,.017,.005,n=32)
 for j in range(3):
  a=j*tau/3
  tube('Brass',(x,y,z-.001),(x+r*cos(a),y+r*sin(a),z+.001),.0013,n=6)
def lamp(x,y,z):
 round_column('Seal',x,y,z,.080,.005,n=72)
 round_column('Brass',x,y,z+.005,.084,.005,n=72)
 turn('Porcelain',x,y,z,[(.010,.074,0),(.015,.076,.0008),(.027,.083,.0013),(.051,.087,.0016),(.074,.082,.0016),(.098,.065,.0013),(.116,.034,.0008),(.126,.027,0),(.129,.026,0)],216,36)
 round_column('Brass',x,y,z+.128,.029,.005)
 round_column('Metal',x,y,z+.133,.014,.048)
 shade(x,y,z+.164,.123,.153)
 round_column('Brass',x,y,z+.317,.011,.014,.008,36)
 # flush dimmer with a single index
 round_column('Brass',x,y-.084,z+.029,.013,.006,n=32)
for x,y,z in [(-1.304,1.83,.723),(-.56,-2.64,.81)]:lamp(x,y,z)
# A brass drop stem from a stepped ceiling rose. Clear of both seated sightlines.
round_column('Metal',-1.34,.03,2.958,.084,.032,n=64)
round_column('Brass',-1.34,.03,2.953,.064,.005,n=64)
round_column('Metal',-1.34,.03,2.535,.006,.421,n=20)
round_column('Brass',-1.34,.03,2.531,.028,.032,n=48)
shade(-1.34,.03,2.397,.213,.134,True)
# Recessed wall-washer at the head of the entry slats.
B('Metal',-3.903,-1.13,2.932,.114,3.16,.058,.008,.003)
B('Glow',-3.917,-1.13,2.928,.067,3.11,.006,.002,.001)
# Exterior troughs are rooted into the slab and remain below the sill view.
for x,y,w,d,h in [(.465,-2.095,.79,1.40,.327),(-.596,2.495,1.012,.84,.275)]:
 B('Stone',x,y,-.175,w,d,h+.175,.063,.014)
 B('Metal',x,y,h-.045,w+.008,d+.008,.018,.066,.003)
 B('Seal',x,y,h,w-.066,d-.066,.008,.051,.002)
 B('Stone',x,y,-.263,w*.8,d*.8,.09,.046,.012)
 B('Metal',x*.58 if x>0 else x,y if x>0 else 2.18,-.215,w+.28 if x>0 else w*.86,d*.73 if x>0 else d+.26,.145,.033,.012)
