"""Two local finishes for the suspended storage and display."""
from pathlib import Path
import unreal as u
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==p
assert globals().get('generated') or not (u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor() or u.EditorLoadingAndSavingUtils.get_dirty_content_packages() or u.EditorLoadingAndSavingUtils.get_dirty_map_packages())
folder='/Game/Undercroft/Materials'
M=u.MaterialEditingLibrary
E=u.EditorAssetLibrary
def node(k,x,y,**kwargs):
 a=M.create_material_expression(m,getattr(u,'MaterialExpression'+k),x,y)
 for key,v in kwargs.items():a.set_editor_property(key,v)
 return a
def bind(a,key):assert M.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+key))
def shader(code,**pins):
 ins=[]
 for key in pins:
  t=u.CustomInput();t.set_editor_property('input_name',key);ins.append(t)
 a=node('Custom',-371,-180,code=code,inputs=ins,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
 for k,q in pins.items():assert M.connect_material_expressions(q,'',a,k)
 return a
for key in ['Ply','RelayLCD']:
 name='M_'+key
 path=folder+'/'+name
 if E.does_asset_exist(path) and not globals().get('refresh'):continue
 m=E.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 m.modify()
 M.delete_all_material_expressions(m)
 pos=node('WorldPosition',-1190,40)
 if key=='Ply':
  wood=node('TextureSample',-915,460,texture=u.load_asset('/Game/Undercroft/Textures/T_Walnut_C'))
  norm=node('TextureSample',-915,785,texture=u.load_asset('/Game/Undercroft/Textures/T_Walnut_N'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
  bind(norm,'NORMAL')
  bind(node('Constant',-443,726,r=.81),'ROUGHNESS')
  bind(shader("""
float2 q=P.xy+float2(710.,34.);
q.y+=step(.0,q.y)*17.;
float2 d=(q-float2(36.,28.))*float2(.49,1.);
float2 e=(q-float2(-55.,-57.))*float2(.35,1.);
float k=min(length(d),length(e));
float g=q.y+1.44*sin(.067*q.x+.031*q.y)+.45*sin(q.x*.121+q.y*.28)+3.8*exp(-.093*k)*sin(q.y*.33);
float w=cos(g*.49+.29*sin(g*.63)+.072*q.x);
float stripe=.29*w+.35*sin(2.3*g+.47*w)+.21*sin(4.17*g);
float knots=exp(-k*.23)*(.66+.35*cos(2.61*k));
float veneer=frac((P.z-270.8)*13./3.60);
float band=1.-smoothstep(.29,.51,abs(veneer-.5));
float ply=lerp(.48,1.,band)*(1.-.18*cos((P.z-270.8)*11.345));
float3 raw=float3(.51,.323,.151)*(.68+.67*sqrt(saturate(W.r))+.16*stripe-.52*knots);
return raw*lerp(ply,1.,smoothstep(.38,.81,abs(N.z)));
""",P=pos,N=node('VertexNormalWS',-971,-150),W=wood),'BASE_COLOR')
 else:
  m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
  bind(shader("""
float2 q=float2((-388.-P.x)/42.6,(P.z-88.4)/23.7);
float x=q.x,y=q.y;
float3 teal=float3(.035,.43,.44);
float3 amber=float3(.76,.302,.068);
float3 c=float3(.005,.014,.022);
c+=float3(.015,.034,.042)*(step(.883,y)+step(y,.099));
float a=max(.0026,fwidth(y)*.69);
if(x>.034 && x<.675 && y>.394 && y<.767){
 float2 t=(q-float2(.034,.394))/float2(.641,.373);
 float2 grid=abs(frac(t*float2(16.,6.))-.5);
 c+=teal*(.022+.078*smoothstep(.46,.498,max(grid.x,grid.y)));
 float phase=frac(t.x*2.15+T*.195);
 float sig=.47+.31*(smoothstep(.09,.105,phase)-smoothstep(.43,.45,phase))-.17*(smoothstep(.48,.51,phase)-smoothstep(.72,.74,phase));
 float trace=.394+.373*(sig+.032*sin(64.*phase)*exp(-abs(phase-.45)*9.)+.012*sin(114.*phase));
 float err=abs(y-trace);
 c+=teal*(1.26*(1.-smoothstep(.001,.0024+a,err))+.22*exp(-109.*err));
 c+=amber*(1.-smoothstep(.001,.0018+a,abs(y-.503-.014*cos(31.*phase)-.011*sin(18.*phase))));
}
if(x>.034 && x<.675 && y>.138 && y<.298){
 float j=floor((x-.034)*87.);
 float h=.17+.36*pow(.5+.5*sin(j*.43+T*.77),2.)+.27*abs(sin(j*.7+T))+.09*cos(j*2.3);
 c+=lerp(teal,amber,smoothstep(30.,52.,j))*(.09+.94*step(y,.138+.158*h))*step(.16,frac((x-.034)*87.));
}
if(x>.723 && x<.958 && y>.134 && y<.76){
 float idx=floor((.759-y)/.153);
 float u=frac((.759-y)/.153);
 float f=(x-.723)/.235;
 if(u>.56 && u<.81)c+=lerp(teal,amber,step(2.,idx))*(.12+step(f,.57+.21*sin(T*.72+idx*7.))*.78)*step(.15,frac(f*20.));
}
return c+float3(.004,.009,.013)*sin(3.141593*y);
""",P=pos,T=node('Time',-980,350)),'EMISSIVE_COLOR')
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
