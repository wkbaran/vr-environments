"""Non-emitting screen print, graphite trim and black hob grips."""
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
for name,albedo,rough,metal in [
 ('BayInk',(.65,.605,.51),.60,0.),
 ('BayStencil',(.238,.236,.213),.79,0.),
 ('HobBlack',(.012,.014,.018),.34,.11),
 ('HobRim',(.068,.072,.079),.26,.76)]:
 m=surface(name)
 paint=node('Constant3Vector',-750,-290,constant=u.LinearColor(*albedo,1.))
 if name=='BayStencil':
  # Faded paint with scattered worn flecks, fixed to this stationary wall in centimetres.
  paint=expr(3,"""
float2 p=Position.yz;
float2 cell=floor(p*4.);
float seed=frac(52.982*frac(dot(cell,float2(.06711,.00584))));
float spot=saturate(1.-4.*length(frac(p*4.)-.5));
return Ink*(.94+.06*sin(p.y*2.+sin(p.x*3.))-.65*step(.91,seed)*spot);
""",-410,-320,Position=node('WorldPosition',-750,-520),Ink=paint)
 bind(paint,'BASE_COLOR')
 bind(node('Constant',-340,-100,r=metal),'METALLIC')
 bind(node('Constant',-340,40,r=rough),'ROUGHNESS')
 assert not M.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 print('HOB_FINISH',m.get_name())
