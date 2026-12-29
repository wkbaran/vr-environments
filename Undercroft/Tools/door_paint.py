"""Satin lacquer for the six doors under the copper sink. Run before galley_fit."""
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
m=surface('DoorPaint')
pos=node('WorldPosition',-1450,-490)
uv=node('TextureCoordinate',-1440,170,u_tiling=3.45,v_tiling=3.45)
normal=node('TextureSample',-1160,240,texture=u.load_asset(base+'Textures/T_Clay_N'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
link(uv,normal,'Coordinates')
bind(expr(3,'return normalize(float3(N.xy*.09,max(.5,N.z)));',-460,260,N=normal),'NORMAL')
# Satin teal end pairs, storm blue under the bowl. Darken the reveals, the
# contact points of the handle feet, and the patches shadowed by the towels.
tint=expr(3,"""
float y=P.y-.7;
float centre=step(abs(y),58.3);
float3 paint=lerp(float3(.055,.169,.176),float3(.066,.127,.249),centre);
float pair=abs(frac(y/116.6+.5)-.5)*116.6;
float2 d=float2(pair-4.5,P.z-65.65);
float edge=min(min(pair,58.3-pair),min(P.z-9.6,79.3-P.z));
float shade=.64+.36*smoothstep(.2,1.12,edge);
shade*=1.-.72*exp(-.96*length(float2(d.x,abs(d.y)-5.55)));
shade*=1.-.33*exp(-.41*length(max(abs(d)-float2(.81,6.84),0.)));
float2 towelA=max(abs(float2(y+87.6,P.z-50.1))-float2(16.2,22.2),0.);
float2 towelB=max(abs(float2(y+29.2,P.z-56.35))-float2(11.9,15.95),0.);
shade*=1.-.52*exp(-.19*min(length(towelA),length(towelB)));
return paint*shade;
""",-890,-510,P=pos)
bind(tint,'BASE_COLOR')
bind(node('Constant',-500,-160,r=.39),'ROUGHNESS')
bind(expr(3,"""
float toe=smoothstep(9.,47.,P.z);
float lip=1.-.44*smoothstep(72.,80.,P.z);
float3 bounce=lerp(float3(.075,.063,.060),float3(.18,.14,.117),toe)*lip;
return C*bounce;
""",-480,550,C=tint,P=pos),'EMISSIVE_COLOR')
import runpy
runpy.run_path(str(p/'Tools/patina.py'),init_globals={'generated':True,'targets':['DoorPaint']})
print('DOOR_READY',m.get_name())
