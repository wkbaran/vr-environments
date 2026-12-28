"""Second pass, hardware, signs and in-use groups. Called by relay.py."""
# Independent relay pegboard. Empty hooks mark the tools currently in use.
for i in range(13):
 y=(i-6)*.174
 length=rng.uniform(.12,.265)
 if i in (3,8):continue
 line('Metal',[(0,y,.23),(.061,y,.23),(.066,y,.258)],.005)
 if i<4:
  for j in range(3):hoop('Seal' if i!=1 else 'Rust',.022+j*.011,y,.132,.097,.006)
  line('Seal',[(.04,y,.228),(.04,y+.049,.18),(.061,y+.075,-.025)],.006)
 else:
  pipe('Carbon',(.041,y,.23),(.041,y,.128),.016)
  pipe('Rust' if i%2 else 'Petrol',(.041,y,.198),(.041,y,.134),.017)
  pipe('Skin',(.041,y,.13),(.041,y,.22-length),.004)
  if i%3==0:pipe('Metal',(.041,y-.041,.23),(.041,y+.041,.23),.018)
finish('PegTools')
# Discarded boarding pass and a live repair note. Rotate printed geometry into the table plane.
for j in (0,1,2,3):
 a=mark();b('Paper',0,0,0,.0012,.098,.142)
 b('Brick',.00078,0,.116,.0003,.084,.017)
 label('E 17    /    072',.0011,0,.12,.009)
 for i in range(5):b('Seal',.00108,.009,.091-i*.011,.0004,rng.uniform(.031,.064),.0012)
 for i in range(17):b('Seal',.00108,-.036+i*.004,.007,.0004,rng.uniform(.0007,.003),.014)
 angle=.16*sin(j*7)
 transform(a,lambda x,y,z:((.071-z)*cos(angle)-y*sin(angle)+.009*j,y*cos(angle)+(.071-z)*sin(angle)+.009*j,.001+.0018*j+x))
finish('Waybill')
# Improvised repair. A clamp, split hose and basin under the same downpipe.
for z in [.24,1.33,1.46,1.58,2.04,2.61,3.44]:
 disc('Skin',0,0,z,.092,.049)
 b('Metal',.093,0,z,.034,.148,.036)
 for y in [-.055,.055]:face('Seal',.111,y,z+.024,.011,.01)
disc('Rust',0,0,0,.071,3.64)
disc('Seal',0,0,1.382,.084,.157)
line('Petrol',[(.08,0,1.45),(.197,0,1.38),(.246,.017,.96),(.194,.09,.43),(.242,.13,.203)],.018)
disc('Steel',.272,.172,0,.153,.204)
disc('Seal',.272,.172,.204,.138,.002)
disc('Wet',.272,.172,.207,.129,.001)
finish('Catch')
# Indoor conduit terminates in the block beside the seat and a repaired cable on the shelf
b('Enamel',0,0,0,.076,.295,.085)
for j in range(4):
 y=-.105+.07*j
 disc('Seal',0,y,.086,.022,.004)
 for i in [-1,1]:disc('Skin',.008*i,y,.09,.003,.001)
b('Seal',0,-.109,.089,.054,.048,.055)
line('Seal',[(0,-.109,.142),(.036,-.174,.155),(.069,-.221,.094),(.081,-.291,.042),(.111,-.352,.02),(.137,-.482,.013),(.201,-.562,.012),(.211,-.69,.02),(.186,-.83,.253),(.15,-.861,.461),(.113,-.916,.53)],.005)
pipe('Thread',(.186,-.83,.253),(.177,-.838,.305),.008)
finish('Charger')
# Mismatched mug, ring, packet, saucer and chopsticks
cup(.04,-.046,.001,'Enamel')
for i in range(23):
 t=i*.229
 pipe('Rust',(.04+.029*cos(t),-.046+.029*sin(t),.0855),(.04+.029*cos(t+.23),-.046+.029*sin(t+.23),.0855),.001)
disc('Pot',0,.133,0,.084,.016)
for j in range(4):oval('Thread',.013*(j-2),.121+.028*(j%2),.033,.019,.022,.016)
for j in range(2):pipe('Timber',(-.11,.148+.016*j,.024),(.112,.211+.013*j,.027),.0036)
finish('LateDinner')
# Lamp and ceiling rigging
disc('Steel',0,0,.221,.031,1.264)
tube('Petrol',(0,0,.105),(0,0,.259),.195,.065,36)
disc('Glow',0,0,.098,.177,.009);disc('Metal',0,0,.093,.201,.009)
disc('Glow',0,0,.084,.179,.011)
oval('Glow',0,0,.069,.064,.064,.06)
finish('Pendant')
# Wiring, two boards, chafed V-belts and insulators above the protected window rail.
for i in range(3):
 y=-.14+.14*i
 b('Enamel',0,y,.118,.133,.124,.429)
 b('Seal',.075,y,.172,.018,.076,.146)
 b('Rust',.086,y,.204,.034,.058,.069)
 b('Paper',.074,y,.382,.029,.114,.047)
 label('S 0'+str(i+1),.089,y,.393,.029,'Dark')
 line('Seal',[(.02,y,.541),(.044,y,.67),(.053,y-.08,.712),(.077,-.352,.782),(.078,-.352,1.841)],.012)
 line('Seal',[(.026,y,.15),(.019,y,.014),(.04,y+.051,-.012),(.047,.34,-.084),(.05,.355,-.458)],.011)
finish('Cutout')
# Bespoke paired shop identity. Typographic panels are geometry so they keep depth on a head turn.
for i,word in enumerate(['QUAY','TRANSIT']):
 b('Steel',0,0,-.1,.293,4.47,1.46)
 b('Brick' if i else 'Petrol',.161,0,0,.034,4.3,1.26)
 label(word,.183,0,.392,.778 if not i else .623,'Ice' if i else 'Warm')
 label('7   /   W E S T',.185,0,.115,.156,'Paper')
 for s in [-1,1]:
  for z in [.13,.966]:b('Steel',-.638,s*1.741,z,1.142,.128,.124)
 finish(['Quay','Transit'][i])
# Raised annexes with recessed windows, corrugated shutters, water lines and a service spine.
for i in range(3):
 w=[6.2,8.1,5.7][i];h=[3.27,3.6,3.43][i]
 b('Concrete',-.141,0,-.29,4.33,w,.295)
 b('Steel',-.19,0,h-.21,4.51,w+.24,.261)
 b('Panel',-.437,0,.018,2.52,w-.15,h-.38)
 for j in [-1,1]:
  b('Rust' if i==1 else 'Skin',.209,j*(w/2-.11),0,3.45,.17,h-.22)
  pipe('Steel',(1.86,j*w*.463,0),(1.86,j*w*.463,h),.082)
 for j in range(6):
  y=(j-2.5)*w/6
  b('Steel',.934,y,0,.22,.118,h-.24)
  if j==i+1 or j==4:
   for l in range(15):b('Skin',1.085,y+w/12,h-.385-l*.158,.122,w/6,.108)
  if (j+i)%3==0:b('Warm',1.037,y,h-.46,.086,.663,.049)
 b('Steel',1.11,0,.01,.581,w,.61)
 for z in [.762,1.32]:pipe('Steel',(1.901,-w/2,z),(1.901,w/2,z),.037)
 for j in [-1,0,1]:
  b('Steel',1.905,j*w*.293,0,.069,.076,1.36)
  pipe('Skin',(1.901,j*w*.293,-.22),(-.141,j*w*.293,-2.027),.084)
 for j in range(3):pipe('Rust' if j==1 else 'Steel',(1.611,-w/2+.31+.18*j,-.241),(1.611,-w/2+.31+.18*j,h-.221),.077)
 finish('Walkup'+str(i))
# A lateral truss and two piers take the weight of the shops, which look into the light well.
for y in [-4.11,4.11]:
 b('Concrete',0,y,-16.1,1.01,1.24,16.1)
 pipe('Steel',(.02,y,-2.12),(1.87,y,-.27),.19)
b('Steel',0,0,-.38,4.21,9.83,.382)
finish('Corbel')
# Numerous smaller lights and structure at intermediate distances, in a single mesh.
for j in range(28):
 y=(j-14)*6.82
 x=66+rng.uniform(-1,2)
 h=rng.choice([4.2,9.1,15.4,20.7,25.8])
 if abs(y)<14:h=-3+rng.random()*3
 b('Panel',x,y,-20,5.62,6.68,h+20)
 for v in range(-16,int(h),4):
  b('Concrete',x-.201,y,v,6.31,6.76,.29)
  for k in (-1,1):b('Steel',x-3.291,y+2.981*k,v,.272,.22,4)
  if rng.random()<.47:b('Warm' if j%2 else 'Lit',x-3.233,y-1.41,v-.122,.111,1.731,.101)
 if j%2:
  b('Steel',x,y,h,2.11,3.24,1.381)
  pipe('Skin',(x,y,h),(x,y,h+5.76),.056)
  disc('Rose',x,y,h+5.76,.074,.198)
finish('Canal')

# Partition back and a shallow equipment loft, with riveted frame.
b('Steel',-5.972,-.948,0,.117,1.936,2.31)
for y in [-1.828,-.081]:
 b('Skin',-5.951,y,0,.152,.122,4.07)
 for j in range(12):bolt(-5.875,y,.12+.185*j)
b('Timber',-7.091,-.355,2.59,2.232,2.95,.154)
for y in [-1.78,-.379,1.06]:
 b('Steel',-7.074,y,2.48,2.254,.117,.124)
 pipe('Steel',(-6.007,y,2.59),(-6.007,y,4.07),.041)
for z in [2.871,3.141,3.47]:pipe('Skin',(-5.99,-1.781,z),(-5.99,1.067,z),.025)
finish('Mezzanine')
# Coat hooks and jacket seams.
for i in (0,2,3):
 y=(i-2)*.279
 for s in [-1,1]:
  line('Timber',[(.117,y,1.836),(.162,y+s*.178,1.755),(.153,y,1.719)],.014)
 line('Steel',[(.127,y,1.828),(.132,y,1.917),(.089,y,1.956),(.063,y,1.907)],.009)
 line('Seal',[(.225+.022*i,y,1.801),(.232+.022*i,y+.033,1.452),(.258+.022*i,y-.024,.881+.076*i)],.005)
finish('Hangers')
# A separate rim, drainer, rail and utensil hooks for the retrofitted counter.
for s in [-1,1]:
 b('Skin',.029+.217*s,-.16,.901,.017,.637,.029)
 b('Skin',.029,-.16+.313*s,.901,.434,.017,.029)
disc('Steel',.029,-.16,.906,.037,.005)
for i in range(5):b('Seal',.029,-.18+i*.01,.911,.043,.004,.002)
pipe('Steel',(-.242,.201,1.453),(-.242,.944,1.453),.012)
for y in [.21,.935]:pipe('Steel',(-.323,y,1.453),(-.24,y,1.453),.014)
for i in range(5):
 y=.27+i*.145
 pipe('Rust' if i%2 else 'Petrol',(-.248,y,1.291),(-.248,y,1.433),.016)
 if i%2==0:b('Steel',-.248,y,1.112,.037,.083,.082)
for i in range(6):
 b('Skin',.029,-.525-.016*i,.882,.392,.009,.005)
finish('Sinkrail')
# Second generation passenger stock. Different window patterns in each car.
for version in range(2):
 code=(root/'coach.py').read_text()
 exec(code[code.index("box('Steel',0,0,.042"):code.index("finish('Coach')")])
 for j in ([0,3,4,7] if not version else [2,5,6,9]):
  y=(j-4.5)*1.504
  b('Steel',-.102,y,1.142,.14,1.422,1.114 if j%3 else .54)
  b('Seal',-.189,y,1.217,.063,.734,.765 if j%3 else .384)
  for i in range(6):b('Skin',-.229,y,1.36+i*.082,.027,.591,.026)
  if j%3:b('Warm' if version else 'Lit',-.237,y,2.056,.037,.722,.067)
 for y in [-5.33,4.24]:
  for j in range(4):
   yy=y+j*.341
   b('Skin',-1.59,yy,.182,.035,.23,.166)
   for i in range(4):b('Steel',-1.617,yy,.202+i*.031,.026,.218,.016)
 finish('NightCar'+str(version))
# Exterior drip lines fall from the drain lip, not inside the room.
for i in range(18):
 y=-3.281+.368*i+rng.uniform(-.126,.126)
 pipe('Rain',(1.656,y,3.144),(1.656,y,3.211),.0035,6)
finish('Gutter')
