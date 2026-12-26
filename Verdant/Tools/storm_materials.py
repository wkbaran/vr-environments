"""Apply the travelling front to existing Verdant materials and the sky dome."""
import unreal as u,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
storm=runpy.run_path(str(root/'Tools/storm_clock.py'))['storm']
M=u.MaterialEditingLibrary
E=u.EditorAssetLibrary
def setp(o,**args):
 for k,v in args.items():o.set_editor_property(k,v)
 return o
def expr(m,name,x,y,**kw):
 return setp(M.create_material_expression(m,getattr(u,'MaterialExpression'+name),x,y),**kw)
def send(src,dst,key):
 assert M.connect_material_expressions(src,'',dst,key),key
def custom(m,code,pins,size=3):
 c=expr(m,'Custom',-380,250,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)),inputs=[setp(u.CustomInput(),input_name=n) for n in pins])
 for n,x in pins.items():send(x,c,n)
 return c
def edit(k):
 m=u.load_asset('/Game/Verdant/Materials/M_'+k)
 assert m,k
 m.modify()
 customs=[c for c in (u.find_object(m,'MaterialExpressionCustom_'+str(j)) for j in range(48)) if c]
 def node(i):
  if k=='Crown' and i==1:
   # Update the base wind node underneath the film and weighted stem offsets.
   return next(c for c in customs if 'frac(Tex.y*2.' in c.get_editor_property('code'))
  if k in ('Mist','Spray','ValleyRain','PaneRain'):
   if k=='Mist' and i==0:return next(c for c in customs if '.44*Tex.x' in c.get_editor_property('code'))
   if k=='ValleyRain' and i==0:return M.get_material_property_input_node(m,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
   return next(c for c in customs if any(str(v.get_editor_property('input_name')) in ('DryStart','Loc') for v in c.get_editor_property('inputs')))
  return customs[i] if i<len(customs) else None
 def clock():return expr(m,'Time',-1050,490)
 def pos():return expr(m,'WorldPosition',-1050,770)
 def replace(i,code):
  e=node(i)
  assert e
  e.modify()
  setp(e,code=code)
 def text(i):return node(i).get_editor_property('code')
 if k=='Sky':
  M.delete_all_material_expressions(m)
  texture=u.load_asset('/Game/Verdant/Textures/T_CloudDeck')
  assert texture
  bank=expr(m,'TextureObject',-1030,60,texture=texture,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
  sky=custom(m,storm('T')+"""// Two projected decks at 315 and 810 m. Camera offset keeps stereo parallax
// without head-locked UVs. Horizon softening approximates distant curvature.
float3 ray=-V;
float3 eye=Eye*.01;
float grazing=.5*(ray.z+sqrt(ray.z*ray.z+.026));
float2 uvHigh=(eye.xy+ray.xy*((810.-eye.z)/(grazing+.076)))*.000117+float2(.00048,-.00192)*T+.263;
float2 uvLow=(eye.xy+ray.xy*((315.-eye.z)/(grazing+.054)))*.000305+float2(.00095,-.00434)*T;
float3 loft=Texture2DSample(Bank,BankSampler,uvHigh).rgb;
float2 uv=uvLow+.035*(loft.bg-.45);
float3 deck=Texture2DSample(Bank,BankSampler,uv).rgb;
float fleck=Texture2DSample(Bank,BankSampler,uv*2.71+float2(.00046,-.0022)*T).b;
float thickness=smoothstep(.16,.93,deck.r*.78+.23*deck.b+.38*(cover-.55)+.094*(fleck-.5));
float higher=lerp(1.5,.47,loft.r)+.34*loft.g;
float3 sky=float3(.143,.245,.261)*higher;
float silver=smoothstep(.21,.63,deck.g)*(.78+.22*fleck);
float3 base=float3(.014,.029,.044)+float3(.047,.077,.096)*silver;
float3 cloud=lerp(sky,base,thickness);
float horizon=smoothstep(-.062,.115,ray.z);
return lerp(float3(.078,.155,.169),cloud,horizon)*(.82+.18*saturate(1.-abs(ray.z)))*(1.28-.57*cover-.084*gust);""",dict(T=clock(),Eye=expr(m,'CameraPositionWS',-960,650),V=expr(m,'CameraVectorWS',-1050,-200),Bank=bank))
  assert M.connect_material_property(sky,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 elif k in ('ValleyRain','PaneRain'):
  return runpy.run_path(str(root/'Tools/monsoon.py'))['edit'](k)
 elif k=='Crown':
  replace(1,storm('T-(Loc.y*.00091-Loc.x*.00022)')+"""
 float tip=1.-frac(Tex.y*2.);
 float phase=Loc.x*.0043+Loc.y*.0041+.0018*Loc.z;
 float side=.38+.74*sin(3.*frontAngle-.8)+.16*cos(5.*frontAngle);
 float wave=sin(.96*T+phase)+.43*cos(1.59*T+phase*1.19);
 float ripple=sin(3.02*T+phase*2.9)*sin(.58*T+.004*Loc.z);
 float sway=(1.7+gust*5.7)*wave+1.6*ripple*gust+gust*gust*10.8*side;
 return float3(-.28*sway,sway,.86*wave-.78*gust)*tip*tip;""")
 elif k in ('FernWild','ShrubWild'):
  # Bend around the planted root. Interior pots use separate static materials.
  if not any('petiole' in x.get_editor_property('code') for x in customs):
   wpo=custom(m,storm('T-Loc.y*.00091+Loc.x*.00022')+"""
 float petiole=saturate((Loc.z-Base.z)*.013);
 float phase=Loc.y*.014+Loc.x*.018;
 float wind=gust*(.38+.74*sin(3.*frontAngle-.8)+.16*cos(5.*frontAngle));
 float bend=3.8*wind+(.65+2.76*gust)*sin(T*1.55+phase)+.44*sin(T*3.9+.8*phase);
 return float3(-.22*bend,bend,-.11*abs(bend))*petiole*petiole;""",dict(T=clock(),Loc=pos(),Base=expr(m,'ActorPositionWS',-1100,1010)))
   assert M.connect_material_property(wpo,'',u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
 elif k=='Mist':
  # The original valley mist lives in UV 0..1. Each additional arc carries a
  # separate range and wind field. Use one translucent material for all four.
  M.delete_all_material_expressions(m)
  texture=u.load_asset('/Game/Verdant/Textures/T_CloudDeck')
  bank=expr(m,'TextureObject',-1020,-220,texture=texture,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
  pins=dict(T=clock(),Loc=pos(),Tex=expr(m,'TextureCoordinate',-810,80),Bank=bank)
  alpha=custom(m,storm("T-.00073*Loc.y-3.")+"""
 float layer=floor(Tex.x*.5);
 float u=Tex.x-2.*layer;
 float v=2.*Tex.y-1.;
 float edges=smoothstep(0.,.16,min(u,1.-u));
 float2 xy=float2(u*(.78+.27*layer)-(.0051-.0008*layer)*T,.188*v+.32*layer);
 float3 body=Texture2DSample(Bank,BankSampler,xy).rgb;
 float detail=Texture2DSample(Bank,BankSampler,xy*2.33+.00068*T).b;
 float mass=saturate(.56*body.r+.17*body.b+.27*detail);
 float w=v+.45*(body.b-.66)+.11*sin(u*19.+layer+T*.064);
 float density=smoothstep(.17,.78,mass-.57*w*w);
 float band=edges*density*(.69+.31*detail)*(1.-smoothstep(.46,1.,abs(v)));
 float amplitude=layer<.5?.050:(layer<1.5?.082:(layer<2.5?.235:.4));
 return band*amplitude*(.69+.58*cover+.19*gust);""",pins,1)
  depth=expr(m,'DepthFade',-130,290,fade_distance_default=405.)
  send(alpha,depth,'Opacity')
  assert M.connect_material_property(depth,'',u.MaterialProperty.MP_OPACITY)
  tint=custom(m,"""return lerp(float3(.133,.235,.245),float3(.103,.184,.208)*(.68+.29*Tex.y),step(1.2,Tex.x));""",dict(Tex=pins['Tex']))
  assert M.connect_material_property(tint,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 elif k=='Spray':
  if 'frontAngle' not in text(0):replace(0,storm('T-.00091*Loc.y')+text(0).replace('float2 q=p+', 'float2 q=p-float2(.31*gust*sin(frontAngle*3.-.8),.04*gust)+'))
 # Fixed lit windows and lamp lenses stay independent of passing cloud shadows.
 if k in ('Crown','Core','Slab','Rib','Loggia','Trunk','Banyan','Chasm','Leaf','Lime','Shade'):
  pin=u.MaterialProperty.MP_EMISSIVE_COLOR
  src=M.get_material_property_input_node(m,pin)
  assert src,k
  if src.get_editor_property('desc')!='Squall daylight':
   dim=custom(m,storm('T-.00051*P.y+.00016*P.x')+'return 1.28-.57*cover-.084*gust;',dict(T=clock(),P=pos()),1)
   mult=expr(m,'Multiply',-160,0,desc='Squall daylight')
   send(src,mult,'A');send(dim,mult,'B')
   assert M.connect_material_property(mult,'',pin)
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 return k
keys=['Sky','ValleyRain','PaneRain','Crown','FernWild','ShrubWild','Mist','Spray','Core','Slab','Rib','Loggia','Trunk','Banyan','Chasm','Leaf','Lime','Shade']
if __name__=='__main__':
 for key in keys:edit(key)
