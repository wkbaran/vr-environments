"""Sencha on the terrace. One static HDR room lookup, analytic local sources and the actual cup profile."""
from pathlib import Path
import sys,unreal as u
root=Path(__file__).resolve().parents[1]
assert root.name=='Tideglass2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
sys.path.insert(0,str(root/'Tools'))
from storm_probe import E,LEVEL,levels,PROBE
M=u.MaterialEditingLibrary
import coast_glaze as celadon
SURFACE="""
float3 w=P-float3(20000.,0.,-14955.);
float2 p=w.xy-(w.y>4.85?float2(-25.7,11.8):float2(-22.5,-2.1));
float r=length(p);
float2 axis=p/max(.001,r);
float edge=saturate((r-3.49)/.39);
// Ease into the measured contact curve; near the wall even a flat
// reflection turns a little before it disappears into the porcelain.
float bow=.034*smoothstep(2.58,3.78,r)+1.23*edge*edge;
float3 n=normalize(float3(-axis*bow,1.));
float3 eye=normalize(V);
float3 R=reflect(-eye,n);
"""
PATH=SURFACE+"""
// Intersection of refracted view with the tapered inner glaze or the foot.
float3 t=refract(-eye,n,.7502);
float slope=.064*t.z;
float a=dot(t.xy,t.xy)-slope*slope;
float b=dot(p,t.xy)-3.86*slope;
float c=min(-.001,dot(p,p)-3.86*3.86);
float wall=-c/max(.0001,b+sqrt(max(0.,b*b-a*c)));
float depth=min(wall,(w.z-1.5)/max(.1,-t.z));
float absorb=1.-exp(-.315*depth);
float fres=.021+.979*pow(1.-saturate(dot(eye,n)),5.);
float spec=saturate(.046+fres*1.15);
float film=.765+.222*absorb;
float alpha=film+(1.-film)*spec;
"""
COLOR=PATH+"""
// Tideglass2 sencha. Attenuate the view into the bowl independently of the reflected image.
float3 brew=lerp(float3(.84,.86,.093),float3(.44,.54,.026),smoothstep(.0,.81,absorb));
brew*=.41+.59*LampGain;
float2 lip=p+R.xy*max(0.,7.4-w.z)/max(.03,R.z);
float l=length(lip);
float2 lipDir=lip/max(.01,l);
float litSide=saturate(dot(lipDir,float2(.96,-.28)));
float aperture=(1.-smoothstep(3.45,4.74,l))*smoothstep(.01,.16,R.z);
float3 room=min(max(Env,0.)*3.6,14.);
// Lamp beside the service, real downlights above and log bowl by the rail.
float3 lamp=normalize(float3(-28.,30.,21.)-w);
float3 flame=normalize(float3(79.,189.,23.)-w);
room+=LampGain*float3(1.,.62,.24)*(9.*smoothstep(.982,.997,dot(lamp,R))+2.6*pow(saturate(dot(lamp,R)),65.));
room+=Burner*float3(7.,2.85,.46)*smoothstep(.96,.992,dot(flame,R));
float2 ceiling=w.xy+R.xy*(281.-w.z)/max(.025,R.z);
float x=min(abs(ceiling.x+200.),min(abs(ceiling.x+32.),abs(ceiling.x-138.)));
float bulb=length(float2(x,abs(ceiling.y)-121.));
room+=LampGain*float3(7.,4.,1.8)*(1.-smoothstep(4.,10.+min(fwidth(bulb),12.),bulb));
float3 china=float3(.46,.65,.47)*(.58+litSide*LampGain);
float3 image=lerp(china,room,aperture);
// Bright edge of the reflected celadon opposite the key. Vary around
// the wet line, avoiding an inner solid-looking ring.
float west=pow(saturate(dot(axis,normalize(float2(.64,-.77)+eye.xy*.37))),38.);
float east=pow(saturate(dot(axis,normalize(float2(-.37,.93)+eye.xy*.31))),23.);
float roll=1.-smoothstep(.012,.084+clamp(fwidth(r),.004,.2),abs(r-3.71));
image+=float3(1.,.86,.59)*roll*west*LampGain*48.+float3(.64,1.12,1.75)*roll*east*16.;
// The far lip is reflected on the plane of the drink, inside the wet edge.
float aa=clamp(fwidth(l),.001,.5);
float arc=(1.-smoothstep(.035,.109+aa,abs(l-3.954)))*.098/(.098+aa);
float facing=pow(litSide,38.);
float3 rimLight=float3(1.,.89,.56)*arc*(.003+facing*(.15+.37*LampGain))*(1.-edge);
float fw=clamp(fwidth(r),.001,.37);
float crest=(1.-smoothstep(.014,.051+fw,abs(r-3.733)))*.05/(.05+fw);
float shine=pow(saturate(dot(axis,normalize(eye.xy+float2(.17,-.32)))),10.);
rimLight+=crest*float3(1.,.96,.75)*(.13+shine*(1.1+2.35*LampGain));
return (brew*film*(1.-spec)+image*spec+rimLight)/max(.01,alpha);
"""
def material(liquid):
 assert not levels.is_in_play_in_editor() and levels.get_current_level().get_path_name().split('.')[0]==LEVEL
 cube=u.load_asset(PROBE)
 assert isinstance(cube,u.TextureCube)
 name='Sencha' if liquid else 'Celadon'
 folder='/Game/Tideglass2/Storm'
 m=u.load_asset(folder+"/M_"+name) if E.does_asset_exist(folder+'/M_'+name) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_'+name,folder,u.Material,u.MaterialFactoryNew())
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
 ray=expr((SURFACE if liquid else celadon.RAY)+celadon.PROJECT,fields,3,-1070,-380)
 env=node(u.MaterialExpressionTextureSample,-730,-380)
 env.set_editor_property('texture',cube)
 env.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 env.set_editor_property('mip_value_mode',u.TextureMipValueMode.TMVM_MIP_LEVEL)
 lod=node(u.MaterialExpressionConstant,-1050,-140)
 lod.r=.95 if liquid else 3.07
 assert M.connect_material_expressions(ray,'',env,'Coordinates')
 assert M.connect_material_expressions(lod,'',env,'MipLevel')
 color=dict(**fields,Env=env)
 for j,key in enumerate(('LampGain','Burner')):
  v=node(u.MaterialExpressionScalarParameter,-810,240+170*j)
  v.set_editor_property('parameter_name',key);v.set_editor_property('default_value',1.)
  color[key]=v
 assert M.connect_material_property(expr(COLOR if liquid else celadon.GLOW,color,3,-330,-310),'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 if not liquid:
  world={'P':fields['P']}
  assert M.connect_material_property(expr(celadon.BASE,world,3,-330,230),'',u.MaterialProperty.MP_BASE_COLOR)
  assert M.connect_material_property(expr(celadon.ROUGH,world,1,-330,580),'',u.MaterialProperty.MP_ROUGHNESS)
 else:assert M.connect_material_property(expr(PATH+'return alpha;',fields,1,-330,310),'',u.MaterialProperty.MP_OPACITY)
 errors=list(M.recompile_material(m));assert not errors,errors
 assert E.save_loaded_asset(m,False)
 return m

def install():
 return {'Tea':material(True),'Pot':material(False)}
