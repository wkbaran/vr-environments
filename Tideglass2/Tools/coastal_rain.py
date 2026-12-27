"""Verdant monsoon adapted to Tideglass2. No sheet geometry or distance veils.
Lengths are cm. Keep the storm pressure and gust phases in rain_garden.py.
The same vertex calculation feeds WPO and UV1. Only coverage runs per pixel.
"""
from pathlib import Path
import runpy
source=Path(__file__).parent
garden=runpy.run_path(str(source/'rain_garden.py'))
front= garden['wind'].split('float frontAngle=',1)[1]
def weather(time):
    return 'float ts='+time+';\nfloat frontAngle='+front

# Each old mesh has pairs of crossed quads. The two constant face normals
# distinguish independent streaks. No noise based on interpolated positions.
seed="""
float3 key=float3(round(255.*C.rg),round(255.*C.b)+37.*step(.5,abs(N.x)));
float3 r=frac(key*float3(.1031,.11369,.13787)+float3(.13,.61,.23));
r+=dot(r,r.yzx+19.19);
r=frac((r.xxy+r.yzz)*r.zyx);
float lane=frac(r.x*17.71+r.y*6.91);
float3 local=P-float3(20000.,0.,-15000.);
float2 v=UV-.5;
"""
streak=seed+"""
// Use the original 4200 quads. Concentrate the short drops at 3-11m.
// Wind translates both ends and tilts the streak in the direction of fall.
float nearBand=1.-step(.75,C.b);
float span=lerp(1810.,828.,nearBand);
float x=lerp(1120.+2740.*r.y,306.+793.*r.y,nearBand);
float y=(r.z-.5)*(nearBand>.5?2010.:5470.);
bool flank=(r.x<.21 && nearBand>.5);
if(flank){ x=-410.+r.y*710.; y=sign(y+.001)*(366.+642.*abs(2.*r.z-1.)); }
"""+weather('T-.45-.00091*y+.00022*x')+"""
float z=frac(r.z*11.12+r.x-T*(489.+304.*lane)/span);
float wind=(.026+.207*gust)*front+.022*sin(ts*1.87+lane*3.);
float2 drift=float2(-.30*wind,wind);
float lengthDrop=(10.8+6.2*lane)*(1.+.21*gust)*(1.38-.38*nearBand);
float along=(.5-z)*span+v.y*lengthDrop;
float2 center=float2(x,y)+drift*along;
// Keep all drops beyond the overhang, even in the peak gust.
if(flank)center.y=sign(y)*max(322.,abs(center.y));
else center.x=max(291.,center.x);
float2 across=normalize(float2(-y,x+175.));
float width=(.25+.24*r.x)*(1.+.23*r.y)*(1.8-.8*nearBand);
float3 pos=float3(center+across*width*v.x,131.-along);
float drive=lerp(.32,1.12,shower);
float keep=smoothstep(-.036,.021,drive-frac(lane*23.71+r.y*2.));
float life=smoothstep(.025,.15,z)*(1.-smoothstep(.82,.985,z));
float alpha=keep*life*(.151+.169*lane)*(.65+.45*shower)*(.56+.44*nearBand);
float phase=-1.;
"""

# Same curved edge as soffit.py, including the projecting stone cap.
roof="""
float t=smoothstep(64.,238.,abs(y));
float lip=288.-30.*(y/312.)*(y/312.)-56.*(1.-t)+4.9;
float height=336.-30.*(y/312.)*(y/312.)+4.5*sin(lip*.0065)+12.4;
"""
eave=seed+"""
// Outboard corners and side drips fall beyond the glass, into open air.
float sgn=r.z>.5?1.:-1.;
bool lateral=r.x<.63;
float y=lateral?sgn*311.5:sgn*(158.+139.*r.y);
"""+roof+"""
float x=lateral?-325.+547.*r.y:lip;
if(lateral)height=318.+4.5*sin(.0065*x);
"""+weather('T-3.15-.0016*y')+"""
float run=1.68+1.97*r.x;
float cycle=T/run+r.z*7.;
float age=frac(cycle)*run;
float keep=smoothstep(-.052,.038,.21+.76*shower-frac(lane+floor(cycle)*.618034));
float fall=max(0.,age-.18);
float drag=(.27+.73*gust)*front;
float2 drift=float2(-4.*drag,19.*drag);
float2 across=lateral?float2(1.,0.):float2(0.,1.);
float u=fall+v.y*.014;
float3 pos=float3(float2(x,y)+across*v.x*(.30+.23*r.y)+drift*u*u,
 height-.41-490.*u*u-1.38*v.y);
float alpha=keep*.33*smoothstep(0.,.14,age)*(1.-smoothstep(.93,1.18,age));
float phase=-1.;
"""
catch=seed+"""
// One quad is successively a pendant drop, a falling drop and its impact.
// The flight terminates on the 8.5 cm channel from perch.py. Never spawn
// a second, unrelated ring or draw splashes through the dry timber floor.
float y=(r.z-.5)*277.;
"""+roof+weather('T-2.72-.0016*y')+"""
float run=2.62+2.91*r.x;
float cycle=T/run+r.y*7.;
float age=frac(cycle)*run;
float keep=smoothstep(-.058,.042,.135+.69*shower-frac(lane+floor(cycle)*.618034));
float dropH=height-4.68;
float flight=sqrt(dropH/490.);
float fall=age-.19;
float phase=(fall-flight)/.49;
float contact=ts-(fall-flight);
float hitGust=saturate(.48+.31*sin(.207*contact+.62)+.24*sin(.12*contact+1.3)
                      +.17*sin(.45*contact-.7)+.09*sin(.73*contact+1.7));
float angle=contact*.0556034098;
float targetY=y+hitGust*(.38+.74*sin(angle*3.-.8)+.16*cos(5.*angle))*6.7;
float targetX=259.25-25.*(targetY/252.)*(targetY/252.);
float3 pos;
float alpha;
if(phase<0.){
 float f=saturate((max(0.,fall)+.013*v.y)/flight);
 float z=height-.44-dropH*f*f-(1.-f)*v.y*1.42;
 pos=float3(lerp(lip,targetX,f),lerp(y,targetY,f*f)+v.x*(.28+.22*r.y),max(4.68,z));
 alpha=keep*(.39+.15*lane)*smoothstep(.0,.15,age);
}else{
 pos=float3(targetX,targetY,4.68)+float3(v*7.2,0.);
 alpha=keep*.47*(1.-smoothstep(.0,.94,phase));
}
"""
coverage="""
float2 d=UV*2.-1.;
float edge=saturate(1.-abs(d.x));
return saturate(State.x)*saturate(1.-abs(d.y))*sqrt(edge);
"""
impact="""
float2 d=UV*2.-1.;
float radius=length(d);
float a=State.y;
float w=max(.053,.5*fwidth(radius));
if(a<0.)return saturate(State.x)*saturate(1.-abs(d.y))*sqrt(saturate(1.-abs(d.x)));
float wave=(radius-.83*sqrt(saturate(a)))/w;
float rebound=exp(-16.*radius*radius-17.*a);
return saturate(State.x)*(exp(-wave*wave)*min(1.,.074/w)+rebound);
"""
materials=[
 ('Rain depth layers','SilverRain',streak,coverage,'return float3(.39,.57,.69);'),
 ('Canopy edge drips','EaveDrops',eave,coverage,'return float3(.53,.68,.75);'),
 ('Rain impact rings','RainImpactRings',catch,impact,'return float3(.62,.78,.84);')]


# Additive safety glass. Preserve its existing reflections and keep the
# drop field locked to the physical pane as the head moves. CPD 8..10
# use the same transition as the nearby ferns, including a saved dry start.
pane="""
// Rain on exposed glass
float3 rel=P-float3(20000.,0.,-15000.);
float sidePane=step(238.,abs(rel.y))*step(rel.x,239.);
float alongPane=lerp(rel.y,sign(rel.y)*(246.5+239.-rel.x),sidePane);
float2 q=float2(alongPane,105.-rel.z);
float px=max(.018,length(fwidth(q))*.52);
float age=Dry>.5?max(0.,T-SwitchTime):0.;
float damp=1.-saturate(Dry+(StartDry-Dry)*exp(-max(0.,T-SwitchTime)/(Dry>.5?12.:1.85)));
float shelter=lerp(.33+.67*smoothstep(-188.,202.,rel.x),1.,1.-sidePane);
float3 glassRain=0.;
[branch] if(damp>.01 && px<.51){
 float clockWet=T-age;
"""+weather('clockWet-2.75-.0019*q.x')+"""
 float exposed=(.48+.66*shower)*shelter;
 float lane=floor(q.x/10.);
 float seed=frac(sin(lane*37.71+1.3)*1837.27);
 float run=10.+12.*seed;
 float cycle=(clockWet)/run+seed*7.;
 float stamp=floor(cycle);
 float t=frac(cycle)+age/run;
 float nonce=frac(sin(stamp+lane*105.9)*3845.);
 float x0=lane*10.+1.3+nonce*7.4;
 float drift=.31*sin(stamp*.61+seed*2.5);
 float path=x0+drift*smoothstep(5.,87.,q.y)+.31*sin(.31*q.y+lane)+.12*sin(.87*q.y+seed*19.);
 float dx=q.x-path;
 float start=3.+nonce*38.;
 float fall=saturate((t-.21)*1.55);
 float head=start+(101.-start)*(.46*fall+.54*fall*fall)+.63*sin(fall*31.+seed)*fall;
 float behind=head-q.y;
 float trail=smoothstep(0.,3.,q.y-start)*smoothstep(-.2,1.,behind)*(1.-smoothstep(4.,61.,behind));
 float pathMask=1.-smoothstep(.10,.46+px,abs(dx));
 // Thin lanes and smaller beads. Dry paths retain the original drainage clock.
 float laneWet=saturate(1.+(exposed-frac(lane*.75487766+.39))*20.);
 float wet=(1.-smoothstep(12.,31.,age))*laneWet;
 float rivulet=trail*(1.-smoothstep(.026,.071+px,abs(dx)))*wet;
 float shade=0.;
 [unroll] for(int i=0;i<3;i++){
  float spacing=i==0?2.23:.94;
  float2 g=q/spacing+float(i)*8.65;
  float2 id=floor(g);
  float3 rnd=frac(float3(id.xyx)*float3(.1031,.11369,.13787));
  rnd+=dot(rnd,rnd.yzx+19.19);
  rnd=frac((rnd.xxy+rnd.yzz)*rnd.zyx);
  float2 v=(frac(g)-.17-.66*rnd.xy)*spacing;
  float radius=(i==0?.054+.094*rnd.z:.028+.045*rnd.z);
  float vis=smoothstep(.21,.4,rnd.z)*smoothstep(2.,37.,q.y+10.*rnd.y);
  float life=frac((clockWet)*(.018+.034*rnd.x)+rnd.y);
  radius*=.52+.48*smoothstep(0.,.7,life);
  vis*=smoothstep(0.,.16,life)*(1.-smoothstep(.91,1.,life));
  vis*=1.-smoothstep(3.+20.*rnd.x,12.+21.*rnd.x,age);
  vis*=saturate(1.+(exposed-frac(rnd.x*7.31+rnd.y*17.47))*20.);
  vis*=1.-pathMask*trail*laneWet;
  if(i==2){
   radius=.267*(.3+.7*smoothstep(0.,.22,t));
   v=float2(dx,-behind/(1.+fall*.85));
   vis=smoothstep(.01,.12,t)*(1.-smoothstep(.84,.97,t))*wet;
  }else v.y*=.86;
  float d=length(v);
  float coverage=(1.-smoothstep(max(0.,radius-.64*px),radius+.66*px,d))*saturate(radius/px);
  float2 n=v/max(radius,.01);
  float glint=exp(-dot(n+float2(.32,.43),n+float2(.32,.43))*14.);
  float rim=exp(-pow(abs(length(n)-.74)*4.,2.))*smoothstep(-.23,.61,n.y);
  float a=coverage*vis;
  shade+=a*(.004+.63*glint+.21*rim);
 }
 float sill=smoothstep(91.,95.,q.y);
 float fire=exp(-.011*length(rel.xy-float2(79.,189.))-.02*abs(rel.z-65.));
 float3 tint=lerp(float3(.46,.68,.81),float3(1.13,.48,.096),fire);
 glassRain=tint*(.91*shade+.056*rivulet+.0016*sill*exposed)
   *damp*(1.-smoothstep(.19,.51,px));
}
"""
# The open catchment tracks the same delayed gust as the falling drops.
gutter=weather('T-3.2-.0016*(P.y)')+"""
float rain=saturate(RainAmount);
float ripple=sin(142*UV.x-3.7*T+sin(UV.x*53+T)*1.6)*sin(37*UV.y+5*T);
float sheen=smoothstep(.47,.98,.5+.5*ripple)*rain*(.53+.81*shower);
return float3(.042,.061,.067)*(.7+.51*rain)+float3(.15,.22,.25)*sheen*.3;
"""
