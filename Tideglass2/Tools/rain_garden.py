"""Verdant's delayed gust, wet film and rebound, tuned to the North Atlantic deck."""
from pathlib import Path
base=Path(__file__).parent
wet="""
float rain=1.-Dry;
float film=1.-saturate(Dry+(StartDry-Dry)*exp(-max(0.,T-SwitchTime)/(Dry>.5?12.:1.85)));
"""
wind=wet+"""
// Verdant's lagged pressure front, with Tideglass rain and breeze phases.
float ts=T-.091*p.y+.022*p.x;
float frontAngle=ts*.0556034098;
float cover=.51+.23*cos(2.*frontAngle-.63)+.145*sin(3.*frontAngle+.68)+.088*cos(5.*frontAngle-1.2);
float gust=saturate(.48+.31*sin(.207*ts+.62)+.24*sin(.12*ts+1.3)+.17*sin(.45*ts-.7)+.09*sin(.73*ts+1.7));
float front=.38+.74*sin(frontAngle*3.-.8)+.16*cos(5.*frontAngle);
float side=.25+.75*gust;
float shower=saturate(.22+.48*cover+.38*gust);
"""
perch="""
bool bead=UV.x>=7.9;
float k=round(UV.x)-8.;
float3 dr=bead?.22*float3(k==0?1.:(k==2?-1.:0.),k==1?1.:(k==3?-1.:0.),k==4?1.:(k==5?-1.:0.)):float3(0.,0.,0.);
float3 p=(P-dr-float3(20000,0,-15000))*.01;
"""+wind+"""
float drop=step(1.47,p.z);
float exposed=smoothstep(.5,2.26,p.x);
float f=smoothstep(p.x>2.01?.214:.33,p.x>2.01?.65:1.01,p.z);
float amplitude=lerp((.45+1.69*exposed)*f,Stem.x,drop);
float phase=lerp(p.y*3.1+p.x,Stem.y*6.283,drop);
float t=ts-amplitude*.126;
float wave=sin(t*1.39+phase)+.36*sin(t*2.03+phase*1.77+.62);
float swash=(.15+.31*gust)*wave+.66*gust*gust*front;
float minor=(.058+.084*gust)*cos(.86*t+2.46*phase);
float seed=dot(p,float3(5.73,2.58,3.1));
// Keep neighboring vertices phase-locked over long sessions.
float period=lerp(4.34,5.83,drop);
float cycle=frac(T/period+seed);
float age=(cycle-.78)*period;
float mass=smoothstep(.095,.763,cycle)*(1.-smoothstep(.772,.80,cycle));
float spring=sin(22.*max(0.,age))*exp(-6.*max(0.,age));
float strike=frac(T*1.57+seed+.16*sin(seed*4.7));
float tap=rain*side*exp(-7.*strike)*sin(15.*strike);
float tip=bead?1.:(UV.x>=1.?saturate(frac(UV.x)/.87):0.);
float flutter=tip*tip*side*sin(6.53*T+p.y*18.+p.z*13.);
float3 motion=amplitude*float3(-.23*swash+minor,swash,-.048*abs(swash));
motion+=exposed*tip*tip*float3(.08*flutter,.13*flutter,.21*flutter-.42*tap+film*(.23*spring-.34*mass-.13));
motion*=1.-Still;
if(!bead)return motion;
// Each bead follows its own deforming tip until release. All units are cm.
float fall=max(age,0.);
float path=490.5*fall*fall;
float limit=UV.y>.4?53.:23.;
float size=exposed*rain*smoothstep(.2,.87,film)*(.48+.61*side)*smoothstep(.31,.77,cycle)*(1.-smoothstep(limit*.68,limit,path));
return motion+float3(0.,fall*3.1*gust,-min(path,limit)-.11)+dr*(size*float3(.95,.95,1.25+smoothstep(.0,.078,fall)) -1.);
"""
def fern(noise):
 import runpy
 from pathlib import Path
 source=noise+wet+"""
if(UV.x>=7.9)return float3(.18,.37,.42);
float2 q=p.xy+p.z*float2(.48,.66);
float mottling=c.f(q*7.8);
float3 col=lerp(float3(.021,.049,.012),float3(.085,.148,.032),mottling);
if(UV.x>=1. && UV.x<6.){
 float species=floor(UV.x);
 float a=saturate(frac(UV.x)/.87),x=abs(UV.y-.5)*2.;
 float3 pigment=float3(.045,.143,.031);
 if(species==2.)pigment=float3(.016,.102,.049);
 if(species==3.)pigment=float3(.105,.159,.038);
 if(species==4.)pigment=float3(.019,.113,.067);
 if(species==5.)pigment=float3(.036,.129,.044);
 // The smallest pigment flecks average to half grey across a pixel.
 float2 cell=q*457.;
 float finest=lerp(c.n(cell),.5,smoothstep(.43,1.4,max(length(ddx(cell)),length(ddy(cell)))));
 float arc=a*(species==1.?6.:10.4)-1.61*x+.45*x*x+.085*sin(11.*a);
 float vein=abs(frac(arc)-.5);
 float aa=1.-smoothstep(.073,.47,fwidth(arc));
 float rib=1.-smoothstep(.009,.058+fwidth(x),x);
 float stress=smoothstep(.53,.88,c.n(q*18.+.31))*smoothstep(.58,1.,max(a,x));
 col=pigment*(.58+.76*mottling+.31*a+.22*finest);
 col+=float3(.075,.112,.023)*(rib*(1.-smoothstep(.035,.18,fwidth(x)))+.32*aa*(1.-smoothstep(.006,.069,vein))*(1.-x*x));
 col=lerp(col,float3(.197,.124,.026),stress*.43);
 col+=smoothstep(.88,1.,x)*float3(.019,.034,.009);
}
float exposed=smoothstep(.41,2.26,p.x);
return col*(.49+.64*Exposure.x)*(1.-.18*film*exposed);
"""
 return runpy.run_path(str(Path(__file__).with_name('pixel_cost.py')))['cached_fbm'](source)
emission=wet+"""
if(UV.x>=7.9)return float3(.93,1.74,2.04)*(.52+.71*abs(N.z));
float3 p=(P-float3(20000,0,-15000))*.01;
float exposed=smoothstep(.45,2.28,p.x);
float3 normal=N*sign(dot(N,V));
float rim=pow(1.-saturate(dot(normal,V)),3.);
float trans=saturate(dot(-V,normalize(float3(.71,.48,.54))));
float sky=exposed*lerp(.43,1.,smoothstep(1.48,2.9,p.z));
float3 glow=Diffuse*(float3(.19,.25,.32)+sky*float3(.45,.84,.63)+trans*sky*float3(.47,1.27,.19));
float catchLight=saturate(dot(normal,normalize(V+float3(.65,.54,.53))));
return glow+sky*(.26+.74*film)*float3(.1,.195,.24)*(.46*rim+.58*pow(catchLight,38.));
"""
rough=wet+"""
if(UV.x>=7.9)return .12;
float exposed=smoothstep(45.,228.,P.x-20000.);
float beading=smoothstep(.79,.985,cos(76.*UV.x+sin(33.*UV.y))*sin(43.*UV.y));
// Blend subpixel pinpoints into the film instead of turning the whole leaf matte.
float2 span=fwidth(UV)*float2(76.,43.);
beading=lerp(beading,.037,smoothstep(1.2,3.1,max(span.x,span.y)));
return .54-exposed*film*(.22+.13*beading);
"""
impulse="""
float phaseLeaf=dot(p,float3(2.73,3.68,2.01));
float cycleLeaf=frac(T/5.83+.74*phaseLeaf+.089*sin(T*.38+phaseLeaf));
float contact=frac(1.41*T+phaseLeaf+.21*sin(phaseLeaf*3.3));
float tap=rain*shower*exp(-7.*contact)*sin(15.*contact);
float since=max(0.,cycleLeaf-.78)*5.83;
float shed=sin(22.*since)*exp(-6.*since);
float load=smoothstep(.038,.77,cycleLeaf)*(1.-smoothstep(.775,.805,cycleLeaf));
float leafFall=film*(.34+shower*(.75*load-.42*shed))+.84*tap;
float subtle=1.-smoothstep(44.,120.,length(p));
"""
position="float3 p=(P-float3(20000,0,-15000))*.01;"
garden=position+wind+impulse+"""
float reach=UV.y>=8.?0.:saturate(UV.y-2.*floor(UV.y*.5));
float phase=dot(p,float3(1.9,.66,.31));
float sway=3.7*gust*gust*front+(.59+1.84*gust)*sin(ts*1.46+phase);
float flick=sin(4.13*T+phase*3.)*subtle;
return (1.-Still)*reach*reach*float3(-.31*sway,sway+.42*gust*flick,.48*gust*flick-leafFall);
"""
canopy=(base/'Original/CanopyHQ_WORLD_POSITION_OFFSET.usf').read_text().split('float a=saturate')[0]+wind+impulse+"""
float reach=UV.x<4.?0.:saturate(frac(UV.x)/.92);
float bulk=sin(ts*.837+p.x*.36+p.z*.29)+.34*sin(ts*1.37+p.y*.4);
float bow=gust*gust*front+(.16+.43*gust)*bulk;
float tip=side*sin(3.98*T+p.y*2.8+p.z*1.54)*subtle;
float crown=6.3*smoothstep(-3.,17.,p.z)*smoothstep(4.,10.,p.x);
float3 move=crown*float3(-.23*bow,bow,-.06*bow*bow);
move+=reach*float3(.49*tip,2.32*bow+.56*tip,.61*tip-leafFall);
return (1.-Still)*move;
"""
villa_motion=position+"""
[branch] if(Bend.x<.001 || p.x>110. || Still>.5)return float3(0.,0.,0.);
"""+wind+impulse+"""
float t=ts-Bend.x*.014;
float phase=frac(Bend.y)*6.2831853;
float heavy=step(1.5,Bend.y);
float sway=sin(t*.837+phase)+.34*sin(t*1.37+phase*1.54);
float wave=sin(t*1.21+phase)+.38*sin(t*2.07+phase*2.+.67);
float bow=lerp((.14+.29*gust)*wave+.52*gust*gust*front,
 .65*front*gust*gust+(.084+.31*gust)*sway,heavy);
float crosswind=(.048+.092*gust)*sin(.83*t+phase*2.41);
float3 motion=Bend.x*float3(-.23*bow+crosswind,bow,-.045*bow*bow);
float flutter=side*sin(5.38*T+phaseLeaf*3.)*subtle;
return motion+Blade.x*Blade.x*float3(-.17*flutter,.46*flutter,.51*flutter-leafFall);
"""
