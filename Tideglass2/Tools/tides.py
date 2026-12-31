"""Reflection, advection and breaking swell for the two contour mesh."""
from pathlib import Path
import runpy,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
try:s=runpy.run_path(str(root/'Tools/squall.py'))
finally:sys.path.pop(0)
edit=s['edit']
profile=runpy.run_path(str(root/'Tools/rollers.py'))['profile']()
# Keep the phase reference for all impacts and audio. Add an asymmetric face on approach.
def shoal(code):
 code=code[:code.index('float dist=min(')]+"""
float tide=saturate(.39+.45*sin(a)+.11*sin(b));
float dist=lerp(UV.x,UV.y,tide);
""" + s['island']['exposure'] + """// Only the mainland shelf develops an overturning lip. Keep the true
// contact distance for reflection, churning water and foam at the stack.
float stackZone=(1.-smoothstep(39.,60.,sideMetres))*smoothstep(-70.,-55.,downWave)*(1.-smoothstep(25.,45.,downWave));
float approach=(1.-lee)*(1.-stackZone);
// The two shoulders share the incoming phase. The centre takes a
// longer path, so each front turns inward as it clears the rock.
// Spread recovery over more than a wavelength to keep crests ordered.
float wrapWindow=passBy*smoothstep(-43.,-13.,downWave)*(1.-smoothstep(40.,61.,sideMetres));
"""+s['island']['delay']+"""float wrapZone=wrapWindow*releaseToBank;
float innerEdge=19.-22.*smoothstep(4.,55.,downWave);
float arm=wrapZone*smoothstep(innerEdge,innerEdge+10.,sideMetres)*smoothstep(.8,5.,min(UV.x,UV.y));
float shadow=lee*smoothstep(-7.,12.,downWave+.17*acrossWave)*(1.-smoothstep(4.,31.,sideMetres));
a-=phaseLag;
float contactPhase=a;
float incoming=stackZone*(1.-lee);
"""+code[code.index('float impact='):]
 code=edit(code,'a+=openSea*','a+=openSea*(1.-.78*max(wrapZone,incoming))*')
 code=edit(code,'float impact=1-smoothstep(.1,7.,dist);',
           'float impact=(1.-lee)*(1.-smoothstep(.1,7.,dist));')
 code=edit(code,'float2 kC=',"""
float shelf=approach*smoothstep(.29,3.9,dist)*(1.-smoothstep(10.,28.,dist));
float curl=shelf*(.42+.58*bunch);
a+=.22*curl*sin(.32*dist+.14*q.x+.37*clockSea);
float2 kC=""")
 # Behind the stack the ordinary swell grows back as the shelter fades.
 # Keep actual distance for rebound, residual foam and waterline turbulence.
 code=edit(code,'float mainHeight=lerp(.445,.19+.151*bunch,openSea);',"""
amp*=1.-.53*shadow;
float mainHeight=lerp(.445,.19+.151*bunch,lerp(openSea,1.,lee));""")
 code=edit(code,'float h=amp*',"""// Positive phase travels toward -kA. Concentrate the crest on its
// shoreward face, then pitch the top past the base and collapse in the wash.
float facePhase=-cos(a);
float rise=smoothstep(.35,1.,sin(a));
float bar=approach*smoothstep(.42,3.65,dist)*(1.-smoothstep(11.,31.,dist));
float setWave=saturate(.26+.82*bunch+.12*sin(.25*q.x-.078*q.y+.77*clockSea));
// The shoulder rises first. A second, narrower parcel runs out over
// the trough and tips downward before the bore spreads across the shelf.
float peelLine=.57*sin(.27*q.x-.067*q.y+.38*clockSea)+.43*sin(.52*q.x-.133*q.y-.42*clockSea);
float turn=1.-smoothstep(4.1,14.2,dist+1.52*peelLine);
float pitch=bar*turn*(.45+.55*smoothstep(.22,.82,setWave));
float tipPhase=facePhase+.023+.075*turn;
float lip=rise*exp2(-39.*tipPhase*tipPhase);
float liftCrest=rise*exp2(-5.1*facePhase*facePhase);
float collapse=1.-smoothstep(1.,5.85,dist);
float plunge=pitch*lip;
float toe=rise*exp2(-21.*(facePhase+.37)*(facePhase+.37));
float hook=rise*exp2(-61.*(tipPhase+.083)*(tipPhase+.083));
"""+profile+"""
// A rounded shoulder under the same displacement and shading clock.
// This lift contributes neither a plunging lip nor a foam source.
float roundCrest=max(arm,incoming*smoothstep(.3,5.,dist));
float wrapLift=roundCrest*(.39+.22*setWave)*rise*rise;
float swellFront=bar*rise*smoothstep(-.45,-.25,facePhase)*(1.-smoothstep(-.05,.18,facePhase));
float running=dot(q,float2(-.239,.369))*frequency+2.079*clockSea+.41*bend;
float reflected=.93*dist-2.74*clockSea+.67*sin(q.x*.41+.33*clockSea);
float h=amp*""")
 return edit(code,'sin(a+C1-1.57)));',"""sin(a+C1-1.57)));
h+=amp*(crestHeight+wrapLift+.063*sin(running)+impact*.14*sin(reflected));""")
wpo=shoal(s['source']('SoundHQ','WORLD_POSITION_OFFSET'))
wpo=edit(wpo,'return float3(amp*orbit',"""orbit-=100.*normalize(kA)*slide/frequency;
orbit+=float2(-2.1,3.7)*cos(running);
return float3(amp*orbit""")
sea=shoal(s['materials']['SoundHQ'])
sea=edit(sea,'float surfZone=', 'float surfZone=approach*')
sea=edit(sea,'float2 wrinkles=',"""
// Surface normal of the displaced parametric profile, including horizontal compression.
float det=ddx(q.x)*ddy(q.y)-ddx(q.y)*ddy(q.x);
// Rotate the lighting normal with the delayed front, including the sides
// where the slope changes sign. Use the same world-space Jacobian as foam.
float2 lagGradient=float2(ddx(phaseLag)*ddy(q.y)-ddy(phaseLag)*ddx(q.y),
                         ddy(phaseLag)*ddx(q.x)-ddx(phaseLag)*ddy(q.x));
slope-=(mainHeight*cos(a)+.084*cos(2.*a-1.571))*lagGradient*sign(det)/max(abs(det),.000001);
// Take the full two-dimensional slope of the bent ridge.
float2 wrapGradient=float2(ddx(wrapLift)*ddy(q.y)-ddy(wrapLift)*ddx(q.y),
                          ddy(wrapLift)*ddx(q.x)-ddx(wrapLift)*ddy(q.x));
slope+=wrapGradient*sign(det)/max(abs(det),.000001);
float2 invK=kA/dot(kA,kA);
float2 weights=float2(dot(invK,float2(ddy(q.y),-ddy(q.x))),dot(invK,float2(-ddx(q.y),ddx(q.x))))*sign(det)/max(abs(det),.000001);
float dSlide=dot(weights,float2(ddx(slide),ddy(slide)));
float grad=dot(weights,float2(ddx(crestHeight),ddy(crestHeight)));
float jac=1.-amp*length(kA)*dSlide/frequency;
slope+=grad*kA+.063*float2(-.239,.369)*frequency*cos(running);
slope+=normalize(kA)*dot(slope,normalize(kA))*(1./max(.19,abs(jac))-1.);
float2 gradUV=float2(ddx(dist)*ddy(q.y)-ddy(dist)*ddx(q.y),ddy(dist)*ddx(q.x)-ddx(dist)*ddy(q.x));
float2 away=clamp(gradUV*sign(det)/max(abs(det),.000001),-1.,1.);
slope+=impact*.091*cos(reflected)*away;
float2 wrinkles=""")
sea=edit(sea,'float2 wash=q+float2(.34*sin(a+.42*q.y),.68*cos(a)+.22*sin(b));',"""
// Advect two independent foam samples through the wave cycle and back out along the shore normal.
float2 driftFoam=away*(.57*saturate(.6+.44*sin(a-1.45))+.13*rebound);
float2 wash=q+float2(.24*sin(a+.42*q.y),.64*cos(a)+.22*sin(b))-driftFoam;
float phaseCurrent=clockSea*.237+.028*q.x;
float2 flowVec=float2(.47,1.58)+.73*away;
float2 streamA=wash+flowVec*(frac(phaseCurrent)-.5);
float2 streamB=wash+flowVec*(frac(phaseCurrent+.5)-.5);
float streamMix=abs(2.*frac(phaseCurrent)-1.);
float fizz=lerp(c.f(streamA*float2(1.55,3.51)),c.f(streamB*float2(1.55,3.51)),streamMix);
""")
sea=edit(sea,'float froth=c.f(wash*2.37+float2(.21,-.31)*T);','float froth=lerp(c.f(wash*2.37+float2(.21,-.31)*T),fizz,.62);')
sea=edit(sea,'float glint=',"""
float lipLace=smoothstep(.23,.72,.46*lace+.36*fizz+.18*froth);
float peel=approach*smoothstep(.14,.75,pitch+.56*curl+.36*(lipLace-.5));
float spilling=peel*smoothstep(.38,.85,lip+.29*liftCrest+.39*(fizz-.5));
float tumble=pitch*toe*(.29+.71*lipLace)+plunge*smoothstep(.72,1.38,1.-jac);
float wake=rise*smoothstep(-.09,.19,facePhase)*(1.-smoothstep(.29,.8,facePhase));
float washOut=impact*(.5+.5*sin(a-1.81+.28*edge))*(.33+.67*boil);
float caught=exp(-edge*.27)*(.54+.46*sin(a-1.27+.49*edge+lace));
float veil=smoothstep(.27,.62,.74*fizz+.26*boil+.19*(fine-.5)*aa);
float whitewater=saturate(.19+1.31*veil-.78*pow(saturate(1.-2.*abs(strand-.48)),4.));
float drainage=.66+.32*smoothstep(-.34,.45,h+.29*rebound-.16*edge*.1);
foam=saturate(.58*foam+ShoreFoam*(.36*exp(-edge*.241)*whitewater+.58*caught*(.24+.76*veil)+.65*spilling*whitewater));
foam*=lerp(1.,drainage,smoothstep(.48,2.4,edge));
// Let dark water show through the channels between the outer reefs.
float reach=smoothstep(49.,69.,q.x)*(1.-smoothstep(54.,81.,q.y));
float channel=smoothstep(.43,3.1,edge);
float washBands=smoothstep(.26,.74,.53*boil+.27*veil+.2*lace);
foam*=lerp(1.,lerp(.98,.23+.62*washBands,channel),reach);
col=lerp(col,float3(.058,.43,.53),.57*curl*smoothstep(.11,.62,h)*(.5+.5*rip));
// Aerated roller above a darker hollow. Keep the back of each set translucent.
col=lerp(col,float3(.015,.091,.118),saturate(.64*swellFront+.28*toe*pitch));
col+=float3(.036,.164,.175)*liftCrest*bar*(.59+.41*rip);
float shreds=smoothstep(.26,.68,.48*fizz+.32*lace+.2*froth+.17*(fine-.5)*aa);
// In crest-relative coordinates the top advects shoreward faster
// than the wave. At the foot it decelerates into streaks of backwash.
float2 forward=-normalize(kA);
float2 crossSea=float2(forward.y,-forward.x);
float2 rollerUV=float2(dot(q,crossSea),-tipPhase*6.1);
// Give the extended face extra texture length, otherwise the bubbles
// stretch into long lines when viewed under the overhanging lip.
float arc=smoothstep(-.34,.02,facePhase)+smoothstep(-.01,.35,facePhase)-1.;
float crestFlow=rollerUV.y-1.96*clockSea-1.29*pitch*arc;
float clots=c.f(float2(rollerUV.x*1.96,crestFlow*2.37)+1.14*lace);
float bubbles=c.n(float2(rollerUV.x*6.74,crestFlow*8.1)+2.2*clots);
float aeration=smoothstep(.23,.72,.54*clots+.3*bubbles+.16*fizz);
float rollBand=rise*exp2(-18.*(tipPhase+.06)*(tipPhase+.06))*pitch;
// Wave-relative space. The inner sheet runs back toward the rising lip
// while crestFlow carries foam forward over the outside. Never reverse the swell.
// Parameter samples crowd into the folded section. Match the added
// arc length so that a thin thread still reads as foam inside the curl.
float throat=smoothstep(-.285,-.081,facePhase);
float throatArc=(throat-.5)*blend1*(1.-blend4);
float drawUp=rollerUV.y+1.53*clockSea-.87*arc-1.82*throatArc;
float2 inlet=float2(rollerUV.x+.19*sin(1.27*drawUp+.81*rollerUV.x),drawUp);
float filaments=c.n(inlet*float2(2.71,.91)+.72*lace);
float swirls=c.n(inlet*float2(6.7,2.48)+1.24*filaments);
float jet=c.n(inlet*float2(15.7,6.24)+float2(swirls,filaments)*2.37);
float detailFade=1.-smoothstep(.056,.27,max(fwidth(inlet.x),fwidth(inlet.y)));
float streaks=smoothstep(.60,.84,.56*filaments+.44*swirls+.30*(jet-.5)*detailFade);
float ribs=smoothstep(.39,.78,.72*filaments+.28*swirls);
float veilGap=.044*(filaments-.5)+.063*(lace-.5)+.031*(swirls-.5);
float uFace=facePhase+veilGap;
// Shadow the underside and the water *ahead* of it. The old shadow was
// largely occluded from above. Project the toe farther out as the lip pitches.
float hollowTime=(.46*blend0+.54*blend1)*(1.-smoothstep(.11,.99,blend3));
float shelter=hollowTime*bar*smoothstep(.33,.85,sin(a))*(.56+.44*setWave);
float span=.49+.18*blend1+.052*blend2;
float toeShade=smoothstep(-span-.12,-span+.13,uFace);
// The shaded face meets the aerated lip more abruptly as it pitches.
// The same shelf weights drive the fold. Ease back into the broken wash.
// Retain a pixel footprint where the lip turns edge-on in either eye.
float lipFocus=(.46*blend0+.46*blend1+.08*blend2)*(1.-blend3);
float lipWidth=lerp(.0765,clamp(1.15*fwidth(uFace),.009,.0765),lipFocus);
float lipEdge=smoothstep(-lipWidth,lipWidth,uFace+.1285);
float barrel=shelter*toeShade*(1.-lipEdge);
float tunnel=saturate(barrel+.27*toe*pitch*(1.-blend3));
float innerRim=shelter*exp2(-(155.+740.*lipFocus)*(uFace+.132)*(uFace+.132));
foam*=1.-saturate(.98*tunnel+.59*rollBand+.28*peel*liftCrest);
float capFoam=spilling*(.18+.38*lipLace)+.32*tumble+.41*peel*wake*whitewater;
capFoam+=rollBand*(.24+1.21*aeration)+pitch*hook*(.28+.68*clots);
capFoam+=.57*bar*collapse*toe*whitewater+lipChurn*(.53+.25*ripples)*whitewater;
float frothPatch=smoothstep(.24,.76,.56*clots+.22*bubbles+.22*shreds);
capFoam*=(.16+.47*shreds+.45*frothPatch)*(1.-.91*tunnel);

float backFoam=washOut*exp(-edge*.31)*(.42+.65*veil);
foam=saturate(foam*(1.-.29*channel*bar)*(1.-.41*peel*swellFront)+ShoreFoam*(capFoam+backFoam));
// Let a little blue-green sky through the thin overhang. The eye sees
// the darkest water at the turn, edged by broken up-flow, never a black stripe.
float hollow=saturate(1.24*barrel+.35*innerRim);
float transmission=innerRim*(.26+.74*ribs);
float3 deep=col*float3(.13,.21,.24)+float3(.004,.03,.043);
deep+=float3(.014,.081,.092)*ribs*(.39+.61*filaments);
col=lerp(col,deep,hollow)+float3(.021,.216,.215)*transmission;
float trails=(.18+.82*detailFade)*streaks*(.31+.69*jet);
float feather=innerRim*(.14+.45*aeration)*(.2+.8*swirls);
foam=saturate(foam*(1.-.88*hollow)+ShoreFoam*(.28*barrel*trails+feather*(.29+.65*jet)));
// Keep the light side textured. Pull stray foam off the shaded face
// only at the turning crest, preserving the backwash and broken trails.
foam=saturate(foam*(1.+.81*lipFocus*bar*lip*(lipEdge-.72)));
// Keep a thin, broken waterline and let residual bubbles fade quickly.
// This also gates the non-crest backwash terms which use raw rock distance.
foam*=1.-lee*(.83+.17*smoothstep(.2,2.8,edge));
// Project the crest onto the fixed contour, so water offshore cannot
// light up simply because the travelling crest passes under it.
[branch] if(stackZone>0. && dist<17.){
 float foamZone=stackZone*(1.-smoothstep(13.,17.,dist));
 float normalTravel=clamp(dot(away,offshore),-.35,1.);
 float fixedDist=max(0.,.5*(UV.x+UV.y));
 float flankFlow=smoothstep(9.,25.,sideMetres);
 float angleAtRock=contactPhase-length(kA)*fixedDist*normalTravel;
 // A little extra travel around the ends after the direct strike.
 float sinceHit=(angleAtRock-1.30-.53*flankFlow)*.159154943;
 float age=frac(sinceHit);
 float exposed=1.-smoothstep(-17.,2.,downWave+fixedDist*normalTravel);
 float shoulder=smoothstep(10.,24.,sideMetres)*(1.-smoothstep(1.,18.,downWave+.17*acrossWave));
 float flow=max(exposed,shoulder);
 float pathAlong=sideMetres+downWave*.86;
 // Advect large patches along each shoulder. Finer bubbles use the
 // existing water detail, so both eyes follow the same world-space film.
 float shoalNoise=c.n(float2(.19*pathAlong-.28*clockSea,.33*fixedDist-.12*clockSea));
 float pocket=c.n(float2(.088*pathAlong-.11*clockSea,.19*fixedDist+.41*shoalNoise));
 float rippleEdge=1.43*(shoalNoise-.5)+.86*(lace-.5)+.53*(rip-.5);
 float foamRange=max(0.,edge+rippleEdge);
 float jetAge=age-.042*foamRange;
 float surgeFoam=smoothstep(0.,.055,jetAge)*(1.-smoothstep(.12,.46,jetAge));
 float burst=surgeFoam*(1.-smoothstep(.35,4.8,foamRange))*(.94*exposed+.48*shoulder);
 // Reconstruct the last three arrivals. Each patch detaches from the
 // rock, broadens and dissipates. Zero weight at both ends of the loop.
 float remnants=0.;
 [unroll] for(int waveIndex=0;waveIndex<3;waveIndex++){
  float cycles=age+waveIndex;
  float strength=.78+.22*sin((floor(sinceHit)-waveIndex)*2.39+.17*pathAlong);
  float travel=(2.7+1.76*pocket)*cycles;
  float radial=(foamRange-travel)/(.95+.57*cycles);
  float brokenPatch=smoothstep(.29,.66,.42*shoalNoise+.37*pocket+.21*lace+.26*(froth-.5)+.17*(strength-.78));
  float lifetime=smoothstep(.04,.32,cycles)*(1.-smoothstep(.45,3.,cycles));
  remnants+=strength*lifetime*exp2(-1.58*radial*radial)*(.08+.92*brokenPatch);
 }
 float frothDetail=.29+.57*whitewater+.31*threads+.19*boil;
 const float islandFoamGain=2.5;
 float aerated=islandFoamGain*ShoreFoam*saturate(amp*1.48)*frothDetail*(1.25*burst+.96*flow*remnants);
 foam=lerp(foam,saturate(foam*(1.-.81*flow)+aerated),foamZone);
}
// Broad shaded face and a narrow sky reflection distinguish the swell
// in the mist. Both follow the raised water, without whitening the lip.
float sheen=facePhase+.035+.24*(rip-.5)+.17*(swell-.5);
float waveLight=roundCrest*saturate(amp)*rise;
col*=1.-.51*waveLight*exp2(-7.*(sheen+.52)*(sheen+.52));
col+=float3(.19,.36,.40)*waveLight*exp2(-17.*sheen*sheen)*(.44+.86*lace);
float glint=""")
sea=edit(sea,'float3 dir=-normalize(V);','col*=1.-.19*hollow;\nfloat3 dir=-normalize(V);')
sea=edit(sea,'foamColor*(.52+.48*shoreShadow)','foamColor*(.61+.39*shoreShadow)*(.83+.37*veil)*(1.+.39*rollBand*(frothPatch-.57))')
spray=edit(s['materials']['SpindriftHQ'],'(.38+1.23*breakup)','(.54+1.43*breakup)')
spray=edit(spray,'1.39,2.38,elapsed','1.42,2.61,elapsed')
spray=edit(spray,'(.28+bead*.64)','(.33+bead*.69)')
spray=edit(spray,'(.69,1.04,1.23)','(.79,1.15,1.32)')
splash=edit(s['spray_wpo'],'3.45+4.15*burst','3.73+5.08*burst')
splash=edit(splash,'level*(3.1*(force-1.)+.89)','level*(3.1*(force-1.)+.89+burst*1.18*sin(1.36*min(2.31,tBreak)))')
splash=edit(splash,'.33+.84*min(tBreak,2.2)','.41+1.09*min(tBreak,2.2)')
# Both stages evaluate identical impact times at the fixed rock contact.
contact=(root/'Tools/SurfContact.usf').read_text(encoding='utf-8-sig')
rate='.67'
shared,passes=contact.split('// DISPLACE')
shared=f'const float swellRate={rate};\n'+shared
motion,color=passes.split('// SHADE')

def impact_time(code):
 # Legacy UV0 sites 15 and 16 are the two coast-facing ledges on the stack.
 # Neither intercepts the incoming crest. Skip the entire event (including
 # falling sheets and beads) in additive colour and vertex displacement.
 # UV ids are constant per triangle. The 63 traced sites use a separate path.
 code=edit(code,'float siteId=floor(UV.x);',
           'float siteId=floor(UV.x);\nif(siteId==15. || siteId==16.) return float3(0.,0.,0.);')
 # Reuse the continuous sea phase even on the original 17 sites. Only
 # impact strength repeats every 12 waves. Keep ballistic time in seconds.
 a=code.index('// Same twelve crest times')
 b=code.index('float eventId=',a)
 code=code[:a]+"""float phase=breaker.phaseAt(anchor,splashTime);
float hitTime=frac(phase)*secondsPerWave;
float age=max(0.,hitTime-.12*seed);
float force;
"""+code[b:]
 code=edit(code,'frac(phase)*4.8481368','hitTime')
 return edit(code,'hitTime-.07-.12*abs(track-1.44)-.045*sin(track*9.+eventId)',
             'hitTime-.054*abs(track-1.44)-.019*(1.+sin(track*9.+eventId))')
splash=shared+motion+'}\n'+impact_time(splash)
spray=edit(impact_time(spray),'float siteId=floor(UV.x);',shared+color+'\nfloat siteId=floor(UV.x);')
import re
def ocean_time(code):
 return re.sub(r'\bT\b',f'(T*{rate})',code)
sea,wpo=map(ocean_time,(sea,wpo))
# Fixed world-space radii from the perch keep the two eyes and adjacent patches in phase.
# No full breaker simulation on the outer skirt. Fade the last wave before flattening it.
wpo=edit(wpo,'float frequency=',"""float oceanRadius=length(q);
[branch] if(oceanRadius>=240.) return float3(0.,0.,0.);
float frequency=""")
wpo=edit(wpo,'return float3(amp*orbit,100.*(h+surge));',
         'return (1.-smoothstep(165.,240.,oceanRadius))*float3(amp*orbit,100.*(h+surge));')
# Past the mist, keep the directional horizon color without evaluating foam or waves.
mist=sea[sea.index('float3 dir=-normalize(V);'):sea.index('float transmittance=')]
sea=edit(sea,mist,'')
sea=edit(sea,'float D=length(p);','float D=length(p);\n'+mist+'[branch] if(D>=285.) return seaMist;')
sea=edit(sea,'1.-smoothstep(140.,355.,D)','(1.-smoothstep(140.,355.,D))*(1.-smoothstep(210.,285.,D))')
sea=runpy.run_path(str(root/"Tools/pixel_cost.py"))["water"](sea)
graphs={'SoundHQ':(sea,wpo),'SpindriftHQ':(spray,splash)}
