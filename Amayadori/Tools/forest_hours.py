"""Bind daylight and lamp reflections after the storm materials have been applied."""
import runpy,unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def script(k):return runpy.run_path(str(root/'Tools'/(k+'.py')),run_name='hours')
lib=script('storm_materials')
M,base,prop,node,h,send,finish=[lib[k] for k in ('M','base','prop','node','h','send','finish')]
actors=script('storm_place')['a']
leaves=('Fern','Shrub','WetSaplings','WetUnderwood')
rain=('ForestRain','PaneRain','Cascade')
exterior=leaves+rain+('WetBog','WetLeaves','WetForest','WetSprays','WetCanopy','WetRidge','Sky')
sources=('Window spill','Linen bounce','Sill bounce','Wet foliage','Understory','Cloud cover','Forest mist')

# Project light from the sill lantern, paper shade and diffuse room opening
# through the actual glazing. Broad lobes keep small highlights stable in stereo.
response="""
 float3 result=Fill.rgb*Sky.rgb;
 if(P.x<395. && Power>.001){
  float3 r=reflect(-V,N);
  float wet=saturate(Film);
  float3 spill=0.;
  [unroll] for(int i=0;i<3;i++){
   float3 origin=i==0?float3(-38.,-203.,80.):i==1?float3(-79.7,255.6,99.9):float3(-112.,-32.,143.);
   float3 toLamp=origin-P;
   float2 glass=P.yz+toLamp.yz*saturate((P.x-3.)/max(.1,-toLamp.x));
   float opening=smoothstep(-22.,14.,min(min(glass.x+230.,165.-glass.x),min(glass.y-64.,228.-glass.y)));
   float3 L=normalize(toLamp);
   float falloff=(1.-smoothstep(125.,395.,P.x))/(1.+dot(toLamp,toLamp)*.000055);
   float strength=i==0?1.05:i==1?.89:.52;
   float3 warmth=i==0?float3(1.,.403,.116):float3(1.,.527,.234);
   float diffuse=.17+.83*abs(dot(N,L));
   float spec=pow(saturate(dot(r,L)),i==2?6.:14.);
   spill+=opening*falloff*strength*warmth*(Leaf.rgb*diffuse*.65+wet*spec*.128);
  }
  result+=Power*spill;
 }
 return result;
"""
def shade(name):
 m=u.load_asset(base+'Materials/M_'+name)
 m.modify()
 def add(k,**props):return node(m,k,-1030,2720,**props)
 def src(k):return M.get_material_property_input_node(m,getattr(u.MaterialProperty,'MP_'+k))
 current=src('EMISSIVE_COLOR')
 assert current,name
 code='return Fill.rgb*Sky.rgb;'
 if name in leaves:code=response
 if name in rain:
  code="""
  float d=length((P-float3(-38.,-203.,80.))*float3(1.,1.,1.15));
  float area=(1.-smoothstep(46.,290.,d))*.54+(1.-smoothstep(120.,316.,length(P-float3(-84.,80.,136.))))*.24;
  return Fill.rgb*(pow(Sky.rgb,.74)+Power*area*float3(1.63,.62,.18));
  """
 if isinstance(current,u.MaterialExpressionCustom) and str(current.get_editor_property('desc'))=='Forest hours':
  current.modify();prop(current,code=code)
 else:
  pins=dict(Fill=current,Sky=add('VectorParameter',parameter_name='ForestSky',default_value=u.LinearColor(1,1,1,1)))
  if name in leaves+rain:
   pins.update(P=add('WorldPosition'),Power=add('ScalarParameter',parameter_name='WindowPower',default_value=1.))
  if name in leaves:
   custom=[u.find_object(m,'MaterialExpressionCustom_'+str(i)) for i in range(100)]
   film=next(x for x in custom if x and str(x.get_editor_property('desc'))=='Cedar film')
   pins.update(N=add('PixelNormalWS'),V=add('CameraVectorWS'),Film=film,Leaf=src('BASE_COLOR'))
  wrapper=prop(h(m,code,pins,3,2760),desc='Forest hours')
  send(wrapper,'EMISSIVE_COLOR')
 finish(m)
 print('HOURS MATERIAL',name)
def apply():
 for label in sources:
  a=actors[label]
  if 'AmayaDaylight' not in map(str,a.get_editor_property('tags')):
   a.modify()
   prop(a,tags=[*a.get_editor_property('tags'),u.Name('AmayaDaylight')])
 for name in exterior:shade(name)
if __name__ in ('__main__','<run_path>'):
 editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
 world=editor.get_editor_world()
 assert not editor.get_game_world() and world.get_name()=='L_Amayadori'
 assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
 lib['pane']()
 apply()
 runpy.run_path(str(root/'Tools/verify_map.py'),init_globals={'LIVE':True})
 if u.EditorLoadingAndSavingUtils.get_dirty_map_packages():
  assert u.EditorLoadingAndSavingUtils.save_map(world,'/Game/Amayadori/Maps/L_Amayadori')
 print('HOURS INSTALLED')
