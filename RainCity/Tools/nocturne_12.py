"""Tabletop hearth and individually movable throw pillows. Dimensions in centimetres."""
from nocturne import *
from nocturne_util import Batch
def tag(a,label,kind):
 a.set_actor_label(label);a.set_folder_path('V2/Nocturne/Hearth');a.tags=['RainCityV2','Nocturne',kind]

def pillows():
 import fabric_texture as f
 importlib.reload(f)
 dest=ROOT+'/Meshes/SM_LooseSateen'
 if not E.does_asset_exist(dest):assert E.duplicate_asset(ROOT+'/Meshes/SM_SateenSoft',dest)
 model=u.load_asset(dest)
 sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 if sub.get_simple_collision_count(model)<=0 and sub.get_convex_collision_count(model)<=0:
  assert sub.add_simple_collisions(model,u.ScriptingCollisionShapeType.NDOP26)>=0
  E.save_loaded_asset(model,False)
 assert sub.get_convex_collision_count(model)>0
 maps={k:u.load_asset(f.ROOT+'/Textures/Fabric026_8K_PNG_'+k) for k in ['Color','NormalDX','Roughness']}
 palette={'Copper':(1,.31,.143),'Spruce':(.043,.31,.265),'Flax':(.81,.76,.58)}
 count=0
 try:
  f.ROOT=ROOT;f.PALETTE={'Loose'+k:v for k,v in palette.items()}
  for a in actors():
   if group(a)!='V2/Nocturne/Upholstery':continue
   name=lab(a).split(' / ')[-1]
   if name not in palette:continue
   material=mat('Fabric026_Loose'+name) if E.does_asset_exist(ROOT+'/Materials/M_Fabric026_Loose'+name) else f.make_material('Loose'+name,maps,True)
   c=comps(a)[0];assert c.static_mesh.get_name()=='SM_SateenSoft'
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,world_space=True)
    obj=A.spawn_actor_from_class(u.StaticMeshActor,t.translation);tag(obj,name+' pillow '+str(i+1),'LoosePillow')
    body=obj.static_mesh_component;body.set_mobility(u.ComponentMobility.MOVABLE);body.set_static_mesh(model)
    body.set_material(0,material);body.set_material(1,material)
    body.set_collision_profile_name('NoCollision')
    obj.set_actor_transform(t,False,True);count+=1
   c.set_visibility(False);c.set_hidden_in_game(True)
 finally:importlib.reload(f)
 assert count==10
 return count

def arrange():
 # Absolute destinations make repeat builds safe. Recenter the chart printed on the book.
 cover=mat('Atlas')
 art=M.get_material_property_input_node(cover,u.MaterialProperty.MP_BASE_COLOR).get_editor_property('code')
 chart=material('HearthAtlas',art.replace('19933','19928').replace('P.y-31','P.y-36'),lit=True,rough=.46)
 joinery=None
 for a in actors():
  g=group(a);name=lab(a)
  if name.startswith('Lantern pool') and abs(a.get_actor_location().y)<60:
   a.set_actor_location(u.Vector(19953,-43,-14948),False,True)
  if g not in ['V2/Lounge','V2/Lighting','V2/Nocturne/Lanterns']:continue
  for c in comps(a):
   if not isinstance(c,u.InstancedStaticMeshComponent):continue
   if 'wood' in name and 'RoundedJoinery' in name:joinery=c.static_mesh
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,world_space=True);x,y,z=t.translation.to_tuple();x-=20000;z+=15000
    if not (-109<x<-36 and abs(y)<58 and 42<z<61):continue
    if g=='V2/Lighting' or name.endswith(('Lamp bands','Honey glow')):
     if y<-20:continue
     x+=9;y-=40
    elif 'dark' in name:x,y=-78,-37.5;t.rotation=u.Rotator(yaw=90).quaternion()
    elif 'ceramic' in name or 'soil' in name or name.endswith('Tea rest'):x,y=-83,-40
    elif 'Tea ' in name:x,y=-66,-30
    elif name.endswith('Bookmarks'):x,y=-86.4,36.9+i*2.2
    elif any(k in name for k in ['rust','teal','ivory']):
     x,y=-72,36
     if 'rust' in name:c.set_material(0,chart)
    else:continue
    t.translation=u.Vector(20000+x,y,z-15000)
    c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=True)
 assert joinery
 return joinery

def material(name,code,**kw):
 path=ROOT+'/Materials/M_'+name
 if E.does_asset_exist(path):
  m=mat(name)
  node=M.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR if kw.get('lit') else u.MaterialProperty.MP_EMISSIVE_COLOR)
  if node and node.get_editor_property('code')==code:return m
 return texture(name,code,**kw)

# Integrate light through the burner volume in world centimetres for true stereo depth.
FLAME="""
float3 q=P-float3(19930,0,-14946.5);
float3 ray=-normalize(V);
float3 ext=float3(14,14,25);
float3 exitT=(step(0,ray)*2*ext-float3(14,14,0)-q)/(ray+1e-6);
float path=min(min(exitT.x,exitT.y),exitT.z);
float ds=clamp(path,0,43)/36;
float3 radiance=0;
[loop] for(int j=0;j<36;j++){
 float3 p=q+ray*((j+.5)*ds);
 float h=p.z;
 float t=T*3.35-h*.54;
 float2 bend=float2(sin(t+p.y*.41)+.53*cos(1.73*t+p.x*.64),cos(t*1.15+p.x*.43)+.42*sin(2.37*t+p.y*.7));
 float2 xy=p.xy-bend*(.18+.105*h)-float2(.055*h,0);
 float a=atan2(xy.y,xy.x);
 float jet=floor(a*1.909859+.5);
 float phase=jet*2.618;
 float2 nozzle=float2(cos(jet*.523599),sin(jet*.523599))*6.85;
 if(length(xy)<3.2){nozzle=0;phase=1.84;}
 float power=13.2+3.8*sin(T*3.8+phase-h*.22)+2.6*cos(T*5.7-phase-h*.32)+1.17*sin(1.52*t+xy.x*.65);
 float f=h/power;
 float r=length(xy-nozzle);
 float width=max(.08,(1.34+.31*cos(phase+1.6*t))*(1-f)+.5*sin(saturate(f)*3.14));
 float d=r/width;
 float shell=exp2(-13*(d-.72)*(d-.72));
 float body=exp2(-4*d*d);
 float root=smoothstep(.3,2.4,h);
 float fade=(1-smoothstep(.74,1.08,f))*smoothstep(.03,.67,h);
 float3 color=lerp(float3(.11,.49,3.9),lerp(float3(6.2,2.05,.19),float3(3.8,.36,.025),saturate(f)),root);
 radiance+=ds*fade*(color*(.53*shell+.36*body)+float3(2.6,1.36,.43)*body*root*(1-saturate(f)));
}
return .63*radiance;
"""
def hearth(b):
 wood=arrange()
 metal=material('HearthIron','return float3(.048,.056,.078)*(.95+.05*sin(P.z*41));',lit=True,rough=.37)
 satin=material('HearthNickel','return float3(.48,.485,.51);',lit=True,rough=.23)
 stone=material('HearthCobalt','''float3 n=normalize(N);
 float highlight=pow(saturate(dot(reflect(-normalize(V),n),normalize(float3(-.24,.38,1)))),17);
 float shine=pow(saturate(1-abs(dot(n,V))),3);
 return lerp(float3(.009,.018,.125),float3(.036,.23,.84),R*R)*(.65+.8*abs(n.z)) + float3(.38,.58,.93)*shine+float3(3,2.2,1.8)*highlight;''')
 glass=material('WindGlass','''float edge=pow(1-saturate(abs(dot(N,V))),4);
 float2 q=P.xy-float2(19930,0);
 float s=abs(N.x)>.5?q.y:q.x;
 float hot=pow(saturate(1-abs(s+.19*(P.z+14946))/13),3);
 return float3(.022,.061,.076)*(.46+edge*4)+float3(.23,.078,.008)*hot*(.71+.25*sin(4*T+s*.45));''',blend=True)
 edge=material('GlassEdge','return float3(.22,.46,.51)*(.64+.59*abs(V.z));')
 flame=material('HearthJets',FLAME,blend=True)
 if flame.get_editor_property('two_sided'):
  flame.set_editor_property('two_sided',False);assert not list(M.recompile_material(flame));E.save_loaded_asset(flame,False)
 def put(name,x,y,z,d,m,me='Cube',rot=(0,0,0)):
  b.put(name,(x-70,y,z),d,m,rot,me,True)
 put('Shadow plinth',0,0,43.27,(28.7,28.7,1.54),metal,wood)
 put('Reveal',0,0,44.25,(29.7,29.7,.56),satin,wood)
 put('Enamel casing',0,0,48.55,(32,32,8.6),metal,wood)
 put('Burner pan',0,0,52.75,(29,29,.46),material('CobaltBed','return float3(.024,.041,.134);'),wood)
 put('Flame chamber',0,0,66,(28,28,25),flame)
 for i in range(4):
  a=i*math.pi/2;co=math.cos(a);si=math.sin(a)
  def rail(name,r,z,d,m):put(name,co*r,si*r,z,d,m,'Cube',(0,0,90*i))
  rail('Lip',15.17,53,(1.44,31.76,.76),metal)
  rail('Glass',14.35,59.35,(.23,28.55,12.85),glass)
  rail('Polished edges',14.35,65.77,(.27,28.74,.112),edge)
  for j in [-1,1]:
   x,y=co*14.33-si*j*14.33,si*14.33+co*j*14.33
   if j==1:
    put('Corner posts',x,y,59.3,(.119,.119,12.9),edge)
    put('Clips',x,y,54.27,(2.08,2.08,2.36),satin,wood)
 for x,d,r,m in [(-16.22,.6,3.9,satin),(-16.88,1.17,3.37,metal),(-17.5,.13,2.72,satin),(-17.61,.12,2.49,metal)]:
  put('Valve '+str(r),x,8,48.6,(r,r,d),m,'Cylinder',(0,90,0))
 put('Valve index',-17.7,8,49.45,(.07,.14,.59),edge)
 rng=random.Random(181)
 for i in range(18):
  for j in range(18):
   x,y=[(k-8.5)*1.53+rng.uniform(-.31,.31) for k in [i,j]]
   d=rng.uniform(1.78,2.63)
   put('Cobalt glass',x,y,53.17+rng.uniform(-.39,.43),(d,d*.83,d*.65),stone,'Sphere',(rng.uniform(0,50),rng.uniform(0,45),rng.uniform(0,170)))
 light=A.spawn_actor_from_class(u.PointLight,u.Vector(19930,0,-14934));tag(light,'Firelight','GasFlame')
 c=light.point_light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS);c.set_cast_shadows(False);c.set_editor_property('source_radius',10)
 point(light,116,(1,.30,.075),197)

def build():
 assert E.does_asset_exist(LEVEL+'_BeforeHearth')
 b=Batch('Hearth')
 hearth(b)
 return dict(pillows=pillows(),hearth=b.counts())
