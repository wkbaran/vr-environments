"""Build the independent Tideglass perch in a separate candidate map.

The original L_Tideglass and the RainCity-derived template are not saved or
modified. New materials/meshes live in /Game/TideglassV3. Only shared control,
audio, rain-effect and movable pillow assets are retained from the prior scene.
"""
from pathlib import Path
import unreal as u, sys, json, re, traceback, runpy

tools=Path(__file__).resolve().parent; project=tools.parent
assert project.name=='Tideglass' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==project
sys.path.insert(0,str(tools))
import shaders as s, storm
import perch_materials as pbr
from scene import LEVEL_V3,validate_v3,survey,write_survey
from perch_fingerprint import fingerprint

BASE='/Game/Retreat/Maps/L_Tideglass'
LEVEL=LEVEL_V3
ASSET='/Game/TideglassV3'
SOURCE=tools/'SourcesV3'
REVIEW=project/'Review'/'V3';REVIEW.mkdir(parents=True,exist_ok=True)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
W=u.get_editor_subsystem(u.UnrealEditorSubsystem)
E=u.EditorAssetLibrary; M=u.MaterialEditingLibrary; T=u.AssetToolsHelpers.get_asset_tools()
ORIGIN=u.Vector(20000,0,-15000)
layout=json.loads((SOURCE/'perch_layout.json').read_text())
import shorebreak
coast={
 'Headland':(pbr.rock_hq,None,False), 'Habitat':(storm.habitat.replace('5.5,1.28,.275','6.5,1.27,.21').replace('14,6.3,1.68','14,4.5,.93'),None,False),
 'Glazing':(s.glass,None,True), 'Canopy':(pbr.garden_hq,pbr.botanical_sway,False),
 'Sound':(pbr.ocean_hq,pbr.lift_hq,False), 'Spindrift':(shorebreak.spray,shorebreak.travel,True), 'SeaFret':(s.mist.replace('fog*.34','fog*.047'),None,True),
}

def vec(*xyz):return ORIGIN+u.Vector(*xyz)

# Keep the existing mesh and its baked lighting. Sink the distant artificial basalt bank.
coast['Headland']=(coast['Headland'][0],"""
float2 coastXY=(P.xy-float2(20000.,0.))*.01;
return float3(0.,0.,-3600.*smoothstep(204.,231.,length(coastXY)));
""",coast['Headland'][2])
# The sea stack and its treetops share meshes with the mainland.
# Transform both from the waterline and move the breaker masks with them.
island_offset="""
float3 original=(P-float3(20000,0,-15000))*.01;
float2 baseXY=original.xy-float2(82.,141.);
if(dot(baseXY,baseXY)<729.){
 // Form a sloping, wave-cut shoulder and a lower crown from the original basalt rings.
 float z=original.z+11.;
 float rise=max(z,0.);
 float shelf=1.-smoothstep(.4,3.8,abs(z-1.25));
 float swell=1.+.07*shelf+.055*sin(.62*baseXY.y+.33*baseXY.x);
 float2 rockXY=baseXY*float2(2.27,1.73)*swell;
 rockXY.x-=.19*min(rise,16.)+.14*rockXY.y;
 rockXY.y+=.43*sin(baseXY.x*.73+.11*rise);
 float shoulder=smoothstep(1.,11.,rise);
 float crown=smoothstep(10.,22.,rise);
 float height=min(0.,z)*1.32+rise*1.18-5.3*crown-1.65*shoulder;
 height+=shoulder*(.29*baseXY.x-.16*baseXY.y+.44*sin(.78*baseXY.x+.49*baseXY.y));
 float u=rockXY.x*.956-rockXY.y*.293;
 float cap=16.9-.036*(u-4.)*(u-4.)+.38*sin(.74*u)+.25*sin(rockXY.y);
 cap=max(1.25,cap);
 float blend=max(0.,3.-abs(height-cap));
 height=min(height,cap)-blend*blend/12.+.13*rise;
 float3 stackPos=float3(float2(39.,128.)+rockXY,height-11.);
 return (stackPos-original)*100.;
}
"""
for part in ('Headland','Canopy'):
 shader,motion,blend=coast[part]
 coast[part]=(storm.offshore_light(shader),island_offset+motion,blend)
def moved_foam(s):
 return s.replace('float2(82,141)','float2(39,128)').replace('float2(79,153)','float2(29.4,148.8)').replace('float2(1.09,.82))-7.77','float2(.94,.82))-15.6').replace('-2.745','-5.35')
coast['Sound']=(storm.offshore_light(moved_foam(pbr.ocean_hq)),moved_foam(pbr.lift_hq),False)
ocean_parameters=dict(SwellSpacingMetres=36.7,SwellHeight=1.,SwellSpeed=1.,ShoreFoam=1.)
def flip_texture():
 task=u.AssetImportTask();task.filename=str(SOURCE/'T_FLIPBreak.png')
 task.destination_path=ASSET;task.destination_name='T_FLIPBreak'
 task.automated=True;task.replace_existing=True;task.save=True
 T.import_asset_tasks([task])
 tex=u.load_asset(ASSET+'/T_FLIPBreak');assert isinstance(tex,u.Texture2D)
 tex.set_editor_property('srgb',False)
 tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
 tex.set_editor_property('never_stream',True)
 assert E.save_loaded_asset(tex,False)
 return tex

def crashing_surf(actor):
 task=u.AssetImportTask()
 task.filename=str(SOURCE/'A_Breakers.wav');task.destination_path=ASSET
 task.destination_name='A_Breakers';task.automated=True;task.save=True;task.replace_existing=True
 T.import_asset_tasks([task])
 wave=u.load_asset(ASSET+'/A_Breakers')
 assert isinstance(wave,u.SoundWave)
 wave.set_editor_property('looping',True)
 wave.set_editor_property('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT)
 assert E.save_loaded_asset(wave,False)
 actor.modify();c=actor.audio_component;c.modify();c.set_sound(wave)
 c.set_editor_property('pitch_multiplier',1.)
 u.log('IMPACT WAVE '+str(wave.get_path_name())+' '+str(wave.get_editor_property('duration')))
def ocean_instance(parent):
 name='MI_CoastalSwell'
 path=ASSET+'/'+name
 inst=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,ASSET,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
 assert inst
 M.set_material_instance_parent(inst,parent)
 M.update_material_instance(inst)
 assert E.save_loaded_asset(inst,False)
 u.log('TIDEGLASS SWELL '+str({k:M.get_material_instance_scalar_parameter_value(inst,k) for k in ocean_parameters}))
 return inst

def make_material(name,code,*,unlit=False,additive=False,wpo=None,rough=.7,metal=0,two_sided=False,surface=None):
 if name=='M_PerchRug':surface=None
 path=ASSET+'/'+name
 m=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,ASSET,u.Material,u.MaterialFactoryNew())
 assert m,name
 M.delete_all_material_expressions(m)
 m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT if unlit else u.MaterialShadingModel.MSM_DEFAULT_LIT)
 liquid=name=='M_PerchTea'
 m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT if liquid else u.BlendMode.BLEND_ADDITIVE if additive else u.BlendMode.BLEND_OPAQUE)
 m.set_editor_property('two_sided',two_sided)
 def scalar(value,prop,y):
  a=M.create_material_expression(m,u.MaterialExpressionConstant,-300,y);a.r=value
  assert M.connect_material_property(a,'',prop),name
 if liquid:scalar(.80,u.MaterialProperty.MP_OPACITY,380)
 if additive:
  m.set_editor_property('use_translucency_vertex_fog',False);scalar(1,u.MaterialProperty.MP_OPACITY,380)
 if not unlit:
  if not surface:scalar(rough,u.MaterialProperty.MP_ROUGHNESS,390)
  scalar(metal,u.MaterialProperty.MP_METALLIC,520)
 def graph(code,prop,y):
  node=M.create_material_expression(m,u.MaterialExpressionCustom,-360,y)
  node.set_editor_property('code',code);node.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
  fields={'Exposure':u.MaterialExpressionTextureCoordinate,'P':u.MaterialExpressionWorldPosition,'UV':u.MaterialExpressionTextureCoordinate,
          'V':u.MaterialExpressionCameraVectorWS,'T':u.MaterialExpressionTime,
          'RainAmount':u.MaterialExpressionScalarParameter}
  fields['FlipTex']=u.MaterialExpressionTextureObject
  fields['SlopeNormal']=u.MaterialExpressionPixelNormalWS
  fields.update({k:u.MaterialExpressionScalarParameter for k in ocean_parameters})
  inputs=[]
  for key in fields:
   if re.search(r'\b'+key+r'\b',code):
    i=u.CustomInput();i.set_editor_property('input_name',key);inputs.append(i)
  node.set_editor_property('inputs',inputs)
  for j,i in enumerate(inputs):
   key=str(i.get_editor_property('input_name'));expr=M.create_material_expression(m,fields[key],-790,y+170*j)
   if key=='FlipTex':
    expr.set_editor_property('texture',flip_texture())
    expr.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_MASKS)
   if key=='Exposure':expr.set_editor_property('coordinate_index',1)
   if key in ocean_parameters:
    expr.set_editor_property('parameter_name',key);expr.set_editor_property('default_value',ocean_parameters[key])
    expr.set_editor_property('group','Coastal swell')
   if key=='RainAmount':expr.set_editor_property('parameter_name','RainAmount');expr.set_editor_property('default_value',1.)
   assert M.connect_material_expressions(expr,'',node,key),(name,key)
  if prop is not None:assert M.connect_material_property(node,'',prop),name
  return node
 if name=='M_PerchRug':
  code=s.common+"""
float2 carpet=(p.xy-float2(-.87,.21))/float2(1.30,.99);
float radius=length(carpet);
float2 yarn=p.xy*float2(223.,312.);
float grain=c.n(yarn+.24*c.n(yarn*.53));
float nap=c.f(p.xy*14.);
float fuzz=c.n(p.xy*750.);
float pixel=max(length(ddx(p)),length(ddy(p)));
float fiber=(grain-.5)*(1.-smoothstep(.002,.009,pixel))+.63*(fuzz-.5)*(1.-smoothstep(.0007,.003,pixel));
float3 wool=lerp(float3(.27,.208,.145),float3(.52,.418,.295),nap);
float binding=smoothstep(.959,.967,radius);
float trim=1.-smoothstep(.008,.013,abs(radius-.897));
float piping=1.-smoothstep(.002,.006,abs(radius-.924));
wool=lerp(wool,float3(.063,.129,.126),max(binding,.86*trim));
wool=lerp(wool,float3(.19,.102,.042),piping);
float2 row=p.xy*float2(112.,156.);
row.x+=.46*sin(1.71*floor(row.y))+.21*c.n(row*.47);
float2 q=frac(row)-.5;
float loopTop=1.-smoothstep(.18,.58,length(q));
float dye=c.n(floor(row)+.52);
float aa=1.-smoothstep(.002,.008,pixel);
float napLight=dot(V.xy,float2(.57,.32))*(nap-.5);
wool*=1.+aa*(.41*(loopTop-.5)+.52*(dye-.5))+.9*fiber+.36*(c.n(p.xy*47.)-.5)+napLight;
return wool*((Exposure.x>.01)?.16+.84*Exposure.x:1.);
"""
  graph(s.common+"""
float2 yarn=p.xy*float2(223.,312.);
float fade=1.-smoothstep(.001,.009,max(length(ddx(p)),length(ddy(p))));
float2 row=p.xy*float2(112.,156.);
row.x+=.46*sin(1.71*floor(row.y))+.21*c.n(row*.47);
float2 q=frac(row)-.5;
float2 pile=q*(1.-smoothstep(.36,.59,length(q)))*1.32;
return normalize(float3((pile+(float2(c.n(yarn),c.n(yarn+12.3))-.5)*.95)*fade,1.));
""",u.MaterialProperty.MP_NORMAL,580)
 base=graph(code,None if surface else (u.MaterialProperty.MP_EMISSIVE_COLOR if unlit else u.MaterialProperty.MP_BASE_COLOR),0)
 if surface:
  paths,tint,amount,normal_strength=surface
  def sample(path,y):
   tex=u.load_asset(path);assert isinstance(tex,u.Texture2D),path
   n=M.create_material_expression(m,u.MaterialExpressionTextureSample,-800,y)
   n.set_editor_property('texture',tex)
   # Texture sampler semantics match the existing immutable texture asset.
   comp=str(tex.get_editor_property('compression_settings')).upper();srgb=tex.get_editor_property('srgb')
   if 'NORMALMAP' in comp:kind='NORMAL'
   elif 'MASKS' in comp:kind='MASKS'
   elif 'GRAYSCALE' in comp or 'ALPHA' in comp:kind='GRAYSCALE' if srgb else 'LINEAR_GRAYSCALE'
   else:kind='COLOR' if srgb else 'LINEAR_COLOR'
   n.set_editor_property('sampler_type',getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
   return n
  def combine(code,inputs,prop,y):
   n=M.create_material_expression(m,u.MaterialExpressionCustom,-300,y);n.set_editor_property('code',code);n.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
   ci=[]
   for _,_,key in inputs:
    i=u.CustomInput();i.set_editor_property('input_name',key);ci.append(i)
   n.set_editor_property('inputs',ci)
   for expr,out,key in inputs:assert M.connect_material_expressions(expr,out,n,key),(name,key)
   assert M.connect_material_property(n,'',prop),name
   return n
  rgb=sample(paths[0],-470);normal=sample(paths[1],-250);r=sample(paths[2],-80)
  t=','.join(str(v) for v in tint)
  diffuse_inputs=[(base,'','Base'),(rgb,'RGB','TexColor')]
  modulation='float ao=1.;'
  if name in ('M_PerchStone','M_PerchRug','M_PerchTimber'):
   diffuse_inputs.append((M.create_material_expression(m,u.MaterialExpressionWorldPosition,-850,350),'','WorldPoint'))
   modulation=pbr.contact
  ambient=M.create_material_expression(m,u.MaterialExpressionTextureCoordinate,-890,605)
  ambient.set_editor_property('coordinate_index',1)
  diffuse_inputs.append((ambient,'','ShadeUV'))
  modulation+=f"float3 dye=lerp(Base,TexColor*float3({t}),{amount});ao*=ShadeUV.x>.01?(.16+.84*ShadeUV.x):1.;"
  if name=='M_PerchSage':
   modulation+="dye=float3(.058,.267,.255)*(.52+2.15*dot(TexColor,float3(.55,.32,.13)));ao=max(.66,ao);"
  if name=='M_PerchLinen':
   modulation+="dye*=float3(1.21,1.44,1.46);ao=max(.58,ao);"
  if name=='M_PerchTimber':
   modulation+="""
if(pos.z>.025 && pos.z<.049){
 float row=floor((pos.y+2.431)/.143);
 float board=frac(sin(row*62.51+floor((pos.x+2.12-fmod(row,3.)*.59)/2.04)*44.1)*2179.4);
 dye*=lerp(float3(.69,.74,.76),float3(1.23,1.29,1.25),board);ao=max(.55,ao);
}"""
  if name=='M_PerchRug':
   modulation+="""
float2 coord=(pos.xy-float2(-.87,.21))/float2(1.30,.99);
float radius=length(coord);float phi=atan2(coord.y,coord.x);
float stitch=abs(frac(phi*22.91831)-.5);
float chevron=abs(radius-.802-.082*stitch);
float stripe=max(1.-smoothstep(.008,.012,chevron),1.-smoothstep(.021,.026,abs(radius-.92)));
stripe=max(stripe,1.-smoothstep(.003,.006,abs(radius-.748)));
dye*=lerp(float3(.98,.9,.77),float3(.11,.30,.32),stripe);
"""
  color=combine(modulation+'return ao*dye;',diffuse_inputs,u.MaterialProperty.MP_BASE_COLOR,-250)
  base=color
  if name=='M_PerchTimber':
   grainUV=M.create_material_expression(m,u.MaterialExpressionTextureCoordinate,-840,890)
   combine(s.common.split('float3 p=')[0]+"""
float2 grain=WoodUV*float2(172.,1160.);
grain.y+=3.5*c.n(WoodUV*float2(17.,42.));
float2 split=float2(c.n(grain+.41)-.5,c.n(grain+float2(0.,.47))-c.n(grain-float2(0.,.47)));
float fade=1.-smoothstep(.55,2.,max(length(ddx(grain)),length(ddy(grain))));
return normalize(float3(TexNormal.xy*1.74+float2(.09,.32)*split*fade,max(.18,TexNormal.z)));
""",[(normal,'RGB','TexNormal'),(grainUV,'','WoodUV')],u.MaterialProperty.MP_NORMAL,95)
  else:
   combine(f'return normalize(float3(TexNormal.xy*{normal_strength},max(.001,TexNormal.z)));',[(normal,'RGB','TexNormal')],u.MaterialProperty.MP_NORMAL,95)
  combine(f'float v=clamp(lerp({rough},SampleR,.72),.18,.98);return float3(v,v,v);',[(r,paths[3],'SampleR')],u.MaterialProperty.MP_ROUGHNESS,285)
 # Approximate diffuse sky bounce under the roof in the forward VR renderer.
 if not unlit and name.startswith('M_Perch'):
  bounce=M.create_material_expression(m,u.MaterialExpressionCustom,200,735)
  bounce.set_editor_property('code','return Diffuse*float3(.19,.25,.32);')
  bounce.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
  pin=u.CustomInput();pin.set_editor_property('input_name','Diffuse');bounce.set_editor_property('inputs',[pin])
  assert M.connect_material_expressions(base,'',bounce,'Diffuse')
  assert M.connect_material_property(bounce,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 if wpo:graph(wpo,u.MaterialProperty.MP_WORLD_POSITION_OFFSET,850)
 errors=list(M.recompile_material(m));assert not errors,(name,str(errors)[:2000])
 if surface:u.log('TIDEGLASS PBR '+name+' '+str(paths[:3]))
 assert E.save_loaded_asset(m,False),name
 return m

def import_mesh(name):
 file=SOURCE/(name+'.fbx');assert file.is_file(),file
 task=u.AssetImportTask();task.filename=str(file);task.destination_path=ASSET;task.destination_name=name
 task.automated=True;task.save=True;task.replace_existing=True;task.replace_existing_settings=True
 opt=u.FbxImportUI();opt.import_mesh=True;opt.import_materials=False;opt.import_textures=False;opt.import_as_skeletal=False
 opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
 data=opt.static_mesh_import_data;data.combine_meshes=True;data.auto_generate_collision=False;data.generate_lightmap_u_vs=False
 data.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 task.options=opt;T.import_asset_tasks([task]);mesh=u.load_asset(ASSET+'/'+name)
 assert mesh and isinstance(mesh,u.StaticMesh),name
 assert E.save_loaded_asset(mesh,False),name
 return mesh

def spawn(label,mesh,mat,tag,shadow=False):
 a=A.spawn_actor_from_class(u.StaticMeshActor,ORIGIN);assert a,label
 a.set_actor_label(label);a.set_folder_path('Tideglass V3/'+('Coast' if tag=='CoastV3' else 'Perch'))
 a.tags=[tag];c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,mat)
 c.set_cast_shadow(shadow);c.set_collision_profile_name('NoCollision')
 if label in ('Sound','Spindrift'):c.set_editor_property('bounds_scale',1.5)
 return a

def place(actor,coords,yaw=None):
 actor.set_actor_location(vec(*coords),False,False)
 if yaw is not None:actor.set_actor_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False)

def light(label,xyz,intensity,color,radius,standing=False):
 a=A.spawn_actor_from_class(u.PointLight,vec(*xyz));assert a,label
 a.set_actor_label(label);a.set_folder_path('Tideglass V3/Lighting');a.tags=['PerchV3']
 c=a.light_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_intensity_units(u.LightUnits.LUMENS);c.set_intensity(intensity)
 c.set_light_color(u.LinearColor(*color,1.));c.set_editor_property('attenuation_radius',radius)
 c.set_editor_property('source_radius',11. if standing else 6.);c.set_editor_property('soft_source_radius',9. if standing else 4.)
 # Keep the diffuser and shade from occluding their own bulb.
 c.set_cast_shadows(False)
 return a

def build():
 assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'Save any currently edited map before building.'
 if E.does_asset_exist(LEVEL): assert L.load_level(LEVEL),LEVEL
 else: assert L.new_level_from_template(LEVEL,BASE),(LEVEL,BASE)
 assert W.get_editor_world().get_path_name().split('.')[0]==LEVEL,'Refusing to modify any other map'
 E.make_directory(ASSET)
 # All imports and compilation happen before deleting inherited architecture.
 hq={};perch={}
 bolster=import_mesh('SM_PerchBolster')
 meshes=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 if meshes.get_simple_collision_count(bolster):meshes.remove_collisions(bolster)
 assert meshes.add_simple_collisions(bolster,u.ScriptCollisionShapeType.BOX)>=0
 assert meshes.get_simple_collision_count(bolster)==1
 assert E.save_loaded_asset(bolster,False)
 u.log('Bolster collision ready '+str(bolster.get_bounds().box_extent))
 for k,(code,wpo,blend) in coast.items():
  hq[k]=(import_mesh('SM_'+k+'HQ'),make_material('M_'+k+'HQ',code.replace('-.013*max(D-5,0)','-.0068*max(D-5,0)').replace('2.09,2.79,3.54','1.44,2.07,2.85'),unlit=True,additive=blend,wpo=wpo,two_sided=True))
 hq['Sound']=(hq['Sound'][0],ocean_instance(hq['Sound'][1]))
 sky=make_material('M_CloudbankV3',storm.sky.replace('2.09,2.79,3.54','1.44,2.07,2.85'),unlit=True,two_sided=True)
 for k,(code,rough,metal,emissive,wpo) in pbr.DEFS.items():
  perch[k]=(import_mesh('SM_Perch'+k),make_material('M_Perch'+k,code,unlit=emissive,additive=k in ('Flame','Glass'),wpo=wpo,
                                                 rough=rough,metal=metal,two_sided=k in ('Glass','Fern','Rug','Throw','GutterWater'),surface=pbr.SURFACES.get(k)))
 existing=list(A.get_all_level_actors());rain=[];surf=[];pillows=[];firelight=None;trim=[];kept=[]
 rain_effects={'Rain depth layers','Canopy edge drips','Rain impact rings','Rain - outside shelter'}
 keep_labels={'Moon','Sky fill','Distance haze','Stable exposure','Cloudbank','Dusk sky','Seated start'}|rain_effects
 for a in existing:
  label=a.get_actor_label();folder=str(a.get_folder_path());name=''
  if isinstance(a,u.AmbientSound):
   c=a.audio_component;name=c.sound.get_name() if c.sound else ''
   if name in ('A_BasinRain','A_CanopyRain','A_EaveEast','A_EaveWest','A_RunoffEast','A_RunoffWest'):
    rain.append(name);kept.append(a);continue
   if name in ('A_Reef','A_Breakers'):
    if name=='A_Breakers':crashing_surf(a)
    surf.append(name);a.tags=['CoastV3'];a.set_folder_path('Tideglass V3/Audio');kept.append(a);continue
   if name in ('A_BlueFlame','A_TerraceAir'):
    if name=='A_BlueFlame':place(a,layout['fire_audio'])
    a.set_folder_path('Tideglass V3/Audio');kept.append(a);continue
  if a.actor_has_tag('LoosePillow'):
   pillows.append(a);continue
  if a.actor_has_tag('GasFlame'):
   if firelight is None:firelight=a;place(a,layout['fire_light']);a.set_folder_path('Tideglass V3/Lighting');kept.append(a);continue
  if label in keep_labels:
   if label in ('Cloudbank','Dusk sky'):
    a.static_mesh_component.set_material(0,sky);a.set_actor_label('Cloudbank')
   if label=='Seated start':place(a,[*layout['views'][0][:2],5],layout['views'][0][2])
   if label=='Distance haze':a.component.set_editor_property('fog_density',0.0)
   if label=='Sky fill':a.light_component.set_intensity(1.34)
   if label=='Moon':
    a.light_component.set_intensity(.78)
    a.set_actor_rotation(u.Rotator(pitch=-22,yaw=-23,roll=0),False)
   if label=='Stable exposure':
    st=a.settings;st.set_editor_property('override_auto_exposure_bias',True);st.set_editor_property('auto_exposure_bias',-1.97);a.settings=st
   kept.append(a);continue
  # Preserve world settings, framework actors, and any non-artwork essentials.
  authored=folder.startswith('V2/') or folder.startswith('Tideglass') or folder in ('Lighting','Atmosphere') or a.actor_has_tag('Coast') or a.actor_has_tag('CoastV3') or a.actor_has_tag('PerchV3') or a.actor_has_tag('RainCurtain')
  if authored or a.get_class().get_name()=='LevelSequenceActor':trim.append(a)
  else:kept.append(a)
 assert len(rain)==6 and len(set(rain))==6,rain
 assert sorted(surf)==['A_Breakers','A_Reef'],surf
 assert firelight,'Existing controllable fireplace light not found'
 assert len(pillows)>=len(layout['pillows']),'Missing reusable loose pillow meshes'
 pillows.sort(key=lambda a:a.get_actor_label())
 for i,coords in enumerate(layout['pillows']):
  a=pillows[i]
  c=a.get_components_by_class(u.StaticMeshComponent)[0]
  c.set_mobility(u.ComponentMobility.MOVABLE);c.set_simulate_physics(False)
  c.set_static_mesh(bolster);a.set_actor_scale3d(u.Vector(1,1,1))
  place(a,coords[:3],coords[3]);a.set_actor_label('Perch pillow '+str(i+1));a.set_folder_path('Tideglass V3/Pillows');a.tags=['PerchV3','LoosePillow']
  c.set_material(0,perch['Throw' if i in (1,2) else 'Sage' if i==0 else 'Linen'][1]);kept.append(a)
 trim+=pillows[len(layout['pillows']):]
 A.clear_actor_selection_set()
 for a in trim:assert A.destroy_actor(a),a.get_actor_label()
 for k,(mesh,mat) in hq.items():
  a=spawn(k,mesh,mat,'CoastV3')
  if k=='Spindrift':a.tags=['CoastV3','SaltSpray']
 for k,(mesh,mat) in perch.items():
  a=spawn('Perch '+k,mesh,mat,'PerchV3',shadow=k in ('Stone','Timber','Linen','Sage','Metal'))
  if k=='Fern':a.tags=['PerchV3','PerchPlantMotion']
  if k=='Flame':a.tags=['PerchV3','PerchFlame']
 import cliff_galleries
 from types import SimpleNamespace
 cliff_galleries.install(SimpleNamespace(**globals()))
 import winter_materials
 winter_materials.install(SimpleNamespace(**globals()))
 for fixture in layout['fixtures']:
  standing=fixture['type']=='floor'
  light(fixture['name'],fixture['location'],fixture['lumens'],(1.,.73,.45) if standing else (1.,.68,.39),fixture['radius'],standing)
 A.clear_actor_selection_set()
 if not u.SystemLibrary.is_unattended():
  W.set_level_viewport_camera_info(vec(*layout['views'][0][:2],135),u.Rotator(pitch=-5,yaw=layout['views'][0][2],roll=0))
 records=survey(LEVEL);counts=validate_v3(records)
 assert L.save_current_level()
 # Verify the persisted candidate, not just in-memory actors.
 assert L.load_level(LEVEL)
 records=survey(LEVEL);counts=validate_v3(records)
 write_survey(REVIEW/'scene.json',records)
 info=dict(level=LEVEL,revision=3,source_fingerprint=fingerprint(project),assets=sorted(['SM_PerchBolster',*['SM_'+k+'HQ' for k in hq],*['SM_Perch'+k for k in perch]]),rain=rain,surf=surf,removed=len(trim),view=layout['views'][0],**counts)
 tmp=REVIEW/'ready.tmp';tmp.write_text(json.dumps(info,indent=2));tmp.replace(REVIEW/'ready.json')
 u.log('TIDEGLASS V3 OK '+str(info))

if __name__ != 'tideglass_v3':
 try:build()
 except Exception:
  (REVIEW/'failure.txt').write_text(traceback.format_exc());raise
 
 if not u.SystemLibrary.is_unattended():runpy.run_path(str(tools/'views.py'))
