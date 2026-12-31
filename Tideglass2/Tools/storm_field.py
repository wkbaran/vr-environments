"""Travelling gusts over the shelf. Seated eye height and all positions in cm."""
GUST="""
struct RainAir {
 float2 wind(float t,float y,float x){
  float s=t-.00105*y-.00018*x;
  float front=saturate(.48+.31*sin(.207*s+.62)+.24*sin(.12*s+1.3)+.17*sin(.45*s-.7)+.09*sin(.73*s+1.7));
  float pulse=smoothstep(-.48,.84,sin(1.43*s+.63*sin(.71*s))+.28*sin(2.7*s+.63));
  float gust=(.55+.45*front)*pulse;
  float eddy=sin(2.87*t-.0068*y-.0032*x+.75*sin(t*1.023+.002*y));
  return float2(-12.-gust*(139.+40.*sin(.72*s)),-18.+56.*front+gust*334.)+float2(12.,27.)*eddy;
 }
};
RainAir air;
"""
FALL=GUST+"""
// Three independently seeded sectors.
float3 q=P-float3(20000.,0.,-15000.);
float face=Sector;
float2 id=floor(C.rg*255.+.5);
float seed=dot(id,float2(.19731,.80137))+C.b*1.345+face*3.194;
float4 h=frac(seed*float4(1.28283,2.64821,5.04371,3.76537));
float speed=590.+h.z*340.;
float cycle=T*speed/1590.+frac(C.r+.318*face);
float a=frac(cycle);
float4 j=frac(h+floor(cycle)*float4(.618034,.414214,.754878,.328176));
float depth=C.b<.25?352.+j.x*1033.:(C.b<.85?1385.+j.x*1540.:2925.+j.x*3080.);
float across=(2.*j.y-1.)*depth;
float x=face==0.?depth:across;
float y=face==0.?across:face*depth;
// Anchor the paths at seated eye height so wind cannot open a hole at the sector seams.
float age=(a*1590.-780.)/speed;
float start=T-age;
float2 v0=air.wind(start,y,x);
float2 vm=air.wind(start+.5*age,y,x);
float2 v=air.wind(T,y,x);
float2 v1=air.wind(start+.25*age,y,x);
float2 v3=air.wind(start+.75*age,y,x);
float2 adv=age*(v0+4.*v1+2.*vm+4.*v3+v)/12.;
float len=(speed*.019+depth*.002)*(.67+.65*j.z);
float dz=sign(q.z)*.5*len;
// Translucent diagonals need a little more coverage in the lulls-to-gust transition.
float footprint=.00134+.00026*smoothstep(55.,270.,length(v));
float width=clamp(depth*footprint,.63,8.3)*(.9+.2*h.w);
float2 side=float2(N.y,-N.x)*(2.*UV.x-1.)*width;
float3 center=float3(float2(x,y)+adv,915.-a*1590.);
float3 pos=center+float3(side-v*(dz/speed),dz);
float phase=-1.;
float elapsed=a*1590./speed;
float alive=(DrainAge<0. || elapsed>=DrainAge)?1.:0.;
float dryEdge=max(smoothstep(293.,371.,center.x),smoothstep(322.,395.,abs(center.y)));
float edge=smoothstep(-660.,-375.,center.z)*(1.-smoothstep(650.,905.,center.z));
float pack=.5+.5*sin(.0071*center.y+.0031*center.x+.0018*center.z-2.93*T+.76*sin(T*1.13-.004*center.y));
float sparkle=smoothstep(.62,.995,.53*C.g+.29*sin(.0065*center.z+.0042*center.y+.0016*depth)+.23*pack+.12*C.r);
float energy=(.38+.84*C.g*C.g)*(.60+.80*pack+.43*sparkle);
float fade=DrainAge<0.?1.:1.-smoothstep(.12,.67,DrainAge);
// Two broad moving rain bands modulate individual streaks beyond the rail.
// Integrated drift keeps the distant wind continuous through a lull.
float farLayer=smoothstep(1385.,3500.,depth);
float tc=T-1.85*farLayer;
float drift=8.8*tc-10.8*cos(.207*tc+.62)-14.4*cos(.12*tc+1.3)-2.72*cos(.45*tc-.7)-.89*cos(.73*tc+1.7);
float laneWind=.01*(y+.23*x)-drift*(1.+.42*farLayer);
float bank=.5+.5*sin(laneWind*.24+.66*sin(.31*tc+.071*laneWind)+center.z*.001);
energy*=lerp(1.,.48+1.04*bank,smoothstep(600.,1850.,depth));
float alpha=alive*dryEdge*edge*energy*fade*lerp(.44,.13,smoothstep(670.,4350.,depth));
"""

# Density is keyed to one complete trajectory, including its splash.
def field(label,vertex):
 if label=='Rain depth layers':
  return FALL+"""
float3 local=q;
float rank=frac(h.w*13.717+h.x*7.173);
alpha*=RainAmount>0.?1.-smoothstep(RainAmount,RainAmount+.012,rank):0.;
"""
 return vertex+"""
float rank=frac(r.x*7.133+r.y*11.719+r.z*3.319);
alpha*=RainAmount>0.?1.-smoothstep(RainAmount,RainAmount+.012,rank):0.;
if(DrainAge>=0. && age<DrainAge) alpha=0.;
"""
