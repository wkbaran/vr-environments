# Metres. Translate whole groups to preserve the mounting of signs, service bays and bridges.
shifts={'home':(0,0,0),'west':(43,-38,-43),'east':(62,54,-32),'garden':(89,-22,-53),
 'aerial':(50,16,-34),'arc':(123,79,-9),'centre':(165,54,14),'row':(174,0,-4),
 'north':(119,135,-9),'market':(191,94,6),'blue':(71,-49,-17),'gap':(57,100,-51)}
def zone(key,x,y):
 if key in ('Street','Avenue') or x<25 or abs(y)>200:return 'home'
 if key in ('Exchange','Lanai','SkyDeck','ExchangeRim') or (key=='Spire2' and x==76):return 'garden'
 if key in ('TerraceTower','SkyLounge','Vesper','SignCyan','Atrium') or (key in ('Cradle','PlantRoom','Chiller','Relay','Prism') and 25<x<62 and 51<y<75):return 'east'
 if x<71 and -50<y<0:return 'west'
 if key in ('Oriel','Spire4') and x==162 and y==51:return 'centre'
 if (x,y) in ((66,33),(57.9,39.5),(58.72,28.97)):return 'aerial'
 if (x,y)==(87,111):return 'gap'
 if y>120 and x<120:return 'north'
 if (x,y) in [(86,-51),(112,-104),(55,-86)]:return 'blue'
 if x>149 and y>18:return 'market'
 if x>=100 and 20<y<105:return 'arc'
 return 'row'
lampZone={'Neon west':'west','Neon east':'east','West canopy':'west','West canopy lower':'west','Western return':'west','Sora spill':'west','Mira spill':'arc','Aerial cyan':'centre','Atrium pool':'east','Exchange rail':'garden'}
def mount(label,pos,rise,terrace):
 group=lampZone[label]
 x,y,z=shifts[group]
 return (pos[0]+100*x,pos[1]+100*y,pos[2]+100*z+(terrace if group in ('east','garden') else rise))
def fabMount(label,rise,terrace):
 x,y,z=shifts['garden' if label.startswith('Terrace') else 'west']
 return (100*x,100*y,100*z+(terrace if label.startswith('Terrace') else rise))
