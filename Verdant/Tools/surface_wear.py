"""Distant masonry, glazing and bark. Preserve animated light and the shared rain film."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/rain_film.py'))
M,E,expr,custom,setp,source,wire=[api[k] for k in ('M','E','expr','custom','setp','source','wire')]
keys=('Core','Atrium','Slab','Loggia','Rib','Banyan','Trunk','Chasm')
masonry=('Slab','Loggia','Rib')
def apply(k):
 m=u.load_asset('/Game/Verdant/Materials/M_'+k)
 tex=u.load_asset('/Game/Verdant/Textures/T_Patina')
 assert m and tex and k in keys
 m.modify()
 bark=k in ('Banyan','Trunk')
 glass=k in ('Core','Atrium')
 # Use the true footprint of the texture samples. No per-eye noise or fine
 # linework at distance. Protect warm room light from the facade dirt mask.
 code="""float deposit=Wide.r-.5;
 float streak=Small.g-.5;
 float grain=Small.b-.5;
 float wall=saturate(1.-abs(N.z));
 float sky=smoothstep(-.18,.77,N.z);
 float runoff=wall*smoothstep(.57,.86,Small.g)*(.44+.56*Wide.r);
 float erosion=saturate(.55+grain*.57+deposit*.68-.45*runoff);
 float rough=clamp(.61+.35*grain+.36*deposit-.46*runoff,.2,.93);
 float3 r=reflect(-V,N);
 float sheen=smoothstep(-.12,.86,r.z)*(.24+.76*pow(1.-saturate(abs(dot(N,V))),3.));
 float3 bounce=float3(.033,.064,.072)*sheen*(1.-rough);
 float discolor=.51*deposit+.18*grain+.17*streak*wall-.32*runoff;
 """
 if bark:code+="""
 float3 pigment=lerp(float3(.024,.017,.008),float3(.036,.062,.016),erosion);
 return Base.rgb*(1.07+discolor)+pigment*(.054+.31*sky+.16*runoff)+bounce*.21;"""
 # Broad changes in mineral colour must survive the view across the ravine.
 # The second projection is much more anisotropic along gravity. Its G channel
 # is a periodic drainage mask, not a new high-frequency specular layer.
 elif k in masonry:
  code="""float wall=1.-saturate(abs(N.z));
 float top=smoothstep(-.09,.71,N.z);
 float exposed=smoothstep(-.78,.13,N.z);
 float bloom=Wide.r*.69+Small.r*.31;
 float runnels=.62*Small.g+.24*Wide.g+.14*Small.b;
 float stain=smoothstep(.32,.72,.54*Wide.r+.46*Wide.g);
 float tracks=smoothstep(.39,.74,runnels+.19*(stain-.5));
 float soak=saturate(.47*stain+.48*tracks*wall+.17*top+.13*(Small.b-.5));
 float crust=smoothstep(.59,.82,.54*bloom+.31*Small.b+.15*(1.-tracks));
 float colony=smoothstep(.59,.81,.42*Wide.g+.34*Small.r+.24*Small.b+.12*top);
 float lichen=colony*saturate(.23+.71*stain+.29*top)*exposed;
 float3 lime=float3(1.09,1.026,.98);
 float3 light=Base.rgb*lime*1.48;
 float3 damp=Base.rgb*float3(.34,.43,.44);
 float3 concrete=lerp(light,damp,soak);
 float3 stone=concrete+float3(.014,.016,.011)*crust*exposed;
 float3 growth=float3(.039,.053,.023)*(.36+.64*top);
 stone=lerp(stone,stone*.43+growth,lichen*.78);
 float3 r=reflect(-V,N);
 float sheen=smoothstep(-.12,.86,r.z)*(.24+.76*pow(1.-saturate(abs(dot(N,V))),3.));
 float gloss=clamp(.24+.48*tracks+.19*soak-.32*lichen-.22*crust,.05,.88);
 float3 wetSky=float3(.015,.028,.033)*sheen*gloss;
 // Protected soffits do not catch the same pale mineral wash as the rim.
 return (stone+wetSky)*lerp(.63,.97,smoothstep(-.85,.08,N.z));"""
 elif glass:
  code+="""
 float mask=1.-smoothstep(.038,.112,max(Base.x,max(Base.y,Base.z)));
 float seam=.61*Wide.r+.39*Wide.g;
 float trails=smoothstep(.38,.74,.67*Small.g+.33*seam);
 float grime=.62*smoothstep(.31,.67,seam)+.38*trails;
 float chalk=smoothstep(.63,.83,Small.r*.39+Wide.r*.61)*(1.-trails);
 float3 haze=float3(.009,.019,.021)*(.32+erosion)*(.24+wall*.29);
 float3 facade=Base.rgb*lerp(float3(1.65,1.5,1.42),float3(.35,.42,.46),grime);
 facade+=float3(.009,.010,.007)*chalk*wall;
 return lerp(Base.rgb,facade+haze*.89+bounce*.65,mask);"""
 else:code+="""
 float3 mineral=float3(.054,.063,.052)*smoothstep(.63,.91,Wide.r)*(.06+.19*sky+.11*wall);
 float3 damp=float3(.015,.034,.018)*runoff*(.25+.35*sky);
 return Base.rgb*(1.+discolor)+mineral+damp+bounce*.43;"""
 scale=.0023 if bark else .00021 if glass else .00042
 broad=f'return float2(.66*P.x+.86*P.y,P.z+.37*P.y-.27*P.x)*{scale*.292};'
 detail=f'return float2(.94*P.y-.79*P.x,P.z+.07*P.x+.063*P.y)*{scale};'
 if glass or k in masonry:
  # Project in different directions. Damp paths follow gravity on vertical faces.
  broad='return float2(.74*P.x+.94*P.y,.83*P.z+.19*P.y-.17*P.x)*'+('.000037;' if glass else '.000059;')
  detail='return float2(.85*P.y-.72*P.x,.72*P.z+.031*P.x+.02*P.y)*'+('.000116;' if glass else '.000195;')
 if k=='Atrium':
  # Reuse the anti-aliased window mask so only the surrounding frame changes.
  panel=next(v for v in (u.find_object(m,'MaterialExpressionCustom_'+str(j)) for j in range(48))
             if v and 'float grid=' in v.get_editor_property('code'))
  text=str(panel.get_editor_property('code'))
  if 'float3 surround=' not in text:
   marker='return env*.78+reflected*.74+grid*lit'
   assert marker in text
   panel.modify()
   setp(panel,code=text.replace(marker,'''float band=1.-smoothstep(.05,.29,a.y);
 float lip=lerp(band,.16,smoothstep(.19,.71,w.y));
 float3 surround=float3(.0034,.0032,.0024)*(.56+.44*sun)*(1.-grid);
 return env*(.7+.08*grid)+surround*(1.-.84*lip)+reflected*.69+grid*lit'''))
 prev=source(m,'EMISSIVE_COLOR')
 assert prev
 if str(prev.get_editor_property('desc'))=='Verdant surface wear':
  prev.modify()
  setp(prev,code=code)
  if glass or k in masonry:
   pins=list(prev.get_editor_property('inputs'))
   linked=M.get_inputs_for_material_expression(m,prev)
   assert len(pins)==len(linked)
   nodes={str(p.get_editor_property('input_name')):v for p,v in zip(pins,linked)}
   for key,uv in [('Wide',broad),('Small',detail)]:
    sample=nodes[key]
    assert isinstance(sample,u.MaterialExpressionTextureSample)
    at,=[v for v in M.get_inputs_for_material_expression(m,sample) if v]
    assert isinstance(at,u.MaterialExpressionCustom)
    at.modify()
    setp(at,code=uv)
 else:
  P=expr(m,'WorldPosition',-2150,900,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
  def sample(uv):
   at=custom(m,uv,dict(P=P),2)
   t=expr(m,'TextureSample',-1280,840,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
   assert M.connect_material_expressions(at,'',t,'UVs')
   return t
  # Independent projections. Canopy bark is metres across, towers are blocks.
  wide=sample(broad)
  small=sample(detail)
  N=expr(m,'PixelNormalWS',-1270,1240)
  V=expr(m,'CameraVectorWS',-1270,1360)
  wear=custom(m,code,dict(Base=prev,Wide=wide,Small=small,N=N,V=V))
  setp(wear,desc='Verdant surface wear')
  wire(m,wear,'EMISSIVE_COLOR')
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
if __name__=='__main__':
 for k in keys:apply(k)
