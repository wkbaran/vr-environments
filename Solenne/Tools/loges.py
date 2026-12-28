"""Fitted exterior shading on selected south and west bays in metres."""
from pathlib import Path
source=Path(__file__).with_name('glacier.py').read_text()
exec(source[:source.index('def panel')].replace('Art/Glacier','Art/Loges'))
survey=__import__('runpy').run_path(str(Path(__file__).with_name('survey.py')))['target']
rng=random.Random(26593)
num=0
for tower,south in [('TerraceTower 001',True),('TerraceTower 001',False),('Crown1 002',False),('Crown1 002',True)]:
 (x,y,z),sc,yaw=survey[tower]
 x,y,z=x/100,y/100,z/100
 w,d=(31,21) if yaw==0 else (21,31)
 length=w if south else d
 pitch=length/8.
 def bay(k,u,t,b,span,recess,h):
  if south:block(k,x+u,y-d/2-t,b,span,recess,h)
  else:block(k,x-w/2-t,y+u,b,recess,span,h)
 for floor in range(1,19 if yaw==0 else 31):
  if floor%10 in [0,1] or rng.random()<.25:continue
  bottom=z-floor*3.94
  for run in range(2):
   first=rng.choice([-4,-3,-2] if not run else [0,1,2])
   count=rng.choice([1,1,2])
   if rng.random()<.28:continue
   num+=1
   # Slip the outer jambs behind the tower's original piers.
   span=count*pitch-.22
   u=(first+count*.5)*pitch
   deep=rng.uniform(.88,1.63)
   bay('Steel',u,deep/2,bottom+.06,span+.17,deep+.12,.20)
   bay('Wet',u,deep/2,bottom+.26,span+.19,deep+.14,.058)
   bay('Skin',u,deep/2,bottom+3.53,span+.17,deep+.16,.28)
   for side in [-1,1]:
    bay('Steel',u+side*span*.5,deep*.48,bottom+.21,.17,deep+.1,3.38)
   # Recessed window reveals, part-drawn timberless exterior sunshades and planters.
   side=rng.choice([-1,1])
   if rng.random()<.56:
    for j in range(rng.randint(2,5)):
     bay('Skin',u+side*(span*.5-.24-j*.35),deep-.18,bottom+.31,.106,.45,3.26)
   else:
    for j in range(rng.randint(2,6)):
     bay('Steel',u,deep-.11,bottom+3.32-j*.24,span-.04,.23,.116)
   if rng.random()<.49:
    bay('Seal',u,deep-.11,bottom+.31,span-.04,.11,.61)
    bay('Wet',u,deep-.11,bottom+.93,span,.14,.075)
   if rng.random()<.31:
    bay(rng.choice(['Lit','Warm','Warm']),u-side*span*.19,deep*.58,bottom+3.38,span*.35,.24,.18)
   if rng.random()<.24:
    for j in range(3):
     bay('Dark',u+side*span*.16+j*.29,.41,bottom+.3,.26,.65,rng.uniform(.63,1.46))
finish('Loges')
print('Fitted bays',num)
exec(source[source.index("(out/'kit.json')"):].replace("Glacier.blend","Loges.blend"))
