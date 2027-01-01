"""Solenne, floor 68. All positions in cm. The front follows Tideglass2 rain_garden.py."""
# A single UE game-time clock. Query earlier phases for water held on glass.
def wind(ts):
 return """
float ts="""+ts+""";
float frontAngle=ts*.0556034098;
float cover=.51+.23*cos(2.*frontAngle-.63)+.145*sin(3.*frontAngle+.68)+.088*cos(5.*frontAngle-1.2);
float gust=saturate(.48+.31*sin(.207*ts+.62)+.24*sin(.12*ts+1.3)+.17*sin(.45*ts-.7)+.09*sin(.73*ts+1.7));
float front=.38+.74*sin(frontAngle*3.-.8)+.16*cos(5.*frontAngle);
float shower=saturate(.22+.48*cover+.38*gust);
float pulse=sin(1.43*ts+.57*sin(.41*ts));
float2 drift=WindGain*float2(-.028-.078*gust,.032+(.035+.249*gust)*front+gust*.056*pulse);
"""
# UV integer is a common seed, signed quarter offsets identify the four corners.
seed="""
float2 id=round(UV);
float2 corner=2.*(UV-id);
float3 h=frac(float3(id.xyx)*float3(.1031,.11369,.13787)+float3(.13,.61,.23));
h+=dot(h,h.yzx+19.19);
h=frac((h.xxy+h.yzz)*h.zyx);
float lane=frac(h.x*17.71+h.y*6.91);
float side=step(.844,h.x);
float farBand=step(.69,h.z);
float x=lerp(92.+667.*h.y,763.+1300.*h.y,farBand);
float y=(frac(h.z*13.64+h.y*3.42)-.5)*lerp(1580.,3020.,farBand);
if(side>.5){x=-343.+h.y*452.;y=325.+h.z*832.;}
float span=lerp(856.,1440.,farBand);
float speed=485.+332.*lane;
float fall=frac(T*speed/span+h.x*15.21+h.z);
"""
# Three velocity samples integrate the travelling front between eye height and
# each streak's current altitude. Motion stays continuous across slider changes.
flight=seed+"""
float along0=(fall-.5)*span;
float dt=along0/speed;
float2 sumWind=0.;
float gustNow=0.,rainNow=0.;
[unroll] for(int sampleIndex=0;sampleIndex<3;++sampleIndex){
"""+wind('T-.00094*y-.00028*x-dt*.5*sampleIndex')+"""
 drift.y+=WindGain*.027*sin(ts*1.87+lane*12.);
 sumWind+=drift*(sampleIndex==1?4.:1.);
 if(sampleIndex==0){gustNow=gust;rainNow=shower;}
}
float gust=gustNow;
float shower=rainNow;
float2 drift=sumWind/6.;
// The strongest cells contain a mix of ordinary rain and larger, faster drops.
float heavy=smoothstep(.54,1.29,D)*(.77+.23*shower);
float sizeGain=heavy*(.46+.54*lane);
float lengthDrop=(1.+.38*sizeGain)*(5.1+6.5*lane)*(1.+.21*gust)*(1.+.49*farBand);
float along=along0+corner.y*lengthDrop;
float2 center=float2(x,y)+along*drift;
if(side>.5) center.y=max(238.,center.y);
else center.x=max(41.,center.x);
float2 across=normalize(float2(-y,x+214.));
float width=(1.+1.24*sizeGain)*(.198+.204*h.x)*(1.+.25*h.y)*(1.+1.35*farBand);
// Reserve the extra 24 columns above 100%, including at peak gusts.
float amount=id.x>=96.?saturate((D-1.)*4.):saturate(D);
float chosen=step(.0001,amount)*smoothstep(-.022,.019,amount*(.62+.42*shower)-frac(23.71*lane+1.7*h.y));
float life=(Stop<0. ? 1. : step(T-Stop,fall*span/speed))*smoothstep(0.,.09,fall)*(1.-smoothstep(.90,1.,fall));
return float3(center+across*width*corner.x*chosen*life*step(.0001,D),132.-along)-P;
"""
opacity="""
float2 v=abs(UV-round(UV))*4.;
float heavy=smoothstep(.54,1.29,D);
float profile=(1.-smoothstep(.21+.09*heavy,1.,v.x))*(1.-smoothstep(.07,1.,v.y));
return step(.0001,D)*(.021+(.217+.139*heavy)*profile)*(.72+.28*smoothstep(0.,600.,P.x));
"""

pane="""
float side=step(202.,P.y);
float2 a=float2(lerp(P.y,-P.x+373.,side),P.z);
float frame=lerp(min(abs(P.y+77.5),min(abs(P.y-198.5),abs(P.y+281.))),min(abs(P.x+139.),abs(P.x+4.)),side);
float foot=lerp(34.,33.,side);
float edge=1.-smoothstep(1.,19.,frame);
float pooling=1.-smoothstep(foot,foot+23.,a.y);
float around=saturate(edge+.74*pooling+.24*smoothstep(222.,278.,a.y));
float3 norm=lerp(float3(1,0,0),float3(0,1,0),side);
float glancing=pow(1.-saturate(abs(dot(norm,V))),3.);
float dry=.055+.17*glancing+.026*smoothstep(245.,289.,a.y);
// The 16 mm panel has two faces. Keep water on the exposed face only.
float exterior=lerp(step(2.65,P.x),step(205.24,P.y),side);
if(D<.0001 || exterior<.5)return float4(dry,0.,0.,0.);
"""+wind('T-1.25-.0011*a.x')+"""
float shear=lerp(drift.y,-drift.x,side);
float exposed=lerp(.64+.49*shower,.47+.57*saturate(.5-front*gust*WindGain),side);
float2 cloud=a*float2(.076,.038);
float patches=sin(cloud.x+.75*sin(cloud.y*1.38))+cos(cloud.y+sin(cloud.x*.73))+.51*sin(2.37*cloud.x+.71*cloud.y);
float film=smoothstep(-.98,1.58,patches);
float heavy=smoothstep(.54,1.29,D)*(.78+.22*shower);
float load=saturate((.081+.36*film+.45*around+.097*heavy)*exposed*D);
float aa=clamp(.54*length(fwidth(a)),.018,.48);
// Separate anchored beads from passing water. No scrolling or stretching the view.
float2 q=a/float2(2.81,4.17);
float3 h=frac(floor(q).xyx*float3(.1031,.11369,.13787)+float3(.43,.21,.64));
h+=dot(h,h.yzx+19.19);
h=frac((h.xxy+h.yzz)*h.zyx);
float2 b=(frac(q)-.5-(h.xy-.5)*(.73-.16*heavy))*float2(2.81,4.17);
float r=.068+(.203+.101*around)*h.y*h.y;
r*=(.85+.36*film)*(1.+heavy*(.24+.33*h.y));
b.x+=.13*r*sin(10.*b.y+h.y*31.);
b.y+=.105*r*cos(b.x*9.+h.z*7.);
float swell=.82+.18*sin(1.43*T+46.*h.x);
b.x+=b.y*shear*.32;
float rad=length(b*float2(1.1,.91-.22*h.y));
float bead=(1.-smoothstep(r*swell-aa,r*swell+aa,rad))*saturate(r/aa);
bead*=smoothstep(-.024,.035,load-h.z)*(.66+.34*smoothstep(-r,r,b.y));
// Thin winding tracks persist after the faster drop. Local drops coalesce at the head.
float lane=floor(a.x/10.67);
float seed=frac(sin(lane*23.7+.319)*483.2);
float pathY=a.y*.052+seed*31.;
float curve=.37*sin(pathY)+.153*sin(3.1*pathY+seed*3.)+.041*cos(11.8*pathY);
float across=(frac(a.x/10.67)-.19-.62*seed)*10.67-curve;
float cycle=frac(T*(.052+.092*frac(seed*11.13))+seed*17.21);
float head=285.-263.*pow(cycle,1.47);
float trail=a.y-head;
float dx=across-shear*(.68-.029*clamp(trail,-2.,18.));
float feed=saturate((load+.11)*1.75);
float on=smoothstep(-.031,.031,D*(.3+.26*exposed+.23*around)-frac(seed*39.8));
float taper=1.-smoothstep(.14,(16.+18.*seed)*(1.+.55*heavy),trail);
float clumps=.47+.38*sin(a.y*1.59+seed*33.+sin(a.y*.8))+.15*cos(5.1*a.y);
float path=1.-smoothstep(.009,(.043+.098*taper)*(1.+.42*heavy)+aa,abs(dx));
float satellites=length(float2(dx+.077*sin(pathY*19.),(frac(a.y*.32+seed)-.5)*1.76));
float pearls=(1.-smoothstep(.041,.109+aa,satellites))*smoothstep(.18,.83,clumps);

float wet=smoothstep(-.34,.12,trail)*taper*(path*(.12+.51*clumps)+.81*pearls)*(.51+.41*feed);
float drop=length(float2(dx,trail*.43));
float join=length(float2(dx+.15*sin(17.*seed),.68*(trail-.45-.41*sin(T*3.+seed*7.))));
float rivulet=1.-smoothstep(.109,.237+aa,min(drop,join*1.26)/(1.+.48*heavy));
float branchX=dx-.78*sin(seed*17.)*smoothstep(.19,6.,trail);
float branch=(1.-smoothstep(.018,.084+aa,abs(branchX)))*smoothstep(.1,1.1,trail)*(1.-smoothstep(3.,9.,trail))*step(.5,seed);
wet+=.59*branch;
float stream=on*(.48*wet+.51*rivulet+.034*path*film*clumps);
float rim=1.-smoothstep(foot,foot+1.38+sin(a.x*1.3)*.38,a.y);
float sill=rim*(.096+.064*film)+.055*edge*film;
// Lens response from the bead profile in pane space, rotated by the screen derivatives.
float2 slope=bead*clamp(b/max(.05,r),-1.,1.);
slope+=on*(rivulet*clamp(float2(dx,trail*.41)*4.3,-1.,1.)+.36*wet*float2(clamp(dx*7.,-1.,1.),.25*clumps));
float2 sx=ddx(a),sy=ddy(a);
float2 bend=float2(dot(slope,sx)/max(.025,length(sx)),dot(slope,sy)/max(.025,length(sy)));
bend*=float2(.0046,.0073)*smoothstep(.01,.36,D)*(1.-smoothstep(.22,.58,aa));
// Resolve the meniscus on close drops. Leave subpixel droplets as soft pinpoints.
float resolved=smoothstep(.94,2.12,r/max(.012,aa));
float2 unitB=b/max(.026,r*swell);
float2 direction=normalize(float2(.32+.58*h.x,1.-.4*h.z));
float litSide=dot(unitB,direction);
float ring=smoothstep(.31,.87,rad/max(.021,r*swell));
float highlight=ring*smoothstep(.25,.82,litSide);
float lower=ring*smoothstep(.23,.72,-litSide);
float shape=lerp(.78,.205+.53*highlight+.48*lower,resolved);
float coat=bead*shape+.83*stream;
float glint=lerp(.58,.052+1.49*highlight,resolved)*bead+.55*stream;
return float4(saturate(dry+coat+sill*D),bend,glint);
"""

# Preserve luminous ads and windows while changing reflected skylight on exposed surfaces.
district="""
if(length(W.xy)<1050.)return C;
float horizontal=saturate(N.z);
float ledge=1.-smoothstep(.025,.11,abs(frac(W.z*.002538+.5)-.5));
float variation=.56+.22*sin(.023*W.x+.016*W.y)+.22*cos(.046*W.y+.009*W.z);
float film=saturate((.16+.68*horizontal+.41*ledge)*(.44+.67*variation));
float grazing=pow(1.-saturate(abs(dot(V,N))),2.);
float3 sheen=float3(.058,.069,.081)*(.36+.76*grazing);
// Only reduce the cool base on dark opaque cladding and unlit panes.
 // Retain the local hue of occupied offices, signs and their bright reflections.
float peak=max(C.r,max(C.g,C.b));
float cool=smoothstep(.03,.34,(C.b-C.r)/max(.001,peak));
float shadow=1.-smoothstep(.115,.34,peak);
float neutral=dot(C,float3(.2126,.7152,.0722));
float3 graphite=neutral*float3(.99,.98,.96);
float3 finish=lerp(C,graphite,.9*shadow*cool);
float3 skyFill=min(finish,float3(.13,.21,.32));
return finish+skyFill*(Cover-.5)*(-.084)+film*((Wet-.62)*sheen-.061*Wet*skyFill);
"""
