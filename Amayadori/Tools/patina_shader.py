"""Finish fixed indoor surfaces in room centimetres. Movable cloth uses UVs."""
import unreal as u
import json
from pathlib import Path

def finish(m,key,node,h,send,plug):
 M=u.MaterialEditingLibrary
 col=M.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
 rough=M.get_material_property_input_node(m,u.MaterialProperty.MP_ROUGHNESS)
 assert col and rough,key
 def sample(uv):
  t=u.load_asset('/Game/Amayadori/Textures/T_Walnut_C')
  s=node(m,'TextureSample',-1100,1250,texture=t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
  plug(uv,s,'UVs')
  return s
 if key=='Fabric':
  uv=node(m,'TextureCoordinate',-1660,1200,u_tiling=.77,v_tiling=.77)
  stain=sample(uv)
  send(h(m,'return C*(.979+.080*saturate(A.r*2.1));',dict(C=col,A=stain),3,1420),'BASE_COLOR')
  send(h(m,'return saturate(R+.032*(A.r*2.-.41));',dict(R=rough,A=stain),1,1630),'ROUGHNESS')
  return
 pos=node(m,'WorldPosition',-2020,1280)
 normal=node(m,'PixelNormalWS',-1740,1580)
 uv=h(m,'return float2(W.x+.46*W.z,W.y-.72*W.z)*.013;',dict(W=pos),2,1070)
 stain=sample(uv)
 common="""
 float grain=saturate(Mottle.r*2.28);
 float patch=.34+.66*grain;
 float up=smoothstep(.50,.96,N.z);
 float recess=1.-smoothstep(0.,13.,min(min(abs(W.x+460.),abs(W.x)),abs(abs(W.y)-280.)));
 float dust=up*patch*(.016+.024*recess);
 float polish=0.;
 float tint=.105*(grain-.38);
 """
 params=dict(Mottle=stain,W=pos,N=normal)
 if key in ('Charcoal','Joinery'):
  table=json.loads((Path(__file__).resolve().parents[1]/'Planning/layout.json').read_text())['coffee_table']
  params['Top']=node(m,'Constant3Vector',-1530,1810,constant=u.LinearColor(*table['center_xy'],table['top_cm'],1.))
  common+="""
   float room=step(W.x,.0)*step(-466.,W.x)*step(abs(W.y),285.);
   float floorMask=1.-smoothstep(.12,.6,abs(W.z));
   float2 edge=abs(W.xy-Top.xy)-float2(29.,62.);
   float rim=max(edge.x,edge.y);
   float table=step(rim,.2)*(1.-smoothstep(.12,2.4,abs(W.z-Top.z)));
   float aisle=(1.-smoothstep(12.,60.,abs(W.x+91.)))*(1.-recess);
   float reach=table*(1.-smoothstep(.05,3.6,abs(rim)));
   polish=patch*(.081*reach+.047*aisle*floorMask);
   dust*=room*(1.-.76*table)*(1.-.86*aisle*floorMask);
   tint=room*(tint*.71+.62*polish);
  """
 elif key in ('Brass','Metal','Pen'):
  common+='polish=.052*grain; dust*=.51; tint*=1.7;'
 elif key in ('Plaster','Shoji','Drape'):
  common+='dust*=.24; tint*=.62;'
 elif key in ('Pages','Edge','Notebook'):
  common+='dust*=.46; tint*=.75;'
 else:
  common+='polish=.034*grain*(1.-up); tint+=.041*up;'
 mask=h(m,common+'return float3(dust,polish,tint);',params,3,1840)
 send(h(m,'return lerp(C*(1.+F.z),float3(.34,.274,.201),F.x);',dict(C=col,F=mask),3,2090),'BASE_COLOR')
 send(h(m,'return saturate(R+1.85*F.x-F.y+.32*F.z);',dict(R=rough,F=mask),1,2300),'ROUGHNESS')
