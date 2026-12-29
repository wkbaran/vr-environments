"""Install Bay 17 sink finishes in Unreal. Rerun to refresh both materials."""
from pathlib import Path
import unreal as u
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
base='/Game/Undercroft/'
E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
M=u.MaterialEditingLibrary
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def node(k,x,y,**kw):
 return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+k),x,y),**kw)
def link(a,b,k):assert M.connect_material_expressions(a,'',b,k),k
def bind(a,k):assert M.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+k)),k
def expr(size,code,x,y,**inputs):
 a=node('Custom',x,y,code=code,inputs=[prop(u.CustomInput(),input_name=k) for k in inputs],output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)))
 for k,v in inputs.items():link(v,a,k)
 return a
def surface(key):
 folder=base+'Materials'
 name='M_'+key
 mat=E.load_asset(folder+'/'+name) if E.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 mat.modify()
 M.delete_all_material_expressions(mat)
 return mat
def save():
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 print('SINK_FINISH',m.get_name())
m=surface('Copper')
pos=node('WorldPosition',-1250,-550)
uv=node('TextureCoordinate',-1500,240,u_tiling=2.3,v_tiling=2.3)
def alloy(suffix,kind,y):
 t=node('TextureSample',-1200,y,texture=u.load_asset(base+'Textures/T_Alloy_'+suffix),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))
 link(uv,t,'Coordinates')
 return t
r=alloy('R','MASKS',-300)
n=alloy('N','NORMAL',280)
bind(expr(3,'return normalize(float3(N.xy*.115,max(.54,N.z)));',-560,300,N=n),'NORMAL')
# Vary satin polish between the wet well and the hand-polished taps.
col=expr(3,"""
float well=1.-smoothstep(85.,88.4,P.z);
float stain=smoothstep(.2,.8,R.r);
return lerp(float3(.88,.387,.185),float3(.69,.262,.121),well)*(.87+.21*stain);
""",-740,-540,P=pos,R=r)
bind(col,'BASE_COLOR')
bind(node('Constant',-400,-380,r=.89),'METALLIC')
bind(expr(1,'return clamp(.231+.107*(1.-smoothstep(84.,88.,P.z))+.21*(R.r-.5),.18,.45);',-530,-180,P=pos,R=r),'ROUGHNESS')
# Soft reflected shapes of the under-cabinet strip and cool opening across the room.
bind(expr(3,"""
float3 D=reflect(-V,N);
float3 light=float3(.066,.064,.067)+float3(.036,.052,.078)*smoothstep(-.29,.65,D.x);
float3 rel=P-float3(-781.1,-15.3,0.);
float2 hit=rel.xy+D.xy*max(0.,159.-P.z)/max(.06,D.z);
float strip=(1.-smoothstep(1.,12.,abs(hit.x+4.1)))*(1.-smoothstep(27.,88.,abs(hit.y)))*smoothstep(.04,.38,D.z);
float side=exp(-9.*abs(D.z-.17))*smoothstep(.22,.88,D.x);
float edge=max(abs(rel.x)-18.4,abs(rel.y)-28.4);
float contact=1.-.35*smoothstep(-4.,1.8,edge)*(1.-smoothstep(68.,74.,P.z));
float polish=1.-.41*(1.-smoothstep(81.,88.,P.z));
float3 env=light+float3(.81,.66,.48)*strip+float3(.11,.21,.36)*side;
return C*env*polish*contact;
""",-290,500,C=col,P=pos,N=node('PixelNormalWS',-860,610),V=node('CameraVectorWS',-860,780)),'EMISSIVE_COLOR')
save()
m=surface('TapIndex')
# Marker buttons are centred either side of the spout at Y = -15.3 cm.
index=expr(3,'return P.y > -15.3 ? float3(.78,.018,.009) : float3(.009,.13,.67);',-680,-210,P=node('WorldPosition',-1200,-240))
bind(index,'BASE_COLOR')
bind(expr(3,'return C*.13;',-380,140,C=index),'EMISSIVE_COLOR')
bind(node('Constant',-300,-50,r=.28),'ROUGHNESS')
save()
