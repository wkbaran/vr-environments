"""Dressing script evaluated by scene.py. Positions in metres."""
rng=random.Random(1718)
def exhaust(x,y,z):
 add('Exhaust',x,y,z,180)
 a=add('Impeller',x-.181,y,z+.36,180)
 prop(a,tags=[u.Name('Rotor')])
add('StormGlass');add('Canopy')
add('Backdrop',s=2.4);add('CrossRain')
add('Door',-8.094,2.26,0)
add('BayTag',-6.04,-1.407,1.37,180)
add('Hooks',-8.058,3.15,0)
add('Scullery',-7.84,.007,0)
add('ColdStore',-1.55,3.541,0,-90)
add('RouteMap',-5.98,-2.946,1.043)
add('Breakers',-6.71,-1.781,1.087,90,.78)
add('Dispatch',-5.897,-.814,.71,0,1.18)
add('StockRack',-.356,2.815,0,180)
add('StockRack',-2.22,-3.898,0,90,(1.,.61,.84))
for k,b in [('Table','table'),('Divan','bed'),('Chair','nook'),('LockerBench','bench')]:
 x,y,z=layout[b][:3];add(k,x*.01,y*.01,z*.01,s=(.6096/.68,1.9304/1.81,1.) if b=='bed' else 1,over={'Stone':'Timber'} if k=='Table' else {})
add('BedRail',-2.22,-.58)
add('Down',-2.22,-.58,0,over={'Pillow':'Linen','Cove':'Glow'})
add('Pillow',-.531,-2.405,.595,-12)
add('Pillow',-5.097,1.12,.595,17)
add('Gather',-.55,-1.19,.4953,0,1,{'Petrol':'Pillow'})
add('Drape',-5.125,1.769,.493,0,.94)
add('Kyusu',-1.34,-.4048,.4445)
add('Vellum',-1.358,.109,.4445,12)
add('Readers',-1.382,-.108,.4445,-22)
add('Votive',-1.139,.287,.4445,0,.85)
add('Folio',-1.345,.064,.114,12,.77)
add('Stack',-2.636,.693,0,0,.84)
add('SilkLamp',-2.64,.693,.724,0,.83)
add('Fig',-.524,1.442,0,169,.69)
add('Stack',-.526,-3.733,0,0,1.14)
add('CapLamp',-.546,-3.717,.982)
# Facing the negative Y wall the bench local X points towards the aisle.
add('Trestle',-4.333,-3.801,0,90)
add('TraceBench',-4.142,-3.934,.857,90)
add('SortBins',-5.351,-3.965,.857,90)
add('SortBins',-3.433,-3.965,1.4,90)
add('Interlock',-4.472,-3.652,.864,73)
# Original workshop instruments in place of the optional pack.
add('HandMeter',-3.73,-3.663,.857,97,.81)
add('Waybill',-5.56,-3.628,.857,-6)
add('TestKit',-5.38,-3.965,.857,90,.78)

add('Iron',-4.961,-3.746,.857,90)
add('Repair',-3.61,-3.633,.857,83,.78)
add('Servers',-5.274,-3.942,1.4,90,.72)
add('Parcels',-4.684,-3.953,1.4,90,.76)
add('Tins',-4.079,-3.947,1.4,90,.57)
add('Editions',-3.498,-3.957,1.839,90)
add('Airband',-4.643,-.23135,1.14035,90,.89)
add('Aloe',-5.572,-3.847,1.839,15,.89)
for i,k in enumerate(['Stack','Servers','Parcels','Tins']):
 add(k,-5.31+i*.657,-3.798,.18,90,[.65,1.,1.,.94][i])
add('Stack',-3.46,-3.12,0,13,.82)
add('Loom',-4.211,-4.073,2.879,90)
add('Loom',-4.181,-4.014,2.938,90,(1,.93,.78))
# A second salvaged bench carries a mismatched hi-fi and the network link.
add('Trestle',-4.14,3.517,0,-90,(1,.88,.89))
add('Console',-4.128,3.578,.763,-90,1.25)
add('Keys',-4.083,3.326,.763,-90)
add('Nearfields',-1.129,1.695,-.048)
add('LineStage',-2.014,1.621,-.048)
add('Editions',-3.242,3.574,.763,-90)
add('Monographs',-4.286,3.642,1.246,-90)
add('Aloe',-4.814,3.591,1.246,9,1.11)
add('Badges',-3.79,3.566,1.246)
add('Tins',-5.089,3.59,1.637,-90,.65)
add('Folio',-3.834,3.611,1.637,-90,.86)
add('Servers',-4.933,3.51,.16,-90,1.18)
add('Stack',-3.02,2.77,0,-12,.85)
add('Fig',-2.277,3.486,0,0,1.36)
add('PipeRack',-1.106,3.729,0,-90)
add('BirdsNest',-1.524,3.504,1.709,14,.83)
add('StockRack',-6.69,3.576,0,-90,(1,.795,.859))
for i,(x,y,rot,f,g) in enumerate([(-.356,2.815,180,1,1),(-2.22,-3.898,90,.61,.84),(-6.69,3.576,-90,.795,.859)]):
 for j,z in enumerate([.12,.57,1.03,1.46,1.96,2.49]):
  for l in [-1,0,1]:
   if rng.random()<.21:continue
   k=rng.choice((['Parcels','Tins','Servers'] if j<2 else ['Aloe','Cups','Folio','Parcels','Monographs','Tins','Editions','Receiver']))
   if j==5:k=rng.choice(['Fig','Aloe','Parcels'])
   a=math.radians(rot);dy=(.591*l+rng.uniform(-.055,.055))*f
   scale=min(f*1.12,g)*rng.uniform(.62,.93)
   if k=='Fig':scale*=.62
   theta=rot+rng.uniform(-12,12)
   if i==0 and j in (2,3):continue
   if i==2 and j in (0,1,2,3) and l==0:continue
   add(k,x-dy*math.sin(a),y+dy*math.cos(a),z*g,theta,scale)
add('ModelSix',-.486,2.428,1.03,161)
add('Aloe',-.352,3.542,1.03,24,1.08)
add('Monographs',-.387,3.088,1.03,169,.84)
add('Stores',-.421,2.884,1.46,174,.88)
add('Receiver',-.371,2.227,1.46,191,.68)
add('Folio',-.329,3.473,1.46,184,.82)
add('Parcels',-6.729,3.572,.10308,-92,.68)
add('Servers',-6.674,3.568,.48963,-90,.65)
add('Stores',-6.688,3.51,.88477,-84,.72)
add('Receiver',-6.679,3.582,1.25414,-101,.56)
add('Receiver',-5.134,3.648,.764,-90,.69)
add('SortBins',-3.408,3.651,1.246,-90,.71)
add('Parcels',-4.422,3.614,1.637,-80,.74)
add('Stack',-4.389,3.516,.16,-86,.621)
add('Monographs',-3.232,3.614,1.637,-84,.79)
add('Folio',-3.553,3.472,.763,-67,.66)
add('Badges',-6.649,3.481,1.68364,-84,.63)
add('Waybill',-7.645,1.632,.879,17)
add('Cups',-7.817,1.408,.881,7,.64)



# Foreground framing. Keep an open slot between the stair and the wet laundry.
add('Balcony',.122,-.4,0,0,1,{'Cyan':'Steel'})
for y in [-5.35,4.55]:add('Balcony',.122,y,0,0,1,{'Cyan':'Steel'})
for k in ['Stair','StairJoints']:add(k,1.159,-1.411,0,90,over={'Rust':'Rust'})
add('CageLight',.467,-2.57,1.451)
add('Drain',.122,-.4)
add('Stack',.552,1.687,0,8)
add('Fig',.544,1.687,.861,34,.57)
add('PipeRack',.142,-3.929);add('PipeRack',.18,2.904)
add('Loom',.224,-.775,2.802);add('Loom',.294,.427,2.972)
exhaust(.55,2.541,.03)
# Rail alignment. Coaches are placed and driven by UndercroftRoom.
alt=-.48
for j in range(-9,10):
 add('Viaduct',12,j*24,alt,over={'Ice':'Steel'})
 add('Pier',12,j*24+11.9,alt)
 if abs(j)<=1:add('TrackWeb',12,j*24,alt)
for i in range(4):add(['LineCar2','LineCar1','LineCar0','LineCar1'][i],12,-17.38*i,alt+.14,over={'Glaze':'TransitGlass','Cyan':'Steel','Warm':['Warm','Dim','Lit','Warm'][i]})
add('Street',12,0,-18,0,(4,3,1))
for y in [-11.2,11.3]:
 add('Spire0',2,y*1.53,-28,90,(.91,.79,.72))
 for i in range(-4,6):
  add('Gallery'+str(rng.randrange(3)),3.41,y,4*i-1.07,90 if y>0 else -90,over={'Cyan':'Steel','Gold':'Skin','Rose':'Rust','Lit':'Panel'})
for x,y,height,side in [(26.4,-15.6,13,-1),(29.4,21.7,8,1),(25.4,43,23,1),(25.4,-39,18,-1)]:
 add('Spire0',x,y,0,0,(1.,1.07,(height+1)*.01))
 for j in range(-4,1+int(height/4)):
  front=x-7.08
  add('Gallery'+str(rng.randrange(3)),front,y,4*j-.91,0,over={'Rose':'Rust','Cyan':'Steel','Gold':'Steel','Lit':'Panel','Warm':'Panel','Dim':'Panel'})
  if j in [-2,0,2]:
   add('Laundry',x-7.35,y-side*7.21,j*4-.31,180)
   add('BirdsNest',x-7.53,y-side*6.931,j*4-.31,21,1.13)
  if j in [-1,1]:exhaust(front-.518,y+1.81,j*4-.59)
 add('Chiller',x,y,height+1.,0,.73)
 add('Cistern',x-4.012,y+4.8,height+1.1)
 add('Relay',x+2,y-4,height+1.14,0,.63)
 add('PlantRoom',x-6.9,y+side*6.28,-9.2,0,.67)
 add('Noodle',x-7.42,y-side*3.4,-4.59,180)
 add('Vapour',x-9.,y-side*3.62,-1.53,180,(1.,1.91,1.6))
 add('Lightbox' if side<0 else 'Quay',x-8.69,y-side*4.69,-1.42,180,.82)
 add('Corbel',x-7.42,y-side*3.4,-4.59,180)
 for j in range(3):
  add('Walkup'+str((j+side)%3),x-6.56,y-side*7.47,height-.3+3.37*j,180)
 if side>0:add('Transit',x-9.17,y-side*6.41,4.65,180)
for y,sign in [(-18,'SignRose'),(19,'SignCyan')]:add(sign,17.11,y,-2.71,0,.57)
add('Crossing',56,0,-6.7,11)
add('Crown0',57,-28,53);add('Crown2',58,31,87)
add('TerraceTower',151,57,182)
add('Oriel',162,23,-18,0,(1.06,1.06,1.06))
add('Canal')
for i in range(-3,4):
 y=i*6.37
 add('Walkup'+str((i+4)%3),32.44,y,-9.91,180,(1.26,1.17,1.42))
 add('Walkup'+str((i+5)%3),32.44,y,-5.57,180,(1.26,1.17,.8))
 if i%2:add('Quay',29.857,y,-6.25,180,.61)
 if i in [-2,1]:add('Noodle',29.63,y,-9.58,180,1.12)
 add('Spire1',37.6,y,-20.,0,(.64,.375,.061))
for j in [-1,1]:add('Pier',30.1,j*7.65,-2.67)
add('Noodle',20.8,1.59,-10.235,180,1.21)
add('Transit',18.584,-3.57,-8.21,180,.7)
add('Vapour',18.34,2.66,-6.55,180,2.04)
add('Crown1',109,-47,103)
add('Exchange',93,32,-12)
for y in [-23,22]:add('Spire3',84,y,0,0,(1.,1.,.139))
for j in range(-5,6):
 for i in range(4):
  if i<3 and abs(j)<2:continue
  x=110+i*48+rng.uniform(0,8);y=j*35+rng.uniform(-7,7)
  add('Spire'+str(rng.randrange(6)),x,y,0,0,(1.,1.,rng.uniform(.18,.79)))
for y in [-9,7]:
 add('Lightbox',79.44,y*2.38,-.9+rng.uniform(-2,3),180,1.38)
for i in range(-5,6):
 add('Viaduct',49.1+i*8.993,22.253*i,9.93,-22,over={'Ice':'Dim'})
 if i%2:add('Pier',49.1+i*8.993,22.253*i,9.93,-22)
for i in range(11):
 y=(i-5)*6.12
 add('Walkup'+str(i%3),20.22,y,-16.98,180)
 add('Walkup'+str((i+1)%3),20.22,y,-13.55,180)
 if i%2:add('Quay' if i==5 else 'Transit',17.41,y,-14.893,180,.89)

for j in range(4):
 add('Loom',5.42,.25,5.27+j*.109,0,(1,5,2))
for k,x,z,yaw in [('Swift',36.5,3.13,90),('Cab',41.,-3.19,-90)]:
 o=spawn(u.StaticMeshActor,'Courier '+k,(x*100,0,z*100),yaw)
 c=o.get_component_by_class(u.StaticMeshComponent);c.set_mobility(u.ComponentMobility.MOVABLE)
 c.set_static_mesh(u.load_asset(base+'Airway/SM_'+k));c.set_material(0,u.load_asset(base+'Airway/M_Airframe'))
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);prop(o,tags=[u.Name('Courier')])

add('Mezzanine')
add('Hangers',-8.058,3.15)
add('Understairs')
add('Collars',-8.058,3.15)
add('GalleyHandle',-7.84,.007)
add('NightSignal')
add('PartsCart',-5.68,.35,0,-3)

add('PegTools',-4.333,-4.055,1.09,90)
add('Charger',-2.82,1.145,.005)
add('LateDinner',-7.675,-1.362,.881,-8)

add('Waybill',-1.324,.267,.445,11,.73)
add('Waybill',-3.394,3.368,.764,16)
add('Cutout',-.203,-2.321,.88,180)
add('Cutout',-4.241,-1.94,1.13,180)
add('Catch',-1.45,-4.031)
for x,y,z in [(-4.966,1.463,2.545),(-1.778,-.878,2.565),(-6.413,2.924,2.551)]:
 add('Pendant',x,y,z)
for j,k in enumerate(['Stack','Parcels','Servers','Parcels','Tins']):
 add(k,-6.384,-1.468+j*.565,2.744,(-8,14,-3,3,15)[j],(.87,.9,1.18,.93,1.1)[j])
for j,k in enumerate(['Parcels','Stack','Tins']):add(k,-6.973,-1.276+j*.799,2.744,22*j,1.113)
for j,k in enumerate(['Parcels','Tins','Folio']):add(k,-.29,2.315+.526*j,.57,165+j*9,.52)
add('Cups',-2.079,-3.809,1.2264,90,.74)
add('Badges',-4.039,-3.954,1.839)
add('Gutter',over={'Rain':'Gutter'})
for j in range(3):
 a=add('LineCar'+str(j),49.1+6.5107*j,16.1144*j,10.07,-22,over={'Glaze':'TransitGlass','Warm':'Dim','Cyan':'Steel'})
 prop(a,tags=[u.Name('UpperLine')])
