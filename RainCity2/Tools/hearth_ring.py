"""Install Rain City 2's baked 96 ring, leaving the linear materials available."""
from pathlib import Path
import math, random, sys, unreal as u
root=Path(__file__).resolve().parents[1]
assert root.name=='RainCity2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
sys.path.insert(0,str(root/'Tools'))
from nocturne import ROOT, LEVEL, actors, levels, comps, lab, texture, E, M
from ring_volume import volume
# Reproduce nocturne_12's deterministic spread of 324 cobalt pieces.
rng=random.Random(181)
bed=[]
for i in range(18):
 for j in range(18):
  x,y=[(k-8.5)*1.53+rng.uniform(-.31,.31) for k in [i,j]]
  d=rng.uniform(1.78,2.63)
  z=rng.uniform(-.39,.43)
  for _ in range(3):rng.random()
  bed.append((x,y,d,z))
def sample(a):
 candidates=[]
 for dr in (-1.05,-.7,-.35,0.,.35,.7,1.05):
  x,y=(8.25+dr)*math.cos(a),(8.25+dr)*math.sin(a)
  cover=sum(math.exp(-((x-p)**2+(y-q)**2)/(.128*d*d))*(.74+z) for p,q,d,z in bed if abs(x-p)<3 and abs(y-q)<3)
  candidates.append((dr,math.exp(-3.65*cover-dr*dr)))
 offset=sum(d*w for d,w in candidates)/sum(w for _,w in candidates)
 return 'float2(%.5f,%.5f)'%(offset*1.36,min(1.28,.49+max(w for _,w in candidates)*2.5))
table=','.join(sample(math.tau*(i%64)/64) for i in range(65))
ring=(root/'Tools/HearthRing96.ush').read_text(encoding='utf-8-sig').replace('GAP_TABLE',table)
def flame(tex):
 folder=ROOT+'/Materials'
 name='M_HearthRing96'
 path=folder+'/'+name
 m=u.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(m)
 m.set_editor_property('two_sided',False)
 m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
 m.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
 m.set_editor_property('use_translucency_vertex_fog',False)
 m.set_editor_property('used_with_instanced_static_meshes',True)
 def create(name,x=-550,y=0):
  return M.create_material_expression(m,getattr(u,'MaterialExpression'+name),x,y)
 nodes={'P':create('WorldPosition'),'V':create('CameraVectorWS',y=200),'Gas':create('TextureObjectParameter',y=400),'Clock':create('Time',y=720)}
 gas=nodes['Gas']
 gas.set_editor_property('parameter_name','Gas')
 gas.set_editor_property('texture',tex)
 gas.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
 expr=create('Custom',-220)
 expr.set_editor_property('code',ring)
 expr.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
 inputs=[]
 for key in nodes:
  arg=u.CustomInput()
  arg.set_editor_property('input_name',key)
  inputs.append(arg)
 expr.set_editor_property('inputs',inputs)
 for key,val in nodes.items():assert M.connect_material_expressions(val,'',expr,key)
 assert M.connect_material_property(expr,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 alpha=create('Constant',-210,590);alpha.r=1
 assert M.connect_material_property(alpha,'',u.MaterialProperty.MP_OPACITY)
 errors=list(M.recompile_material(m))
 assert not errors,errors
 assert E.save_loaded_asset(m,False)
 return m

def install():
 assert not levels.is_in_play_in_editor()
 jets=flame(volume())
 chips=texture('RingCobalt96',"""float3 n=normalize(N);
float3 v=reflect(-V,n);
float shine=pow(saturate(dot(v,normalize(float3(-.25,.32,1)))),24.);
float x=P.x-19930.;
float rad=length(float2(x,P.y));
float hot=exp2(-.164*(rad-8.25)*(rad-8.25))*(.87+.25*sin(T*8.45+P.y*.46+x*.53)+.12*sin(T*11.6-x*.72));
float3 glass=lerp(float3(.013,.021,.031),float3(.043,.107,.14),R*R);
return glass*(.49+.68*abs(n.z))+float3(.31,.49,.65)*shine+Burner*hot*(float3(.58,.156,.021)*(.28+.58*abs(n.x))+float3(.28,.16,.32)*pow(saturate(v.z),6));""",scalars={'Burner':1.})
 glass=texture('RingGuard96',"""float edge=pow(1.-saturate(abs(dot(N,V))),4);
float2 q=P.xy-float2(19930,0);
float s=abs(N.x)>.5?q.y:q.x;
float hot=.51*exp2(-.054*(abs(s)-6.4)*(abs(s)-6.4))+.14;
return float3(.016,.041,.058)*(.46+edge*4.)+Burner*float3(.19,.073,.01)*hot*(.68+.25*sin(8.45*T+s*.46));""",blend=True,scalars={'Burner':1.})
 targets={'Hearth / Flame chamber':jets,'Hearth / Cobalt glass':chips,'Hearth / Glass':glass}
 updates=[(a,comps(a)[0],targets[lab(a)]) for a in actors() if lab(a) in targets]
 assert len(updates)==3 and {lab(a) for a,c,m in updates}==set(targets)
 for a,c,m in updates:
  if c.get_material(0)!=m:
   a.modify();c.modify();c.set_material(0,m)
  assert c.get_material(0)==m
  print('RING bound',lab(a),m.get_name())
if __name__=='__main__':
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 assert world.get_path_name().split('.')[0]==LEVEL
 F=u.EditorLoadingAndSavingUtils
 assert not F.get_dirty_map_packages() and not F.get_dirty_content_packages()
 install()
 assert levels.save_current_level()
 u.SystemLibrary.execute_console_command(world,'MAP CHECK')
 print('RING installed',world.get_path_name())
