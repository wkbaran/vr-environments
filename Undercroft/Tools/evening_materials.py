"""Local-only finishes for afterhours.py and the two train lines."""
import unreal as u,runpy
from pathlib import Path
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==p
assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
base='/Game/Undercroft/'
folder=base+'Materials'
E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
M=u.MaterialEditingLibrary
runpy.run_path(str(p/'Tools/import_kit.py'),init_globals={'only_meshes':['ColdLetters','TradingPC','PorchLamp']})
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def node(k,x,y,**kw):
 return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+k),x,y),**kw)
def link(a,b,k):assert M.connect_material_expressions(a,'',b,k),k
def bind(a,k):assert M.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+k)),k
def shader(code,**pins):
 a=node('Custom',-560,-730,code=code,inputs=[prop(u.CustomInput(),input_name=k) for k in pins],output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
 for k,q in pins.items():link(q,a,k)
 return a
tex=base+'Textures/T_QuayMarket'
if not E.does_asset_exist(tex):
 t=prop(u.AssetImportTask(),filename=str(p/'Art/Letterpress/T_QuayMarket.png'),destination_path=base+'Textures',automated=True,save=True)
 tools.import_asset_tasks([t])
 tx=u.load_asset(tex)
 prop(tx,srgb=True,compression_settings=u.TextureCompressionSettings.TC_BC7)
 assert E.save_loaded_asset(tx,False)
# Keep the time math identical for both materials. The existing straps are centered at
# y = window - 26 or + 19 cm. All four vertices at the strap top are fixed to the rail.
swing="""
float mid=150.4*(floor(P.y/150.4)+.5);
float anchor=mid+((P.y-mid < -3.5)?-26.:19.);
float dy=P.y-anchor;
if(abs(abs(P.x)-63.9)>1.55 || abs(dy)>8.6 || P.z<182.8 || P.z>216.)return float3(0,0,0);
float h=215.7-P.z;
if(h<.2)return float3(0,0,0);
float seed=frac(sin(anchor*.219+sign(P.x)*4.26)*1246.5);
float phase=6.32*T + mid*.00105 + .41*sign(P.x);
float swing=.178*sin(phase+.54*seed)+.073*sin((6.07+.51*seed)*T+6.28*seed);
float lateral=.062*sin(5.91*T+mid*.00076+seed*1.74);
float dz=dy*sin(swing)-h*cos(swing);
return float3(-dz*sin(lateral),dy*(cos(swing)-1.)+h*sin(swing),h+dz*cos(lateral));
"""
result=[]
for k in ['QuayMarket','PorchLit','PorchDark','CabMetal','CabSeal']:
 name='M_'+k;path=folder+'/'+name
 if E.does_asset_exist(path) and k not in globals().get('refresh',[]):continue
 if k.startswith('Cab'):
  # The originals have no vertex offset. Only these local duplicates ever animate.
  assert not E.does_asset_exist(path)
  m=E.duplicate_asset(folder+'/M_'+k[3:],path)
  m.modify()
  local=shader(swing,P=node('PreSkinnedPosition',-965,-787),T=node('Time',-965,-570))
  ws=node('Transform',-234,-706,transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,transform_type=u.MaterialVectorCoordTransform.TRANSFORM_WORLD)
  link(local,ws,'')
  bind(ws,'WORLD_POSITION_OFFSET')
 else:
  m=E.load_asset(path) if E.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
  m.modify()
  M.delete_all_material_expressions(m)
  if k=='QuayMarket':
   prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
   uv=node('Custom',-1130,-800,code='return saturate(float2((-388.-P.x)/42.6,(112.1-P.z)/23.7));',inputs=[prop(u.CustomInput(),input_name='P')],output_type=u.CustomMaterialOutputType.CMOT_FLOAT2)
   link(node('WorldPosition',-1390,-810),uv,'P')
   image=node('TextureSample',-845,-804,texture=u.load_asset(tex))
   link(uv,image,'UVs')
   bind(shader('return A*.69+float3(.004,.009,.014);',A=image),'EMISSIVE_COLOR')
  else:
   bind(node('Constant3Vector',-380,-211,constant=u.LinearColor(.22,.197,.158,1.)),'BASE_COLOR')
   bind(node('Constant',-380,-55,r=.42),'ROUGHNESS')
   bind(shader('return Power*float3(4.6,2.38,.94);',Power=node('ScalarParameter',-902,-711,parameter_name='Power',default_value=float(k=='PorchLit'))),'EMISSIVE_COLOR')
 errors=M.recompile_material(m)
 assert not errors,(k,errors)
 assert E.save_loaded_asset(m,False)
 result.append(k)
