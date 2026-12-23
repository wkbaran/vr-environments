"""Atmosphere shared between the sea, sky and distant coastal surfaces."""
from shaders import common, waves, shoal, residence, haze
air="""
float3 dir=-normalize(V);
float bloomPath=pow(saturate(dot(dir.xy,float2(.806,.592))),13.);
float bank=c.f(p.xy*.028+p.z*.016+float2(.008*T,0));
float spume=(1.-smoothstep(-10.,2.,p.z))*(.24+.76*bank);
float3 scatter=lerp(float3(.92,1.49,2.03),float3(3.68,2.54,1.54),bloomPath*.84);
float islandAir=smoothstep(78.,103.,p.y)*(1.-smoothstep(34.,45.,length(p.xy-float2(39.,128.))));
float airWeight=lerp(.32,1.,smoothstep(174.,310.,D));
float depth=exp2(-max(D-3.,0.)*(.0046+.005*bank+.0073*spume)*lerp(airWeight,.39,islandAir));
return lerp(scatter*(.72+.5*bank),col,depth);
"""
sky=common+"""
float3 ray=-normalize(V);
float3 lightDir=normalize(float3(.806,.592,.093));
float az=dot(ray.xy,lightDir.xy);
float shine=pow(saturate(dot(ray,lightDir)),26.);
float z=max(0.,ray.z);
float2 position=ray.xy/(.16+z)*float2(1.1,.84)+float2(T*.004,-T*.001);
float upper=c.f(position*1.7+4.);
float bank=c.f(position*2.6+upper*1.72);
float detail=c.f(position*10.2+bank*2.+T*.004);
float veil=c.f(float2(ray.x*6.+ray.y*2.+T*.007,ray.z*39.)+detail*.97);
float cloud=smoothstep(.26,.74,.57*bank+.25*detail+.34*upper+.24*z-.26*shine+.22*veil-.17);
float3 bright=lerp(float3(1.2,2.26,3.57),float3(4.9,3.22,1.86),shine);
float3 storm=lerp(float3(.19,.35,.57),float3(1.08,1.58,1.87),saturate(1.17-1.45*bank+.4*detail));
float3 sky=lerp(bright,storm,cloud);
sky+=float3(2.2,1.12,.44)*shine*(1.1-cloud)*(.64+detail);
sky+=float3(8.4,4.6,2.2)*exp(-length(ray-lightDir)*39.)*smoothstep(.2,.65,veil);
float3 horizonColor=lerp(float3(.94,1.48,2.01),float3(3.12,2.29,1.61),pow(saturate(dot(ray.xy,float2(.806,.592))),13.));
return lerp(horizonColor,sky*(1.-.17*smoothstep(.5,.68,veil)),1.-exp(-max(0.,ray.z)*15.));
"""
rock=common.replace('float f(float2 x)',"""
 float volume(float3 q) {
  float z=floor(q.z);float t=frac(q.z);t=t*t*(3.-2.*t);
  float2 off=float2(37.,17.);
  return lerp(n(q.xy+z*off),n(q.xy+(z+1.)*off),t);
 }
 float f(float2 x)""")+"""
float3 n=normalize(SlopeNormal);n*=sign(dot(n,V));
// Interpolate between decorrelated lattice slices along the third axis.
float3 r=p*float3(.68,.68,.94);
float warp=.59*c.volume(r)+.28*c.volume(2.27*r)+.13*c.volume(4.34*r);
r+=.73*warp;
float fault=.55*c.volume(r*2.64)+.31*c.volume(r*5.1)+.14*c.volume(r*10.5);
float pixel=max(length(ddx(p)),length(ddy(p)));
float grit=c.volume(p*16.8);
float grain=lerp(.5,grit,1.-smoothstep(.018,.12,pixel));
float chips=lerp(.5,c.volume(p*69.),1.-smoothstep(.003,.028,pixel));
float wet=smoothstep(-10.85,-8.1,p.z+.64*grain+.13*sin(T*1.61+p.x*.81));
float sprayBand=1.-smoothstep(-9.3,-5.,p.z);
float patch=.57*warp+.32*fault+.24*grain+.12*chips;
// Water gathers in fissures. Keep coverage low on exposed walls.
float tufts=lerp(.5,c.volume(p*43.+warp*1.65),1.-smoothstep(.009,.061,pixel));
float tips=lerp(.5,c.volume(p*288.),1.-smoothstep(.001,.008,pixel));
float velvet=.54*tufts+.31*tips+.15*grain;
float shelf=c.volume(p*float3(.17,.15,.32)+.23*warp);
float moss=smoothstep(.26,.81,.46*shelf+.19*warp+.07*velvet+.31*n.z+.15*sprayBand)*smoothstep(-10.88,-9.67,p.z+grain*.43);
float band=p.z*1.67+p.x*.23-p.y*.14+.41*warp+.08*fault;
float jointMask=(1.-smoothstep(.01,.085+pixel,abs(frac(band)-.5)))*(1.-smoothstep(.03,.32,pixel));
float3 stone=lerp(float3(.071,.092,.108),float3(.197,.222,.222),.55*shelf+.45*fault)*(1.-.24*jointMask);
float3 carpet=lerp(float3(.021,.058,.033),float3(.098,.175,.069),.4*velvet+.6*shelf);
carpet*=.94+.12*tips;
float3 col=lerp(stone,carpet,moss)*(.54+.46*wet)*(.82+.24*grain+.12*chips);
// Wet run-up fades into the exposed stone as the water falls away.
float arrival=dot(p.xy,float2(.042,.166))+T*1.296+.20*sin(p.x*.059+.11*T);
float swash=.445*sin(arrival)+.042*sin(2.*arrival-1.571)+.117*sin(dot(p.xy,float2(-.078,.257))+1.623*T);
float runup=p.z+11.-swash-.33*max(0.,sin(arrival-.48))-.26*(warp-.5);
float bubbles=c.f(p.xy*3.6+p.z*1.3+float2(.27,-.32)*T);
float washMask=(1.-smoothstep(-.16,.54,runup+.33*(grain-.5)))*smoothstep(.28,.75,bubbles+.19*(grain-.5));
col=lerp(col,float3(.44,.72,.78)*(.65+.56*grain),washMask*.84);
// Eroded bedding planes and seams on the offshore stack.
if(p.y>90.){
 float strata=p.z*.94+.127*p.x-.081*p.y+.23*warp+.06*fault;
 float joint=abs(frac(strata)-.5);
 float crack=1.-smoothstep(.016,.074+pixel*.15,joint);
 float ledge=smoothstep(.23,.33,frac(strata))*(1.-smoothstep(.34,.46,frac(strata)));
 col*=1.+(.14*ledge-.31*crack+.28*(warp-.5))*(1.-moss);
 col+=float3(.047,.044,.037)*smoothstep(.5,.79,fault)*(1.-moss);
}
float3 nn=normalize(n+float3(.19*(grain-.5),.22*(chips-.5),.28*(fault-.5))+moss*float3(tufts-.5,tips-.5,0.)*.19);
float light=saturate(dot(normalize(float3(.46,.76,.47)),nn))*Exposure.y;
col*=float3(.62,.88,1.17)*(.16+.89*Exposure.x)+float3(.85,.71,.59)*light;
col+=float3(.26,.36,.44)*pow(saturate(1-dot(V,nn)),4.)*(.13+.76*Exposure.x)*grain*(1.-.8*moss);
col+=float3(.06,.094,.109)*(1.-wet)*(.38+.62*grain);
// The closest outcrop has two distinct contact arcs. Compute run-up on real rock.
float2 shoreR=p.xy-float2(10.,6.);
if(dot(shoreR,shoreR)<20.25 && p.z< -7.6){
 float localAngle=atan2(shoreR.y,-shoreR.x);
 float2 splashList[2]={float2(7.01,6.6),float2(10.7,8.85)};
 float film=0.,damp=0.;
 [unroll] for(int j=0;j<2;j++){
  float2 anchor=splashList[j];
  float playhead=frac(T/58.1776417)*58.1776417;
  float first=(1.5707963-dot(anchor,float2(.042,.166)))/1.296;
  float cycle=floor((playhead-first+.31)/4.8481368);
  float eta=first+4.8481368*cycle;
  float loopEta=first+4.8481368*(cycle-12.*floor(cycle/12.));
  eta-=.2*sin(anchor.x*.059+.11*loopEta)/1.296;
  float phase=cycle+(playhead-eta)/4.8481368;
  float eventId=floor(phase)-12.*floor(phase/12.);
  float punch=.56+.31*sin(2.094395*eventId+1.72*j)+.115*cos(eventId*1.047198+j);
  float burst=smoothstep(.26,.88,punch);
  float delta=abs(localAngle-(j==0?-.08:1.58));
  float coverage=(1.-smoothstep(.48,1.23,delta))*(1.-smoothstep(3.55,4.46,length(shoreR)));
  float t=frac(phase)*4.8481368-.21*delta;
  float z=p.z+11.;
  float3 fluid=float3(p.xy*3.4,z*2.3+2.3*t)+float3(eventId,.13*t,.0);
  float flow=c.volume(fluid*.68+.97*warp);
  float strands=c.volume(fluid*float3(4.,4.,1.42)+1.76*flow);
  float filmGrain=c.volume(fluid*6.4+strands);
  float peak=.67+1.24*burst;
  float up=smoothstep(-.04,.44,t);
  float down=smoothstep(.46,1.81,t);
  float front=.32+up*peak-down*(peak+.57);
  float fuzz=.18*(grain-.5)+.32*(strands-.5)+.63*(flow-.5)+.18*(filmGrain-.5);
  float foam=1.-smoothstep(-.42,.19,z-front+fuzz);
  float toe=1.-smoothstep(.01,.24,abs(z-front+fuzz));
  float lace=smoothstep(.25+.18*down,.79,.45*flow+.26*strands+.18*bubbles+.11*filmGrain);
  float fade=up*(1.-smoothstep(1.3,2.48,t));
  film=max(film,coverage*fade*saturate(foam*(.12+.81*lace)+.27*toe*lace));
  damp=max(damp,up*coverage*(1.-smoothstep(1.36,4.29,t))*(1.-smoothstep(.1,.45,z-peak+fuzz)));
 }
 col*=1.-.37*damp;
 col+=float3(.07,.14,.175)*damp*(.3+.7*grain)*pow(1.-saturate(dot(nn,V)),2.);
 col=lerp(col,float3(.56,.88,1.01)*(.38+.67*bubbles+.26*grain),film);
}
"""+air
habitat=residence.removesuffix(haze)+"""
float skyOcclusion=saturate(Exposure.x);
float sunVis=saturate(Exposure.y);
float3 key=normalize(float3(.46,.76,.47));
float facing=saturate(dot(N,key));
float3 baseLight=float3(.52,.74,1.)*(.084+skyOcclusion*skyOcclusion*.99)*(.52+.48*saturate(N.z+.68));
float3 direct=float3(1.25,1.01,.79)*sunVis*facing;
float age=c.f(float2(p.x-p.y*.42,p.z)*1.23);
float2 uvWall=float2(abs(N.x)>.69?p.y:p.x,p.z);
float2 roomUV=float2(p.x*.79+p.y*.58,p.z);
float poolLight=pow(saturate(.5+.5*cos(roomUV.x*2.41+.55*sin(p.z*2.))),3.);
if(k==1 || k==2 || k==3 || k==10 || k==6){
 float salt=c.f(uvWall*float2(23.,2.7));
 float seam=abs(frac(uvWall.x*.37)-.5);
 float join=smoothstep(.002,.013+fwidth(seam),seam);
 if(k==1)col=lerp(float3(.34,.401,.435),float3(.72,.76,.73),.55*age+.45*salt)*w;
 if(k==2 || k==6)col=float3(.034,.044,.052)*w;
 if(k==10)col=float3(.28,.119,.046)*w*(.52+.86*salt);
 // Recessed panel returns, fasteners, vents and mineral runoff.
 float2 shell=abs(N.z)>.68?p.xy:uvWall;
 float farWing=step(58.,p.x);
 float tier=floor((p.z+.16)/3.43);
 float2 panelSize=float2(1.62+.67*farWing+.31*step(.5,frac(tier*.41)),.61+.18*farWing);
 float2 plateUV=(shell+float2(.36*tier,.09))/panelSize;
 float2 cell=floor(plateUV);
 float2 local=frac(plateUV)*panelSize;
 float2 rim=min(local,panelSize-local);
 float gap=min(rim.x,rim.y);
 float footprint=clamp(max(length(ddx(p)),length(ddy(p))),.002,.18);
 float id=c.h(cell+31.2);
 float recess=1.-smoothstep(.002,.012+.54*footprint,gap);
 float reveal=1.-smoothstep(.004,.027+footprint,abs(gap-.021));
 float pin=1.-smoothstep(.005,.011+footprint,length(rim-float2(.052,.049)));
 float grime=c.f(float2(shell.x*9.,shell.y*.73)+id*.34);
 float trail=smoothstep(.5,.78,grime)*exp(-2.9*(panelSize.y-local.y));
 float patina=saturate(.11*age+.24*trail+.14*exp(-gap*17.)*salt);
 float clarity=1.-smoothstep(.025,.128,footprint);
 col*=lerp(.89,1.09,id)*lerp(float3(1,1,1),float3(.23,.41,.34),patina);
 col*=1.+clarity*(.19*reveal-.76*recess-.64*pin);
 col+=float3(.082,.063,.043)*trail*salt;
 if(k==1 && abs(N.z)<.55 && id>.78){
  float2 vent=abs(local-float2(.31,.18))-float2(.176,.058);
  float mask=1.-smoothstep(.0,.009+footprint,length(max(vent,0.)));
  float slat=.5+.5*cos(local.y*237.);
  col*=1.-mask*clarity*(.87-.39*slat);
 }
 col*=.85+.15*join;
 col*=baseLight+direct;
 float edge=pow(saturate(1.-dot(N,V)),4.);
 col+=float3(.18,.29,.38)*edge*skyOcclusion*skyOcclusion;
 col+=float3(.37,.106,.025)*(.13+.87*poolLight)*saturate(-N.z)*(.84-.67*skyOcclusion);
}
if(k==5)col*=.36;
if(k==4)col*=.32+.59*poolLight;
if(k==9)col*=float3(1.,.74,.54)*(.34+1.04*poolLight);
if(k==11)col*=float3(1.,.76,.47);
if(k==12 || k==13)col*=.42+.69*poolLight;
"""+air
def leaves(old):
 old=old.replace('float vein=1-smoothstep(.016,.045,across);',"""
 // Reconstruct the local axes of each leaf from its texture coordinates.
 float3 dxL=ddx(p),dyL=ddy(p);
 float2 ds=ddx(UV),dt=ddy(UV);
 float orient=sign(ds.x*dt.y-ds.y*dt.x);
 float3 Uaxis=(dxL*dt.y-dyL*ds.y)*orient;
 float3 Waxis=(dyL*ds.x-dxL*dt.x)*orient;
 Uaxis*=rsqrt(max(1e-14,dot(Uaxis,Uaxis)));
 Waxis*=rsqrt(max(1e-14,dot(Waxis,Waxis)));
 float sideL=clamp(UV.y*2.-1.,-1.,1.);
 float vein=1.-smoothstep(.012,.042+fwidth(sideL),across);
 float arc=along*8.7-1.57*across+.47*across*across+.13*sin(along*9.);
 float curl=.39*sideL+.14*sin(4.6*along+sideL*2.)+.11*sign(sideL)*vein;
 float ridge=sin(arc*6.283)*.088*(1.-smoothstep(.09,.49,fwidth(arc)));
 float pores=(fine-.5)*(1.-smoothstep(.003,.018,length(dxL)));
 n=normalize(n+Waxis*(curl+.18*pores)+Uaxis*(.51*(along-.39)+ridge+.12*pores));
 """).replace('along*10.5-across*1.9','arc').replace('aa*(.55*vein+.17*branches)','aa*(.78*vein+.36*branches)').replace('.2+.60*m+.15*speck','.11+.65*m+.24*speck').replace('.79+.25*sqrt(saturate(1-across))+.12*fine*aa','.67+.46*sqrt(saturate(1-across))+.22*fine*aa')
 return old.removesuffix(haze)+"""
float3 key=normalize(float3(.46,.76,.47));
float back=pow(saturate(dot(-V,key)),3.);
float light=Exposure.y*(.08+.92*abs(dot(key,n)))*smoothstep(.12,.74,Exposure.x+.17);
col*=float3(.43,.73,1.04)*(.114+1.21*Exposure.x*Exposure.x)+float3(1.24,1.13,.73)*light;
if(UV.x>4.){
 float facing=pow(saturate(dot(n,normalize(key+V))),14.);
 col+=float3(.23,.32,.28)*facing*Exposure.y+float3(.21,.27,.04)*back*light;
 col+=float3(.04,.079,.10)*pow(saturate(1-dot(V,n)),3.)*Exposure.x;
 float3 H=normalize(V+key);
 float wetGloss=pow(saturate(dot(H,n)),68.);
 col+=float3(.24,.34,.41)*wetGloss*(.22+.78*Exposure.x);
 col+=float3(.045,.094,.016)*saturate(-dot(n,key))*Exposure.x;
}
"""+air

# Broad, slow ocean swell. Shared phase and wavevectors for displacement and shading.
def rolling_swell(shore):
 return """
float2 q=(P.xy-float2(20000,0))*.01;
float frequency=36.7/clamp(SwellSpacingMetres,12.,95.);
float clockSea=T*clamp(SwellSpeed,.05,2.)*sqrt(frequency);
float2 kA=float2(.042,.166)*frequency;
float2 kB=float2(-.078,.257)*frequency;
float a=dot(q,kA)+clockSea*1.296+.20*sin(q.x*.059+.11*T);
float b=dot(q,kB)+clockSea*1.623+.16*sin(q.y*.08-.15*T);
""" +shore.replace('2.36-T*3.14','1.34-T*1.59')+"""
// Fade the secondary trains in offshore, retaining the timed impact at the rocks.
float openSea=smoothstep(1.5,19.,dist);
float2 drift=q*frequency;
float groupPhase=dot(drift,float2(.065,.049))+.223*clockSea;
float crossPhase=dot(drift,float2(-.093,.028))+.164*clockSea;
float bunch=.5+.27*sin(groupPhase)+.23*cos(crossPhase);
float bend=sin(.104*drift.x-.038*drift.y+.314*clockSea);
a+=openSea*(.83*bend+.48*sin(crossPhase));
float2 kC=float2(.103,.096)*frequency;
float2 kD=float2(-.164,.084)*frequency;
float2 kE=float2(.018,.313)*frequency;
float C1=dot(q,kC)+clockSea*1.176+.79;
float D1=dot(q,kD)+clockSea*1.344+2.18;
float E1=dot(q,kE)+clockSea*1.754+.36*bend;
float amp=clamp(SwellHeight,0.,1.75)*lerp(.84+.11*sin(.051*q.x+.038*q.y+T*.21)+.09*sin(.042*q.y+T*.157),.54+.52*bunch,openSea);
float mainHeight=lerp(.445,.19+.151*bunch,openSea);
float sideHeight=lerp(.117,.072,openSea);
float crossHeight=.14-.065*bunch;
float h=amp*(mainHeight*sin(a)+.042*sin(2.*a-1.571)+sideHeight*sin(b)
 +openSea*(.143*sin(C1)+crossHeight*sin(D1)+.048*sin(E1)+.024*sin(a+C1-1.57)));
float surge=impact*(.157*rebound+.14*max(0.,h));
float2 orbit=float2(5.*cos(a)-2.*cos(b),21.*cos(a)+4.*cos(b));
orbit+=openSea*(float2(7.,6.)*cos(C1)+float2(-4.,2.)*cos(D1)-float2(2.,9.)*cos(a));
return float3(amp*orbit,100.*(h+surge));
"""

def ocean(lift):
 return common+lift[:lift.index('float surge=')]+"""
float2 path=q*float2(.36,.89)+float2(.045*T,.38*T);
float swell=c.f(path*.61);
float rip=c.f(path*3.32+float2(-.27*T,.09*T));
float lace=c.f(path*1.53+swell*2.5+float2(.11*T,-.3*T));
float fine=c.n(q*float2(24.,51.)+float2(-1.2*T,2.3*T));
float aa=1-smoothstep(.016,.18,max(fwidth(q.x),fwidth(q.y)));
float2 slope=(mainHeight*cos(a)+.084*cos(2.*a-1.571))*kA+sideHeight*cos(b)*kB;
slope+=openSea*(.143*cos(C1)*kC+crossHeight*cos(D1)*kD+.048*cos(E1)*kE+.024*cos(a+C1-1.57)*(kA+kC));
float3 N=normalize(float3(-slope*amp+float2(swell-.5,rip-.5)*(.135+.16*impact)+float2(rip-fine,fine-.5)*aa*.052,1.));
float3 R=reflect(-V,N);
float F=.036+.964*pow(1-saturate(dot(N,V)),4.2);
float gloss=pow(saturate(dot(R.xy,float2(.806,.592))),16.);
float3 sky=lerp(float3(.24,.63,1.04),float3(.085,.29,.49),saturate(R.z*1.7));
sky=lerp(sky,float3(4.35,2.85,1.55),gloss*exp(-abs(R.z-.1)*3.7));
float shoreShadow=smoothstep(.4,15.,shore+2.2*swell);
float cliff=(1.-smoothstep(-.08,.11,R.y+.11+.18*(rip-.5)))*(1.-shoreShadow*.94);
sky=lerp(sky,float3(.036,.086,.093),cliff);
float3 col=lerp(float3(.014,.066,.149),float3(.034,.34,.449),saturate(.27+.48*h+.54*impact+.27*(swell-.5)));
col=lerp(col,sky,F)*(.55+.45*shoreShadow);
float sun=pow(saturate(dot(R,normalize(float3(.806,.592,.093)))),210.);
col+=float3(2.27,1.48,.84)*sun*(.41+1.32*rip);
// The cliff-side water reflects shaded stone and sky.
// Residual bubbles and streaks spread back out as the swell drains.
float pulse=smoothstep(-.28,.48,h+.14*rebound);
float2 wash=q+float2(.34*sin(a+.42*q.y),.68*cos(a)+.22*sin(b));
float2 eddy=float2(c.n(wash*.91+T*.13),c.n(wash*1.32-T*.16))-.5;
wash+=.82*eddy;
float froth=c.f(wash*2.37+float2(.21,-.31)*T);
float strand=c.f(wash*float2(3.16,1.42)+eddy*2.1+float2(.12,.38)*T);
float edge=max(0.,dist+.92*(swell-.5)+.49*(froth-.5)-.54*h);
float churn=exp(-edge*(1.2-.67*pulse));
float backwash=exp(-edge*.39)*(.68+.32*cos(1.82*edge+T*1.296+3.1*lace));
float cellular=abs(strand-.5+.23*(froth-.5));
float threads=1.-smoothstep(.009,.064+.04*(1.-aa),cellular);
float broken=smoothstep(.29,.75,.64*froth+.36*lace+.26*(fine-.5)*aa+.22*(pulse-.5));
float foam=saturate((churn*(.18+.65*broken+.19*pulse)+backwash*(.25*broken+.53*threads)*(.41+rip))*ShoreFoam);
col=lerp(col,float3(.082,.32,.32)*(.73+.41*rip),.49*churn);
float3 foamColor=lerp(float3(.39,.74,.83),float3(1.95,2.52,2.71),saturate(.17+.36*pulse+.52*froth+.21*(fine-.5)*aa));
col=lerp(col,foamColor*(.52+.48*shoreShadow),foam);
float3 dir=-normalize(V);
float warm=pow(saturate(dot(dir.xy,float2(.806,.592))),13.);
float3 seaMist=lerp(float3(.94,1.48,2.01),float3(3.12,2.29,1.61),warm);
float transmittance=exp2(-max(0.,D-5.)*(.004+.0018*swell))*(1.-smoothstep(140.,355.,D));
return lerp(seaMist,col,transmittance);
"""

# The directional light points down and toward yaw -23, from behind the right shoulder.
def offshore_light(code):
 return code.replace('.806,.592,.093','-.9205,.3907,.404').replace('.806,.592','-.9205,.3907').replace('.46,.76,.47','-.9205,.3907,.404')
sky=offshore_light(sky)
def coastal_film(code):
 # Match each wash to its nearest contact patch. Only shade the winning one.
 import shorebreak as sb
 patches=[]
 for k,band in enumerate(sb.bands[2:],2):
  x,y=sb.sites[k]
  points=band[8::16]
  distance="dot(d0,d0)"
  block="{float2 d0=p.xy-float2(%s,%s);"%points[0]
  for i,point in enumerate(points[1:],1):
   block+=f"float2 d{i}=p.xy-float2({point[0]},{point[1]});"
   distance=f"min({distance},dot(d{i},d{i}))"
  patches.append(block+f"float metric={distance};if(metric<best){{best=metric;indexHit={k}.;sourceHit=float2({x},{y});}}}}")
 start=code.index('// The closest outcrop')
 end=code.index('float3 dir=-normalize(V);',start)
 base=code[start:end]
 tail=base[base.index('  float playhead='):]
 tail=tail[:tail.index('  float delta=')]+"""
  float delta=sqrt(best)*.33;
  float coverage=1.-smoothstep(1.18,3.21,sqrt(best));
 """+tail[tail.index('  float t=frac(phase)'):]
 extra="""
 else if(p.z < -7.6 && p.z > -12.6){
  float best=10.31,indexHit=0.;
  float2 sourceHit=float2(0.,0.);
 """+"".join(patches)+"""
  float film=0.,damp=0.;
  [branch] if(indexHit>1.){
   float j=indexHit;
   float2 anchor=sourceHit;
 """+tail
 return code[:end]+extra+code[end:]
rock=coastal_film(rock)
rock=offshore_light(rock)
habitat=offshore_light(habitat)
