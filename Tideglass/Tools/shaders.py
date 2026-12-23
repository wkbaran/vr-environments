"""Tideglass, Unreal custom material expressions. P cm, p metres, T seconds."""
common="""
struct CoastNoise {
 float h(float2 x) {
  float3 a=frac(x.xyx*float3(.1031,.1030,.0973));
  a+=dot(a,a.yzx+33.33); return frac((a.x+a.y)*a.z);
 }
 float n(float2 x) {
  float2 i=floor(x),a=frac(x);a=a*a*(3-2*a);
  return lerp(lerp(h(i),h(i+float2(1,0)),a.x),lerp(h(i+float2(0,1)),h(i+1),a.x),a.y);
 }
 float f(float2 x) {
  float2x2 m=float2x2(1.7,1.17,-1.17,1.7);
  float s=.52*n(x); x=mul(m,x)+4.9;s+=.265*n(x); x=mul(m,x)+3.7;
  return s+.145*n(x)+.07*n(mul(m,x)+2.1);
 }
};
CoastNoise c;
float3 p=(P-float3(20000,0,-15000))*.01;
float D=length(p);
float3 fog=float3(2.09,2.79,3.54);
"""
haze="""
float cloud=c.f(p.xy*.021+p.z*.019+float2(.009*T,0));
float air=exp2(-.013*max(D-5,0)*(.79+.6*cloud));
return lerp(fog*(.79+.36*cloud),col,air);
"""
sky=common+"""
float3 d=-normalize(V);
float s=c.f(d.xy*2.2+d.z*float2(.3,1.8)+T*.002);
float g=saturate(d.z*1.37);
return lerp(fog,float3(1.08,1.86,2.69),g)*(.82+s*.43)+g*s*.57;
"""
rock=common+"""
float3 normal=normalize(cross(ddy(p),ddx(p)));normal*=sign(dot(normal,V));
float2 a=float2(p.x*.89+p.y*.68,p.z+.21*p.x-.3*p.y);
float crag=c.f(a*float2(1.4,.46));
float grain=c.f(a*9.23);
float wet=smoothstep(-10.4,-8.3,p.z+.37*grain+.16*sin(T*1.61+p.x*.81));
float green=smoothstep(.48,.81,.71*crag+.23*grain+.29*normal.z+.113*wet)*wet;
float3 col=lerp(float3(.058,.083,.105),float3(.095,.265,.123),green);
col*=(.33+.84*wet)*(.75+.6*normal.z+.23*normal.y)*(.45+1.22*crag)*(.41+grain)*(.52+UV.y);
col+=float3(.13,.19,.2)*pow(1-saturate(dot(V,normal)),4)*grain;
col+=float3(.17,.26,.27)*(1-wet)*smoothstep(.55,.9,grain);
col+=float3(.16,.25,.093)*green*smoothstep(.52,.73,grain)*saturate(.33+normal.z);
"""+haze
garden=common+"""
float3 normal=normalize(cross(ddy(p),ddx(p)));
float3 col=UV.x<4?float3(.063,.102,.063):lerp(float3(.036,.185,.102),float3(.249,.434,.104),saturate(UV.x-7));
float scatter=c.n(p.xy*3.2+p.z*.9);
col*=UV.y*(.58+abs(normal.z))*(.61+.92*scatter);
col+=float3(.083,.147,.037)*smoothstep(.83,1.1,UV.y)*scatter;
col+=float3(.16,.29,.29)*pow(1-abs(dot(normal,V)),5)*UV.y;
"""+haze
sway="""
float3 p=(P-float3(20000,0,-15000))*.01;
float w=.7*sin(dot(p.xy,float2(.41,.65))+T*1.65)+.3*sin(T*2.62+p.z);
return float3(.84,1.62,-.34)*w*smoothstep(.21,1.,UV.y);
"""
residence=common+"""
float3 N=normalize(cross(ddy(p),ddx(p)));N*=sign(dot(N,V));
int k=int(UV.x+.5);
float w=UV.y;
float3 col=float3(.057,.089,.093)*w;
if(k==1){
 float salt=c.f(float2(p.x+p.y,p.z)*5);
 col=float3(.75,1.03,1.14)*w*(.75+.24*N.z+.18*N.y)*(.75+.31*salt);
 col*=1-.18*step(.967,frac(p.z*2.4));
}
if(k==3)col=float3(.052,.165,.095)*w;
if(k==4){
 float2 a=float2(p.x*.93+p.y*.69,p.z);
 float2 b=a+.56*float2(V.y+V.x*.36,V.z);
 float seed=floor(b.x/2.9)+floor(b.y/3.8)*45;
 float light=.79+.2*sin(seed*7+T*.035);
 float blind=smoothstep(.13,.15,frac(b.y*4.9))*.18+.82;
 float drape=smoothstep(.08,.18,frac(b.x*.34));
 float lamp=exp(-11*length(float2(frac(b.x*.36)-.5,frac(b.y*.39)-.69)));
 float prop=step(.72,c.n(float2(b.x*2.2,floor(b.y*.73))))*step(frac(b.y*.73),.52);
 col=float3(5.5,1.28,.275)*light*blind*w*(.41+.62*drape)*(1-.81*prop);
 col+=float3(14,6.3,1.68)*lamp*w;
 col+=float3(.24,.36,.46)*pow(1-saturate(dot(V,N)),3);
}
if(k==5)col=float3(10,3.94,1)*w;
if(k==6)col=float3(.35,2.3,2.38)*w;
if(k==9){
 float2 wall=float2(p.x*.77+p.y*.87,p.z);
 float slat=smoothstep(.01,.065,frac(wall.x*6.2));
 float pool=.5+.5*cos(wall.x*2.7);
 col=lerp(float3(.78,.23,.085),float3(5.95,2.32,.72),pool*pool)*w*(.63+.37*slat);
}
if(k==10)col=float3(.67,.213,.071)*(.65+.5*abs(N.z))*w;
if(k==11)col=float3(20.,9.4,3.23)*w;
if(k==12)col=lerp(float3(.045,.083,.097),float3(.89,.26,.064),saturate(w*.79))*(.55+.5*N.z);
if(k==13)col=float3(1.43,.87,.42)*w;
if(p.x>115 && k==4)col*=1.57;
"""+haze
glass=common+"""
float3 N=normalize(cross(ddy(p),ddx(p)));
float fres=pow(1.-saturate(abs(dot(N,V))),3.);
float3 R=reflect(-V,N);
float cloud=c.n(R.xy*8+R.z*4+.005*T);
float edge=1-smoothstep(0.,.036,min(UV.x,1.-UV.x));
float skyLight=smoothstep(-.21,.33,R.z+.18*cloud);
return float3(.48,.78,1.02)*(.068+fres*.62+.076*edge)*(.25+skyLight)*(.53+.62*cloud);
"""
shoal="""
float shore=q.y+5-.173*q.x-1.6*sin(.19*q.x)+5.3*exp(-pow(abs((q.x-25)/16),2));
float dist=min(shore,min(length(q-float2(10,6))-2.6,length(q-float2(25,1))-4.3));
dist=min(dist,min(length(q-float2(43,16))-4.8,length(q-float2(70,11))-4.6));
dist=min(dist,min(length(q-float2(-8,9))-3.3,length(q-float2(96,31))-6.2));
dist=min(dist,min(length(q-float2(-24,22))-5.2,length(q-float2(12,8))-1.32));
float impact=1-smoothstep(.1,7.,dist);
float rebound=sin(dist*2.36-T*3.14+sin(q.x*.84)+sin(q.y*.72));
"""
waves="""
float2 q=(P.xy-float2(20000,0))*.01;
float a=dot(q,float2(.132,.44))+T*2.13+.58*sin(q.x*.31+T*.53);
float b=dot(q,float2(-.33,.721))+T*2.77+.51*sin(q.y*.65-T*.32);
float e=dot(q,float2(.69,1.03))+T*3.49;
float amp=.81+.22*sin(.17*q.x+.081*q.y+T*.54)+.13*sin(.09*q.y+T*.261);
float h=amp*(.64*sin(a)+.16*sin(2*a-1.57)+.31*sin(b)+.175*sin(e)+.088*sin(1.5*q.x+1.74*q.y+T*4.74));
"""
lift=waves+shoal+"""
float surge=impact*(.32*rebound+.26*max(0.,h));
return float3(8*cos(b),amp*(34*cos(a)+11*cos(b)),100*(h+surge));
"""
ocean=common+waves+shoal+"""
float2 drift=float2(.19*T,.94*T);
float2 st=q*float2(.86,1.3)+drift;
float swell=c.f(st*.72);
float ripples=c.f(3.7*st+float2(-T*.54,.26*T));
float3 N=normalize(cross(ddy(p),ddx(p)));N*=sign(dot(N,V));
N=normalize(N+float3((swell-.5)*.47,(ripples-.5)*.64,0));
float F=pow(1-saturate(dot(N,V)),3);
float3 col=lerp(float3(.056,.249,.284),float3(.78,1.32,1.58),F);
col+=float3(.06,.19,.23)*saturate(h+.29)*(1+swell);
col+=float3(.016,.22,.205)*impact*(.65+.45*rebound);
float turbulent=1-smoothstep(-.2,6.5,dist+3.4*(swell-.5)+1.14*sin(T*1.31+dist*.83));
float top=smoothstep(.55,1.11,h+.54*(swell-.51)+.34*(ripples-.5));
float lace=c.f(st*1.17+swell*2.3+float2(.11*T,-.3*T));
float foam=smoothstep(.47,.83,max(top,turbulent*(.79+.18*rebound))+lace*.86+ripples*.37-.56);
float runup=1.-smoothstep(.08,.78,dist-.57*h+.54*(ripples-.52));
float eddy=impact*smoothstep(.15,.0,abs(lace+.11*rebound-.52));
foam=max(foam,max(.76*runup,.53*eddy));
col=lerp(col,float3(2.16,2.94,3.24)*(.58+ripples*.69),foam);
col+=float3(.58,.29,.085)*exp(-abs(q.x-19)*.53)*saturate(1-q.y*.05)*smoothstep(.54,.82,ripples)*F;
col+=float3(.43,.58,.68)*pow(saturate(dot(N,normalize(V+float3(.37,.36,.86)))),38)*(1-foam);
"""+haze
spray=common+"""
float2 q=2*UV-1;
float a=sin(T*2.13+p.x*.132+p.y*.44+.58*sin(p.x*.31+T*.53));
float s=c.f(float2(q.x*2.5,q.y*2.4-.81*T));
float splash=smoothstep(-.7,1.,a);
float shape=saturate(1-q.x*q.x-(q.y+.77-.54*splash)*(q.y+.77-.54*splash));
return float3(1.72,2.14,2.42)*shape*shape*smoothstep(.19,.8,s)*(.09+.78*splash)*smoothstep(.0,.22,UV.y);
"""
mist=common+"""
float2 q=2*UV-1;
float n=c.f(q*float2(2.1,1.64)+p.x*.29+float2(.082*T,.03*T));
float mask=saturate(1-dot(q,q));
return fog*.34*mask*mask*smoothstep(.19,.81,n);
"""

