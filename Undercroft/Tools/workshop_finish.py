"""Undercroft surface finishes. Mesh UVs for repeatable detail, cm for fixed contacts."""
from pathlib import Path
import runpy

# A contact from the side of a hot tip, a shorter nick, and a few pinpricks.
# Restrict both the heat tint and the change in sheen to the top of the green mat.
scorch="""
float2 q=P.xy-float2(-413.6,-359.5);
float aa=min(.32,.42*length(fwidth(q)));
if(abs(P.z-86.4)>.06 || any(abs(q)>float2(7.,5.)))return float3(0.,0.,0.);
float2 a=float2(.906*q.x-.423*q.y,.423*q.x+.906*q.y);
float x=clamp(a.x,-1.57,.83);
float d=length(a-float2(x,.055*x*x))-(.144+.038*x);
float2 b=q-float2(3.67,1.04);
float2 dir=float2(.708,-.706);
d=min(d,length(b-dir*clamp(dot(b,dir),-.52,.35))-.095);
d=min(d,min(length(q-float2(-2.9,1.56))-.128,length(q-float2(-2.42,2.14))-.06));
d=min(d,length(q-float2(2.75,-.92))-.087);
d+=.036*(.5-R.r)+.015*sin(23.*q.x+12.*q.y);
float coal=1.-smoothstep(-.055-aa,.057+aa,d);
float toast=1.-smoothstep(-.012-aa,.342+aa,d);
float rim=1.-smoothstep(.014,.084+aa,abs(d-.074));
return float3(coal,toast,rim)*saturate(1.4-aa*4.);
"""
mat="""
float3 c=lerp(C,C*float3(.70,.31,.18)+float3(.053,.012,.002),.78*Heat.y);
c=lerp(c,float3(.007,.005,.004),.94*Heat.x);
return c+float3(.025,.012,.003)*Heat.z;
"""
# Floor strips are 30 cm apart. The end joints in the short return are offset.
boards="""
float2 id=floor(float2((2.5-P.x)/163.,(P.y+420.)/30.));
float key=frac(dot(id,float2(.38197,.72361))+.14*id.x*id.y);
float edge=abs(frac((P.y+420.)/30.)-.5);
float floorFace=step(abs(P.z),.08)*step(P.x,.01)*step(-820.,P.x)*step(abs(P.y+15.),405.);
return float3(key,floorFace,smoothstep(.456,.498,edge));
"""
wood="""
float3 c=C*(.76+clamp(1.75*G.r,.08,.46));
float3 timber=lerp(float3(.46,.40,.366),float3(.62,.606,.55),B.x);
c*=lerp(float3(1.,1.,1.),timber*(1.-.20*B.z),B.y);
// Lighter rubbed arris along the front of the bench and under the user's wrists.
if(abs(P.z-85.7)<.06 && abs(P.x+433.3)<153. && abs(P.y+380.1)<36.1){
 float wear=(1.-smoothstep(.16,1.58,abs(P.y+344.1)))*(.31+.69*exp(-abs(P.x+430.)*.024));
 c*=1.+wear*float3(.34,.42,.43);
 float2 a=P.xy-float2(-386.7,-351.8);
 float d=abs(a.y+.263*a.x+.015*a.x*a.x)+max(0.,abs(a.x)-2.31);
 float aa=min(.21,.39*length(fwidth(a)));
 c*=1.+.42*(1.-smoothstep(.0,.047+aa,d))*saturate(1.-4.*aa);
}
return c;
"""
# Fine fibres and orange peel use object UVs, including when a pillow is carried.
sheen="""
float grazing=1.-saturate(abs(dot(N,V)));
return C*(float3(.043,.068,.118)+.144*grazing*grazing*(.43+R.r)) + float3(.001,.003,.007);
"""
if not globals().get('library_only'):
 runpy.run_path(str(Path(__file__).with_name('surfaces.py')),init_globals={'subset':{
  'Steel','Timber','Stone','Skin','Rust','Wet','Linen','Petrol','Pillow','Rug','Twill','Muslin',
  'Pot','Metal','Glaze','Enamel','Paper','Concrete','Brick','Seal','Dark','Leaf','Guard','Tea'}})
