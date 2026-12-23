from nocturne import *
from nocturne_util import Batch,mesh
def build():
 import atmosphere_polish as atm
 b=Batch('Lanterns')
 shells={k:mesh('SM_'+k+'Soft') for k in ['DeepSeat','Bolster','Sateen']}
 brass=texture('Oxide','return float3(.075,.035,.016);',lit=True,rough=.28)
 paper=texture('Mulberry','''float t=.9+.07*sin(P.z*4)+.03*sin(P.y*8+sin(P.x*16));
return float3(20,6.18,1.46)*t*(.50+.50*abs(dot(V,N)));''')
 amber=texture('Honey','float2 p=(UV-.5)*2;return float3(1.5,.36,.063)*pow(saturate(1-length(p)),4);',True)
 gild=texture('GoldLeaf','return float3(.77,.5,.187);',lit=True,rough=.38)
 book=texture('Atlas','''
float2 q=float2(P.x-19933,P.y-31);
q=mul(float2x2(.99619,-.08716,.08716,.99619),q);
float cover=max(abs(q.x)/12.55,abs(q.y)/14.62);
float r=length(q/float2(1,1.2));float a=atan2(q.y,q.x);
float border=step(abs(cover-1),.009)+step(abs(cover-.97),.004);
float chart=step(abs(r-7),.086)+step(abs(r-6.3),.042)+step(abs(r-5.1-.7*sin(6*a)),.058);
float star=step(abs(sin(a*4))*r*r,2.1)*step(r,6.35);
float gold=saturate((border+chart+star)*step(.6,N.z));
return lerp(float3(.082,.102,.134),float3(.93,.61,.28),gold);''',lit=True,rough=.46)
 rug=texture('Kilim','''
float2 q=float2(P.x-19903,P.y);float2 f=abs(frac(q/float2(16,14))-.5);
float d=f.x+f.y;float gr=.5+.25*sin(q.x*11)+.25*cos(q.y*16);
float edge=max(abs(q.x)/112,abs(q.y)/150);
float outline=step(abs(d-.36),.033)+step(d,.075)+step(abs(edge-.924),.012);
return lerp(float3(.033,.065,.061),float3(.25,.132,.067),saturate(outline)*.78)*(.75+.45*gr);''',lit=True,rough=.93)
 lane=texture('RoadLights','return lerp(float3(6,2.2,.58),float3(1.6,3.1,4.3),step(.83,R))*(.48+.65*R);')
 star=texture('StreetScatter','float2 q=(UV-.5)*2;return lerp(float3(1.7,.77,.27),float3(.4,1.24,1.5),step(.78,R))*pow(saturate(1-length(q)),4)*(.3+.9*R);',True)
 old=atm.ROOT
 try:
  atm.ROOT=ROOT
  rain=atm.material('M_SilverRain','return lerp(float3(.33,.46,.55),float3(.17,.29,.35),C.b)*(.3+C.g*.7)*2.75;',
   'return pow(saturate(1-abs(UV.x-.5)*2),.5)*sin(UV.y*3.14159)*.78;',
   'float a=frac(T*(.68-C.b*.14)+C.r);return float3(-32*a,8*sin(T*.08)*a,700-1250*a);')
 finally:atm.ROOT=old
 def change(c,i,x=None,y=None,z=None,dims=None):
  t=c.get_instance_transform(i,world_space=True);q=t.translation
  t.translation=u.Vector(20000+x if x!=None else q.x,y if y!=None else q.y,z-15000 if z!=None else q.z)
  if dims:t.scale3d=u.Vector(*(k/100 for k in dims))
  c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=True)
 for a in actors():
  g=group(a);name=lab(a)
  if g=='V2/Plants' and name.endswith('LoungePlant'):
   c=comps(a)[0]
   change(c,0,dims=(73,73,76));change(c,1,dims=(80,80,78))
  if g=='V2/Nocturne/Upholstery':
   for c in comps(a):
    k=c.static_mesh.get_name().removeprefix('SM_').removesuffix('Soft')
    if k in shells:c.set_static_mesh(shells[k])
    if k=='SettledQuilt':change(c,0,-17,-124,9.4)
  if g=='V2/Lounge':
   for c in comps(a):
    if 'ivory' in name and 'RoundedJoinery' in name:change(c,0,x=-97,dims=(226,302,1.5))
    if 'rug' in name:
     c.set_material(0,rug);change(c,0,x=-97,dims=(224,300,1.5))
    if 'rust' in name and 'RoundedJoinery' in name:c.set_material(0,book)
    if 'ivory' in name and name.endswith('Cube'):
     for i in range(2):change(c,i,dims=(27.45,32.2,2.77))
    if 'metal' in name and name.endswith('Cube'):
     for i in range(c.get_instance_count()):
      t=c.get_instance_transform(i,world_space=True)
      if t.scale3d.z>3 and t.translation.x>20000:change(c,i,x=49)
    if 'wood' in name and 'RoundedJoinery' in name:walnut=c.get_material(0);joinery=c.static_mesh
  if name=='Wood067 · Deck':
   deck=comps(a)[0];wet=deck.get_material(0)
   dest=ROOT+'/Materials/M_Rainwood';m=u.load_asset(dest) if E.does_asset_exist(dest) else E.duplicate_asset(wet.get_path_name().split('.')[0],dest)
   e=M.get_material_property_input_node(m,u.MaterialProperty.MP_ROUGHNESS)
   original=e.get_editor_property('code')
   if 'float edge=' in original:
    e.set_editor_property('code',original.split('float edge=')[0]+'''float edge=smoothstep(8,158,P.x-20000);
float patch=.68+.24*sin(P.y*.53+sin(P.x*.19))+.08*sin(P.y*.35+P.x*.89);
return lerp(.35+.25*r,.15+.12*r,edge*patch*saturate(N.z));''')
    m.set_editor_property('used_with_instanced_static_meshes',True);assert not list(M.recompile_material(m));E.save_loaded_asset(m)
   deck.set_material(0,m)
  if name=='Rain depth layers':a.static_mesh_component.set_material(0,rain)
  if name=='Warm lounge key':point(a,395,(1,.58,.34),460)
  if name=='Balcony bounce':point(a,316,(.36,.63,1),420)
  if name=='Distance haze':a.component.set_editor_property('fog_inscattering_luminance',u.LinearColor(.44,.9,1.15,1))
  if g=='V2/Lighting' and 'amber' in name:comps(a)[0].set_material(0,paper)
  if name=='Lantern pool' and abs(a.get_actor_location().y)<10:point(a,44,(1,.35,.115),141)
  if name=='Radiance / Twin signals':
   c=comps(a)[0];change(c,0,y=90000);change(c,1,y=134000)
  if name=='Radiance / Glass scatter':
   c=comps(a)[0]
   for i,k in enumerate(['obsidian','lesser']):
    h=next(h for h in layout.load()['landmarks'] if h['id']==k)
    x,y,z=layout.world(layout.load(),h['x'],h['y'])
    change(c,i+2,y=(y*(1-145/(x-200)))*100,z=(z+h['height_m']-109)*100+15000,dims=(21600,14700,100))
 def put(name,p,d,m,me='Cube',r=(0,0,0)):b.put(name,p,d,m,r,me,True)
 def glow(x,y,z,s):
  for j in range(5):
   put('Lamp bands',(x,y,z+s*(6+j*6)),(17.55*s,17.55*s,.97*s),brass,'Cylinder')
  put('Honey glow',(x-10*s,y,z+18*s),(92*s,92*s,1),amber,'Plane',(0,90,0))
 for x,y,z,s in [(-197,-192,37,.8),(-197,192,37,.8),(-56,-3,43,.45),(147,140,5,.8)]:glow(x,y,z,s)
 for x,y,s in [(118,-69,1.1),(155,65,.88)]:
  z=4
  for h in [1,35]:
   put('Lamp crown',(x,y,z+h*s),(22*s,22*s,3*s),brass,'Cylinder')
   put('Brass inlay',(x,y,z+(h+.65)*s),(22.22*s,22.22*s,.4*s),gild,'Cylinder')
  put('Paper shade',(x,y,z+18*s),(16*s,16*s,31*s),paper,'Cylinder')
  for i in range(12):
   t=i*math.pi/6;put('Mullions',(x+9*s*math.cos(t),y+9*s*math.sin(t),z+18*s),(.94*s,.94*s,34*s),brass)
  glow(x,y,z,s)
  a=A.spawn_actor_from_class(u.PointLight,u.Vector(20000+x,y,-15000+z+18*s));a.set_actor_label('Lantern spill');a.tags=['RainCityV2','Nocturne'];a.set_folder_path('V2/Nocturne/Lanterns')
  c=a.point_light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_cast_shadows(False);c.set_editor_property('source_radius',6)
  point(a,276*s,(1,.245,.068),180)
 # Incised rail cap and the smaller objects in the tea tray.
 put('Handrail',(230,0,99.3),(7,485,2.1),walnut,joinery)
 put('Tea rest',(-82,-29,45.67),(14,14,.4),brass,'Cylinder')
 put('Tea tin',(-64,-19,49.36),(9,9,7.8),brass,'Cylinder')
 put('Tea lid',(-64,-19,53.44),(9.2,9.2,.5),gild,'Cylinder')
 put('Tea knob',(-64,-19,54.1),(2,2,1.2),brass,'Cylinder')
 for i in [-1,1]:put('Bookmarks',(-81.4,33+i*1.1,49.3),(5,.9,.1),gild,'Cube',(0,0,-5))
 L=layout.load();rng=random.Random(355)
 for road in L['roads']:
  if road['id'] not in ['mono','sky','east','west','meridian','blvd','ring','concourse','terrace']:continue
  for i,p in enumerate(road['points']):
   x,y,z=layout.world(L,*p,road['elevation_m']+16)
   if abs(y)>x*1.8 or x<450:continue
   y+=rng.choice([-1,1])*road['width_m']*.39
   if rng.random()<.19:b.put('Street diffusion',(x,y,z),(83,133,1),star,(0,90,math.degrees(math.atan2(y,x-200))),'Plane')
   if rng.random()<.68:b.put('Highway lights',(x,y,z),(5,5,6),lane)
 for h in L['buildings']:
  if h['district'] not in ['sprawl','plaza','circuit','east','screen'] or rng.random()>.44:continue
  x,y,z=layout.world(L,h['x'],h['y'])
  if x<725 or abs(y)>x*1.55:continue
  z+=h['height_m']+6
  b.put('Highway lights',(x,y,z),(4,4,6),lane)
  if rng.random()<.74:
   r=rng.uniform(63,167);b.put('Street diffusion',(x-5,y,z),(r*.74,r,1),star,(0,90,math.degrees(math.atan2(y,x-200))),'Plane')
 for x,y,z,w,h in [(1560,-210,-776,2810,570),(2770,550,-707,4300,594),(3950,-1370,-585,3920,663)]:
  b.put('Low smog',(x,y,z),(h,w,1),mat('Inversion'),(0,90,math.degrees(math.atan2(y,x-200))),'Plane')
 return b.counts()
