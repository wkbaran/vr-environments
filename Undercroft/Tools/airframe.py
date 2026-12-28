"""Local UE import and single-slot vehicle finish. Run before adding the four schedules."""
import unreal as u,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
src=root/'Art/Airway'
data=json.loads((src/'fleet.json').read_text())
path='/Game/Undercroft/Airway'
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
report={}
for name,(count,radius) in data['meshes'].items():
 f=src/('SM_'+name+'.fbx')
 asset=path+'/'+f.stem
 refresh=name in globals().get('refresh_meshes',())
 if refresh or not E.does_asset_exist(asset):
  opts=prop(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
  prop(opts.get_editor_property('static_mesh_import_data'),combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,build_nanite=False)
  task=prop(u.AssetImportTask(),filename=str(f),destination_path=path,automated=True,replace_existing=refresh,options=opts,factory=u.FbxFactory(),save=True)
  tools.import_asset_tasks([task])
 mesh=u.load_asset(asset)
 assert mesh and mesh.get_num_triangles(0)==count,(name,mesh.get_num_triangles(0),count)
 b=mesh.get_bounds().box_extent
 assert b.x>b.y and b.x<radius*100 and b.x>200 and len(mesh.static_materials)==1
 report[name]=[count,round(2*b.x)]
code="""
// UV.x encodes the finish. Only windows need local planar coordinates.
float id=floor(UV.x);
float x=(frac(UV.x)-.5)/.069;
float3 r=reflect(-V,N);
float rim=pow(1.-saturate(abs(dot(N,V))),3.);
float3 p=P*.01;
float3 cool=float3(.099,.279,.54);
float3 warm=float3(.84,.275,.083);
float3 rose=float3(.86,.048,.171);
float az=atan2(r.y,r.x);
float window=pow(saturate(.48+.52*cos(az*16.+p.y*.077+p.x*.061)),7.);
float band=exp(-abs(r.z-.079)*10.);
float3 street=lerp(cool,warm,.27+.25*sin(az*4.8+p.x*.042));
street=lerp(street,rose,.67*exp(-abs(p.y+53.)*.056));
float3 env=street*band*(.18+.73*window)+cool*(.51*rim+.42*saturate(r.z));
float top=smoothstep(-.48,.57,N.z);
float high=smoothstep(6.,14.,p.z);
float lit=(.135+.39*saturate(N.z+.24)+.187*abs(N.y)+.06*cos(p.y*.19))*(.34+.66*top);
// A passing reflection in the lacquer as the roof crosses the MIZU sightline.
float across=p.y-.1195*p.x+1.7*r.y;
float wash=exp(-abs(across)*.255)*smoothstep(.05,.86,N.z);
float3 water=wash*float3(.059,.573,1.13);
env=env*(.23+.77*top)+water;
float3 base=float3(.058,.089,.146);
if(id==1.)base=float3(1.18,.453,.056);
if(id==2.)return float3(.009,.028,.051)+env*.77;
if(id==3.){
 float h=saturate((UV.y-.38)*1.69);
 float seat=abs(frac((x+.19*V.y)*1.106)-.5);
 float shadow=(1.-smoothstep(.122,.23,seat))*(1.-smoothstep(.48,.8,h));
 return lerp(float3(.4,.763,1.),float3(1.64,.837,.33),.54+.45*sin(4.*x))*(.24+.78*h)*(1.-shadow*.82)+env*.65;
}
if(id==4.)return float3(2.38,5.16,7.86)*(1.-.76*high)*(.48+.52*top);
if(id==5.)return float3(2.14,.84,.155)*(1.-.6*high);
if(id==6.)return float3(8.41,.114,.043);
if(id==7.)base=float3(.24,.34,.44);
if(id==8.)base=float3(.011,.022,.033);
if(id==9.)return float3(3.71,1.77,.29);
if(id==10.)return float3(.019,.146,.266)*(.91+.09*cos(T*12.));
if(id==11. && p.z> -16.58 && p.z< -.58)return float3(8.8,.22,.045)*(.65+.35*pow(saturate(cos(3.2*T)),6.));
if(id==11.)return (float3(.64,.09,.01)+float3(7.8,.75,.069)*pow(saturate(cos(T*3.62)),11.))*(1.-.69*high);
if(id==12.)base=float3(.539,.057,.038);
if(id==13.)base=float3(.025,.312,.255);
if(id==14.)base=float3(.635,.732,.805);
if(id==15.)return float3(6.31,.062,.02);
if(id==16.)return float3(.023,4.3,1.14);
if(id==17.)base=float3(.89,.43,.156);

if(id==12.)base=float3(.441,.039,.028);
return base*lit+env*(id==8.?.14:.54)+.066*base*window*top+.49*water;
"""
name='M_Airframe'
m=u.load_asset(path+'/'+name) if E.does_asset_exist(path+'/'+name) else tools.create_asset(name,path,u.Material,u.MaterialFactoryNew())
M.delete_all_material_expressions(m)
prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
def node(kind,x,y,**kw):return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**kw)
pins=dict(UV='TextureCoordinate',V='CameraVectorWS',N='PixelNormalWS',P='WorldPosition',T='Time')
c=node('Custom',-440,0,code=code,output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,inputs=[prop(u.CustomInput(),input_name=k) for k in pins])
for j,(key,typ) in enumerate(pins.items()):assert M.connect_material_expressions(node(typ,-880,j*176),'',c,key)
assert M.connect_material_property(c,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
M.recompile_material(m)
assert E.save_loaded_asset(m,False)
