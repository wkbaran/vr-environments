"""Execute in Xpedition's UE Python editor. Use centimetres in Unreal and metres in shaders."""
import unreal as u
import json
from pathlib import Path
root=Path(u.Paths.project_dir())
assert root.name=='Xpedition'
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
P=u.MaterialProperty
tools=u.AssetToolsHelpers.get_asset_tools()
base='/Game/Xpedition/'
def prop(x,**kw):
 for k,v in kw.items():x.set_editor_property(k,v)
 return x
def material(key):
 path=base+'Surfaces'
 name='M_'+key
 if E.does_asset_exist(path+'/'+name):
  m=u.load_asset(path+'/'+name);M.delete_all_material_expressions(m)
 else:m=tools.create_asset(name,path,u.Material,u.MaterialFactoryNew())
 return m
def add(m,typ,x=-350,y=0,**kw):
 return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+typ),x,y),**kw)
def output(m,expr,port):
 assert M.connect_material_property(expr,'',getattr(P,'MP_'+port)),port
def val(m,port,v,y=0):
 output(m,add(m,'Constant',-260,y,r=v),port)
def col(m,port,c,y=0):
 output(m,add(m,'Constant3Vector',-260,y,constant=u.LinearColor(*c,1)),port)
def custom(m,code,inputs,port,y=0,kind='3'):
 node=add(m,'Custom',-460,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+kind),inputs=[prop(u.CustomInput(),input_name=k) for k in inputs])
 for j,(key,ref) in enumerate(inputs.items()):
  if isinstance(ref,str):ref=add(m,ref,-910,y+163*j)
  assert M.connect_material_expressions(ref,'NormAltitudeInLayer' if key=='AltitudeN' else '',node,key),key
 output(m,node,port)
 return node
def finish(m):
 if m.get_name() in ('M_Glow','M_Amber'):
  src=M.get_material_property_input_node(m,P.MP_EMISSIVE_COLOR)
  scale=add(m,'ScalarParameter',-320,400,parameter_name='LampGain',default_value=1.)
  mult=add(m,'Multiply',-110,0)
  assert M.connect_material_expressions(src,'',mult,'A')
  assert M.connect_material_expressions(scale,'',mult,'B')
  output(m,mult,'EMISSIVE_COLOR')
 errors=list(M.recompile_material(m))
 assert not errors,errors
 assert E.save_loaded_asset(m,False)
 return m
noise="""
struct Grain {
 float hash(float2 p){float3 v=frac(p.xyx*float3(.1031,.103,.0973));v+=dot(v,v.yzx+33.33);return frac((v.x+v.y)*v.z);}
 float n(float2 p){float2 i=floor(p),u=frac(p);u=u*u*(3.-2.*u);return lerp(lerp(hash(i),hash(i+float2(1,0)),u.x),lerp(hash(i+float2(0,1)),hash(i+1),u.x),u.y);}
}; Grain g;
"""
# texel density = current mesh UV repeat in metres / swatch width in metres.
finishes={
 'Seat':('Flax',5.75,(.606,.631,.661),.41,.165,.69,.118,0),
 'Linen':('Flax',2.473,(.606,.631,.661),.41,.165,.69,.118,0),
 'Sage':('Twill',2.31,(.104,.156,.184),.18,.205,.762,.164,0),
 'Seam':('Flax',1.72,(.398,.439,.483),.41,.21,.755,.122,0),
 'Rug':('Pile',1.08,(.075,.082,.102),.035,.58,.86,.42,0),
 'Timber':('Walnut',.72,(.142,.115,.103),.23,.86,.39,1.02,0),
 'Metal':('Alloy',.64,(.39,.434,.489),.069,.34,.284,.29,.91),
 'Graphite':('Alloy',.82,(.058,.067,.085),.069,.24,.37,.26,.68),
 'Hull':('Alloy',.57,(.179,.226,.30),.069,.291,.385,.274,.5),
 'Bone':('Alloy',.53,(.376,.437,.531),.069,.16,.35,.225,.30),
 'Seal':('Alloy',1.79,(.012,.015,.019),.069,.24,.58,.21,.04),
 'Pot':('Alloy',2.8,(.183,.159,.142),.069,.63,.5,.63,0)
}
def scanned(m,key):
 name,scale,tint,mean,amp,rough,variation,metal=finishes[key]
 uv=add(m,'TextureCoordinate',-1400,0,u_tiling=scale,v_tiling=scale)
 def data(ch,y,typ):
  t=u.load_asset(base+'Scans/T_'+name+'_'+ch)
  assert t
  node=add(m,'TextureSample',-960,y,texture=t,automatic_view_mip_bias=key not in ('Rug','Metal','Graphite','Hull','Bone','Seal'),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+typ))
  assert M.connect_material_expressions(uv,'',node,'UVs')
  return node
 albedo=data('C',-410,'COLOR')
 mask=data('R',70,'MASKS')
 normal=data('N',520,'NORMAL')
 shade=','.join(map(str,tint))
 gain={'Walnut':1.62,'Pile':.49,'Twill':.245,'Flax':.185,'Alloy':.17 if key!='Bone' else .105}[name]
 color=noise+f"""
 float l=dot(C,float3(.25,.64,.11))/{mean};
 float3 dye=float3({shade});
 float3 baseColor=dye*clamp(1.+(l-1.)*{gain},.27,1.84);
 float patina=g.n(U*6.)*.08+g.n(U*29.)*.04-.06;
 """
 if name in ('Flax','Twill'):color+='patina*=.24; baseColor*=.96+.052*g.n(U*1.4)+.034*g.n(U*4.7);'
 if name=='Walnut':color+='baseColor*=lerp(float3(1,1,1),C/max(.015,dot(C,float3(.25,.64,.11))),.115);'
 if name=='Pile':color+='''
// Soften unresolved pile and integrate both carpet stripes over one pixel.
float2 edge=float2(130.35,194.35)-abs(P.xy-float2(-7.1,0.));
float v=min(edge.x,edge.y);
float fw=.12, span=.1;
#if PIXELSHADER || (COMPUTESHADER && !RAYTRACINGSHADER)
 fw=max(.055,fwidth(v));
 span=length(fwidth(P.xy));
#endif
float distant=smoothstep(.32,2.25,span);
baseColor=lerp(baseColor,dye,distant*.52);
float2 stripeCenter=float2(6.,3.6);
float2 halfWidth=float2(.46,.25);
float2 coverage=saturate(.5+(v-stripeCenter+halfWidth)/fw)-saturate(.5+(v-stripeCenter-halfWidth)/fw);
if(P.z<5.){
 baseColor*=.55+.45*smoothstep(7.-.5*fw,7.+.5*fw,v)+dot(coverage,float2(.81,.5));
 // Four 3 mm woven stripes integrated across the screen footprint, in cm.
 float4 centerX=float4(115.5,114.3,113.1,111.9);
 float4 stitches=saturate(.5+(P.x-centerX+.15)/fw)-saturate(.5+(P.x-centerX-.15)/fw);
 float fiber=dot(stitches,float4(1.,1.,1.,1.))*(1.-smoothstep(185.6,186.,abs(P.y)));
 baseColor=lerp(baseColor,float3(.23,.252,.29),saturate(fiber));
}
'''
 if name=='Alloy':color+='baseColor*=1.-.048*smoothstep(.69,.93,R.x);'
 if key=='Metal':color+="""
 if(abs(P.x-2.)<21. && abs(P.y-27.5)<21. && P.z>37. && P.z<55.){
  float2 q=P.xy-float2(2.,27.5);
  baseColor=float3(.41,.457,.49)*(.97+.03*cos(length(q)*14.));
  patina=0.;
 }
 """
 color+='return saturate(baseColor*(1.+patina));'
 custom(m,color,{'C':albedo,'U':uv,'P':'WorldPosition','R':mask},'BASE_COLOR',-330)
 center={'Walnut':.69,'Pile':.81,'Twill':.86,'Flax':.72,'Alloy':.66}[name]
 custom(m,f'return clamp({rough}+(R.x-{center})*{variation},.115,.98);',{'R':mask},'ROUGHNESS',80,'1')
 normal_code=f'float k=(abs(P.x-2.)<21. && abs(P.y-27.5)<21. && P.z>37. && P.z<55.)?.02:{amp};'
 if name in ('Pile','Alloy'):
  normal_code+='''
#if PIXELSHADER || (COMPUTESHADER && !RAYTRACINGSHADER)
 k*=1.-.59*smoothstep(.32,2.25,length(fwidth(P)));
#endif
'''
 custom(m,normal_code+'return normalize(float3(N.xy*k,max(.14,N.z)));',{'N':normal,'P':'WorldPosition'},'NORMAL',430)
 val(m,'METALLIC',metal,735)
 if name in ('Flax','Twill','Pile'):
  val(m,'SPECULAR',.31,920)
 return finish(m)

def surface(key,c):
 if key in ('Pot','Tea'):
  import runpy
  return runpy.run_path(str(root/'Tools/cabin_tea.py'))['material'](key=='Tea')
 if key in ('Ivory','Champagne','Glow'):return enamel(key)
 m=material(key)
 if key=='Leaf':
  prop(m,two_sided=True,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.38)
  for i,(kind,ext,tc,st,port,channel) in enumerate([('Color','jpg','DEFAULT','COLOR','BASE_COLOR','RGB'),('Mask','png','MASKS','MASKS','OPACITY_MASK','R'),('Normal','png','NORMALMAP','NORMAL','NORMAL','RGB')]):
   name='T_Bracken'+kind;folder=base+'Scans'
   if not E.does_asset_exist(folder+'/'+name):
    task=prop(u.AssetImportTask(),filename=str(root/'Art'/(name+'.'+ext)),destination_path=folder,automated=True,save=True)
    tools.import_asset_tasks([task])
   tex=u.load_asset(folder+'/'+name);assert tex,name
   prop(tex,compression_settings=getattr(u.TextureCompressionSettings,'TC_'+tc),srgb=kind=='Color')
   if kind=='Normal':prop(tex,flip_green_channel=True)
   E.save_loaded_asset(tex,False)
   t=add(m,'TextureSample',-730,i*330,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+st))
   assert M.connect_material_property(t,channel,getattr(P,'MP_'+port)),kind
   if kind=='Color':custom(m,'return C*.17;',{'C':t},'EMISSIVE_COLOR',-245)
  val(m,'ROUGHNESS',.53,960)
  return finish(m)
 if key=='Chart':
  prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
  custom(m,noise+"""
float2 p=(P.xy+float2(76.,529.))/60.;
float2 q=p-float2(-.18,.08);
float r=length(q),a=atan2(q.y,q.x);
float2 cell=frac(p*9.); float chartGrid=step(.981,max(cell.x,cell.y));
float orbit=1.-smoothstep(.001,.005,abs(frac(r*8.)-.5)*.125);
float stars=step(.96,g.hash(floor(p*16.)))*(1.-smoothstep(.01,.08,length(frac(p*16.)-.5)));
float route=1.-smoothstep(.002,.008,abs(p.y-.19*sin(3.*p.x)-.102*p.x));
float fade=exp(-8.*r*r);
float planet=1.-smoothstep(.082,.086,r);
float ticks=step(.91,frac(52.*a))*(1.-smoothstep(.008,.012,abs(r-.402)));
float3 sea=float3(.007,.022,.042)+float3(.05,.49,.69)*(.11*chartGrid+.22*orbit+stars+.6*ticks+.4*fade);
sea+=planet*float3(.16,.64,.8)*(.14+.85*smoothstep(.32,.71,g.n(q*47.+T*.036)));
float side=step(.84,abs(p.x));
float2 bin=float2(9*p.x,25*p.y);
sea=lerp(sea,float3(.1,.47,.67)*(.13+.9*step(frac(bin.y),.21)*step(frac(bin.x),g.hash(floor(bin)))),side);
return sea+float3(.91,.53,.155)*route*(1.-side);
""",{'P':'WorldPosition','T':'Time'},'EMISSIVE_COLOR')
  return finish(m)
 if key in ('Celadon','Bronze'):
  shader={
   'Celadon':'float glaze=smoothstep(37.5,61.,P.z)+.1*g.n(P.xy*2.+P.z);return lerp(float3(.028,.094,.078),float3(.16,.39,.33),glaze);',
   'Bronze':'return lerp(float3(.18,.072,.026),float3(.5,.26,.084),g.n(P.xy*.6+P.z));',
  }[key]
  custom(m,noise+shader,{'P':'WorldPosition','UV':'TextureCoordinate'},'BASE_COLOR')
  val(m,'ROUGHNESS',{'Celadon':.23,'Bronze':.29}[key],290)
  val(m,'METALLIC',.87 if key=='Bronze' else 0.,460)
  return finish(m)
 if key in finishes:return scanned(m,key)
 cloth=key in ['Linen','Seat','Sage','Bolster','Seam','Rug']
 if key in ['Ice','Amber','Display']:
  prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
  if key=='Display':
   custom(m,noise+"""
float2 uv=frac((P.xz+P.y*.14)*.036);float id=1;
if (P.y < -1170 && P.x > -310){
float station=(P.x+62.+P.y+1252.)*.70710678-11.;
float bank=step(-11.,station); float center=lerp(-82.,60.,bank);
id=round((station-center)/43.6)+1+bank*3;
uv=UV;
}
float2 a=uv-.5;float2 q=a*float2(1.54,1);
float r=length(q);float theta=atan2(q.x,q.y);
float grid=step(.96,frac(uv.x*16))+step(.974,frac(uv.y*10));
float d=.066*grid;
float amber=0.;
float sideline=step(abs(abs(a.x)-.39),.003)*step(abs(a.y),.38);
float band=step(.34,abs(a.x))*step(abs(a.x),.39)*step(abs(a.y),.37);
d+=sideline*.44+band*step(.915,frac(uv.y*44))*(.5+.5*step(.72,frac(uv.y*11)));
amber+=band*step(abs(a.y+.17*cos(T*.14+id+sign(a.x))),.009);
d+=step(abs(abs(a.y)-.4),.002)*.85;

float ticks=step(.72,frac(theta*10.186));
if (id==1 || id==4){
 float horizon=abs(a.y-.027*sin(T*.45)-a.x*.085);
 d+=1.-smoothstep(.001,.009,abs(r-.346));
 d+=ticks*step(.313,r)*step(r,.346);
 d+=step(horizon,.005)*step(r,.326)+.46*step(frac(horizon*12.),.073)*step(abs(q.x),.10)*step(r,.32);
 amber=step(abs(a.y),.007)*step(abs(a.x),.135)+step(r,.014);
}else if(id==0 || id==5){
 for(int i=0;i<5;i++){
 float u=frac(a.y*5.);
 d+=step(abs(u-.5),.18)*step(.1,uv.x)*step(uv.x,.5+.26*sin(i*2.45+T*.26))*step(i,floor(uv.y*5.))*step(floor(uv.y*5.),i)*step(.16,frac(uv.x*40))*.7;
 }
 amber=step(.82,uv.x)*step(uv.x,.865)*step(.15,uv.y)*step(uv.y,.84)*step(.12,frac(uv.y*24.));
}else{
 d+=.53*step(frac(r*10.),.052)*step(r,.414);
 d+=step(.997,cos(theta-T*.38))*step(r,.42);
 d+=step(.986,g.hash(floor(uv*36)))*step(.5,frac(uv.x*36))*step(.3,frac(uv.y*36));
 amber=step(length(q+.17*float2(sin(T*.18),cos(T*.18))),.022);
}
float2 dataUV=uv*float2(112,47);
d+=step(.54,g.hash(floor(dataUV)+floor(T*.48)))*step(.32,frac(dataUV.y))*step(.17,frac(dataUV.x))*saturate(step(.42,abs(a.y))+step(.408,abs(a.x)))*.65;
return float3(.005,.018,.024)+lerp(float3(.18,.74,.82),float3(.45,.82,.52),step(3.,id))*d+float3(1,.55,.14)*amber;
""",{'P':'WorldPosition','T':'Time','UV':'TextureCoordinate'},'EMISSIVE_COLOR')
  elif key=='Ice':
   # Stable blue backing with a single set of fibre sockets. The knob
   # powers the fibres and other Ice fittings, never the backing itself.
   gain=add(m,'ScalarParameter',-910,350,parameter_name='LampGain',default_value=1.)
   custom(m,noise+"""
float2 p=P.xy*.139;
float2 cell=floor(p);
float2 off=float2(g.hash(cell),g.hash(cell+26.))*.64+.18;
float d=length(frac(p)-off);
float t=g.hash(cell+4.);
// The back of the long light wells is at z=421.5 cm. Keep all other Ice fixtures steady.
if(P.z>419. && P.x>74. && P.x<206.){
 float phase=6.283185*g.hash(cell+57.);
 float rate=.67+1.41*g.hash(cell+90.);
 float peak=smoothstep(.84,.995,t);
 float pulse=.5+.5*sin(T*rate+phase+.39*sin(.53*T+phase));
 float energy=(.65+3.7*t*t+peak*38.)*(.62+.69*pulse*pulse);
 float variance=.00125+.0013*t;
 float footprint=.0;
#if PIXELSHADER || (COMPUTESHADER && !RAYTRACINGSHADER)
 footprint=min(.09,dot(fwidth(p),fwidth(p))*.042);
#endif
 float v=variance+footprint;
 float core=exp(-.5*d*d/v)*variance/v;
 float halo=.051*exp(-32.*d*d)*peak;
 float socket=exp(-.5*d*d/(.004+footprint))*.004/(.004+footprint);
 float3 blue=float3(.059,.196,.455)*(.94+.12*g.n(p*.36));
 float3 white=float3(.97,.985,1.);
 return blue*(1.-saturate(socket*1.62))+white*Gain*energy*(core+halo);
}
float flux=exp(-32.*d*d)*.58+exp(-145.*d*d)*4.3;
return Gain*float3(.33,.60,.90)*(.26+.41*g.n(p*.4)+flux*t*t)*(1.+step(315.,P.z)*2.85);
""",{'P':'WorldPosition','T':'Time','Gain':gain},'EMISSIVE_COLOR')
  else:custom(m,'return float3(1.,.57,.24)*(7.6+step(310.,P.z)*41.+step(410.,P.z)*105.);',{'P':'WorldPosition'},'EMISSIVE_COLOR')
  return finish(m)
 if key=='Basin':
  custom(m,noise+"""
float2 p=P.xy*.01;
float2 q=abs(p-float2(2.273,0.));
float e=min(.503-q.x,2.1255-q.y);
float course=smoothstep(.002,.006,min(abs(frac((p.x-2.273)*4.+.5)-.5),abs(frac(p.y*4.+.5)-.5)));
float wash=.89+.1*g.n(p*9.)+.05*g.n(p*121.);
float3 tile=lerp(float3(.006,.019,.029),float3(.015,.057,.078),wash*.72);
return tile*(.74+.26*course)*(.64+.36*smoothstep(.005,.098,e));
""",{'P':'WorldPosition'},'BASE_COLOR')
  val(m,'ROUGHNESS',.33,235)
  return finish(m)
 if key=='Water':
  prop(m,shading_model=u.MaterialShadingModel.MSM_SINGLE_LAYER_WATER,blend_mode=u.BlendMode.BLEND_OPAQUE,tangent_space_normal=False)
  wo=add(m,'SingleLayerWaterMaterialOutput',320,1010)
  scatter,absorb,behind=((.00088,.00255,.0041),(.054,.024,.012),(.81,.905,.98))
  for i,(name,c) in enumerate([('ScatteringCoefficients',scatter),('AbsorptionCoefficients',absorb),('PhaseG',.31),('ColorScaleBehindWater',behind)]):
   t=add(m,'Constant3Vector',-280,990+182*i,constant=u.LinearColor(*c,1)) if isinstance(c,tuple) else add(m,'Constant',-280,990+182*i,r=c)
   assert M.connect_material_expressions(t,'',wo,name),name
  rip=add(m,'ScalarParameter',-1180,475,parameter_name='Ripples',default_value=1.)
  # Gravity-wave phase rates and analytic slopes share one height field. Far ends are return jets.
  waves="""
 float T=Seconds*1.18;
 float2 p=P.xy*.01-float2(2.273,0);
 float2 edge=abs(p)-float2(.333,1.9555);
 float clearance=.17-length(max(edge,0.))-min(max(edge.x,edge.y),0.);
 float t=saturate(clearance/.084);
 float fade=t*t*(3.-2.*t);
 float2 edgeDir=any(edge>0.)?max(edge,0.)/max(length(max(edge,0.)),.00001):
    (edge.x>edge.y?float2(1.,0.):float2(0.,1.));
 float2 df=-sign(p)*edgeDir*(6.*t*(1.-t)/.084);
 float3 w=0.;
 struct Surface {
 float3 wave(float2 p,float2 k,float phase,float a){
  float th=dot(k,p)+phase;
  return a*float3(k*cos(th),sin(th));
 }
 float3 ring(float2 v,float time,float k,float a){
  float d=max(length(v),.007);float ph=d*k-time;
  float att=a*exp(-1.36*d);
  return att*float3(v/d*(k*cos(ph)-1.36*sin(ph)),sin(ph));
 }
 }; Surface surf;
 w+=surf.wave(p,float2(3.13,8.86),-2.68*T,.00073);
 w+=surf.wave(p,float2(-12.48,5.91),3.45*T+.53,.00046);
 w+=surf.wave(p,float2(6.245,17.74),-4.26*T+2.2,.00031);
 w+=surf.wave(p,float2(18.73,-16.25),4.88*T,.00021);
 w+=surf.wave(p,float2(-28.1,10.35),-5.39*T,.00014);
 w+=surf.wave(p,float2(37.46,44.34),7.54*T,.000067);
 // Increase the travelling swells more than the short jet ripples.
 w*=1.42;
 w+=surf.ring(p-float2(.047,2.02),6.79*T,47.,.00059*(.68+.32*cos(1.9*T)));
 w+=surf.ring(p+float2(.079,2.02),5.96*T,36.3,.00053*(.72+.28*sin(1.47*T)));
 // Limit crests below the 11 mm lip, differentiating the limiter and edge fade.
 w*=4.65*saturate(Amount);
 float scale=rsqrt(1.+w.z*w.z/(.010*.010));
 w.xy=fade*w.xy*scale*scale*scale+df*w.z*scale;
 w.z*=fade*scale;
"""
  inputs={'P':'WorldPosition','Seconds':'Time','Amount':rip}
  normal=custom(m,waves+'return normalize(float3(-w.xy,1.));',inputs,'NORMAL',205)
  custom(m,waves+'return float3(0.,0.,w.z*100.);',inputs,'WORLD_POSITION_OFFSET',550)
  col(m,'BASE_COLOR',(.007,.027,.039),-370)
  val(m,'SPECULAR',.48,-244)
  # The moving sky dome is excluded from hardware rays. Sample the static
  # upper sky at reflected elevation, only for rays leaving the long window.
  sky=add(m,'TextureObject',-1060,2250,texture=u.load_asset(base+'Sky/T_DriftEast'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
  custom(m,"""
 float3 view=normalize(Eye);
 float3 D=reflect(-view,normalize(N));
 float3 pos=P*.01;
 float rx=max(.001,D.x);
 float sill=pos.z+(3.16-pos.x)*D.z/rx;
 float2 opening=pos.yz+(3.48-pos.x)*D.yz/rx;
 float visible=smoothstep(.03,.11,D.x)*smoothstep(.245,.31,sill)
   *(1.-smoothstep(3.63,3.93,opening.y))*(1.-smoothstep(7.05,7.33,opening.x))
   *smoothstep(-11.62,-11.34,opening.x);
 float rib=min(abs(opening.x-4.9),min(abs(opening.x+5.25),abs(opening.x+8.78)));
 visible*=smoothstep(.146,.259,rib);
 float slope=D.z/max(length(D.xy),.001);
 float2 uv=float2(.5,.5-clamp(slope,0.,1.)*(.5/1.035));
 float3 skyColor=Texture2DSampleLevel(Sky,SkySampler,uv,3.6).rgb;
 float f=pow(1.-saturate(dot(view,N)),5.);
 float rim=1.-smoothstep(.035,.13,abs(slope));
 return visible*(min(skyColor,float3(2.4,2.9,3.6))*(.05+.74*f)+rim*f*float3(.34,.31,.275));
 """,{'Eye':'CameraVectorWS','P':'WorldPosition','N':normal,'Sky':sky},'EMISSIVE_COLOR',2210)
  val(m,'ROUGHNESS',.045,-132)
  val(m,'OPACITY',.018,0)
  return finish(m)
 if key=='Legend':
  prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True)
  col(m,'EMISSIVE_COLOR',(.62,.87,.88))
  return finish(m)
 pre=noise+'float3 base=float3('+','.join(str(v) for v in c)+');float2 uv=UV;'
 code='return base*(.945+.055*g.n(uv*4.)+.028*g.n(uv*164.));'
 if cloth:
  code="""
 float2 p=uv*float2(196,232);float2 mask=1.-smoothstep(.12,.65,fwidth(p));
 float2 w=sin(p*6.283185);float n=g.n(uv*53.);
 return base*(.91+.09*n+.062*g.n(uv*6)+.067*dot(mask,w)+.04*mask.x*mask.y*w.x*w.y);
"""
  custom(m,'float2 p=UV*float2(196,232);return normalize(float3(.12*sin(6.283185*p)*(1.-smoothstep(.08,.6,fwidth(p))),1.));',{'UV':'TextureCoordinate'},'NORMAL',520)
 elif key=='Timber':
  code="""
 float2 p=uv*float2(45,2.8);float a=g.n(uv*float2(9,1.7));p.x+=a*3.4+1.6*sin(uv.y*4);
 float r=sin(p.x*4.+g.n(p)*4.);return base*(.75+.21*g.n(p)+.081*r+.095*g.n(uv*float2(280,6)));
"""
 custom(m,pre+code,{'UV':'TextureCoordinate'},'BASE_COLOR')
 val(m,'ROUGHNESS',.84 if cloth else {'Metal':.26,'Graphite':.33,'Timber':.36,'Tea':.19,'Leaf':.46,'Bone':.31}.get(key,.46),215)
 val(m,'METALLIC',{'Metal':.86,'Graphite':.58,'Hull':.35,'Bone':.14}.get(key,0),361)
 return finish(m)


# Satin enamel, anodized trim and low-intensity inset lights.
def enamel(key):
 assert key in ('Ivory','Champagne','Glow')
 m=material(key)
 if key=='Ivory':
  col(m,'BASE_COLOR',(.86,.696,.49),-350)
  col(m,'EMISSIVE_COLOR',(.068,.04,.015),850)
  val(m,'METALLIC',.042,610)
  tex=add(m,'TextureSample',-950,0,texture=u.load_asset(base+'Scans/T_Alloy_R'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
  custom(m,'return .416 + (R.x-.66)*.072;',{'R':tex},'ROUGHNESS',50,'1')
 elif key=='Glow':
  prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
  col(m,'EMISSIVE_COLOR',(4.3,2.8,1.55))
 else:
  finishes[key]=('Alloy',.85,(.75,.441,.203),.069,.089,.315,.18,.69)
  return scanned(m,key)
 return finish(m)

def bind_enamel():
 mesh=u.load_asset(base+'Ship/SM_Bone')
 slots=[str(s.get_editor_property('material_slot_name')).removeprefix('Preview_') for s in mesh.get_editor_property('static_materials')]
 assert len(slots)==4 and slots[0]=='Bone' and set(slots)=={'Bone','Champagne','Glow','Ivory'},slots
 for i,key in enumerate(slots):
  m=u.load_asset(base+'Surfaces/M_'+key)
  assert m,key
  mesh.set_material(i,m)
 assert E.save_loaded_asset(mesh,False)
 return slots
