"""Author the Meridian level in a dedicated UE 5.9 commandlet."""
import unreal as u,json,random,runpy,math,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
if '-run=pythonscript' not in u.SystemLibrary.get_command_line().lower():
 assert globals().get('confirmed_live')==root.name=='Solenne'
 assert globals().get('subset') and not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
 assert not u.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().startswith('/Game/Solenne/Maps/L_Solenne.')
n=root.name;low=n=='Undercroft'
base='/Game/'+n+'/'
data=json.loads((root/'Art/Exchange/kit.json').read_text())
layout=runpy.run_path(str(root/'Tools/layout.py'))
tools=u.AssetToolsHelpers.get_asset_tools()
E=u.EditorAssetLibrary
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
M=u.MaterialEditingLibrary
def node(m,kind,x,y,**kw):
 return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**kw)
def send(expr,port,pin=''):
 assert M.connect_material_property(expr,pin,getattr(u.MaterialProperty,'MP_'+port)),port
def h(m,code,pins,size=3,y=0):
 c=node(m,'Custom',-420,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)),inputs=[prop(u.CustomInput(),input_name=k) for k in pins])
 for k,x in pins.items():assert M.connect_material_expressions(x,'',c,k)
 return c
def constant(x):return node(m,'Constant',-690,150,r=x)
def scalar(name,x):return node(m,'ScalarParameter',-890,550,parameter_name=name,default_value=x)
facade="""
float3 p=P*.01;
float dist=length(p.xy);
float2 a=float2(p.x+p.y,p.z);
float z0=(abs(p.x-57.)<=13.12 && abs(p.y+33.)<=13.64)?21.:
 (abs(p.x-122.)<=11.05 && abs(p.y-90.)<=13.55)?31.:
 (abs(p.x-48.)<=15.55 && abs(p.y-68.)<=10.55)?-21.:0.;
float lounge=step(abs(p.x-48.),15.)*step(abs(p.y-60.),2.4)*step(-21.,p.z)*step(p.z,-6.6);
float2 q=(a-float2(0.,z0))/float2(1.67,3.94);
q=lerp(q,float2((p.x-34.)*.57143,(p.z+21.)/4.8),lounge);
float2 id=floor(q),f=frac(q);
float2 unit=floor(id/float2(3,1));
float seed=frac(sin(dot(unit,float2(14.27,31.83)))*731.42);
float bay=frac(sin(dot(id,float2(24.86,7.82)))*951.23);
float r=frac(seed*79.44);
float circuit=frac(sin(dot(floor(id/float2(11,2)),float2(7.19,9.73)))*673.19);
float district=frac(sin(dot(floor(p.xy/44.),float2(28.76,16.38)))*77.13);
float aa=clamp(fwidth(q.x),.018,.29);
float shade=smoothstep(.05,.05+aa,min(f.x,1.-f.x));
float glow=shade*smoothstep(.103,.142,f.y)*smoothstep(.115,.151,1.-f.y);
// Rooms are 3 panes wide. Intersect the view through the window with the first interior plane.
float2 uv=float2(frac(q.x/3.),saturate((f.y-.1)/.79));
float2 tanV=V.xy-N.xy*dot(N.xy,V.xy);
float2 ray=-float2(tanV.x+tanV.y,V.z)/(float2(5.01,3.1126)*max(.13,abs(dot(V,N))));
float2 hit=(step(0.,ray)-uv)/(ray+float2(.000003,.000001));
float depth=2.04+4.43*r+.71*circuit;
float t=min(depth,min(abs(hit.x),abs(hit.y)));
float2 wall=uv+ray*t;
float top=smoothstep(.96,.999,wall.y);
float side=1.-smoothstep(.003,.032,min(wall.x,1.-wall.x));
float2 room=float2(lerp(wall.x,t/depth,side),wall.y);
float downlight=exp(-length((room-float2(.31+.42*r,1.))*float2(6.3,3.9)));
float interior=.2+.42*room.y+.19*side+downlight*2.4;
interior*=1.-.65*step(.55,r)*step(.43,room.x)*step(room.x,.61)*step(room.y,.74);
interior*=.71+.29*smoothstep(.0,.11,1.-abs(2.*room.x-1.));
interior+=top*(.56+2.3*step(.88,frac((t+.3)*.62)))*step(.41,r);
// Mid-room objects, standards, roller shades, and sheer drapes.
float2 desk=uv+ray*(.68+r);
float silhouette=step(.14,desk.x)*step(desk.x,.67)*step(desk.y,.205);
silhouette+=step(.41,desk.x)*step(desk.x,.59)*step(desk.y,.42)*step(.3,r);
interior*=1.-.8*saturate(silhouette)*step(.68+r,t);
float dropHeight=clamp(.09+.77*frac(19.23*seed)+.14*bay,.12,.94);
float blind=step(.43,bay)*smoothstep(dropHeight-.017,dropHeight+.017,uv.y);
interior=lerp(interior,.36+.22*cos(91.*uv.y)*(1.-smoothstep(.014,.038,fwidth(q.y))),blind);
interior*=1.-.63*step(.68,r)*step(f.x,.33)*(.7+.3*cos(51.*f.x));
float3 light=lerp(float3(.22,.44,.74),float3(1.,.57,.30),smoothstep(.52,.66,seed));
light=lerp(light,float3(.43,.75,.89),step(.93,bay));
float3 shell=float3(.008,.019,.048)*(.37+.53*shade+bay*.28);
float3 spill=float3(.87,.009,.131)*exp(-length((p-float3(44,-27,-2))*float3(.16,.116,.065)))+float3(.01,.28,.8)*exp(-length((p-float3(60,59,0))*float3(.18,.19,.085)));
float3 R=reflect(-V,N);
float bank=smoothstep(.17,.94,cos(R.x*17.+R.y*24.+sin(.16*p.z)*.2));
float band=smoothstep(.57,.95,sin(R.y*33.+R.x*12.));
shell+=float3(.019,.044,.078)*bank*shade+spill*.32;
shell+=band*shade*float3(.056,.077,.119)*(.42+.58*smoothstep(-.45,.2,R.z));
float occupancy=step(.42+.112*cos(id.y*.88+unit.x*.031)+.075*sin(unit.x*.64),seed);
float3 lane=float3(.017,.34,1.)*exp(-length((p-float3(169.,3.,2.))*float3(.081,.063,.043)))+float3(1.,.022,.151)*exp(-length((p-float3(108.,97.,2.))*float3(.116,.074,.056)));
lane+=float3(.55,.016,.65)*exp(-length((p-float3(44.,-26.,2.))*float3(.23,.18,.18)));
shell+=lane*(.156+.218*shade);
light=lerp(light,lerp(float3(.81,.35,.155),float3(.223,.66,.81),district),.495);
// A few intensely lit rooms on otherwise closed floors.
float suite=step(.835,frac(seed*86.42))*step(.46,seed)*step(.29,circuit);
occupancy*=step(.145,circuit);
light=lerp(light,float3(1.,.49,.194),suite*.92);
light*=1.+suite*3.82+.18*step(.63,seed);
interior+=suite*(.18+1.74*downlight);

float3 c=shell*.63+light*glow*lerp(.002,.086+1.34*r*r,occupancy)*interior*lerp(.061,1.,step(.19,bay))*(.67+.87*circuit);
float3 glowA=exp(-length((p-float3(174.,2.,6.))*float3(.113,.123,.069)))*float3(.004,.56,.76);
float3 glowB=exp(-length((p-float3(111.,96.,2.))*float3(.221,.118,.066)))*float3(.491,.024,.264);
float3 glowC=exp(-length((p-float3(56.,-19.,-26.58))*float3(.21,.244,.096)))*float3(.01,.241,.355);
float3 curtain=float3(.004,.022,.056)*exp(-abs(p.x-159.)*.022);
c+=(glowA+glowB+glowC)*(.21+.67*shade)*(.57+.44*bay)+curtain;
// Specific glass lites retain different alignment, surface deposits and light transmission.
float nearField=1.-smoothstep(105.,211.,dist);
float2 edges=min(f,1.-f);
float rimX=1.-smoothstep(.05,.14,edges.x);
float rimY=1.-smoothstep(.09,.226,edges.y);
float deposits=saturate((.28+Soil*.83)*max(rimX,rimY));
float fall=pow(saturate(f.y+.024),2.4);
float spout=abs(frac((a.x+.067*sin(p.z*.89)+.029*cos(p.z*2.11))*.176)-.514);
float wash=exp(-spout*33.)*fall*(.16+.82*circuit);
float tracks=saturate(Run*1.81-.164)*(.239+.86*fall)+wash*.617;
float clean=step(.721,frac(bay*12.41));
float stain=saturate(deposits*.48+tracks*.61+.19*Soil)*(1.-.68*clean);
float2 skew=float2(bay-.5,frac(71.*bay)-.5)*.017;
float warp=sin(f.y*6.28)*sin(f.x*3.14)*.006;
float2 azDirection=normalize(R.xy+.0001);
float horizon=atan2(azDirection.y,azDirection.x)+skew.x+warp+.008*(Run-.5);
float az=horizon*3.74;
float high=R.z+skew.y-warp;
float2 imageUV=float2(az*10.5,high*29.);
float2 paneId=floor(imageUV);
float2 local=frac(imageUV);
float randomLight=frac(sin(dot(paneId,float2(7.97,27.35)))*531.92);
float transom=smoothstep(.1,.23,local.x)*smoothstep(.1,.24,1.-local.y)*smoothstep(.14,.26,local.y);
float highrise=step(high,frac(sin(floor(az)*37.1)*150.3)*.47-.053);
float3 reflection=lerp(float3(.038,.117,.206),float3(.004,.014,.033),highrise);
reflection+=highrise*step(.781,randomLight)*transom*lerp(float3(.087,.266,.451),float3(.52,.268,.091),step(.927,randomLight));
float blade=exp(-abs(frac(az*1.55)-.43)*68.)*(.81+.19*sin(42.*high));
reflection+=blade*lerp(float3(.013,.277,.45),float3(.463,.012,.081),step(.32,cos(az*2.4)));
float grazing=pow(1.-saturate(abs(dot(N,V))),3.);
float silver=(.18+.392*bay+.386*grazing)*(.63+.37*clean);
float3 grimeTint=lerp(float3(.021,.032,.052),float3(.126,.096,.078),Soil);
float3 glassTint=lerp(float3(.69,.852,1.02),float3(1.,.856,.719),bay);
float3 aged=c*glassTint*(1.-.57*stain)+reflection*silver*glow*(1.-stain*.6);
aged+=grimeTint*stain*(.31+.87*rimX)+float3(.024,.045,.072)*tracks*shade;
// Randomly open blinds, piers and warm task lights on individual occupied floors.
float deskLamp=exp(-length((room-float2(.691,.371))*float2(24.,22.)));
aged+=float3(1.1,.426,.11)*deskLamp*occupancy*step(.612,r)*glow;
float bandJoint=1.-smoothstep(.008,.026,min(f.y,1.-f.y));
// Group adjacent offices by tenant, with some closed floors between occupied ones.
float lease=frac(sin(dot(floor(id/float2(6.,1.)),float2(9.18,35.61)))*833.67);
float curtains=step(.82,lease)*smoothstep(.12,.22,f.y)*(1.-smoothstep(.79,.88,f.y));
float ripple=.5+.5*sin(37.*f.x+2.8*lease+.27*cos(5.*f.y));
float3 shadeColor=lerp(float3(.018,.029,.052),float3(.22,.141,.083),occupancy)*(.49+.45*ripple);
aged=lerp(aged,shadeColor,.8*curtains*shade);
aged*=lerp(float3(.83,.96,1.12),float3(1.15,.91,.72),smoothstep(.24,.71,lease));
aged*=1.-.47*bandJoint;
c=lerp(c,aged,nearField);
float3 skyline=float3(.018,.098,.161)+float3(.106,.019,.091)*smoothstep(.1,.81,sin(p.y*.027+R.x*3.4));
float mist=1.-exp(-max(dist-99.,0.)*.0059-max(-p.z-4.,0.)*.019);
return lerp(c,skyline,mist*.94);
"""
dusk=runpy.run_path(str(root/'Tools/dusk.py'))
roomPins=dusk['room_sources'](E)
facade=facade.replace('c=lerp(c,aged,nearField);',(dusk['rooms'] if roomPins else '')+'\nc=lerp(c,aged,nearField);')
avenue=runpy.run_path(str(root/'Tools/avenue.py'))
outlook=runpy.run_path(str(root/'Tools/outlook.py'))
facade=avenue['residences'](facade)
screens=runpy.run_path(str(root/'Tools/screens.py'))
data['palette'].update(Ceramic=[.268,.344,.398],Lagoon=[.018,.088,.125],IceLine=[.24,.83,1.],LED=[.18,.2,.27],Bays=[.1,.1,.1],Edge=[.1,.1,.1])
weather=runpy.run_path(str(root/'Tools/driving_rain.py'))
beads=weather['pane']
finish_output=runpy.run_path(str(root/'Tools/finishes68.py'))['finish_output']
original_send=send
# Optics
mats={}
receivers=json.loads((root/'Art/signal.json').read_text())
subset=globals().get('subset',None)
for k,col in data['palette'].items():
 if subset and k not in subset:continue
 bounce_sample=None
 send=finish_output(k,original_send,h,lambda:pos(),node,lambda:m,lambda:bounce_sample)
 name='M_'+{'Glass':'PaneRain','Rain':'ValleyRain'}.get(k,k)
 if k in ('Steel','Skin','Glaze','Panel') and globals().get('storm_variants'):name='M_Storm'+k
 folder=base+'Materials';path=folder+'/'+name
 m=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(m)
 def vec(c):return node(m,'Constant3Vector',-800,0,constant=u.LinearColor(*c,1))
 def pos():
  raw=node(m,'WorldPosition',-1180,-200)
  # Preserve building-local floor numbers, weathering, illumination and lift travel.
  if k in ('Panel','Lift','Blue','Dark','Lit','Dim','Warm','Rose','Ice','Steel','Skin','Wet','Glaze'):
   return h(m,avenue['local'](outlook),dict(W=raw))
  return raw
 def clock():return node(m,'Time',-1180,150)
 def sample(t,typ='COLOR'):
  tex=u.load_asset(base+'Textures/T_'+t)
  assert tex,t
  if typ=='COLOR' and not tex.get_editor_property('srgb'):typ='LINEAR_COLOR'
  return node(m,'TextureSample',-960,125,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+typ))
 def probe(coarse,table=False,glass=False):
  tex=u.load_asset(base+'Optics/TC_'+('GlacierTray' if table else 'GlacierView'))
  assert tex
  spec=node(m,'TextureSample',-1350,960,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL)
  direction=h(m,'''
float3 R=reflect(-V,normalize(N));
float3 boxMin=float3(-413.,-281.,1.);
float3 boxMax=float3(2.,199.,302.);
float3 start=clamp(P,boxMin+.16,boxMax-.16);
float3 t=(lerp(boxMin,boxMax,step(0.,R))-start)/(R+1e-5);
float dist=max(0.,min(t.x,min(t.y,t.z)));
float3 hit=start+R*dist;
float3 delta=hit-Origin;
float outdoors=smoothstep(-2.,1.,hit.x)*smoothstep(31.,46.,hit.z)*(1.-smoothstep(255.,275.,hit.z));
float3 dir=lerp(normalize(delta),R,outdoors*.93);
return dir;
''',dict(V=node(m,'CameraVectorWS',-1820,931),N=node(m,'PixelNormalWS',-1740,864) if not glass else h(m,'return abs(P.y-204.)<3.?float3(0.,1.,0.):float3(1.,0.,0.);',dict(P=pos())),P=pos(),Origin=vec([-137,-28,62] if table else [-97,-42,137])))
  assert M.connect_material_expressions(direction,'',spec,'Coordinates')
  assert M.connect_material_expressions(constant(coarse),'',spec,'MipLevel')
  return spec
 def weather_mask(asset,scale,salt):
  # Epic City Sample masks use BC4 alpha compression. No virtual sampler required.
  path='/Game/CitySampleBuildings/Textures/'+asset
  if not E.does_asset_exist(path):return constant(.42)
  source=u.load_asset(path)
  mask=node(m,'TextureSample',-1670,720,texture=source,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_ALPHA)
  coord=h(m,'return float2(P.x+P.y,-P.z)*S+O;',dict(P=pos(),S=constant(scale),O=constant(salt)),2)
  assert M.connect_material_expressions(coord,'',mask,'Coordinates')
  return h(m,'return A.r;',dict(A=mask),1)
 def rainfield():
  return dict(Run=weather_mask('Grunge/T_GrimeDrip_MediumBreakup_Mask',.00089,.239),Soil=weather_mask('Grunge/T_GrimeCrevice_Breakup_Mask',.00053,.07))
 def shadow(tint):
  if k not in receivers:return tint
  uv=h(m,'float2 uv=float2(.993,.993);'+'\n'.join(receivers[k])+'\nreturn uv;',dict(P=pos()),2)
  ao=sample('Signal_A')
  assert M.connect_material_expressions(uv,'',ao,'Coordinates')
  global bounce_sample
  bounce_sample=ao
  if k=='Petrol':
   return h(m,'''
float back=step(abs(P.x+263.1),2.)*step(abs(P.y+58.),103.)*step(49.,P.z);
float shade=.042+.958*pow(saturate(A.r),1.77);
float h=lerp(87.,77.,smoothstep(-97.,-86.,P.y));
h=lerp(h,84.,smoothstep(-33.,-23.,P.y));
float tuck=1.-smoothstep(h-10.,h,P.z);
return C*lerp(shade,1.-(.056+.46*tuck)*pow(1.-shade,2.4),back);
''',dict(C=tint,A=ao,P=pos()))
  return h(m,'return C*(.042+.958*pow(saturate(A.r),1.77));',dict(C=tint,A=ao))
 def unlit():prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
 def transparent():prop(m,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
 glow=dict(Cyan=3.36,Rose=4.31,Gold=3.09,Blue=3.41,Ice=1.25,Warm=.49,Lit=.48,Dim=.17,Glow=2.33)
 if k in ('Panel','Bays','Edge','Skin','Steel','Glaze','Wet'):
  base_send=send
  def send(expr,port,pin=''):
   if port=='EMISSIVE_COLOR':
    expr=h(m,screens['bounce'](root),dict(C=expr,W=node(m,'WorldPosition',-1570,-810),N=node(m,'PixelNormalWS',-1520,680),V=node(m,'CameraVectorWS',-1400,800)))
    if globals().get('storm_variants') and k in ('Steel','Skin','Glaze','Panel'):
     expr=h(m,weather['district'],dict(C=expr,W=node(m,'WorldPosition',-1460,-90),N=node(m,'PixelNormalWS',-1550,660),V=node(m,'CameraVectorWS',-1490,810),Wet=scalar('DistrictWet',1),Cover=scalar('CloudCover',.5)))
   return base_send(expr,port,pin)
 if k in ('Ceramic','Lagoon'):
  enamel=1. if k=='Ceramic' else 0.
  send(vec(col),'BASE_COLOR')
  send(constant(.17 if enamel else .58),'METALLIC')
  send(constant(.385 if enamel else .266),'ROUGHNESS')
  send(h(m,'''
float f=pow(saturate(1.-abs(dot(N,V))),3.);
float3 r=reflect(-V,N);
float3 sky=min(Env,1.73);
float key=exp(-abs(r.z-.28)*9.)*.21+exp(-abs(r.y+.4)*15.)*.12;
float groove=.985+.009*sin(P.z*.541+P.x*.233);
return C*float3(.138,.191,.242)*groove+sky*(.032+.092*f+.074*(1.-A))+float3(.07,.15,.23)*(key+f*.33);
''',dict(P=pos(),C=vec(col),A=constant(enamel),Env=probe(2.45 if enamel else 1.5),N=node(m,'PixelNormalWS',-925,71),V=node(m,'CameraVectorWS',-912,505))),'EMISSIVE_COLOR')
 elif k=='IceLine':
  unlit();send(vec([.341,1.37,1.91]),'EMISSIVE_COLOR')
 elif k=='LED':
  unlit();send(h(m,screens['display'],dict(W=pos(),UV=node(m,'TextureCoordinate',-991,190),T=clock())),'EMISSIVE_COLOR')
 elif k=='Bays':
  unlit()
  send(h(m,avenue['bays'],dict(W=pos(),N=node(m,'PixelNormalWS',-890,140),UV=node(m,'TextureCoordinate',-1050,380),V=node(m,'CameraVectorWS',-865,550))),'EMISSIVE_COLOR')
 elif k=='Edge':
  unlit()
  send(h(m,'return float3(.018,.033,.062)*(.5+.68*abs(N.z)+.28*N.x);',dict(N=node(m,'PixelNormalWS',-770,20))),'EMISSIVE_COLOR')
 elif k=='Lens':
  unlit();transparent()
  send(h(m,'return saturate(C*.61)+float3(.016,.043,.071);',dict(C=probe(1.,table=True))),'EMISSIVE_COLOR')
  send(constant(.19),'OPACITY')
 elif k=='Lift':
  unlit()
  send(h(m,dusk['lift'],dict(P=pos(),T=clock(),N=node(m,'PixelNormalWS',-850,300),V=node(m,'CameraVectorWS',-898,400))),'EMISSIVE_COLOR')
 elif k=='Cove':
  unlit()
  send(vec([1.74,.84,.32]),'EMISSIVE_COLOR')
 elif k=='Verdigris':
  send(vec([.043,.113,.066]),'BASE_COLOR')
  send(constant(.78),'ROUGHNESS')
  send(h(m,'return float3(.018,.071,.037)*(.52+.45*sin(.13*P.x+.06*P.z)+.31*cos(.27*P.y));',dict(P=pos())),'EMISSIVE_COLOR')
 elif k.startswith('Pine'):
  prop(m,two_sided=True)
  cc=h(m,'return A*C;',dict(A=sample(k+'_C'),C=vec([.76,.89,.8] if 'needles' in k else [.68,.63,.57])))
  send(cc,'BASE_COLOR')
  send(h(m,'return C*float3(.062,.093,.156);',dict(C=cc)),'EMISSIVE_COLOR')
  send(constant(.226 if 'Glazed' in k else .831),'ROUGHNESS')
 elif k in ('Cascade','Station'):
  unlit();prop(m,two_sided=True)
  art=sample('Station_C')
  prop(art,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_BIAS)
  assert M.connect_material_expressions(constant(-.47),'',art,'MipBias')
  tc=h(m,'return float2(A.x,1.-A.y);',dict(A=node(m,'TextureCoordinate',-1530,224)),2)
  assert M.connect_material_expressions(tc,'',art,'Coordinates')
  send(h(m,"""
// Atlas rays use the inset coordinates of each sheet. Only Cascade is driven by the weather controller.
float2 px=uv*float2(2048.,1024.);
float3 rgb=art*float3(.94,1.,1.);
float face=abs(dot(N,V));
float lit=1.-.38*pow(1.-saturate(face),2.);
float glimmer=pow(saturate(.5+.5*sin(8.*V.z+3.42*V.y)),8.);
float2 gauge=(px-float2(637.,167.))/float2(327.,16.);
float2 edge=smoothstep(-.03,.053,min(gauge,1.-gauge));
float gaugeLevel=D/1.25;
float fill=edge.x*edge.y*(1.-smoothstep(gaugeLevel-.013,gaugeLevel+.003,gauge.x))*step(.001,D);
rgb+=float3(.063,.79,.97)*fill;
float channel=step(793.,px.y);
float2 meter=(px-float2(112.,750.+channel*57.))/float2(840.,22.);
float level=.294+.08*sin(T*2.31)+.057*cos(3.21*T+channel*.55)+.032*sin(T*6.31+channel*2.);
float2 ends=smoothstep(-.05,.03,min(meter,1.-meter));
rgb+=ends.x*ends.y*step(meter.x,level)*float3(.113,.599,.47)*(.39+.61*step(.19,frac(meter.x*40.+.16)));
float scale=lerp(1.31,1.29,step(256.,px.y));
return rgb*scale*lit+float3(.0019,.005,.009)+float3(.025,.033,.044)*glimmer*(1.14-face);
""",dict(art=art,uv=tc,N=node(m,'PixelNormalWS',-816,417),V=node(m,'CameraVectorWS',-780,805),T=clock(),D=scalar('RainDensity',1) if k=='Cascade' else constant(0.))),'EMISSIVE_COLOR')
 elif k in ('AlloyFace','Carbon','Porous'):
  tone={'AlloyFace':[.179,.152,.122],'Carbon':[.032,.032,.036],'Porous':[.072,.062,.056]}[k]
  cc=h(m,"""
float2 p=float2(P.z*11.4,P.x+P.y);
float lathe=sin(p.x*3.+.12*sin(p.y*.848))*.038;
return C*(.844+.52*W.r+lathe*saturate(1.-fwidth(p.x)*.72));
""",dict(C=vec(tone),W=sample('Alloy_C'),P=pos()))
  send(cc,'BASE_COLOR')
  send(constant(dict(AlloyFace=.66,Carbon=.26,Porous=.06)[k]),'METALLIC')
  send(constant(dict(AlloyFace=.357,Carbon=.48,Porous=.707)[k]),'ROUGHNESS')
  send(h(m,"""
float rim=pow(saturate(1.-abs(dot(N,V))),4.);
float3 r=reflect(-V,N);
float highlight=exp(-abs(r.z-.468)*10.);
return C*float3(.095,.126,.21)+S*(.19+.36*rim)*min(1.18,E)+C*highlight*.17;
""",dict(S=constant({'AlloyFace':.78,'Carbon':.235,'Porous':.087}[k]),E=probe(3.7),C=cc,N=node(m,'PixelNormalWS',-801,651),V=node(m,'CameraVectorWS',-705,317))),'EMISSIVE_COLOR')
 elif k=='Readout':
  unlit();prop(m,two_sided=True)
  send(h(m,"""
float2 a=uv;
float2 q=float2(a.x,1.-a.y);
float2 d=(q-float2(.145,.505))*float2(4.4,1.);
float r=length(d),ang=atan2(d.y,d.x);
float outer=1.-smoothstep(.007,.023,abs(r-.332));
float ticks=step(.52,frac(ang*5.73))*smoothstep(.243,.266,r)*(1.-smoothstep(.293,.32,r));
float sweep=pow(saturate(.5+.5*cos(ang-T*.42)),6.);
float orbit=exp(-abs(r-.189)*78.)*(.34+.59*sweep);
float2 w=q-float2(.28,.19);
float2 minorGrid=abs(frac(w*float2(21.,8.))-.5);
float graph=step(.27,q.x)*step(q.x,.779)*step(.177,q.y)*step(q.y,.819);
float grid=step(.47,max(minorGrid.x,minorGrid.y))*graph;
float wave=.43+.12*sin(q.x*21.-T*.21+step(0.,P.y)*2.1)+.073*sin(q.x*43.+T*.53)+.038*sin(q.x*81.-T*.42);
float trace=graph*exp(-abs(q.y-wave)*60.);
float bar=step(.83,q.x)*step(q.x,.954)*step(.23,q.y)*step(q.y,.769)*step(.25,frac(q.y*18.));
float2 side=step(float2(.044,.018),min(q,1.-q));
float band=step(.084,q.y)*(1.-step(.118,q.y))*step(.044,frac(q.x*4.9))*side.x;
float val=step(.7,frac(q.y*6.))*step(.25,frac(19.*q.x))*step(.79,q.y)*step(.26,q.x)*step(q.x,.743);
float3 blue=lerp(float3(.055,.813,1.),float3(.57,.37,1.),step(.0,P.y));
return float3(.004,.012,.035)+blue*(outer*.53+ticks*.64+orbit+.076*grid+1.175*trace+bar*.56+.37*val)+float3(1.,.25,.118)*(sweep*ticks+band*.64);
""",dict(uv=node(m,'TextureCoordinate',-1050,231),P=pos(),T=clock())),'EMISSIVE_COLOR')
 elif k.startswith('Haze'):
  unlit();prop(m,blend_mode=u.BlendMode.BLEND_ADDITIVE,two_sided=True)
  send(h(m,"""
float2 a=abs(uv-.5)*2.;
float fall=pow(saturate(1.-dot(a,a)),3.9);
float core=exp(-4.5*length(a*float2(1.65,1.04)));
return C*(fall*.325+core*.44)*lerp(1.,.52,smoothstep(7500.,50000.,length(P.xy)));
""",dict(uv=node(m,'TextureCoordinate',-1050,231),P=pos(),C=vec(col))),'EMISSIVE_COLOR')
  send(constant(1.),'OPACITY')
 elif k in ['Azure','Jade','Violet','Snow','Orchid','Dawn','Amethyst','Ribbon']:
  unlit();prop(m,two_sided=True)
  strength={'Snow':6.7,'Orchid':3.75,'Azure':3.6,'Jade':3.4,'Violet':5.7,'Dawn':4.41,'Amethyst':1.29,'Ribbon':5.5}[k]
  send(h(m,"""
float grad=.7+.24*sin(P.z*.0021+P.y*.0024)+.06*cos(P.z*.023);
float bands=.94+.06*sin(P.z*.26)*saturate(1.-fwidth(P.z)*.048);
float level=lerp(.79,1.03,smoothstep(.13,.89,frac(T*.018+P.z*.00033)));
float secondary=lerp(.91,1.43,smoothstep(16000.,47000.,length(P.xy)));
float office=1.-smoothstep(12.,18.,abs(P.x*.01-108.));
float stepLights=lerp(.81,1.15,frac(sin(floor(P.z*.00139)*78.16)*39.41));
return C*L*bands*grad*level*secondary*lerp(1.,stepLights,office);
""",dict(P=pos(),C=vec(col),T=clock(),L=constant(strength))),'EMISSIVE_COLOR')
 elif k=='Midnight':
  send(vec([.016,.047,.073]),'BASE_COLOR');send(constant(.34),'METALLIC');send(constant(.32),'ROUGHNESS')
  send(h(m,'''float room=1.-smoothstep(492.,585.,length(P.xy));
float rib=.44+.56*abs(N.y);
float sheen=.76+.15*sin(P.z*.153+P.x*.024)+.09*sin(P.z*2.);
float edge=pow(1.-saturate(dot(N,V)),3.);
return room*(float3(.009,.031,.058)*rib*sheen+float3(.026,.024,.027)*edge)+float3(.003,.006,.013);
''',dict(P=pos(),N=node(m,'PixelNormalWS',-780,33),V=node(m,'CameraVectorWS',-800,220))),'EMISSIVE_COLOR')
 elif k=='Panel':
  unlit();send(h(m,facade,dict(Real=node(m,'WorldPosition',-1370,-630),P=pos(),N=node(m,'PixelNormalWS',-790,135),V=node(m,'CameraVectorWS',-1190,50),T=clock(),**(dusk['room_inputs'](u,m,node,base) if roomPins else {}),**rainfield())),'EMISSIVE_COLOR')
 elif k in ['Bronze','Porcelain','Kilim','Linen','Stone']:
  source={'Linen':'Boucle','Stone':'Calacatta'}.get(k,k)
  tone={'Linen':[2.29,2.22,2.16],'Stone':[.63,.58,.515],'Kilim':[.79,.69,.71],'Bronze':[.75,.64,.54],'Porcelain':[.85,.84,.82]}[k]
  basecolor=h(m,'return saturate(A*C);',dict(A=sample(source+'_C'),C=vec(tone)))
  if k=='Kilim':
   basecolor=h(m,'float v=dot(C,float3(.44,.44,.12)); return lerp(float3(.155,.072,.042),float3(.57,.339,.142),saturate(v*2.06));',dict(C=basecolor))
  if k=='Linen':
   basecolor=h(m,'''
float side=1.-smoothstep(0.,6.,abs(P.x+245.));
float seam=exp(-abs(P.z-45.4)*1.2);
float yarn=dot(C,float3(.33,.48,.19));
float3 wool=lerp(float3(.49,.403,.314),float3(.95,.89,.77)*yarn,.123);
if(P.x>-81.)wool*=float3(.39,.62,.78);
if(P.x<-316.)wool*=float3(.74,.56,.476); if(P.z>49.4&&P.x<-248.&&P.x>-280.){
 float mid=step(-89.,P.y)*step(P.y,-25.);
 wool*=lerp(lerp(float3(.81,.58,.33),float3(.235,.47,.53),step(-58.,P.y)),float3(.54,.215,.138),mid);
 float fleck=sin(P.y*2.18+sin(P.z*.93))+cos(P.z*3.08-P.x*.42);
 wool*=1.+.043*fleck*(1.-smoothstep(.13,.43,fwidth(P.y)));
}
float cushion=step(49.4,P.z)*step(-278.,P.x)*step(P.x,-249.);
float compression=smoothstep(49.,61.,P.z);
float piping=smoothstep(0.,2.6,min(abs(P.y+89.),abs(P.y+25.)));
wool*=lerp(1.,(.55+.45*compression)*(.57+.43*piping),cushion);
float rear=exp(-abs(P.x+252.7)*.21);
wool*=1.-.26*rear*(1.-smoothstep(49.,50.,P.z));
return wool*(1.-.34*side)*(1.-.23*seam)*(.65+.35*smoothstep(26.,49.,P.z));
''',dict(C=basecolor,P=pos()))
  if k=='Stone':
   basecolor=h(m,'''
float2 xy=P.xy;
float top=(1.-smoothstep(.2,.65,abs(P.z-44.45)))*step(-168.,P.x)*step(P.x,-100.);
float contact=(1.-smoothstep(17.,22.,length(xy-float2(-134.,-40.48))))*.89;
float2 box=abs(xy-float2(-138.,6.92))-float2(7.7,10.4);
contact+=.68*exp(-length(max(box,0.))*.92);
return C*(1.-top*.57*saturate(contact))*(.34+.66*step(P.y,152.));
''',dict(P=pos(),C=basecolor))
  basecolor=shadow(basecolor)
  send(basecolor,'BASE_COLOR')
  if k!='Stone':
   send(h(m,'return normalize(float3(N.xy*S,max(.48,N.z)));',dict(N=sample(source+'_N','NORMAL'),S=constant(.217 if k=='Linen' else .58))),'NORMAL')
  rough=h(m,'return saturate(A.r*.49+R);',dict(A=sample(source+'_R'),R=constant({'Linen':.55,'Stone':.18,'Bronze':.19,'Porcelain':.17,'Kilim':.5}[k])),1)
  send(rough,'ROUGHNESS')
  if k=='Bronze':send(constant(.77),'METALLIC')
  send(h(m,'''
float3 r=reflect(-V,N);
float2 v=Q.xy*float2(.29,.12);
float gloss=.81+.12*sin(v.x+v.y+.18*sin(v.x*6.))+.066*cos(v.y*5.+v.x*.71)+.038*cos(v.x*22.+v.y*6.);
float edge=pow(saturate(1.-abs(dot(V,N))),3.);
float sky=exp(-pow(abs(r.z)*2.7,2.))*smoothstep(.34,.85,r.x);
float amber=pow(saturate(dot(r,normalize(float3(.2,.67,.48)))),36.);
float3 env=sky*float3(.052,.098,.219)*(.29+.71*edge)+amber*float3(.36,.188,.054);
return C*float3(.037,.049,.073)+S*gloss*(.12*env+min(Env,3.4)*(.96+edge*3.3));
''',dict(Q=pos(),V=node(m,'CameraVectorWS',-816,28),N=node(m,'PixelNormalWS',-864,41),C=basecolor,Env=vec([0,0,0]) if k in ('Kilim','Linen') else probe(2.35 if k=='Stone' else 2.75,k=='Stone'),S=constant(dict(Bronze=.37,Stone=.074,Porcelain=.113).get(k,.014)))),'EMISSIVE_COLOR')
 elif k in ('Clay','Aloe','Foliage'):
  if k=='Foliage':
   prop(m,blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.44)
   send(h(m,'return A.r;',dict(A=sample('Foliage_A')),1),'OPACITY_MASK')
  cc=h(m,'return A*C;',dict(A=sample(k+'_C'),C=vec([1.,1.21,.92] if k!='Clay' else [.63,.61,.58])))
  send(cc,'BASE_COLOR')
  send(h(m,'return normalize(float3(N.xy*.74,max(.45,N.z)));',dict(N=sample(k+'_N','NORMAL'))),'NORMAL')
  send(h(m,'return saturate(A.g*.58+.24);',dict(A=sample(k+'_R')),1),'ROUGHNESS')
  send(h(m,'return C*float3(.11,.207,.254);',dict(C=cc)),'EMISSIVE_COLOR')
 elif k=='Glass':
  unlit();transparent()
  # SolenneRoom rebases these parameters when the slider changes, including mid-drain.
  film=h(m,'float tau=B>A?S:R; return B+(A-B)*exp(-max(0.,T-At)/max(.01,tau));',dict(A=scalar('FilmFrom',1),B=scalar('FilmTo',1),S=scalar('SoakTime',.68),R=scalar('DrainTime',1.93),At=scalar('FilmAt',0),T=clock()),1)
  prop(m,refraction_method=u.RefractionMode.RM_2D_OFFSET)
  lens=h(m,beads,dict(P=pos(),V=node(m,'CameraVectorWS',-831,104),T=clock(),D=film,WindGain=scalar("WindGain",1)),4)
  wet=h(m,'return A.r;',dict(A=lens),1)
  send(h(m,'return A.gb;',dict(A=lens),2),'REFRACTION')
  send(wet,'OPACITY')
  send(h(m,'''
float3 norm=abs(P.y-204.)<3.?float3(0,1,0):float3(1,0,0);
float glancing=pow(1.-abs(dot(V,norm)),3.);
float3 tint=float3(.009,.025,.055)+float3(.063,.106,.121)*glancing;
float3 bounce=min(float3(.605,.54,.473),max(0.,Env));
bounce*=(.64+.47*glancing)-.36*smoothstep(173.,266.,P.z);
float bead=saturate(L.a*2.6);
float3 catchLight=lerp(float3(.37,.47,.62),float3(.96,.46,.18),saturate(Env.r*2.+.19));
return tint+bounce*float3(.83,.78,.72)*(1.-.4*saturate(wet-.08))+catchLight*bead*(.41+.37*saturate(.38+90.*L.b-50.*L.g));
''',dict(P=pos(),V=node(m,'CameraVectorWS',-920,0),Env=probe(2.05,glass=True),wet=wet,L=lens)),'EMISSIVE_COLOR')
 elif k=='Rain':
  unlit();transparent()
  uv=node(m,'TextureCoordinate',-1470,412)
  density=scalar('RainDensity',1)
  send(vec([.46,.58,.72]),'EMISSIVE_COLOR')
  send(h(m,weather['opacity'],dict(P=pos(),UV=uv,D=density),1),'OPACITY')
  wp=pos();prop(wp,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
  send(h(m,weather['flight'],dict(P=wp,UV=uv,T=clock(),D=density,WindGain=scalar('WindGain',1),Stop=scalar('StopAt',-1))),'WORLD_POSITION_OFFSET')
 elif k in ('Warm','Lit','Dim'):
  unlit()
  send(h(m,'''
float2 paneUV=P.xz+float2(P.y,0.);
float2 q=paneUV/float2(202.,394.);
float2 uv=frac(q);
float unit=frac(sin(dot(floor(q),float2(15.74,3.48)))*716.);
float blinds=smoothstep(.07,.11,uv.x)*smoothstep(.04,.09,1.-uv.x);
float trim=lerp(.43,1.,blinds*(.73+.27*step(.15,frac(uv.y*8.))));
float glow=.31+.77*smoothstep(.19,.91,uv.y);
float3 facade=C*lerp(1.,(.49+.97*unit)*glow*trim,smoothstep(520.,1190.,length(P.xy)));
float3 p=P*.01;
float hotel=step(abs(p.y-55.74),.7)*step(abs(p.z+14.69),1.59)*step(abs(p.x-53.8),5.7);
float gallery=step(abs(p.x-108.48),.752)*step(abs(p.z-24.4),2.)*step(abs(p.y-90.),7.24);
return lerp(lerp(facade,float3(1.4,.87,.53),hotel),float3(.055,.56,.71),gallery);
''',dict(C=vec([v*glow[k] for v in col]),P=pos())),'EMISSIVE_COLOR')
 elif k=='Dark':
  send(vec(col),'BASE_COLOR')
  send(constant(.32),'ROUGHNESS')
  send(h(m,'''
float3 rel=P*.01-float3(75.,2.,-40.);
float radius=length(rel.xy);
float drum=step(radius,13.35)*step(7.,radius)*step(rel.z,25.86);
float2 grid=float2(atan2(rel.y,rel.x)*4.4563384,rel.z/4.307);
float2 pane=frac(grid);
float2 id=floor(grid);
float seed=frac(sin(dot(id,float2(12.73,3.39)))*127.16);
float on=step(.31,seed);
float w=step(.11,pane.x)*step(pane.x,.89);
float leftBlind=step(.7,seed)*step(.42,pane.x);
float tenancy=frac(sin(dot(floor(id/float2(3.,1.)),float2(7.94,23.31)))*241.77);
float blind=step(.29,tenancy)*step(.19+.68*frac(tenancy*8.16+.17*seed),pane.y);
float silk=.7+.3*cos(pane.x*21.+seed);
float brightness=(.25+.75*pane.y+1.55*exp(-length((pane-float2(.51,.779))*float2(6.,18.))))*w;
brightness*=1.-.81*step(pane.y,.39)*step(.36,pane.x);
brightness=lerp(brightness,silk*.26,leftBlind);
brightness=lerp(brightness,.176+.058*cos(pane.y*41.),blind);
float rearX=pane.x+.33*(.5-tenancy)+.26*dot(V.xy,normalize(float2(-rel.y,rel.x)+.0001));
float desk=step(.62,tenancy)*smoothstep(.18,.21,rearX)*(1.-smoothstep(.71,.73,rearX))*step(.28,pane.y)*step(pane.y,.335);
brightness*=1.-.76*desk;
float glassFog=.17+.51*tenancy;
float glint=exp(-abs(pane.x-.283-seed*.29)*26.);
float shadeCurtain=step(.57,seed)*step(pane.x,.38)*(.64+.36*cos(51.*pane.x));
brightness*=1.-.68*shadeCurtain;
brightness*=.67+.33*smoothstep(.18,.48,pane.y);
brightness+=.37*exp(-length((pane-float2(.34,.57))*float2(21.,13.)));
float3 interior=lerp(float3(.126,.31,.56),float3(.811,.406,.152),step(.58,seed));
return lerp(C*float3(.074,.11,.155)+float3(.001,.003,.007),interior*brightness*(.052+on*(.55+.71*seed))+float3(.005,.013,.036)+float3(.039,.145,.266)*glassFog*(glint+.152*w),drum);
''',dict(P=pos(),C=vec(col),V=node(m,'CameraVectorWS',-930,410))),'EMISSIVE_COLOR')
 elif k=='Blue':
  unlit()
  send(h(m,'''
float3 p=P*.01;
float2 drum=p.xy-float2(75.,2.);
float tier=smoothstep(-28.,-21.,p.z);
float r=length(drum);
float3 hotel=lerp(float3(.11,.56,.66),float3(2.84,1.33,.44),tier);
float3 strip=lerp(C,hotel,1.-smoothstep(14.,16.,r));
float rim=step(length(p.xy-float2(48.,68.)),21.);
return strip*lerp(1.,.64+.29*cos(p.z*.42+.3),rim);
''',dict(P=pos(),C=vec([v*glow[k] for v in col]))),'EMISSIVE_COLOR')
 elif k=='Rose':
  unlit()
  send(h(m,'''
float a=frac(T*.56+floor(P.x*.003)*.76);
float beacon=.24+3.8*smoothstep(.87,.94,a)*(1.-smoothstep(.94,1.,a));
return C*lerp(1.,beacon,smoothstep(1640.,2110.,P.z));
''',dict(C=vec([v*glow[k] for v in col]),P=pos(),T=clock())),'EMISSIVE_COLOR')
 elif k=='Ice':
  unlit()
  send(h(m,'''
if(P.z>-24000.)return C;
float x=(P.x<5600.?P.x-2400.:P.x-9300.)*.01;
float offset=step(3.5,abs(x));
float d=abs(abs(x)-1.73-3.5*offset);
float y=P.y*.01-sign(x)*T*(11.+offset*4.);
float r=frac(sin(floor(y/21.)*15.791+13.81*sign(x)+offset)*441.);
float z=sign(x)*((frac(y/21.)-.5)*21.+r*9.);
float light=(1.-smoothstep(.18,.52,abs(d-.66)))*step(.13,r);
float3 car=float3(.84,.84,.72)*(1.-smoothstep(.17,.81,abs(z-2.)))+float3(1.,.019,.014)*(1.-smoothstep(.13,.87,abs(z+2.)));
return float3(.012,.018,.038)+light*car*3.4;
''',dict(P=pos(),T=clock(),C=vec(col))),'EMISSIVE_COLOR')
 elif k=='Cyan':
  unlit()
  send(h(m,"""
// Only the three shared-edge inlays are inside this part of the room.
float dy=P.y+281.;
if(P.y>-179.25)dy=P.y+77.5;
if(P.y>60.5)dy=P.y-198.5;
float pixel=max(.025,fwidth(dy));
if(P.x < -12.35 || P.x > -11.58 || abs(dy)>1.32 || P.z<48.9 || P.z>242.1)return C;
// Analytic coverage of a 4.6 mm blue core plus opal shoulders.
// Broadening the profile conserves its energy across subpixel head movements.
float sigma=sqrt(.195*.195+.18*pixel*pixel);
float band=(.195/sigma)*exp(-.5*dy*dy/(sigma*sigma));
float bloom=.105*exp(-3.65*dy*dy);
float ends=smoothstep(49.,51.,P.z)*(1.-smoothstep(237.,240.,P.z));
float3 rim=float3(.055,.07,.087)+.058*abs(dy);
return rim+C*(.46*band+bloom)*ends;
""",dict(P=pos(),C=vec([v*glow[k] for v in col]))),'EMISSIVE_COLOR')
 elif k=='Glow':
  unlit()
  send(h(m,"""
// Recessed lights share the lamp dimmer but never the shelf attenuation.
float2 q=float2(P.x+65.1+47.9*round((-P.x-65.1)/47.9),P.y-(P.y<0.?-269.9:192.1));
float r=length(q);
float px=max(.001,max(length(ddx(q)),length(ddy(q))));
// Guard UVs are offset by 32 in the local soffit exporter. The normal and
// view drive the two copper highlights. Inner faces pick up warm lamp spill.
if(Tag.x>20.){
 float3 copper=float3(.34,.112,.048);
 float3 R=reflect(-V,N);
 float edge=pow(1.-saturate(dot(N,V)),3.);
 float polish=pow(saturate(dot(R,normalize(float3(.61,.28,-.74)))),12.);
 float streak=pow(saturate(dot(R,normalize(float3(-.29,-.8,-.51)))),8.);
 float wear=.95+.05*sin(P.x*11.+P.z*7.+P.y*16.);
 float lamp=saturate(.38+.57*N.z+.32*edge);
 return copper*wear*(.19+.12*N.y+L*(.2+1.42*lamp))+
     float3(.86,.47,.24)*(.7*polish+.36*streak+.32*edge)*(.23+L);
}
if(P.z>279.0 && P.z<281.45 && r<3.78){
 float angle=atan2(q.y,q.x+.00001);
 float ridge=cos(r*19.55)*(1.-smoothstep(.078,.16,px));
 float flank=cos(52.*angle)*(1.-smoothstep(.14,.26,px));
 float frost=sin(q.x*51.5+sin(q.y*32.1))*sin(q.y*61.-sin(q.x*24.7))*(1.-smoothstep(.04,.09,px));
 float outer=smoothstep(1.93,2.15,r);
 float ripple=lerp(.31*ridge,.37*flank,outer);
 float bead=exp(-pow(abs(r-2.04)/max(.075,px),2.));
 float frame=1.-.56*smoothstep(3.19,3.67,r);
 float lens=(1.+ripple+.06*frost-.24*bead)*(.64+.51*exp(-.32*r*r));
 float3 glass=float3(.074,.091,.12)*(.83+.33*ripple+.1*frost);
 float3 R=reflect(-V,N);
 float gloss=pow(saturate(dot(R,normalize(float3(-.6,.15,-.78)))),32.);
 return frame*(glass+C*L*.74*float3(1.,1.13,1.42)*lens)+float3(.26,.33,.48)*gloss;
}
float shelf=step(395.,-P.x)+step(169.,P.y); float f=lerp(.72,.214+.157*cos(P.x*.041+P.y*.033+P.z*.057),saturate(shelf));float lamp=1.-smoothstep(12.9,13.7,length(P.xy-float2(-148.,180.)));float ring=step(181.,P.y)*step(140.,P.z)*step(P.z,231.)*step(-230.,P.x)*step(P.x,-144.);return C*L*lerp(lerp(f,.67,lamp),1.19,ring);
""",dict(Tag=node(m,'TextureCoordinate',-1470,412),N=node(m,'PixelNormalWS',-850,415),V=node(m,'CameraVectorWS',-820,305),P=pos(),C=vec([v*glow[k] for v in col]),L=scalar('Lanterns',1))),'EMISSIVE_COLOR')
 elif k in glow:
  unlit();send(h(m,'return C*L+0.*P;',dict(P=pos(),C=vec([v*glow[k] for v in col]),L=constant(1))),'EMISSIVE_COLOR')
 elif k=='Sky':
  unlit();prop(m,two_sided=True);send(h(m,'''
float3 R=-V;
float2 p=R.xy*6.3+Drift*float2(-.004,.011);
float2 q=R.xy*9.7+Drift*float2(-.012,.028);
float bank=.5+.25*sin(q.x+sin(q.y*.87)+R.z*24.)+.25*cos(q.y*1.71+R.z*35.);

float haze=exp(-abs(R.z)*5.);
float wisps=sin(p.x*3.+R.z*29.+sin(p.y*4.))*.35+sin(p.y*1.8+R.z*47.)*.19+.51;
wisps=lerp(wisps,bank,.33);
float a=atan2(R.y,R.x);
float3 scatter=lerp(float3(.34,.024,.196),float3(.021,.27,.58),.5+.5*sin(a*11.+.35));
float3 zenith=float3(.005,.019,.063)+scatter*.47*exp(-abs(R.z-.09)*6.)*(.4+.45*wisps);
float3 horizon=lerp(float3(.145,.072,.211),float3(.034,.211,.469),smoothstep(.0,.78,R.y));
return (1.06-.12*Cover)*(zenith+haze*horizon*(.61+.37*wisps))+float3(.015,.031,.065)*saturate(-R.z);
''',dict(V=node(m,'CameraVectorWS',-860,0),Drift=scalar('CloudTravel',0),Cover=scalar('CloudCover',.5))),'EMISSIVE_COLOR')
 else:
  if k=='Petrol':col=[.044,.103,.119]
  if k=='Pillow':col=[.184,.052,.026]
  if k=='Rug':col=[.47,.358,.266]
  if k=='Timber':col=[.245,.347,.419]
  if k in ['Tip','Leaf','Pillow','Thread']:prop(m,two_sided=True)
  if k=='Tea':
   transparent();send(h(m,'return .803+.15*pow(1.-abs(V.z),3.);',dict(V=node(m,'CameraVectorWS',-920,0)),1),'OPACITY')
   col=[.058,.078,.007]
  tex={'Linen':'Flax','Petrol':'Twill','Pillow':'Twill','Rug':'Pile','Skin':'Alloy','Steel':'Alloy','Rust':'Alloy','Wet':'Alloy'}.get(k)
  if low and k in ('Linen','Timber','Pillow','Petrol'):col=[x*y for x,y in zip(col,[.19,.38,.35])]
  tint=vec(col)
  if tex:
   tint=h(m,'return C*min(2.7,.24+S*3.1);' if tex not in ('Walnut','Twill','Flax') else 'return C*(.63+min(1.2,S*.84));' if tex!='Walnut' else 'return C*(.32+S*6.);',dict(C=tint,S=sample(tex+'_C')))
   send(h(m,'return normalize(float3(N.xy*.075,max(.55,N.z)));' if tex in ('Twill','Flax') else 'return normalize(float3(N.xy*.62,max(.46,N.z)));',dict(N=sample(tex+'_N','NORMAL'))),'NORMAL')
  if k=='Paper':
   tint=h(m,"""
float block=frac(sin(floor(P.z*18.)*6.18)*19.12);
float pages=.18*(block-.5)*(1.-smoothstep(.026,.092,fwidth(P.z)));
float fold=.92+.046*cos(15.51*P.z+.18*sin(P.x*11.+P.y*3.3));
return C*float3(.89,.79,.68)*(fold+pages);
""",dict(C=tint,P=pos()))
  if low and k in ['Steel','Timber','Stone','Skin','Rust','Wet','Linen','Petrol','Pillow']:
   tint=h(m,'''
float2 a=float2(P.x*.041+P.y*.065,P.z*.031+P.y*.014);
float band=sin(a.x*3.7+.32*sin(a.y*2.1))+sin(a.x*2.57+sin(a.y))+.65*sin(a.x*9.3+.31*a.y);
float stain=smoothstep(.87,2.43,band)*(.5+.5*cos(a.y*2.6));
float grime=.36*(1.-smoothstep(0.,17.,P.z))+.29*stain;
return C*(1.-grime)+float3(.069,.026,.009)*stain;
''',dict(C=tint,P=pos()))
  if k=='Stone':
   tint=h(m,'''
float2 q=float2(P.x+P.z*.66,P.y)*.048;
float fracture=.13*sin(q.x*6.31+q.y*2.1)+.018*sin(q.x*22.+sin(q.y*18.))+.007*cos(q.y*87.);
float vein=fracture+q.x+q.y*.56+.16*sin(4*q.y)+.12*cos(3*q.x+q.y)+.026*sin(q.y*19.);
float w=.58+.081*cos(vein*2.)+.05*cos(vein*6.3)+.046*sin(q.y*4.4+q.x*3.6);
float thread=pow(saturate(.5+.5*cos(vein*5.71)),84.);
return C*(w+.15*thread+.072*pow(saturate(.5+.5*cos(vein*16.+fracture*4.)),16.));
''',dict(C=tint,P=pos()))
  if k=='Timber':
   # Reuse the stone photomaps at slab scale, separate from the tea table.
   uv=h(m,'''
float strip=floor((P.y+285.15)/23.3);
return float2(.83*P.x+.56*P.y,.83*P.y-.56*P.x)/137.+frac(strip*float2(.437,.713))*step(P.z,1.);
''',dict(P=pos()),2)
   quartz=sample('Calacatta_C')
   polish=sample('Calacatta_R')
   for s in (quartz,polish):assert M.connect_material_expressions(uv,'',s,'Coordinates')
   finishData=h(m,'''
float deck=step(P.z,.17);
float cap=step(abs(P.x+14.3),12.26)*step(abs(P.y-39.),98.)*step(abs(P.z-34.65),1.31);
float tray=step(abs(P.x+134.),23.)*step(abs(P.y+15.5),49.)*step(abs(P.z-9.1),2.18);
return float3(deck,cap,tray);
''',dict(P=pos()))
   polishData=h(m,'''
float2 tile=frac((P.xy+float2(444.,285.15))/float2(148.,23.3));
float2 edge=min(tile,1.-tile)*float2(148.,23.3);
float joint=exp(-min(edge.x,edge.y)*2.9)*F.x;
float rubbed=exp(-abs(P.x+25.85)*1.16)*F.y;
float flake=dot(Q,float3(.36,.45,.19));
float striation=.5+.27*sin(P.x*14.6+.051*P.y)+.23*cos(P.x*31.7+.11*P.y);
float satin=lerp(.48,striation,1.-smoothstep(.058,.29,fwidth(P.x)));
float dust=saturate(.58*joint+.32*(1.-flake)+.45*R.r-.23*rubbed);
float path=F.x*exp(-abs(P.y-126.)*.036);
float smoothness=.283+F.x*(.011-.083*path)+F.y*(-.076+.134*satin)+F.z*.136;
return float3(flake,saturate(smoothness+(.22*dust-.078-.063*rubbed)*saturate(dot(F,1.))),saturate(.45*joint+.24*dust-.24*rubbed+.28*F.y*satin));
''',dict(F=finishData,P=pos(),Q=quartz,R=polish))
   send(h(m,'return F.y*.68+F.z*.31;',dict(F=finishData),1),'METALLIC')
   tint=h(m,'''
float shelf=1.-smoothstep(0.,15.,abs(P.x+441.));
float band=frac((P.z-78.)/54.);
float occ=1.-shelf*.44*(1.-smoothstep(.0,.29,band));
float wall=smoothstep(157.,188.,P.y);
float floor=1.-smoothstep(.0,4.,P.z);
float d=min(length(P.xy-float2(-143.5,-34.18)),length(P.xy-float2(-140.3,-48.08)));
float base=1.-smoothstep(.13,.57,abs(P.z-45.95));
float cup=base*(1.-smoothstep(2.36,4.24,d));
float rib=step(P.y,-276.)+step(283.,P.z);
float3 enamel=float3(.307,.406,.449);
float cabinet=saturate(step(162.,P.y)+step(P.x,-390.));
float backing=step(P.x,-440.);
float3 finish=lerp(float3(.027,.101,.14),enamel,cabinet);
finish=lerp(finish,float3(.063,.127,.154),backing);
finish=lerp(finish,float3(.023,.049,.074),saturate(rib));
float3 basalt=float3(.067,.099,.146)*(.69+.55*K.x)*(1.-.54*K.z);
float3 niobium=float3(.226,.341,.416)*(1.08-.59*K.z);
float2 corners=abs(P.xy+float2(134.,15.48));
float leg=length(corners-float2(19.,43.5));
float support=1.-smoothstep(1.98,5.68,leg);
float bevel=smoothstep(-1.,-.16,max(corners.x-22.5,corners.y-48.5));
float3 slate=float3(.039,.088,.103)*(.38+.82*K.x)*(1.-.84*support);
slate=lerp(slate,float3(.14,.205,.232),.77*bevel);
finish=lerp(lerp(lerp(finish,basalt,F.x),niobium,F.y),slate,F.z);
float grain=.986+.012*sin(P.z*4.1+P.x*2.36+sin(P.y*3.1));
return finish*grain*occ*(1.-.72*cup)*(1.-.13*wall);
''',dict(C=tint,P=pos(),K=polishData,F=finishData))
  if k=='Pot':
   tint=h(m,'''
float2 q=P.xy;
float dist=min(length(q-float2(-143.5,-34.18)),length(q-float2(-140.3,-48.08)));
float2 g=float2(P.x+.38*P.z,P.y-.6*P.z);
float freckle=frac(sin(dot(floor(g*6.71),float2(9.214,28.17)))*546.34);
float spot=step(.972,freckle)*(1.-smoothstep(.038,.168,length(frac(g*6.71)-.5)))*(1.-smoothstep(.034,.108,fwidth(g.x)));
float glaze=.017*cos(g.x*4.+sin(g.y*3.))-.31*spot+sin(P.z*16.+.17*sin(P.y*5.))*.012+.009*sin(P.z*53.+P.x);
float contact=smoothstep(45.7,48.33,P.z);
float rim=smoothstep(3.44,4.2,dist);
return C*float3(.78,1.,.933)*(.57+.43*contact+glaze)*(.72+.28*rim);
''',dict(C=tint,P=pos()))
  if k=='Metal':
   tint=h(m,'''
float2 q=P.xy-float2(-128.3,-38.28);
float occlusion=1.-smoothstep(4.,8.4,length(q));
return C*(1.-.93*occlusion*(1.-smoothstep(.24,.8,abs(P.z-45.35))));
''',dict(C=tint,P=pos()))
  if k=='Rug':
   tint=h(m,'''
float2 q=abs(P.xy+float2(179.2,48.));
float b=min(97.-q.x,132.5-q.y);
float2 ring=(P.xy+float2(158.,72.))*float2(.78,.57);
float arc=length(ring)+sin(ring.x*.061)*3.;
float braid=1.-smoothstep(.1,.22,abs(frac(arc*.168)-.5));
float border=1.-smoothstep(.42,.81,min(abs(b-8.),abs(b-10.)));
float occlusion=1.-.78*exp(-length(max(abs(P.xy+float2(134.,15.48))-float2(20.,43.),0.))*.12);
return C*lerp(float3(.62,.76,.91),float3(1.,.74,.57),braid*.66+border)*occlusion;
''',dict(C=tint,P=pos()))
  if k=='Petrol':
   tint=h(m,'''
float2 q=P.xy-float2(-138.,6.92);
float2 r=float2(.9781*q.x+.20791*q.y,-.20791*q.x+.9781*q.y);
float pen=abs(r.y-.77*r.x);
float grain=frac(sin(dot(floor(P.xy*14.),float2(47.31,15.41)))*811.18);
grain=(grain-.5)*(1.-smoothstep(.026,.12,fwidth(P.x)));
C*=1.+.23*grain*(1.-smoothstep(22.,27.,length(q)));
float shade=exp(-max(0.,pen-.21)*1.55)*step(abs(r.x),7.)*(1.-smoothstep(.085,.31,abs(P.z-52.85)));
return C*(1.-shade*.86);
''',dict(C=tint,P=pos()))
   tint=h(m,'''
float shade=smoothstep(49.,69.,P.z);
float3 v=C*float3(.77,1.,1.)*(.42+.58*shade);
return v*(1.+.41*pow(1.-saturate(dot(N,V)),3.));
''',dict(C=tint,P=pos(),V=node(m,'CameraVectorWS',-712,20),N=node(m,'PixelNormalWS',-821,87)))
  tint=shadow(tint)
  send(tint,'BASE_COLOR')
  if k=='Tea':
   send(h(m,'''
float3 ray=reflect(-V,float3(0,0,1));
float2 d1=P.xy-float2(-143.5,-34.18);
float2 d2=P.xy-float2(-140.3,-48.08);
float dist=min(length(d1),length(d2));
float lip=smoothstep(3.47,3.84,dist);
float sheen=pow(saturate(dot(ray,normalize(float3(.46,.39,.82)))),68.);
float band=pow(saturate(dot(ray,normalize(float3(.77,.05,.63)))),129.);
float2 q=length(d1)<length(d2)?d1:d2;
float glint=exp(-abs(ray.y-.281+q.y*.034)*48.)*smoothstep(.44,.91,ray.x);
float edge=pow(saturate(1.-abs(dist-3.72)*7.),2.);
float depth=saturate(dist/3.83);
float sunward=saturate(.46+dot(q,float2(.128,.066)));
float3 tea=lerp(float3(.026,.023,.004),float3(.121,.098,.029),(.45*depth*depth+.55*sunward)*sunward);
return min(2.,Env)*(.079+.22*pow(1.-V.z,2.))+tea*(1.-.63*lip)+float3(.063,.113,.155)*smoothstep(.18,.26,ray.y)*smoothstep(.1,.8,ray.x)+float3(.53,.8,1.)*(band*.31+.38*glint)+.41*sheen+edge*float3(.41,.26,.079)*(.5+.49*cos(atan2(q.y,q.x)*3.));
''',dict(Env=probe(.95,True),P=pos(),V=node(m,'CameraVectorWS',-800,148))),'EMISSIVE_COLOR')
  elif k=='Pot':
   send(h(m,'''
float3 r=reflect(-V,N);
float lit=pow(saturate(dot(r,normalize(float3(.11,.81,.51)))),52.);
float streak=pow(saturate(dot(r,normalize(float3(.87,-.22,.48)))),130.);
float edge=pow(1.-saturate(dot(V,N)),3.);
return C*float3(.047,.062,.075)+min(2.8,Env)*(.072+.267*edge)+lit*float3(.083,.051,.01)+streak*float3(.04,.075,.11);
''',dict(C=tint,Env=probe(3.07,True),N=node(m,'PixelNormalWS',-850,415),V=node(m,'CameraVectorWS',-820,305))),'EMISSIVE_COLOR')
  elif k=='Wet' and low:
   send(h(m,'''
float2 a=P.xy*.047;
float t=T*.81;
float ripple=.014*sin(a.x*12.+2.*cos(a.y*7.))+D*.012*cos(a.x*22.+t*15.+sin(a.y*6.6));
float3 r=reflect(-V,normalize(float3(ripple,sin(a.y*13.+ripple)*.019,1.)));
float m=.73+.13*sin(a.x*4.61+cos(a.y*4.1))+.11*sin(a.x*11.+a.y*2.);
float g=saturate(r.z);
float3 skylight=float3(.021,.159,.184)*(.39+.26*r.y);
float3 streak=float3(1.,.31,.036)*exp(-9.*abs(r.y+.761))+float3(.01,.53,.91)*exp(-14.*abs(r.y-.517));
float3 panel=float3(.81,.026,.071)*exp(-11.*abs(r.y+.27))*(.21+.39*pow(abs(sin(r.z*49.)),3.));
return m*(.21+.79*D)*(skylight+.51*streak+panel)*saturate(1.-g);
''',dict(P=pos(),T=clock(),D=scalar('RainDensity',1),V=node(m,'CameraVectorWS',-820,305))),'EMISSIVE_COLOR')
  elif k in ['Steel','Skin','Glaze','Metal','Wet']:
   send(h(m,'''
float3 R=reflect(-V,N);
float wet=pow(saturate(1.-abs(dot(N,V))),3.);
float3 sky=float3(.009,.028,.078)*(.46+.48*R.z);
float tray=1.-smoothstep(19.1,20.,length(P.xy-float2(-134.,-40.48)));
float ribbon=exp(-abs(R.y-.76)*14.)+.3*exp(-abs(R.y+.6)*11.);
float cup=min(length(P.xy-float2(-143.5,-34.18)),length(P.xy-float2(-140.3,-48.08)));
float kettle=length(P.xy-float2(-128.3,-38.28));
float pad=1.-smoothstep(.13,.48,abs(P.z-45.35));
float shade=1.-.87*pad*max(1.-smoothstep(4.4,7.2,cup),1.-smoothstep(5.4,9.2,kettle));
float polish=.74+.15*sin(kettle*54.)*saturate(1.-fwidth(kettle)*14.)+.054*sin(P.x*5.+P.y*3.)+.06*cos(P.y*16.-P.z*.61);
sky+=tray*float3(.14,.071,.018)*ribbon;
float3 neon=float3(.035,.36,.81)*pow(saturate(dot(R,normalize(float3(1.,.68,.15)))),33.)+float3(.82,.014,.137)*pow(saturate(dot(R,normalize(float3(1.,-.33,.16)))),27.);
float3 pink=float3(.84,.01,.17)*exp(-length((P-float3(1724.,-691.,82.))*float3(.003,.005,.0021)));
float3 blue=float3(.01,.36,.89)*exp(-length((P-float3(2217.,1830.,125.))*float3(.003,.005,.0021)));
float3 spill=(pink+blue)*(.32+.32*abs(dot(V,N)));
float grooves=.72+.22*cos(P.z*.12)+.06*sin(P.y*.46);
float interior=1.-smoothstep(485.,512.,length(P.xy));
float spine=smoothstep(150.,166.,P.y)*smoothstep(68.,81.,P.z);
float3 metal=min(1.79,Env)*(.21+.295*wet)*float3(.71,.88,1.)*(1.-.53*spine);
metal*=lerp(1.,polish*shade,tray);
sky*=shade;
neon*=(1.-spine*.88)*shade;
float nearWest=exp(-length((P*.01-float3(56.,-20.,3.))*float3(.069,.184,.04)));
float nearEast=exp(-length((P*.01-float3(110.,92.,2.))*float3(.151,.079,.049)));
float3 facadeBounce=nearWest*(float3(.046,.077,.137)+float3(.15,.026,.044)*smoothstep(-.9,.91,N.y))+nearEast*float3(.091,.024,.089);
float city=1.-smoothstep(15400.,24400.,length(P.xy));
float2 pp=float2(P.x+P.y,P.z);
float seams=abs(frac(pp.x*.00261)-.5);
float seam=1.-smoothstep(.004,.017,seams);
float fast=1.-smoothstep(.011,.037,abs(frac(pp.y*.00255)-.44));
float drip=saturate(1.46*Run-.152);
float lip=pow(saturate(N.z),5.);
float weather=city*saturate(.53*drip+.47*Soil+.24*lip);
float grit=(.55*weather+.352*seam+.134*fast)*city;
float3 baseLight=facadeBounce*(.55+.39*abs(N.z))+C*float3(.044,.061,.095)+sky+neon*(.026+.11*wet)+spill*grooves+interior*metal;
float2 ex=P.xy*.01-float2(75.,2.);
float cylinder=1.-smoothstep(14.37,15.7,length(ex));
float storey=floor((P.z+4041.)/430.7);
float seedFloor=frac(sin(14.32*storey+8.1)*635.33);
float turn=atan2(ex.y,ex.x);
float distanceDrain=abs(frac((turn/3.14159265-.616)/.272+.5)-.5);
float dryEdge=exp(-distanceDrain*15.);
float overflow=dryEdge*(.27+.73*seedFloor);
float discolor=cylinder*overflow*(.5+.5*Soil);
grit=saturate(grit+discolor*.73);
float3 patina=lerp(float3(.018,.023,.035),float3(.071,.039,.021),saturate(Soil*1.52));
float3 weathered=baseLight*(1.-.57*grit)+weather*patina*(.51+lip)+float3(.019,.042,.077)*drip*(.23+.53*wet)*city;
float patch=sin(P.x*.022+cos(P.y*.017))*sin(P.y*.028+sin(P.z*.014));
float pool=.56*Run+.36*Soil+.172*patch+(.31*seedFloor-.14)*cylinder;
float puddle=smoothstep(.37,.68,pool)*(1.-.77*discolor);
float3 lipLight=float3(.013,.028,.049)*(.27+.63*Soil)*lip*(1.-cylinder*.47);
lipLight+=neon*lip*puddle*.125+float3(.012,.024,.043)*lip*puddle;
weathered*=1.-.29*lip*(1.-puddle);
float3 dripEdge=lerp(float3(.014,.008,.005),float3(.054,.019,.006),seedFloor)*discolor;
float3 edgeDetail=(weathered+lipLight)*lerp(1.,.59+.54*seedFloor,cylinder*lip);
return lerp(edgeDetail+dripEdge,baseLight,interior);

''',dict(C=tint,**(rainfield() if k in ('Steel','Skin','Glaze') else dict(Run=constant(0.),Soil=constant(0.))),Env=probe(2.88) if k=='Metal' else vec([0,0,0]),P=pos(),N=node(m,'PixelNormalWS',-850,415),V=node(m,'CameraVectorWS',-820,305))),'EMISSIVE_COLOR')
  elif k=='Timber':
   send(h(m,'''
float falloff=smoothstep(.01,.91,1.-abs(dot(V,N)));
float lowDeck=1.-smoothstep(0.,6.,P.z);
float varnish=.032+.081*falloff*falloff+lowDeck*.096;
float3 mult=float3(.63,.86,1.)*(.58+.42*smoothstep(.017,.17,C.x));
float3 reflection=mult*varnish*min(Env,1.8);
reflection+=lowDeck*float3(.48,.67,1.)*min(Env,1.93)*.179;
float polish=1.-.49*K.z+.53*(K.x-.65);
reflection*=lerp(1.,polish,saturate(F.x+F.z));
float3 detail=min(Detail,2.2)*float3(.81,.91,1.);
reflection+=detail*(.12*F.x*polish+.32*F.y*(1.-K.z)+.066*F.z);
return C*float3(.083,.119,.152)+reflection;
''',dict(C=tint,Detail=probe(2.27),K=polishData,F=finishData,Env=probe(3.45),P=pos(),N=node(m,'PixelNormalWS',-857,410),V=node(m,'CameraVectorWS',-820,316))),'EMISSIVE_COLOR')
  else:send(h(m,'return C*float3(.074,.11,.155)+float3(.001,.003,.007);',dict(C=tint)),'EMISSIVE_COLOR')
  if k=='Pot':
   send(h(m,'return .288+.021*sin(P.z*5.37+sin(P.y*1.1))+.019*cos(P.x*3.+P.y*1.4);',dict(P=pos()),1),'ROUGHNESS')
  elif k=='Timber':send(h(m,'return A.g;',dict(A=polishData),1),'ROUGHNESS')
  else:send(constant({'Wet':.14,'Metal':.24,'Tea':.13,'Pot':.275,'Stone':.34,'Steel':.38,'Timber':.283,'Skin':.51}.get(k,.79)),'ROUGHNESS')
  if k in ['Metal','Steel','Skin','Wet']:send(constant(.64),'METALLIC')
 if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 mats[k]=m
# The deck uses its original Rust slot for a dedicated record finish.
if not subset or 'Vinyl' in subset:
 name='M_Vinyl'
 folder=base+'Materials'
 path=folder+'/'+name
 m=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(m)
 prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
 # UV0 covers 304 mm. Fade fine grooves before the subpixel range.
 send(h(m,"""
float2 p=(UV-.5)*304.;
float r=max(length(p),.001);
float2 n=p/r;
float aa=max(.09,fwidth(r));
float3 ink=float3(.014,.022,.034);
float3 pale=float3(.76,.56,.32);
if(r<50.){
 float2 xy=float2(-p.y,p.x);
 float3 paper=lerp(float3(.072,.022,.015),float3(.36,.11,.049),saturate(.5+.43*n.y));
 float arc=1.-smoothstep(.34,.34+aa,abs(r-44.));
 float ring=1.-smoothstep(.45,.45+aa,abs(r-13.));
 float sunrise=1.-smoothstep(7.1,7.1+aa,length(xy-float2(0.,-25.)));
 float band=step(.5,frac(xy.y*.25))*smoothstep(-25.,-18.,xy.y);
 float titles=step(abs(xy.y-24.),5.)*step(abs(xy.x),15.-.65*abs(xy.y-24.))*step(.62,frac(xy.y*.28));
 return (.075+.65*L)*lerp(paper,pale,saturate(.74*arc+.55*ring+sunrise*(1.-band)+titles*.71));
}
float2 h=normalize(V.xy+float2(.12,.77));
float streak=pow(abs(dot(h,n)),26.);
float secondary=pow(abs(dot(normalize(V.xy+float2(-.36,-.49)),n)),12.);
float bands=sin(r*.92+sin(.22*r)+.45*cos(r*.51));
float groove=cos(r*5.6)*(1.-smoothstep(.28,.56,aa));
float gap=min(min(abs(r-83.),abs(r-103.)),min(abs(r-122.),abs(r-139.)));
float land=1.-smoothstep(.32,.32+aa,gap);
float music=smoothstep(59.,61.,r)*(1.-smoothstep(147.,148.,r))*(1.-.77*land);
float3 light=float3(.21,.145,.085)*streak+float3(.047,.086,.155)*secondary;
float edge=1.-smoothstep(.3,.3+aa,abs(r-151.));
return (.1+.83*L)*(ink*(.66+.58*music)+light*(.15+.85*music)*(.86+.12*bands+.14*groove)+float3(.017,.021,.029)*(.69*land+edge));
""",dict(L=scalar('Lanterns',1),UV=node(m,'TextureCoordinate',-1470,412),V=node(m,'CameraVectorWS',-820,305))),'EMISSIVE_COLOR')
 if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 mats['Vinyl']=m
print('NL_SURFACES',len(mats))
