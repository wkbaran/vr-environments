"""Project both reflections into the perch, correcting for its gently curved ceiling."""
PROJECT="""
float3 start=P-float3(20000.,0.,-15000.);
float3 origin=float3(-24.1,4.85,51.);
float3 boxMin=float3(-327.,-311.,4.);
float3 boxMax=float3(285.,311.,329.);
float3 towards=step(0.,R);
float3 safeDir=(2.*towards-1.)*max(abs(R),.00001);
float3 t=(lerp(boxMin,boxMax,towards)-start)/safeDir;
float2 roof=start.xy+min(t.z,600.)*R.xy;
float soffit=329.-30.*pow(abs(roof.y)/312.,2.)+4.5*sin(.0065*roof.x);
if(R.z>0.)t.z=(soffit-start.z)/safeDir.z;
float3 hit=start+min(t.x,min(t.y,t.z))*R;
float lip=288.-30.*pow(abs(hit.y)/312.,2.)-56.*(1.-smoothstep(64.,238.,abs(hit.y)));
float outside=max(smoothstep(lip-8.,lip+10.,hit.x),smoothstep(284.,311.,abs(hit.y)));
outside*=smoothstep(78.,106.,hit.z);
return normalize(lerp(normalize(hit-origin),R,outside));
"""
# Solenne/Tools/finishes68.py. Project in centimetres so the flecks remain
# the same size around the spout, small cups, lid and broad belly.
GLAZE="""
// Tideglass2 speckled celadon
float3 q=P-float3(20000.,0.,-14955.);
float2 uv=float2(dot(q.xy,float2(.8,.57)),q.z);
float cloud=sin(dot(q,float3(.81,.55,.57)))+.61*sin(q.z*2.83+cos(q.y*1.67));
float3 tile=q*4.13;
float3 h=frac(floor(tile)*float3(.1031,.11369,.13787));
h+=dot(h,h.yzx+19.19);
h=frac((h.xxy+h.yzz)*h.zyx);
float grain=length(frac(tile)-(.25+.5*h));
float pixel=max(length(ddx(q)),length(ddy(q)));
float fleck=(1.-smoothstep(.064,.245,grain))*step(.75,h.z)*(1.-smoothstep(.085,.27,pixel));
float band=sin(uv.y*13.6+.27*sin(uv.x*.91))*(1.-smoothstep(.064,.28,fwidth(q.z)));
"""
BASE=GLAZE+"""
float2 a=q.xy-float2(-25.7,11.8),b=q.xy-float2(-22.5,-2.1);
float r=sqrt(min(dot(a,a),dot(b,b)));
float lip=(1.-smoothstep(.055,.34,abs(q.z-7.4)))*(1.-smoothstep(4.3,4.6,r));
float3 dye=lerp(float3(.119,.262,.216),float3(.245,.52,.445),smoothstep(1.1,5.9,q.z));
return (dye+lip*float3(.16,.12,.085))*(1.+.045*cloud+.018*band-.49*fleck);
"""
ROUGH=GLAZE+"""
float under=.288+.021*sin(q.z*5.37+sin(q.y*1.1))+.019*cos(q.x*3.+q.y*1.4);
return clamp(.37+.027*cloud+.022*band+.088*fleck+.12*(under-.28),.29,.5);
"""
RAY="float3 R=reflect(-normalize(V),normalize(N));"
GLOW=GLAZE+RAY+"""
float edge=pow(1.-saturate(dot(normalize(N),normalize(V))),3.);
float lamp=pow(saturate(dot(R,normalize(float3(-28.,30.,21.)-q))),52.);
float fire=pow(saturate(dot(R,normalize(float3(79.,189.,23.)-q))),35.);
float3 soft=min(max(Env,0.),3.2)*(.09+.285*edge);
float3 local=LampGain*lamp*float3(.28,.164,.058)+Burner*fire*float3(.24,.085,.016);
float3 ambient=float3(.13,.29,.255)*(.63+.37*saturate(N.z))*(.66+.34*LampGain);
return (ambient+soft+local)*(.97+.041*cloud+.014*band-.35*fleck);
"""
