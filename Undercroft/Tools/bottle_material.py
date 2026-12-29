"""Import the shared label stock in Unreal before galley_fit.py."""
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
tex=base+'Textures/T_BottlePrint'
if not E.does_asset_exist(tex) or globals().get('reprint',False):
 t=prop(u.AssetImportTask(),filename=str(p/'Art/Galley/T_BottlePrint.png'),destination_path=base+'Textures',automated=True,replace_existing=True,save=True)
 tools.import_asset_tasks([t])
 tx=u.load_asset(tex)
 prop(tx,srgb=True,compression_settings=u.TextureCompressionSettings.TC_BC7)
 assert E.save_loaded_asset(tx,False)
folder=base+'Materials'
name='M_BottlePrint'
m=E.load_asset(folder+'/'+name) if E.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
m.modify()
M.delete_all_material_expressions(m)
image=node('TextureSample',-800,-250,texture=u.load_asset(tex))
bind(image,'BASE_COLOR')
bind(node('Constant',-400,-30,r=.54),'ROUGHNESS')
fill=node('Multiply',-260,160)
link(image,fill,'A')
link(node('Constant3Vector',-620,175,constant=u.LinearColor(.026,.035,.055,1.)),fill,'B')
bind(fill,'EMISSIVE_COLOR')
M.recompile_material(m)
assert E.save_loaded_asset(m,False)
print('PRINT_READY',m.get_name())
