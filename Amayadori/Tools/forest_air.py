"""Shared air field in cm/s, adapted from RainCity2 and Tideglass2 for cedar shelter."""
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

# Paths baked in throughfall_mesh. UV1 is constant across both ribbons, UV2
# holds the hit heights in metres. Negative source height marks an open gap.
FALL=GUST+"""
float2 id=Seeds;
bool caught=Path.y>0.;
float top=abs(Path.y)*100.;
float depth=top-Path.x*100.;
float speed=590.+340.*frac(id.y*8.71);
float flight=caught?sqrt(depth/490.5):depth/speed;
float period=flight+(caught?.51+2.52*frac(id.x*18.71):.035);
float t=frac(Clock/period+id.x)*period;
float d=caught?490.5*t*t:t*speed;
float vz=caught?981.*t:speed;
float dz=(Tex.y-.5)*max(.65,vz*.019*(.65+.6*frac(id.y*47.)));
float side=2.*frac(.25+Tex.x*.5)-1.;
float2 edge=(Tex.x>1.5?float2(side,0.):float2(0.,side))*.4;
float2 anchor=P.xy-edge;
float time=caught?t:(d-top+130.)/speed;
float2 v0=air.wind(Clock-time,anchor.y,anchor.x);
float2 vm=air.wind(Clock-time*.5,anchor.y,anchor.x);
float2 v=air.wind(Clock,anchor.y,anchor.x);
float cover=caught?.11:.51;
float2 adv=cover*time*(v0+4.*vm+v)/6.;
float width=clamp(.00067*length(anchor)+.22,.34,.98)*(caught?1.12:.82);
float2 xy=max(float2(111.,-5000.),anchor+adv-cover*v*dz/max(100.,vz));
return float3(xy+edge*width*2.5,top-d+dz)-P;
"""
LIGHT="""
bool caught=Path.y>0.;
float top=abs(Path.y)*100.;
float depth=top-Path.x*100.;
float speed=590.+340.*frac(Seeds.y*8.71);
float flight=caught?sqrt(depth/490.5):depth/speed;
float period=flight+(caught?.51+2.52*frac(Seeds.x*18.71):.035);
float tick=Clock/period+Seeds.x;
float t=frac(tick)*period;
float delay=caught?.38+2.12*frac(Seeds.y*19.7):0.;
float lane=frac(Seeds.x*13.14+Seeds.y*7.985);
float keep=saturate((RainDensity-lane)*48.+.5)*saturate(RainDensity*80.);
float event=frac(floor(tick)*.618+Seeds.y*17.11);
float gust=.5+.5*sin(1.43*(Clock-t-.00105*P.y-.00018*P.x));
if(caught && event>.58+.35*gust)keep=0.;
if((StopAt>=0. && age>t+delay)||DryStart>.5)keep=0.;
float f=1.-smoothstep(flight-.045,flight,t);
f*=smoothstep(0.,caught?.064:.025,t)*smoothstep(110.,122.,P.x);
float shine=.76+.36*Seeds.y+.22*event;
float stripe=1.-abs(frac(Tex.x*.5+.25)*4.-2.);
return keep*f*shine*saturate(stripe)*(1.-abs(2.*Tex.y-1.))*(caught?.68:.52);
"""
