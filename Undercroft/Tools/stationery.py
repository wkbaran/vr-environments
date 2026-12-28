"""Typeset the original network diagram and maintenance slips at print resolution, without embedding fonts."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import random,math
root=Path(__file__).resolve().parents[1]/'Art'/'Letterpress'
root.mkdir(exist_ok=True)
rng=random.Random(17068)
W=3430
dark='#122f37'; cream='#f0ead4'; sub='#42606a'; ink='#14363f'
ochre='#c37714';coral='#c74035';aqua='#008580';purple='#604b86';blue='#235898'
im=Image.new('RGB',(4096,2048),cream);d=ImageDraw.Draw(im)
def txt(x,y,s,size,color=dark,align='lm',face='bahnschrift',width=None):
 while True:
  f=ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size)
  if width==None or f.getlength(s)<=width:break
  size-=1
 d.text((x,y),s,color,font=f,anchor=align)
def rect(x,y,w,h,col,r=0):d.rounded_rectangle((x,y,x+w,y+h),r,col)
def dot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),c)
def route(path,c,w):
 d.line(path,c,w,joint='curve')
 for x,y in path:dot(x,y,w//2,c)
for i in range(24):rect(i*152,0,1,2048,'#dcdcc9')
for i in range(14):rect(0,i*152,3430,1,'#dcdcc9')
rect(0,0,W,266,dark);rect(0,266,W,13,'#df9437')
dot(151,134,79,cream)
txt(151,135,'M',109,dark,'mm','arialbd')
txt(283,104,'MERIDIAN   /   NIGHT NETWORK',94,cream,'lm','arialbd')
txt(289,202,'METROPOLITAN TRANSIT AUTHORITY      /      WESTERN DIVISION',36,'#add2cc')
txt(3320,100,'22:00   -   05:30',72,cream,'rm')
txt(3320,197,'ALL STOPS    /    WEEKDAYS + WEEKENDS',35,'#add2cc','rm')
river=[(0,1330),(433,1330),(920,843),(2050,843),(2450,1243),(2861,1243),(3430,674)]
route(river,'#abd2d3',119);route(river,'#cee3db',5)
txt(1651,840,'N   A   R   R   O   W       C   A   N   A   L',30,'#487781','mm')
def badge(x,y,n,c):
 rect(x-51,y-34,102,68,c,22);txt(x,y+1,n,45,'white','mm','arialbd')
lines=[
 ('17','West line',coral,[(239,692),(562,692),(890,1020),(1835,1020),(2135,1320),(2660,1320),(2960,1620),(3210,1620)]),
 ('68','Solenne express',blue,[(232,1620),(633,1620),(890,1363),(890,634),(1064,460),(1760,460),(1990,690),(2630,690),(2850,470),(3203,470)]),
 ('03','Canal local',aqua,[(252,420),(472,420),(625,573),(625,777),(890,1042),(1813,1042),(2078,777),(2730,777),(2977,1024),(3208,1024)]),
 ('06','Foundry loop',purple,[(1310,690),(2260,690),(2480,910),(2480,1320),(2250,1550),(1310,1550),(1110,1350),(1110,890),(1310,690)]),
 ('11','Market branch',ochre,[(1555,342),(1555,690),(1809,944),(1809,1320),(1579,1550),(1579,1680)])]
# Give the express its own track where it shares the loop.
lines[1][3][4:8]=[(1064,460),(1760,460),(1966,666),(2654,666)]
for n,name,col,pts in lines:
 route(pts,cream,38);route(pts,col,25)
def stop(x,y,name,c,dx=0,dy=-52,side='mm',bold=False):
 if c:
  dot(x,y,18,c);dot(x,y,9,cream)
 else:
  dot(x,y,32,dark);dot(x,y,23,'#fffcef');dot(x,y,9,dark)
 f='arialbd' if c is None or bold else 'bahnschrift'
 size=40 if c is None or bold else 36
 font=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',size)
 bounds=d.textbbox((x+dx,y+dy),name,font=font,anchor=side)
 rect(bounds[0]-4,bounds[1]-3,bounds[2]-bounds[0]+8,bounds[3]-bounds[1]+7,cream,4)
 txt(x+dx,y+dy,name,size,dark,side,f)
for col,places in [
 (coral,[(239,692,'Breakwater'),(507,692,'Tin Wharf',0,60),(1309,1020,'Kiln',0,-59),(1995,1180,'Lower Mill',52,-26,'lm'),(2264,1320,'Kite Row',0,60),(2660,1320,'Crossfields',-49,92),(2959,1620,'Lanterns',-12,60),(3210,1620,'Gate Nine')]),
 (aqua,[(252,420,'Docklands',0,63),(472,420,'Cranes'),(625,595,'Bell',57,0,'lm'),(1377,1042,'Slip Road',0,57),(2078,777,'Lock 3',0,60),(2730,777,'Ebb',0,-63),(2977,1024,'Willow',0,59),(3208,1024,'East Basin')]),
 (blue,[(232,1620,'South Ferry'),(562,1620,'Fens',0,60),(890,1363,'Cables',-59,0,'rm'),(890,728,'Dry Dock',-44,0,'rm'),(1064,460,'Arches',0,-53),(1260,460,'Glassworks',0,56),(1760,460,'Spindle'),(2596,666,'Highbank',-26,-57),(2850,470,'Oriel',0,-57),(3203,470,'Solenne',0,60,'mm',True)]),
 (purple,[(1310,690,'Old Mint'),(2480,993,'Bankside',51,0,'lm'),(2250,1550,'Foundry',0,61),(1310,1550,'Sundial',0,59),(1110,1318,'Assembly',48,0,'lm')]),
 (ochre,[(1555,342,'North Cut',48,3,'lm'),(1809,1320,'Market',56,0,'lm'),(1579,1680,'Glass Yard',57,0,'lm')])]:
 for x,y,label,*etc in places:stop(x,y,label,col,*etc)
for x,y,name,dx,dy,side in [(890,1031,'West Quay',-59,49,'rm'),(1110,1031,'Loop',0,-71,'mm'),(1555,460,'Belvedere',-47,-51,'rm'),(1555,690,'Central',-47,57,'rm'),(2260,678,'Exchange',0,-68,'mm'),(2347,777,'Arcade',-38,61,'rm'),(2480,1320,'South Cut',-22,-69,'mm'),(1579,1550,'Porcelain',-111,-64,'mm'),(1809,1031,'Relay 17',-57,85,'rm')]:
 stop(x,y,name,None,dx,dy,side)
d.ellipse((1759,981,1859,1081),outline=coral,width=9)
rect(1400,1167,353,86,dark,15);txt(1577,1211,'YOU ARE HERE',39,cream,'mm','arialbd')
for x,y,n,c in [(244,555,'17',coral),(231,1465,'68',blue),(151,417,'03',aqua),(1114,656,'06',purple),(1458,341,'11',ochre),(3201,376,'68',blue)]:badge(x,y,n,c)
rect(0,1748,W,300,dark)
for i,(n,name,col,pts) in enumerate(lines):
 x=155+[0,552,1250,1830,2497][i]
 badge(x,1849,n,col);txt(x+78,1849,name,48,cream)
txt(114,1964,'Double ring   /   change trains       •       Lifts at all interchanges       •       Last departures vary by station',34,'#b1ceca')
txt(3311,1964,'BAY 17    /    ISSUE 09    /    NOT TO SCALE',33,cream,'rm')
im.save(root/'T_NightNetwork.png')

# Separate cells let each piece of paper bend while keeping its type registered.
im=Image.new('RGB',(4096,4096),'#f8ecce');d=ImageDraw.Draw(im)
texts=[
 'Bench 2|gate sticks again|on the return.|Check the reed|before opening.|— K',
 'West Quay|last down   01:18|crew door   3B|leave the key|under the radio!',
 'Shopping|ginger / rice|2 lamp fuses|black tea|call Mina',
 'Relay 17|blue pair = aux|brass to ground|do NOT swap|like last time',
 'Thu, 23:10|Solenne 68|meet J. at lifts|bring the old|receiver',
 'Spare parts|4 x M6 bolts|2 brass olives|5m braid|on shelf C-04',
 'Wipers|outside pane|still drips|by the right|hand latch',
 'Reset order|pull main|wait ten|hold yellow|then release',
 'For Ken|your parcel is|behind the tins|on the loft.|Please take it!',
 'Night shift|car 04 / door B|fault at 02:16|runs fine cold|test again warm',
 'Load test|12.4 V at rest|11.8 V open|9.6 V jammed|bad lead?',
 'Watch list|odd hum after|the express.|Is it the fan?',
 'Noodle stand|soup + 2 buns|back at 00:40',
 'Tools|Borrowed by|Rina, bay 12',
 'Meter leads|red clip loose|re-crimp both|before Friday',
 'Reminder|check drain|after rain|empty bucket|first!',
 'Noodle stand|two for one|on Thursdays',
 'Tea|steep 2 mins|not three',
 'Pickup|Sunday 8:30|old ferry',
 'Oriel|tuner 98.6|try the long|aerial after|midnight']
for i,s in enumerate(texts):
 x=i%4*1024;y=round(i//4*819.2)
 paper=rng.choice(['#efdfb4','#b7d6c9','#eab487','#e3d8b4','#f2df9e','#deded1'])
 rect(x,y,1023,818,paper)
 for j in range(7):rect(x+61,y+214+82*j,896,2,'#aa9e86')
 rect(x+118,y+132,2,607,'#ba8676')
 txt(x+81,y+91,'M  /  RELAY    17       •       JOB   '+str(rng.randint(1002,9112)),33,'#5a625a')
 txt(x+920,y+90,'NIGHT',31,'#5a625a','rm')
 ink=rng.choice(['#222c43','#113d5a','#343331'])
 for j,line in enumerate(s.split('|')):
  xx=x+151+rng.randrange(-19,25);yy=y+189+j*96+rng.randrange(-7,8)
  face='Caveat-Bold' if j==0 or i%4==2 else 'Caveat-Regular'
  txt(xx,yy,line,rng.randint(92,102) if j==0 else rng.randint(76,85),ink if j else '#7b3728','lm',face,790)
 for j in [0,1]:d.line([(x+144,y+246+j*3),(x+356,y+237),(x+484,y+241+j*3)],'#813a2c',4)
 if i%3==1:
  d.line([(x+737,y+667),(x+769,y+704),(x+862,y+603)],'#9b352a',9)
im.save(root/'T_DispatchSlips.png')
