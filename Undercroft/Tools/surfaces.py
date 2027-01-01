"""Author the Meridian level in a dedicated UE 5.9 commandlet."""
import unreal as u,json,random,runpy,math,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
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
shell+=float3(.019,.044,.078)*bank*shade+spill*.12;
shell+=band*shade*float3(.056,.077,.119)*(.42+.58*smoothstep(-.45,.2,R.z));
float occupancy=step(.42+.112*cos(id.y*.88+unit.x*.031)+.075*sin(unit.x*.64),seed);
float3 lane=float3(.017,.34,1.)*exp(-length((p-float3(169.,3.,2.))*float3(.081,.063,.043)))+float3(1.,.022,.151)*exp(-length((p-float3(108.,97.,2.))*float3(.116,.074,.056)));
lane+=float3(.19,.022,.16)*exp(-length((p-float3(44.,-26.,2.))*float3(.23,.18,.18)));
shell+=lane*(.092+.097*shade);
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
float3 skyline=float3(.067,.083,.108)+float3(.024,.015,.014)*smoothstep(.1,.81,sin(p.y*.027+R.x*3.4));
float mist=1.-exp(-max(dist-115.,0.)*.0036-max(-p.z-7.,0.)*.009);
return lerp(c,skyline,mist*.94);
"""
dusk=runpy.run_path(str(root/'Tools/dusk.py'))
roomPins=dusk['room_sources'](E)
facade=facade.replace('c=lerp(c,aged,nearField);',(dusk['rooms'] if roomPins else '')+'\nc=lerp(c,aged,nearField);')
weather=runpy.run_path(str(root/'Tools/driving_rain.py'))
beads=weather['pane']
facade=facade.replace('return lerp(c,skyline,mist*.94);',weather['graphite']('lerp(c,skyline,mist*.94)',True))
# Optics
finish=runpy.run_path(str(root/'Tools/workshop_finish.py'),init_globals={'library_only':True})
mats={}
subset=globals().get('subset',None)
data['palette']['TransitGlass']=[.1,.1,.1]
data['palette']['Gutter']=[.2,.38,.56]
for name in ['NightNetwork','DispatchSlips','Guard','Road']:data['palette'][name]=[.2,.21,.22]
for k,col in data['palette'].items():
 if subset and k not in subset:continue
 name='M_'+{'Glass':'PaneRain','Rain':'ValleyRain'}.get(k,k)
 folder=base+'Materials';path=folder+'/'+name
 m=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(m)
 def vec(c):return node(m,'Constant3Vector',-800,0,constant=u.LinearColor(*c,1))
 def pos():return node(m,'WorldPosition',-1180,-200)
 def clock():return node(m,'Time',-1180,150)
 def sample(t,typ='COLOR'):
  tex=u.load_asset(base+'Textures/T_'+t)
  assert tex,t
  if typ=='COLOR' and not tex.get_editor_property('srgb'):typ='LINEAR_COLOR'
  return node(m,'TextureSample',-960,125,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+typ))
 def mapped(t,typ,coord):
  src=sample(t,typ)
  assert M.connect_material_expressions(coord,'',src,'Coordinates')
  return src
 def unlit():prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
 def transparent():prop(m,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
 glow=dict(Cyan=.91,Rose=.97,Gold=1.43,Blue=2.9,Ice=1.25,Warm=.49,Lit=.48,Dim=.17,Glow=3.4)
 def probe(coarse,table=False,glass=False):
  path=base+'Optics/TC_'+('LandingTray' if table else 'LandingView')
  if not E.does_asset_exist(path):return vec([.038,.057,.099])
  tex=u.load_asset(path)
  if not tex:return vec([.038,.057,.099])
  spec=node(m,'TextureSample',-1350,960,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL)
  direction=h(m,'''
float3 R=reflect(-V,normalize(N));
float3 boxMin=float3(-816.,-416.,1.);
float3 boxMax=float3(2.,386.,435.);
float3 start=clamp(P,boxMin+.16,boxMax-.16);
float3 t=(lerp(boxMin,boxMax,step(0.,R))-start)/(R+1e-5);
float dist=max(0.,min(t.x,min(t.y,t.z)));
float3 hit=start+R*dist;
float3 delta=hit-Origin;
float outdoors=smoothstep(-2.,1.,hit.x)*smoothstep(31.,46.,hit.z)*(1.-smoothstep(255.,275.,hit.z));
float3 dir=lerp(normalize(delta),R,outdoors*.93);
return dir;
''',dict(V=node(m,'CameraVectorWS',-1820,931),N=node(m,'PixelNormalWS',-1740,864) if not glass else h(m,'return float3(1.,0.,0.);',dict(P=pos())),P=pos(),Origin=vec([-137,-28,62] if table else [-97,-42,137])))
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
 if k in ['NightNetwork','DispatchSlips']:
  ink=sample(k)
  sharp=h(m,'return pow(saturate(A),1.38);',dict(A=ink))
  send(h(m,'return A*.244;' if k=='NightNetwork' else 'return A*.566;',dict(A=sharp)),'BASE_COLOR')
  send(h(m,'return A*float3(.268,.281,.285);' if k=='NightNetwork' else 'return A*float3(.161,.15,.135);',dict(A=sharp)),'EMISSIVE_COLOR')
  send(constant(.92),'ROUGHNESS')
  send(constant(.04),'SPECULAR')
 elif k in ['Guard','Road']:
  steel=k=='Guard'
  film=h(m,'float tau=B>A?S:R; return B+(A-B)*exp(-max(0.,T-At)/max(.01,tau));',dict(A=scalar('FilmFrom',1),B=scalar('FilmTo',1),S=scalar('SoakTime',1.46),R=scalar('DrainTime',5.31),At=scalar('FilmAt',0),T=clock()),1)
  raw=sample('Alloy_C')
  norm=sample('Alloy_N','NORMAL')
  rough=sample('Alloy_R','MASKS')
  uv=h(m,'return float2(P.y*.007, (P.z-P.x)*.022);' if steel else 'return P.xy*.0019;',dict(P=pos()),2)
  for src in (raw,norm,rough):assert M.connect_material_expressions(uv,'',src,'Coordinates')
  send(h(m,'return normalize(float3(A.xy*.57,max(.55,A.z)));',dict(A=norm)),'NORMAL')
  send(h(m,'return float3(.065,.081,.084)*(.57+T*1.42);' if steel else 'return float3(.033,.042,.06)*(.6+T);',dict(T=raw)),'BASE_COLOR')
  send(constant(.66 if steel else .09),'METALLIC')
  send(h(m,'return clamp(.32+.64*(A.r-.46)-.123*W,.13,.72);',dict(A=rough,W=film),1),'ROUGHNESS')
  if steel:
   send(h(m,"""
float3 r=reflect(-V,N);
float3 spec=float3(.04,.105,.18)*pow(saturate(r.z+.18),3.);
spec+=float3(.21,.057,.032)*exp(-abs(r.z+.38)*13.)*smoothstep(.18,.9,r.x);
spec+=float3(.041,.151,.195)*exp(-abs(r.z-.33)*11.);
float2 q=float2(P.y,P.z-P.x)*2.63;
float hash=frac(sin(dot(floor(q),float2(123.45,17.23)))*1386.31);
float drop=(1.-smoothstep(.07,.19,length(frac(q)-.5)))*smoothstep(.7,.92,hash)*saturate(1.-length(fwidth(q)));
return float3(.005,.013,.022)+spec*(.42+.53*W)*(.67+.51*T.r)+drop*W*.14;
""",dict(N=node(m,'PixelNormalWS',-840,231),P=pos(),V=node(m,'CameraVectorWS',-891,173),W=film,T=raw)),'EMISSIVE_COLOR')
  else:
   send(h(m,"""
float2 road=P.xy*.01;
float lane=abs(road.x-6.42);
float3 s=float3(.038,.089,.139)*exp(-.12*lane*lane)+float3(.251,.065,.011)*exp(-.08*pow(abs(road.x-13.77),2.));
s+=float3(.317,.011,.042)*exp(-.3*pow(abs(road.x-4.2),2.)-.029*pow(abs(road.y+6.2),2.));
return float3(.006,.011,.02)+s*(.16+.6*W)*(.14+T.r*1.6);
""",dict(P=pos(),T=raw,W=film)),'EMISSIVE_COLOR')
 elif k=='Panel':
  unlit();send(h(m,facade,dict(Real=node(m,'WorldPosition',-1370,-630),P=pos(),N=node(m,'PixelNormalWS',-790,135),V=node(m,'CameraVectorWS',-1190,50),T=clock(),**(dusk['room_inputs'](u,m,node,base) if roomPins else {}),**rainfield())),'EMISSIVE_COLOR')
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
float fill=edge.x*edge.y*(1.-smoothstep(D-.013,D+.003,gauge.x))*step(.001,D);
rgb+=float3(.063,.79,.97)*fill;
float channel=step(793.,px.y);
float2 meter=(px-float2(112.,750.+channel*57.))/float2(840.,22.);
float level=.294+.08*sin(T*2.31)+.057*cos(3.21*T+channel*.55)+.032*sin(T*6.31+channel*2.);
float2 ends=smoothstep(-.05,.03,min(meter,1.-meter));
rgb+=ends.x*ends.y*step(meter.x,level)*float3(.113,.599,.47)*(.39+.61*step(.19,frac(meter.x*40.+.16)));
float scale=lerp(1.31,1.29,step(256.,px.y));
return rgb*scale*lit+float3(.0019,.005,.009)+float3(.025,.033,.044)*glimmer*(1.14-face);
""",dict(art=art,uv=tc,N=node(m,'PixelNormalWS',-816,417),V=node(m,'CameraVectorWS',-780,805),T=clock(),D=scalar('RainDensity',1) if k=='Cascade' else constant(0.))),'EMISSIVE_COLOR')
 elif k in ('Clay','Aloe','Foliage'):
  if k=='Foliage':
   prop(m,blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.44)
   send(h(m,'return A.r;',dict(A=sample('Foliage_A')),1),'OPACITY_MASK')
  cc=h(m,'return A*C;',dict(A=sample(k+'_C'),C=vec([1.,1.21,.92] if k!='Clay' else [.63,.61,.58])))
  send(cc,'BASE_COLOR')
  send(h(m,'return normalize(float3(N.xy*.74,max(.45,N.z)));',dict(N=sample(k+'_N','NORMAL'))),'NORMAL')
  send(h(m,'return saturate(A.g*.58+.24);',dict(A=sample(k+'_R')),1),'ROUGHNESS')
  send(h(m,'return C*float3(.11,.207,.254);',dict(C=cc)),'EMISSIVE_COLOR')
 elif k=='Lens':
  unlit();transparent()
  send(h(m,'''float3 r=reflect(-V,N);
float gleam=pow(saturate(dot(r,normalize(float3(.24,.68,.74)))),95.);
return float3(.017,.041,.082)+min(Env,1.2)*.72+float3(.98,.65,.45)*gleam;''',dict(V=node(m,'CameraVectorWS',-952,0),N=node(m,'PixelNormalWS',-826,147),Env=probe(1.3,True))),'EMISSIVE_COLOR')
  send(h(m,'return .106+.67*pow(1.-saturate(abs(dot(N,V))),3.);',dict(N=node(m,'PixelNormalWS',-886,217),V=node(m,'CameraVectorWS',-831,0)),1),'OPACITY')
 elif k=='TransitGlass':
  unlit();transparent()
  send(h(m,'''float3 r=reflect(-V,float3(1,0,0));
float3 sc=abs(sin(8.2*r.y+3.25*r.z+P.z*.011));
float3 lights=float3(1.,.43,.16)*pow(saturate(sc.x),16.)+float3(.07,.64,1.)*pow(saturate(sin(21.*r.y-r.z*2.4)),27.);
return float3(.014,.041,.074)+lights*.75*(.57+.43*cos(P.z*.116));''',dict(P=pos(),V=node(m,'CameraVectorWS',-790,260))),'EMISSIVE_COLOR')
  send(constant(.146),'OPACITY')
 elif k=='Glass':
  unlit();transparent()
  # UndercroftRoom rebases these parameters when the slider changes, including mid-drain.
  film=h(m,'float tau=B>A?S:R; return B+(A-B)*exp(-max(0.,T-At)/max(.01,tau));',dict(A=scalar('FilmFrom',1),B=scalar('FilmTo',1),S=scalar('SoakTime',.68),R=scalar('DrainTime',1.93),At=scalar('FilmAt',0),T=clock()),1)
  prop(m,refraction_method=u.RefractionMode.RM_2D_OFFSET)
  lens=h(m,beads,dict(P=pos(),V=node(m,'CameraVectorWS',-831,104),T=clock(),D=film,WindGain=scalar('WindGain',1)),4)
  wet=h(m,'return A.r;',dict(A=lens),1)
  send(h(m,'return A.gb;',dict(A=lens),2),'REFRACTION')
  send(wet,'OPACITY')
  send(h(m,'''
float3 norm=float3(1,0,0);
float glancing=pow(1.-abs(dot(V,norm)),3.);
float3 tint=float3(.009,.025,.055)+float3(.063,.106,.121)*glancing;
float3 bounce=min(float3(.37,.34,.313),max(0.,Env));
bounce*=(.52+.84*glancing)-.36*smoothstep(173.,266.,P.z);
float bead=saturate(L.a*2.6);
float3 catchLight=lerp(float3(.37,.47,.62),float3(.96,.46,.18),saturate(Env.r*2.+.19));
return tint+bounce*float3(.83,.78,.72)*(1.-.4*saturate(wet-.08))+catchLight*bead*(.52+.52*saturate(.38+90.*L.b-50.*L.g));
''',dict(P=pos(),V=node(m,'CameraVectorWS',-920,0),Env=probe(2.05,glass=True),wet=wet,L=lens)),'EMISSIVE_COLOR')
 elif k=='Rain':
  unlit();transparent()
  uv=node(m,'TextureCoordinate',-1470,412)
  density=scalar('RainDensity',1)
  send(vec([.46,.58,.72]),'EMISSIVE_COLOR')
  send(h(m,weather['opacity'],dict(P=pos(),UV=uv,D=density),1),'OPACITY')
  wp=pos();prop(wp,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
  send(h(m,weather['flight'],dict(P=wp,UV=uv,T=clock(),D=density,WindGain=scalar('WindGain',1),Stop=scalar('StopAt',-1))),'WORLD_POSITION_OFFSET')

 elif k=='Gutter':
  unlit();transparent()
  wp=pos();prop(wp,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
  film=h(m,'float tau=B>A?S:R; return B+(A-B)*exp(-max(0.,T-At)/max(.01,tau));',dict(A=scalar('FilmFrom',1),B=scalar('FilmTo',1),S=scalar('SoakTime',2.1),R=scalar('DrainTime',3.3),At=scalar('FilmAt',0),T=clock()),1)
  send(h(m,'''float seed=frac(sin(floor(P.y*.053)*2.234)*782.9);
float phase=frac(T*(.71+.46*seed)+seed*19.7);
return float3(2.6*sin(T*.9)*phase,3.*sin(P.y*.017+T)*phase,-316.*phase*phase);''',dict(P=wp,T=clock())),'WORLD_POSITION_OFFSET')
  send(vec([.51,.68,.86]),'EMISSIVE_COLOR')
  send(h(m,'return D*.28*saturate(P.z*.17);',dict(P=pos(),D=film),1),'OPACITY')
 elif k=='Ad':
  unlit()
  send(h(m,'''
float2 q=float2((P.y+P.x)*.012,P.z*.006);
float loop=T*.18+floor(P.x*.01);
float t=.5+.5*sin(loop);
float3 a=lerp(float3(.03,.31,.56),float3(.69,.059,.087),smoothstep(.25,.84,t));
float total=.14+.9*exp(-abs(frac(q.y+t*.3)-.48)*9.);
float ring=1.-smoothstep(.021,.064,abs(length(frac(q*.46)-.5)-.24-.05*sin(loop)));
float stripe=1.-smoothstep(.025,.089,abs(frac(q.x*.76+q.y*.43-.117*T)-.5));
float dusk=step(2500.,P.x);
return lerp(a*total+ring*float3(.264,.497,.57),a*(.37+stripe*1.74),dusk);
''',dict(P=pos(),T=clock())),'EMISSIVE_COLOR')
 elif k=='Scope':
  unlit()
  send(h(m,'''
float2 q=float2(P.x,-P.z);
float2 g=abs(frac(q/1.62)-.5);
float grid=1.-smoothstep(.014,.072,min(g.x,g.y));
float a=sin(q.x*1.84+.46*sin(T*.82))+.34*sin(q.x*3.7);
float y=abs(frac((q.y-a*1.73)/10.5)-.5);
float lineA=1.-smoothstep(.002,.021,y);
float lineB=1.-smoothstep(.002,.018,abs(frac((q.y+.78*sin(q.x*1.84+1.2))/10.5)-.73));
return float3(.009,.043,.048)+grid*float3(.02,.05,.04)+float3(.064,.742,.551)*lineA+float3(.71,.36,.06)*lineB;
''',dict(P=pos(),T=clock())),'EMISSIVE_COLOR')
 elif k=='Steam':
  transparent();unlit()
  send(vec([.22,.29,.37]),'EMISSIVE_COLOR')
  send(h(m,'''float2 a=float2(P.x+P.y,P.z);float z=frac(a.y/172.);float t=a.y*.073-T*1.7;
return .081*sin(3.14159*z)*smoothstep(-.4,1.,sin(a.x*.091+sin(t))+.45*sin(t*1.72+a.x*.14));''',dict(P=pos(),T=clock()),1),'OPACITY')
  send(h(m,'return float3(6.*sin(P.z*.052-T),7.*sin(P.z*.034-T*.64),0.);',dict(P=pos(),T=clock())),'WORLD_POSITION_OFFSET')
 elif k in glow:
  unlit();send(h(m,'return C*L;',dict(C=vec([v*glow[k] for v in col]),L=scalar('Lanterns',1) if k=='Glow' else constant(1))),'EMISSIVE_COLOR')
 elif k=='Sky':
  unlit();prop(m,two_sided=True);send(vec([.017,.04,.094]),'EMISSIVE_COLOR')
 else:
  if k in ['Tip','Leaf']:prop(m,two_sided=True)

  if k=='Muslin':
   prop(m,two_sided=True)
   send(h(m,'return float3(smoothstep(230.,700.,P.x)*3.4*sin(.74*T+.021*P.y+.078*P.z)*(.69+.31*sin(.207*T)),0.,0.);',dict(P=pos(),T=clock())),'WORLD_POSITION_OFFSET')
  if k=='Tea':
   wp=pos();prop(wp,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
   send(h(m,'return float3(0.,0.,-.62*(1.-smoothstep(3.8,4.2,length(P.xy-float2(-143.5,-34.18)))));',dict(P=wp)),'WORLD_POSITION_OFFSET')
   transparent();send(h(m,'return .66+.285*pow(1.-abs(V.z),3.);',dict(V=node(m,'CameraVectorWS',-920,0)),1),'OPACITY')
   col=[.058,.078,.007]
  # Local UVs drive colour, relief and reflectance as a set. Never project
  # one common stain through adjacent surfaces or moving objects.
  fabrics={'Linen':'Flax','Pillow':'Twill','Muslin':'Flax','Twill':'Twill','Rug':'Pile'}
  tex={**fabrics,'Timber':'Walnut','Petrol':'Twill','Skin':'Alloy','Steel':'Alloy','Rust':'Alloy','Wet':'Alloy',
       'Concrete':'Alloy','Enamel':'Alloy','Brick':'Alloy'}.get(k)
  if k in ('Linen','Petrol','Pillow','Timber'):col=dict(Linen=[.098,.161,.136],Petrol=[.046,.116,.118],Pillow=[.264,.075,.038],Timber=[.221,.125,.073])[k]
  tint=vec(col)
  tc=node(m,'TextureCoordinate',-1460,530)
  if tex:
   coord=tc
   if k=='Timber':
    board=h(m,finish['boards'],dict(P=pos()))
    coord=h(m,'return U+float2(.63,.47)*B.x*B.y;',dict(U=tc,B=board),2)
   grain=mapped(tex+'_C','COLOR',coord)
   rough=mapped(tex+'_R','MASKS',coord)
   normal=mapped(tex+'_N','NORMAL',coord)
   if k=='Timber':
    tint=h(m,'return C*(.14+S*5.1);',dict(C=tint,S=grain))
    grain2=mapped('Walnut_C','COLOR',h(m,'return U*float2(.48,.72)+float2(.39,.14);',dict(U=coord),2))
    tint=h(m,finish['wood'],dict(C=tint,G=grain2,P=pos(),B=board))
   elif k in fabrics or k=='Petrol':
    tint=h(m,'return C*(.56+min(1.3,S*1.07));',dict(C=tint,S=grain))
    if k=='Petrol':
     heat=h(m,finish['scorch'],dict(P=pos(),R=rough))
     tint=h(m,finish['mat'],dict(C=tint,Heat=heat))
   elif k=='Enamel':
    tint=h(m,'return C*(.85+min(.46,S*.67));',dict(C=tint,S=grain))
   else:
    tint=h(m,'return C*min(2.47,.31+S*2.94);',dict(C=tint,S=grain))
   intensity={'Timber':.79,'Petrol':.25,'Rug':.71,'Enamel':.24,'Concrete':.78,'Wet':.55,'Linen':.34,'Muslin':.29}.get(k,.54)
   if k in fabrics or k in ('Timber','Petrol'):
    fine=mapped(tex+'_N','NORMAL',h(m,'return TC*3.51+float2(.217,.114);',dict(TC=coord),2))
    send(h(m,'return normalize(float3(N.xy*F+M.xy*.14,max(.51,N.z)));',dict(N=normal,M=fine,F=constant(intensity))),'NORMAL')
   else:
    send(h(m,'return normalize(float3(N.xy*F,max(.51,N.z)));',dict(N=normal,F=constant(intensity))),'NORMAL')
  # Scale microdetail separately for glaze, paper stock, switchgear and exposed hardware.
  micro={'Pot':('Clay',3.4,.087,.21,.19),'Glaze':('Clay',2.7,.10,.24,.17),
         'Metal':('Alloy',2.19,.17,.28,.27),'Seal':('Twill',2.4,.085,.64,.15),
         'Paper':('Flax',4.4,.09,.77,.14),'Leaf':('Alloy',2.7,.082,.37,.13),
         'Dark':('Twill',1.7,.12,.52,.19),'Stone':('Clay',.7,.39,.42,.38)}
  if k in micro:
   key,scale,strength,gloss,contrast=micro[k]
   uv=h(m,'return U*S+float2(.214,.351);',dict(U=tc,S=constant(scale)),2)
   relief=mapped(key+'_N','NORMAL',uv)
   detail=mapped(key+'_R','COLOR' if key=='Clay' else 'MASKS',uv)
   send(h(m,'return normalize(float3(N.xy*F,max(.51,N.z)));',dict(N=relief,F=constant(strength))),'NORMAL')
   tint=h(m,'return C*(1.+(R.r-.5)*K);',dict(C=tint,R=detail,K=constant(.33 if k in ('Stone','Metal') else .14)))
   if k=='Pot':
    tint=h(m,'''float lip=1.-smoothstep(.04,.38,abs(P.z-52.65));
float pool=saturate(.33+.36*R.r-.24*lip);
return C*lerp(float3(1.18,1.09,1.035),float3(.79,.95,.98),pool);''',dict(P=pos(),R=detail,C=tint))
  if k in ('Enamel','Rust','Petrol','Skin'):
   # Soft edge wear and finger polish concentrate around actual cabinet pulls.
   if k in ('Enamel','Rust'):
    cabinet='''if(abs(P.x+749.65)>.16 || P.z<9.6 || P.z>79.3 || abs(P.y-.7)>175.)return float3(0.,0.,0.);
float2 q=float2(frac((P.y-.7)/58.3)*58.3-29.15,P.z-72.45);
float edge=min(28.7-abs(q.x),min(79.3-P.z,P.z-9.6));
float2 gap=max(abs(q)-float2(8.65,1.25),0.);
'''
   else:
    cabinet='''if(abs(P.x+780.)>.16 || P.z<163. || P.z>215. || abs(P.y+2.3)>175.)return float3(0.,0.,0.);
float y=frac((P.y+46.3)/88.)*88.-44.;
float2 q=float2(abs(y)-3.9,P.z-172.85);
float edge=min(21.-abs(abs(y)-21.5),min(215.-P.z,P.z-163.));
float2 gap=max(abs(q)-float2(.75,5.85),0.);
'''
   rub=h(m,cabinet+'''
float touched=exp(-.143*length(gap))*(.33+.74*R.r);
float chip=(1.-smoothstep(.11,.76,edge))*smoothstep(.28,.76,R.r);
float shadow=exp(-.86*length(gap+float2(0.,.15)));
return float3(touched,chip,shadow);''',dict(P=pos(),R=rough))
   tint=h(m,'return lerp(C*(1.-.16*W.x-.67*W.z),float3(.29,.208,.133),.47*W.y);',dict(C=tint,W=rub))
  if k in ('Linen','Twill'):
   nap=mapped('Boucle_C','COLOR',h(m,'return U*.39+float2(.162,.41);',dict(U=tc),2))
   tint=h(m,'return C*(.85+.49*B.g+.15*R.r);',dict(C=tint,B=nap,R=rough))
  if k=='Stone':
   tint=h(m,'''
float2 q=float2(P.x+P.z*.66,P.y)*.048;
float fracture=.13*sin(q.x*6.31+q.y*2.1)+.018*sin(q.x*22.+sin(q.y*18.))+.007*cos(q.y*87.);
float vein=fracture+q.x+q.y*.56+.16*sin(4*q.y)+.12*cos(3*q.x+q.y)+.026*sin(q.y*19.);
float w=.58+.081*cos(vein*2.)+.05*cos(vein*6.3)+.046*sin(q.y*4.4+q.x*3.6);
float thread=pow(saturate(.5+.5*cos(vein*5.71)),84.);
return C*(w+.15*thread+.072*pow(saturate(.5+.5*cos(vein*16.+fracture*4.)),16.));
''',dict(C=tint,P=pos()))
  if k in ('Concrete','Steel','Skin','Rust','Enamel','Brick'):
   # Dirt accumulates near the foot of walls. Use mesh-space roughness for
   # paint breakdown so an unrelated floor or shelf cannot inherit a drip.
   tint=h(m,'''float skirting=1.-smoothstep(.5,19.,abs(P.z));
float age=saturate(.17+.49*skirting+.27*(R.r-.48));
return C*(1.-age)+float3(.027,.014,.008)*max(0.,age-.29);''',dict(P=pos(),C=tint,R=rough))
  if k in ('Timber','Skin','Rug','Petrol','Concrete','Pot','Paper','Linen','Metal','Steel','Enamel'):
   tint=h(m,'''
float3 p=P*.01;
float shade=1.;
if(p.x<0. && p.z<.036){
 float2 bed=max(abs(p.xy-float2(-2.32,-.58))-float2(.371,.912),0.);
 float2 desk=max(abs(p.xy-float2(-4.216,sign(p.y)*3.693))-float2(1.262,.287),0.);
 float2 seat=max(abs(p.xy-float2(-5.21,1.39))-float2(.47,.53),0.);
 float2 tray=max(abs(p.xy-float2(-1.34,-.155))-float2(.17,.37),0.);
 shade*=1.-.78*exp(-6.*min(min(length(bed),length(seat)),min(length(tray),length(desk))));
 shade*=.6+.4*smoothstep(.0,.23,min(abs(p.x+7.45),abs(p.y-3.84)));
}
if(abs(p.z-.4445)<.004 && abs(p.x+1.34)<.29){
 float r=length(p.xy-float2(-1.34,-.4048));
 float2 c=P.xy-float2(-151.5,22.3);
 float worn=1.-smoothstep(.056,.289,abs(length(c)-3.61+.036*sin(8.*c.x)));
 float stamp=smoothstep(-.66,.69,cos(c.x*1.46)+sin(c.y*.65))*.39*worn;
 float2 old=c-float2(1.07,.29);
 stamp+=.134*(1.-smoothstep(.038,.143,abs(length(old)-3.83)))*smoothstep(-.33,.27,old.y);
 float scuff=abs(c.y*.93-c.x*.29+3.53+.019*sin(4.*c.x));
 stamp+=.26*(1.-smoothstep(.052,.104,scuff))*(1.-smoothstep(1.,3.3,abs(c.x+1.47)));
 float contact=1.-smoothstep(.247,.279,abs(p.x+1.34));
 shade*=1.-stamp;
 C=lerp(C,C*float3(1.45,1.32,1.21),(.59+.31*cos(P.y))*(1.-contact));
 float2 d=max(abs(p.xy-float2(-1.358,.109))-float2(.083,.101),0.);
 shade*=1.-.72*exp(-max(0.,r-.174)*61.);
 shade*=1.-.72*exp(-length(d)*59.);
 shade*=1.-.45*exp(-max(0.,length(p.xy-float2(-1.139,.287))-.04)*81.);
 shade*=1.-.52*exp(-length(max(abs(p.xy-float2(-1.382,-.108))-float2(.058,.016),0.))*128.);
}
if(p.x> -1.6 && p.x< -1.1 && p.y<-.195 && p.z>=.452 && p.z<.493){
 float a=length(p.xy-float2(-1.283,-.3828));
 float b=min(length(p.xy-float2(-1.435,-.3418)),length(p.xy-float2(-1.403,-.4808)));
 float h=max(0.,p.z-.454);
 float den=exp(-max(0.,a-.051)*39.)+.77*exp(-max(0.,b-.051)*87.);
 shade*=1.-.91*saturate(den)*exp(-h*74.);
}
if(abs(p.z-.764)<.006 && p.y>3.2){
 float2 q=max(abs(p.xy-float2(-4.123,3.519))-float2(.432,.143),0.);
 shade*=1.-.83*exp(-length(q)*24.);
}
if(p.x< -7.58 && p.x> -8.06 && p.z<.907 && p.z>.66 && abs(p.y+.153)<.314)
 shade*=.19+.81*smoothstep(.684,.901,p.z);
if(abs(p.z-.864)<.009 && p.y < -3.4){
 float2 ctrl=p.xy-float2(-4.472,-3.652);
 float2 d=max(abs(float2(dot(ctrl,float2(.29237,.9563)),dot(ctrl,float2(-.9563,.29237))))-float2(.109,.151),0.);
 float2 scope=max(abs(p.xy-float2(-4.142,-3.934))-float2(.193,.12),0.);
 shade*=1.-.73*exp(-min(length(d),length(scope))*76.);
 float2 pad=abs(P.xy-float2(-441.3,-367.4))-float2(43.5,20.25);
 if(P.z<86.) {
  shade*=1.-.57*exp(-length(max(pad,0.))*2.31);
  float2 meter=P.xy-float2(-386.,-364.);
  float2 box=abs(float2(dot(meter,float2(.992546,.121869)),dot(meter,float2(-.121869,.992546))))-float2(7.99,14.59);
  shade*=1.-.70*exp(-length(max(box,0.))*1.28);
 }else{
  float2 driver=P.xy-float2(-414.1,-351.8);
  float t=dot(driver,float2(.996195,-.087156));
  float h=dot(driver,float2(.087156,.996195));
  float contact=length(float2(max(abs(t-6.3)-6.975,0.),h));
  shade*=1.-.64*exp(-1.09*contact);
  shade*=1.-.23*exp(-3.1*abs(max(pad.x,pad.y)));
 }
}
if(p.x<0. && p.z>.06 && p.z<2.48){
 float edge=min(abs(p.y+4.19),min(abs(p.x+8.195),abs(p.y-3.89)));
 shade*=.64+.36*smoothstep(0.,.18,edge);
}
return C*shade;
''',dict(P=pos(),C=tint))
  if k=='Pillow':
   tint=h(m,'return C*(.90+.22*As.g)+.018*As.rgb;',dict(C=tint,As=sample('Boucle_C')))
   send(h(m,'return normalize(float3(A.xy*.49+B.xy*.28,max(.43,A.z)));',dict(A=sample('Boucle_N','NORMAL'),B=normal)),'NORMAL')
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
float3 tea=lerp(float3(.026,.023,.004),float3(.109,.154,.027),(.45*depth*depth+.55*sunward)*sunward);
return min(1.3,Env)*(.18+.34*pow(1.-V.z,2.))+tea*(1.-.63*lip)+float3(.063,.113,.155)*smoothstep(.18,.26,ray.y)*smoothstep(.1,.8,ray.x)+float3(.53,.8,1.)*(band*.31+.38*glint)+.59*sheen+edge*float3(.41,.26,.079)*(.5+.49*cos(atan2(q.y,q.x)*3.));
''',dict(Env=probe(.95,True),P=pos(),V=node(m,'CameraVectorWS',-800,148))),'EMISSIVE_COLOR')
  elif k=='Pot':
   send(h(m,'''
float3 r=reflect(-V,N);
float lit=pow(saturate(dot(r,normalize(float3(.11,.81,.51)))),52.);
float streak=pow(saturate(dot(r,normalize(float3(.87,-.22,.48)))),130.);
return C*float3(.063,.095,.138)+lit*float3(.61,.24,.057)+streak*float3(.21,.55,.77);
''',dict(C=tint,N=node(m,'PixelNormalWS',-850,415),V=node(m,'CameraVectorWS',-820,305))),'EMISSIVE_COLOR')
  elif k=='Wet' and low:
   send(h(m,'''
float2 a=P.xy;
float2 uv=a*.031;
float2 f=frac(uv);f=f*f*(3.-2.*f);
float2 i=floor(uv);
float4 q=frac(sin(dot(i,float2(41.13,17.71))+float4(0.,41.13,17.71,58.84))*17466.);
float noise=lerp(lerp(q.x,q.y,f.x),lerp(q.z,q.w,f.x),f.y);
float2 B=a*.175; i=floor(B);f=frac(B);f=f*f*(3.-2.*f);
q=frac(sin(dot(i,float2(53.19,73.38))+float4(0.,53.19,73.38,126.57))*13763.);
float grain=lerp(lerp(q.x,q.y,f.x),lerp(q.z,q.w,f.x),f.y);
float water=smoothstep(.295,.51,noise*.73+grain*.24+.14*D-.12*saturate((74.-a.x)/60.));
float2 basin=(a-float2(124.,13.5))/float2(52.,68.);
float pool=1.-smoothstep(.77,1.04,length(basin)+.26*grain-.24*noise);
float run=1.-smoothstep(.6,3.6,abs(a.y+23.+2.61*sin(a.x*.12)+a.x*.099-3.2*noise));
water=saturate(water*.64+D*(.83*pool+.66*run));
float seam=abs(frac((a.y+276.)/18.9)-.5)*18.9;
float joint=smoothstep(.18,.68,seam);
float2 tile=frac((a+float2(0.,3.))/31.)-.5;
float phase=frac(T*1.85+frac(sin(dot(floor((a+float2(0.,3.))/31.),float2(14.1,32.3)))*637.8));
float seed=frac(sin(dot(floor((a+float2(0.,3.))/31.),float2(4.16,16.8)))*511.17);
tile+=.34*(frac(seed*float2(5.73,71.1))-.5);
float ring=(1.-smoothstep(.005,.023,abs(length(tile)-phase*(.123+.128*seed))))*(1.-phase)*step(.38,seed);
float2 drift=(grain-.5)*float2(.045,.028)+D*.018*ring;
float3 r=reflect(-V,normalize(float3(drift,1.)));
float3 tone=float3(.017,.058,.077)*(.21+.72*water);
float3 amber=float3(.65,.219,.043)*exp(-16.*abs(r.y+.452-.04*noise));
float3 sign=float3(.019,.41,.78)*exp(-21.*abs(r.y-.526));
float3 trim=float3(.63,.051,.029)*exp(-17.*abs(r.y+.17))*.24;
float3 streaks=(amber*.63+sign*.65+trim)*(.38+.43*grain+.2*noise);
float fres=pow(1.-saturate(r.z),1.4);
float3 pools=streaks*(.04+water*D)*fres;
float rail=1.-.62*(1.-smoothstep(.01,.052,abs(r.z-.252+.023*noise)));
float2 d=a-float2(165.6,-41.);
float dripID=floor(d.y/35.);
float2 j=frac(sin(dripID*float2(54.22,73.41)+float2(12.,74.))*1316.);
float2 rip=float2(d.x+6.4*(j.x-.5)+2.2*sin(.91*T),frac(d.y/35.)*35.-8.-18.*j.y);
float ph=frac(T*(.72+.81*j.y)+j.x*11.);
float arc=sin(atan2(rip.x,rip.y)*3.+j.y*7.)+.5*cos(P.y*.663);
float impact=(1.-smoothstep(.18,.91,abs(length(rip)-ph*(8.+j.x*5.))))*pow(1.-ph,1.56)*smoothstep(-.97,.29,arc)*smoothstep(.21,.66,j.x);
return joint*((tone+pools*1.46)*rail+.067*ring*D*water+.146*impact*D+.06*pool*D*float3(.21,.37,.59));
''',dict(P=pos(),T=clock(),D=scalar('RainDensity',1),V=node(m,'CameraVectorWS',-820,305))),'EMISSIVE_COLOR')
  elif k in ['Steel','Skin','Glaze','Metal','Wet']:
   send(h(m,'''
float3 R=reflect(-V,N);
float wet=pow(saturate(1.-abs(dot(N,V))),3.);
float3 sky=float3(.009,.028,.078)*(.46+.48*R.z);
float3 neon=float3(.035,.36,.81)*pow(saturate(dot(R,normalize(float3(1.,.68,.15)))),33.)+float3(.82,.014,.137)*pow(saturate(dot(R,normalize(float3(1.,-.33,.16)))),27.);
float3 pink=float3(.84,.01,.17)*exp(-length((P-float3(1724.,-691.,82.))*float3(.003,.005,.0021)));
float3 blue=float3(.01,.36,.89)*exp(-length((P-float3(2217.,1830.,125.))*float3(.003,.005,.0021)));
float3 spill=(pink+blue)*(.32+.32*abs(dot(V,N)));
// Smooth sign falloff. Surface detail comes from the finish and panel joints.
float2 t=(P.xy-float2(-134.,-40.48))*.01;
float tray=(1.-smoothstep(.186,.194,length(t)))*(1.-smoothstep(.03,.33,abs(P.z-45.35)));
float contact=min(length(t-float2(.057,.022))-.045,min(length(t-float2(-.095,.063)),length(t-float2(-.063,-.076)))-.053);
float shadow=1.-.94*exp(-max(contact,0.)*73.);
float3 steel=C*float3(.041,.052,.093)+sky*.78+neon*(.056+.29*wet)+spill*.72;
float bridge=step(992.,P.x)*step(P.x,1407.)*step(P.z,-35.);
steel=lerp(steel,steel*.69+float3(.019,.039,.067),bridge);
float rim=step(205.,P.x)*step(P.x,215.)*smoothstep(110.,112.8,P.z);
float pits=smoothstep(.1,.97,sin(P.y*.46+P.z*1.13)+cos(P.y*.71+.91*sin(P.z*1.95)));
steel+=rim*float3(.078,.098,.126)*(.21+.64*pits);
return lerp(steel,shadow*(.018+.073*abs(R.z)+.075*C+.27*neon),tray);
''',dict(C=tint,P=pos(),N=node(m,'PixelNormalWS',-850,415),V=node(m,'CameraVectorWS',-820,305))),'EMISSIVE_COLOR')
  elif k in fabrics:
   send(h(m,finish['sheen'],dict(C=tint,N=node(m,'PixelNormalWS',-840,415),V=node(m,'CameraVectorWS',-820,305),R=rough)),'EMISSIVE_COLOR')
  else:send(h(m,'return C*float3(.042,.067,.119)+float3(.001,.003,.007);',dict(C=tint)),'EMISSIVE_COLOR')
  if tex:
   value=dict(Timber=.405,Skin=.51,Steel=.42,Wet=.23,Linen=.79,Petrol=.675,Pillow=.86,Rug=.88,Twill=.76,Muslin=.82,
              Rust=.67,Brick=.81,Enamel=.32,Concrete=.78)[k]
   r=h(m,'return clamp(L+K*(A.r-.5),.11,.98);',dict(L=constant(value),A=rough,K=constant(.32 if k in fabrics or k=='Enamel' else .57)),1)
   if k in ('Enamel','Rust','Petrol','Skin'):r=h(m,'return clamp(R-.17*W.x+.12*W.y,.105,.98);',dict(R=r,W=rub),1)
   if k=='Petrol':r=h(m,'return saturate(R+.17*H.x-.31*H.z);',dict(R=r,H=heat),1)
   if k=='Timber':r=h(m,'return saturate(R+B.y*(.12-.078*B.x+.063*B.z));',dict(R=r,B=board),1)
   send(r,'ROUGHNESS')
  elif k in micro:
   send(h(m,'return clamp(L+K*(R.r-.5),.105,.98);',dict(L=constant(gloss),K=constant(contrast),R=detail),1),'ROUGHNESS')
  else:send(constant(.13 if k=='Tea' else .79),'ROUGHNESS')
  if k in ['Metal','Steel','Skin','Wet']:send(constant({'Metal':.86,'Steel':.62,'Skin':.39,'Wet':.48}[k]),'METALLIC')
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 mats[k]=m
if low:runpy.run_path(str(root/'Tools/patina.py'),init_globals={'generated':True,'targets':list(mats)})
print('NL_SURFACES',len(mats))
