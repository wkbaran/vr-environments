"""Fitted to the Xpedition cup profile. Bake cabin_probe.py first."""
from pathlib import Path
import unreal as u
import runpy
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
ROOT='/Game/Xpedition'
LEVEL=ROOT+'/L_Xpedition'
PROBE=ROOT+'/Surfaces/T_CabinTray'
GLAZE="""
// Xpedition speckled celadon
float3 q=P-float3(2.,27.5,37.2);
float2 uv=float2(dot(q.xy,float2(.8,.57)),q.z);
float cloud=sin(dot(q,float3(.81,.55,.57)))+.61*sin(q.z*2.83+cos(q.y*1.67));
// Two scales of iron in the glaze. Use a surface footprint to fade
// the smaller grains before they crawl at the home seat.
float3 tile=q*3.1;
float3 h=frac(floor(tile)*float3(.1031,.11369,.13787));
h+=dot(h,h.yzx+19.19);
h=frac((h.xxy+h.yzz)*h.zyx);
float grain=length(frac(tile)-(.25+.5*h));
float pixel=.2, dz=.2;
#if PIXELSHADER || (COMPUTESHADER && !RAYTRACINGSHADER)
pixel=max(length(ddx(q)),length(ddy(q)));
dz=fwidth(q.z);
#endif
float fleck=(1.-smoothstep(.115,.29,grain))*step(.53,h.z)*(1.-smoothstep(.103,.32,pixel));
float3 coarse=q*1.83;
float3 seed=frac(floor(coarse)*float3(.1291,.1031,.1273));
seed+=dot(seed,seed.yzx+23.7);
seed=frac((seed.xxy+seed.yzz)*seed.zyx);
float spot=length(frac(coarse)-(.26+.48*seed));
fleck=max(fleck,(1.-smoothstep(.085,.242,spot))*step(.72,seed.x)*(1.-smoothstep(.15,.42,pixel)));
float band=sin(uv.y*13.6+.27*sin(uv.x*.91))*(1.-smoothstep(.064,.28,dz));
"""
BASE=GLAZE+"""
float2 a=q.xy-float2(-9.5,6.3),b=q.xy-float2(-6.3,-7.6);
float r=sqrt(min(dot(a,a),dot(b,b)));
float lip=(1.-smoothstep(.055,.34,abs(q.z-8.4)))*(1.-smoothstep(4.3,4.6,r));
float3 dye=lerp(float3(.148,.283,.207),float3(.305,.554,.407),smoothstep(1.1,5.9,q.z));
return (dye+lip*float3(.16,.12,.085))*(1.+.071*cloud+.028*band)*lerp(float3(1.,1.,1.),float3(.26,.105,.066),.77*fleck);
"""
ROUGH=GLAZE+"""
float under=.288+.021*sin(q.z*5.37+sin(q.y*1.1))+.019*cos(q.x*3.+q.y*1.4);
return clamp(.37+.038*cloud+.025*band+.16*fleck+.33*(under-.28),.28,.56);
"""
RELIEF=GLAZE+"""
float detail=1.-smoothstep(.066,.21,pixel);
float2 orangePeel=sin(q.xy*19.+q.zz*float2(13.,-17.)+sin(q.yx*7.));
float2 tilt=.013*detail*orangePeel+.027*fleck*(h.xy-.5);
tilt.y+=.011*band;
return normalize(float3(tilt,1.));
"""
RAY="float3 R=reflect(-normalize(V),normalize(N));"

PROJECT="""
float3 toward=step(0.,R);
float3 t=(lerp(float3(-389.,-1534.,0.),float3(320.,735.,405.),toward)-P)/((toward*2.-1.)*max(abs(R),.0001));
float d=min(t.x,min(t.y,t.z));
if(R.x>R.y) d=min(d,(1501.8-P.x+P.y)/max(.0001,R.x-R.y));
float3 hit=P+d*R;
float glass=smoothstep(302.,320.,hit.x)*smoothstep(34.,68.,hit.z)*(1.-smoothstep(305.,350.,hit.z));
return normalize(lerp(normalize(hit-float3(-5.9,26.85,44.3)),R,glass));
"""
LIGHT="""
// Recesses repeat every 290 cm, centred at y=27.5. The ceiling
// fixtures are excluded from the shared unlit tray capture.
float2 ceiling=P.xy+R.xy*(398.-P.z)/max(.01,R.z);
float along=abs(frac((ceiling.y-27.5)/290.+.5)*290.-145.);
float bulb=length(float2(ceiling.x+115.4,min(abs(along-47.),abs(along-98.))));
float up=smoothstep(.16,.45,R.z);
float3 warm=LampGain*float3(1.,.65,.34)*up;
float3 fixture=warm*(16.*exp(-bulb*bulb*.028)+.52*exp(-bulb*bulb*.001));
float well=(1.-smoothstep(44.,51.,abs(ceiling.x-140.)))*(1.-smoothstep(113.,122.,along));
// Integrate the small white fibres over the reflected blue panel.
fixture+=(float3(.059,.196,.455)+LampGain*float3(.23,.24,.25))*well*up;
"""
GLOW=GLAZE+RAY+LIGHT+"""
float edge=pow(1.-saturate(dot(normalize(V),normalize(N))),3.);
float3 soft=min(max(Env,0.),3.2)*(.09+.285*edge);
float3 ambient=float3(.088,.165,.115)*(.63+.37*saturate(N.z))*(.85+.15*LampGain);
return (ambient+soft+.042*fixture)*(.97+.041*cloud+.014*band-.46*fleck);
"""
SURFACE="""
float2 p=P.xy-(P.y>26.85?float2(-7.5,33.8):float2(-4.3,19.9));
float r=length(p);
float2 axis=p/max(.001,r);
float edge=saturate((r-3.49)/.39);
float3 n=normalize(float3(-axis*(.034*smoothstep(2.58,3.78,r)+1.23*edge*edge),1.));
float3 eye=normalize(V);
float3 R=reflect(-eye,n);
"""
PATH=SURFACE+"""
float3 t=refract(-eye,n,.7502);
float slope=.06383*t.z;
float a=dot(t.xy,t.xy)-slope*slope;
float b=dot(p,t.xy)-3.81*slope;
float c=min(-.001,dot(p,p)-3.81*3.81);
float wall=-c/max(.0001,b+sqrt(max(0.,b*b-a*c)));
float depth=min(wall,(P.z-39.7)/max(.1,-t.z));
float absorb=1.-exp(-.315*depth);
float fres=.021+.979*pow(1.-saturate(dot(eye,n)),5.);
float spec=saturate(.046+fres*1.15);
float film=.765+.222*absorb;
float alpha=film+(1.-film)*spec;
"""
COLOR=PATH+LIGHT+"""
float3 brew=lerp(float3(.65,.76,.17),float3(.141,.236,.019),smoothstep(.0,.81,absorb));
float2 lip=p+R.xy*max(0.,45.6-P.z)/max(.03,R.z);
float l=length(lip);
float2 lipDir=lip/max(.01,l);
float litSide=saturate(dot(lipDir,float2(.96,-.28)));
float aperture=(1.-smoothstep(3.45,4.74,l))*smoothstep(.01,.16,R.z);
// Compress the sunlit ceiling without clipping the narrow highlights.
float3 reflected=max(Env,0.)*3.6;
float3 room=reflected/(1.+.23*reflected)+fixture;
// Daylight rolls across the edge of the high forward glazing.
float header=P.z+R.z*(320.-P.x)/max(.01,R.x);
float sky=smoothstep(.1,.48,R.x)*smoothstep(39.,71.,header);
room+=sky*float3(.69,.93,1.21)*(1.-smoothstep(347.,361.,header)+1.4*exp(-.005*(header-343.)*(header-343.))+3.1*exp(-.095*(header-343.)*(header-343.)));
float3 china=float3(.46,.65,.47)*(.5+.81*litSide);
float3 image=lerp(china,room,aperture);
// Bright edge of the reflected celadon opposite the key. Vary around
// the wet line, avoiding an inner solid-looking ring.
float west=pow(saturate(dot(axis,normalize(float2(.64,-.77)+eye.xy*.37))),38.);
float east=pow(saturate(dot(axis,normalize(float2(-.37,.93)+eye.xy*.31))),23.);
float roll=1.-smoothstep(.012,.084+clamp(fwidth(r),.004,.2),abs(r-3.71));
image+=float3(1.,.86,.59)*roll*west*(6.+11.*LampGain)+float3(.64,1.12,1.75)*roll*east*13.;
// The far lip is reflected on the plane of the drink, inside the wet edge.
float aa=clamp(fwidth(l),.001,.5);
float arc=(1.-smoothstep(.035,.109+aa,abs(l-3.954)))*.098/(.098+aa);
float facing=pow(litSide,38.);
float3 rimLight=float3(1.,.89,.56)*arc*(.003+facing*(.15+.37*LampGain))*(1.-edge);
float fw=clamp(fwidth(r),.001,.37);
float crest=(1.-smoothstep(.014,.051+fw,abs(r-3.733)))*.05/(.05+fw);
float shine=pow(saturate(dot(axis,normalize(eye.xy+float2(.17,-.32)))),10.);
rimLight+=crest*float3(1.,.96,.75)*(.13+shine*(.95+1.3*LampGain));
return (brew*film*(1.-spec)+image*spec+rimLight)/max(.01,alpha);
"""
def material(liquid):
 assert not levels.is_in_play_in_editor() and levels.get_current_level().get_path_name().split('.')[0]==LEVEL
 cube=u.load_asset(PROBE)
 assert isinstance(cube,u.TextureCube)
 name='Tea' if liquid else 'Pot'
 folder=ROOT+'/Surfaces'
 m=u.load_asset(folder+'/M_'+name)
 assert m
 M.delete_all_material_expressions(m)
 m.set_editor_property('two_sided',True)
 m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT if liquid else u.BlendMode.BLEND_OPAQUE)
 m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT if liquid else u.MaterialShadingModel.MSM_DEFAULT_LIT)
 if liquid:m.set_editor_property('translucency_pass',u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
 def node(cls,x,y):return M.create_material_expression(m,cls,x,y)
 def expr(code,inputs,n,x,y):
  e=node(u.MaterialExpressionCustom,x,y)
  e.set_editor_property('code',code)
  e.set_editor_property('output_type',getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)))
  pins=[]
  for name in inputs:
   pin=u.CustomInput();pin.set_editor_property('input_name',name);pins.append(pin)
  e.set_editor_property('inputs',pins)
  for name,src in inputs.items():assert M.connect_material_expressions(src,'RGB' if name=='Env' else '',e,name)
  return e
 fields=dict(P=node(u.MaterialExpressionWorldPosition,-1400,120),V=node(u.MaterialExpressionCameraVectorWS,-1400,300))
 if not liquid:fields['N']=node(u.MaterialExpressionPixelNormalWS,-1400,470)
 ray=expr((SURFACE if liquid else RAY)+PROJECT,fields,3,-1070,-380)
 env=node(u.MaterialExpressionTextureSample,-730,-380)
 env.set_editor_property('texture',cube)
 env.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 env.set_editor_property('mip_value_mode',u.TextureMipValueMode.TMVM_MIP_LEVEL)
 lod=node(u.MaterialExpressionConstant,-1050,-140)
 lod.r=.95 if liquid else 3.07
 assert M.connect_material_expressions(ray,'',env,'Coordinates')
 assert M.connect_material_expressions(lod,'',env,'MipLevel')
 color=dict(**fields,Env=env)
 for j,key in enumerate(('LampGain',)):
  v=node(u.MaterialExpressionScalarParameter,-810,240+170*j)
  v.set_editor_property('parameter_name',key);v.set_editor_property('default_value',1.)
  color[key]=v
 assert M.connect_material_property(expr(COLOR if liquid else GLOW,color,3,-330,-310),'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 if not liquid:
  world={'P':fields['P']}
  m.set_editor_property('tangent_space_normal',True)
  assert M.connect_material_property(expr(RELIEF,world,3,-330,940),'',u.MaterialProperty.MP_NORMAL)
  assert M.connect_material_property(expr(BASE,world,3,-330,230),'',u.MaterialProperty.MP_BASE_COLOR)
  assert M.connect_material_property(expr(ROUGH,world,1,-330,580),'',u.MaterialProperty.MP_ROUGHNESS)
 else:assert M.connect_material_property(expr(PATH+'return alpha;',fields,1,-330,310),'',u.MaterialProperty.MP_OPACITY)
 errors=list(M.recompile_material(m));assert not errors,errors
 assert E.save_loaded_asset(m,False)
 return m


if __name__=='__main__':
 assert not levels.is_in_play_in_editor() and levels.get_current_level().get_path_name().split('.')[0]==LEVEL
 mesh=u.load_asset(ROOT+'/Ship/SM_Tea')
 ns=mesh.get_editor_property('nanite_settings')
 if ns.get_editor_property('enabled'):
  ns.set_editor_property('enabled',False)
  mesh.set_editor_property('nanite_settings',ns)
  assert E.save_loaded_asset(mesh,False)
 print('CABIN liquid Nanite',mesh.get_editor_property('nanite_settings').get_editor_property('enabled'))
 surf=runpy.run_path(str(root/'Tools/surfaces.py'))
 for key in ('Amber','Ice','Glow','Pot','Tea'):
  asset=surf['surface'](key,(0,0,0))
  print('CABIN material',asset.get_path_name())
