"""Apply forest weather in the idle Amayadori editor, after throughfall_mesh.py."""
import json,runpy,unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
def script(name):return runpy.run_path(str(root/'Tools'/f'{name}.py'),run_name='throughfall')
lib=script('storm_materials')
M,E,node,send,h,finish,prop,base=[lib[k] for k in 'M E node send h finish prop base'.split()]
place=script('storm_place')
actors,get=place['a'],place['get']
air=script('forest_air')['GUST']
folder=root/'Saved/Throughfall'
def comp(name):return actors[name].get_component_by_class(u.StaticMeshComponent)
def plants(name):
 m=u.load_asset(base+'Materials/M_'+name)
 m.modify()
 existing={str(c.get_editor_property('desc')):c for c in (u.find_object(m,'MaterialExpressionCustom_'+str(i)) for i in range(100)) if c}
 rebuild='Cedar film' in existing
 near=name in ('Shrub','Fern')
 ground=name in ('WetForest','WetBog','WetLeaves')
 def add(kind,**kw):return node(m,kind,-2150,850,**kw)
 def scalar(k,v):return add('ScalarParameter',parameter_name=k,default_value=v)
 def code(tag,expr,pins,size=3):
  if rebuild:
   c=existing['Cedar '+tag]
   c.modify()
   return prop(c,code=expr)
  return prop(h(m,expr,pins,size,1040+len(pins)*148),desc='Cedar '+tag)
 def src(key):return M.get_material_property_input_node(m,getattr(u.MaterialProperty,'MP_'+key))
 if not rebuild:
  T=add('Time')
  P=add('WorldPosition',world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
  N=add('VertexNormalWS')
  V=add('CameraVectorWS')
  goal=scalar('FilmTo',1.)
  pins=dict(T=T,Goal=goal,Initial=scalar('FilmFrom',1.),Epoch=scalar('FilmAt',0.))
 else:pins={}
 on,off=(9.,48.) if ground else (1.85,12.) if near or name=='WetSaplings' else (3.,17.)
 film=code('film',f"""float tau=Goal>Initial?{on}:{off};
 return saturate(Goal+(Initial-Goal)*exp(-max(0.,T-Epoch)/tau));""",pins,1)
 # Patchy wetting favours upper faces. Anchor noise in undeformed world space.
 wet=code('wet',"""
 float3 A=P*float3(.047,.052,.016);
 float rainShadow=.65+.22*sin(A.x+sin(A.y)+A.z)+.13*cos(2.31*A.y+.47*A.z);
 float open=lerp(.22,1.,smoothstep(57.,142.,P.x));
 return saturate(Film*rainShadow*open*(.34+.66*abs(N.z)));
 """,{} if rebuild else dict(Film=film,P=P,N=N),1)
 if name in ('Fern','Shrub','WetUnderwood','WetSaplings'):
  motion=script('leaf_response')['bend'](name,air)
  if not rebuild:
   pins=dict(P=P,T=T,W=film,Rain=goal)
   if near:pins['Base']=add('ActorPositionWS')
  channels={'Blade':1,'Shelter':2,'Rib':3}
  if name in ('WetSaplings','WetUnderwood'):channels['Tex']=0
  def source(k):
   if k=='ChangedAt':return scalar('FilmAt',0.)
   if k=='Exposure':return scalar('LeafExposure',0.)
   if k=='Rate':return scalar('LeafRate',1.)
   if k=='Rain':return scalar('FilmTo',1.)
   if k=='T':return add('Time')
   if k=='W':return film
   return add('TextureCoordinate',coordinate_index=channels[k])
  extra=[*channels,'ChangedAt','Exposure','Rate']
  def extend(tag,keys):
   if not rebuild:
    for k in keys:pins[k]=source(k)
    return
   c=existing['Cedar '+tag]
   inputs=list(c.get_editor_property('inputs'))
   present={str(i.get_editor_property('input_name')) for i in inputs}
   missing=[k for k in keys if k not in present]
   if missing:
    c.modify()
    prop(c,inputs=inputs+[prop(u.CustomInput(),input_name=k) for k in missing])
    for k in missing:lib['plug'](source(k),c,k)
   assert len(M.get_inputs_for_material_expression(m,c))==len(inputs)+len(missing),name
  extend('bend',extra)
  send(code('bend',motion,pins),'WORLD_POSITION_OFFSET')
 elif not ground:
  flex='smoothstep(15.,140.,P.z)'
  power={'WetCanopy':4.3,'WetSprays':2.35}[name]
  motion=air+f"""
  float f={flex};
  float phase=.013*P.y+.018*P.x+.006*P.z;
  float fine=sin(.136*P.y+.085*P.x+.074*P.z);
  float2 wind=air.wind(T-.14-.12*f,P.y,P.x)/320.;
  float beat=frac(T*1.27+.28*sin(phase*7.)+.018*P.z);
  float tap=Rain*saturate(.23+.74*sin(phase*5.4+T*2.3))*sin(16.*beat)*exp(-6.*beat);
  float breeze=.22*sin(T*1.55+phase)+.081*sin(T*3.55+.7*phase);
  float2 shift={power}*(wind*(.32+.68*Rain)+float2(-.22,1.)*breeze);
  return f*float3(shift,-.095*length(shift)-.4*W-.85*tap+.12*Rain*fine*sin(5.1*T+phase));
  """
  if name=='WetCanopy':motion=motion.replace('float f='+flex,'float f=saturate(Tex.y)*'+flex)
  if not rebuild:
   pins=dict(P=P,T=T,W=film,Rain=goal)
   if name=='WetCanopy':pins['Tex']=add('TextureCoordinate')
  send(code('bend',motion,pins),'WORLD_POSITION_OFFSET')
 if not rebuild:
  dry=src('BASE_COLOR')
  rough=src('ROUGHNESS')
  glow=src('EMISSIVE_COLOR') or add('Constant3Vector',constant=u.LinearColor(0,0,0,1))
  assert dry and rough,name
 tint="float3(.90,1.13,.92)" if near else "float3(1.,1.,1.)"
 send(code('colour','return Dry.rgb*'+tint+'*(1.-Wet*'+('.38' if ground else '.21')+');',{} if rebuild else dict(Dry=dry,Wet=wet)),'BASE_COLOR')
 send(code('roughness','return max(.245,R.r*(1.-.61*Wet));',{} if rebuild else dict(R=rough,Wet=wet),1),'ROUGHNESS')
 # Soft skylight in the wet film and a cool, filtered highlight on near leaves.
 gloss="""
 float3 r=reflect(-V,N);
 float face=saturate(abs(dot(N,V)));
 float lobe=pow(saturate(dot(r,normalize(float3(.36,-.26,.89)))),5.);
 float edge=(1.-face)*(1.-face);
 float gleam=(.024+.091*edge+.135*lobe)*smoothstep(-.13,.75,r.z);
 float3 sky=float3(.54,.83,1.)*Wet*gleam;
 """
 if near:
  gloss+="""
  float3 p=P*1.55;
  float3 g=floor(p);
  float3 id=frac(g*float3(.113,.159,.131));
  id+=dot(id,id.zxy+19.34);
  id=frac((id.xxy+id.yzz)*id.zyx);
  float size=length(fwidth(p));
  float d=length(frac(p)-.5-(id-.5)*.43);
  float bead=(1.-smoothstep(.064,.23+.2*size,d))*(1.-smoothstep(.24,1.1,size));
  sky*=1.+3.7*bead;
  return Dry.rgb+sky*.64+Leaf.rgb*float3(.069,.117,.084)*(.6+.4*abs(N.z));
  """
 else:
  if name=='WetSaplings':gloss+=script('leaf_response')['glint']()
  gloss+='return Dry.rgb+sky*'+('.095;' if ground else '.29;')
 if not rebuild:
  pins=dict(Dry=glow,N=add('PixelNormalWS'),V=V,P=P,Wet=wet)
  if near:pins['Leaf']=dry
 if name=='WetSaplings':extend('sheen',extra+['T','W','Rain'])
 sheen=code('sheen',gloss,pins)
 # The time-of-day layer reads this same node on a material refresh.
 if 'Forest hours' not in existing:send(sheen,'EMISSIVE_COLOR')
 finish(m)
 print('FOREST MATERIAL',name)
def install():
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
 assert world.get_name()=='L_Amayadori'
 mesh=script('fit_room')['mesh']
 data=json.loads((folder/'paths.json').read_text())
 def model(key):return mesh(folder/('SM_'+key+'.fbx'),'Meshes/Throughfall')
 paths=model('Drizzle')
 assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_num_uv_channels(paths,0)==3
 c=comp('Drizzle');c.modify()
 c.set_static_mesh(paths)
 c.set_material(0,u.load_asset(base+'Materials/M_ForestRain'))
 prop(c,bounds_scale=1.32)
 def shrub(label,mesh,mat,pos,yaw=0,scale=1.):
  ob=get(label,u.StaticMeshActor,pos)
  c=comp(label);c.modify()
  c.set_static_mesh(mesh);c.set_material(0,u.load_asset(base+'Materials/M_'+mat))
  ob.set_actor_location_and_rotation(u.Vector(*pos),u.Rotator(yaw=yaw),False,False)
  ob.set_actor_scale3d(u.Vector(scale,scale,scale))
  c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  prop(c,cast_shadow=False,bounds_scale=1.23)
 # The stems are baked in bank coordinates. Translate their sprigs by the same amount.
 shift=json.loads((root/'Planning/layout.json').read_text())['evergreen_offset_y_cm']
 shrub('Evergreen stems',model('Evergreen'),'WetForest',(0,shift,0))
 for i,(kind,x,y,z,yaw,s) in enumerate(data['sprigs']):
  shrub('Evergreen %02d'%i,u.load_asset(base+'Meshes/SM_Shrub'+kind),'Shrub',(x,y+shift,z),yaw,s)
 for name in place['layers']:
  audio=actors['Rain '+name].get_component_by_class(u.AudioComponent)
  audio.modify();prop(audio,auto_activate=False)
 for name in actors:
  if name.startswith(('Fern','Shrub','Bank fern ','Edge fern ')):
   c=comp(name);c.modify();prop(c,bounds_scale=1.2)
 lib['pane']();lib['cascade']();lib['shower']()
 script('plant_hits')['install_meshes'](actors,mesh)
 for name in 'Fern Shrub WetSaplings WetUnderwood WetSprays WetCanopy WetBog WetLeaves WetForest'.split():plants(name)
 script('forest_hours')['apply']()
 runpy.run_path(str(root/'Tools/verify_map.py'),init_globals={'LIVE':True})
 assert u.EditorLoadingAndSavingUtils.save_map(world,'/Game/Amayadori/Maps/L_Amayadori')
 print('FOREST INSTALLED',data['direct'],data['drips'])
if __name__ in ('__main__','<run_path>'):install()
