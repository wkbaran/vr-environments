"""Leaf-local deformation, runoff and the wet highlight share one rain clock."""
# Exposure integrates rainfall rather than wall time. Vary the two consecutive
# filling periods and capacities without resetting the phase during a drag.
FILL="""
 float elapsed=max(0.,T-ChangedAt);
 float stopAge=Rain>0.?0.:elapsed;
 float water=Exposure+Rain*elapsed;
 float period=(2.48+3.46*frac(key*37.31))/max(.52,Shelter.x);
 float split=.38+.24*frac(key*73.7);
 float pairTime=frac(.5*water/period+frac(key*19.73));
 float span=pairTime<split?split:1.-split;
 float filled=(pairTime<split?pairTime:pairTime-split)/span;
 float age=filled*(2.*period*span)/max(.001,Rate)+stopAge;
 float capacity=.78+.22*frac(key*57.13);
 float wet=sqrt(saturate(W))*(1.-smoothstep(.12,4.4,stopAge));
"""
def bend(name,air):
 near=name in ('Shrub','Fern')
 shrub=name=='Shrub'
 broad=name=='WetSaplings'
 scale={'WetSaplings':4.65,'WetUnderwood':2.65,'Fern':3.4,'Shrub':.84}[name]
 breeze={'WetSaplings':1.1,'WetUnderwood':.72,'Fern':1.32,'Shrub':.68}[name]
 identity='frac(Blade.x+dot(Base.xy,float2(.0389,.1093)))' if near else 'Blade.x'
 code=air+'float key='+identity+';\n'+FILL
 if broad:
  code+="""
 // Project the icosphere back to the tagged blade tip. Sample the blade's
 // deformation at release, so the falling bead does not follow the recovery.
 bool drop=Tex.x>20.;
 float3 sphere=drop?float3(Tex.x-24.-.17*Rib.x,Tex.y-.23*Rib.x,Rib.x):float3(0.,0.,0.);
 float3 anchor=P-.16*sphere;
 float flight=(drop && age<.49)?age:0.;
 float t=T-flight;
 float u=saturate(Blade.y);
 float side=drop?0.:(frac(Tex.x)-.5)/.42;
 """
 else:
  code+="""
 float3 anchor=P;
 float t=T;
 float u=saturate(Blade.y);
 """
  code+='float side=Rib.x;' if near else 'float side=(frac(Tex.x)-.5)/.42;'
 code+=f"""
 float2 wind=air.wind(t-.12-.07*u,anchor.y,anchor.x)/320.;
 float wave=.013*anchor.y+.018*anchor.x+.006*anchor.z;
 float breeze=.17*sin(t*1.55+wave)+.06*sin(t*3.55+.7*wave);
 float2 drift={breeze}*(wind*(.32+.68*Rain)+float2(-.22,1.)*breeze);
 float storm=Rain>0.?Rain:W*(1.-smoothstep(.06,1.94,stopAge));
 float open=lerp(.34,1.,smoothstep(57.,120.,anchor.x))*Shelter.x;
 float close=1.-smoothstep(530.,1400.,length(anchor.xy));
 float flex=smoothstep(.12,1.,u);
 float twist=2.*frac(key*81.32)-1.;
 float reach={scale}*Rib.y*close;
 // A growing pocket cups the blade beyond its attachment. The rim turns
 // down last. Unload travels back from the tip in a single, damped lift.
 float onset=.085*(1.-u);
 float unload=smoothstep(onset,onset+.155+.115*key,age);
 float loadFraction=lerp(1.,filled*(.45+.55*filled),unload);
 """
 if broad:code+="if(drop && flight>0.)loadFraction=1.;\n"
 code+="""
 float load=capacity*wet*loadFraction*lerp(.58,1.,open);
 float bend=u*u*(.62+.38*u);
 float cup=flex*(1.-smoothstep(.68,1.,u));
 float tilt=side*(twist*.53-.21*side)*cup;
 float sag=load*(bend+.29*cup+tilt);
 // Irregular impact patches land to one side of the midrib. A shallow crease
 // travels outwards and disappears. No common spring on the branch.
 float tick=t*(1.41+1.18*frac(31.9*key))+key*21.;
 float index=floor(tick);
 float chance=frac(key*77.17+index*.618034);
 float where=.37+.46*frac(key*21.03+index*.3547);
 float edge=1.24*frac(key*41.81+index*.819)-.62;
 float dist=length(float2((u-where)*2.5,(side-edge)*.73));
 float localAge=(frac(tick)-.23*frac(key*12.91+index*.433))/
                (1.41+1.18*frac(31.9*key))-.074*dist;
 float impulse=smoothstep(0.,.03,localAge)*(1.-smoothstep(.035,.176,localAge));
 float pressure=storm*storm*open*smoothstep(.72-.58*storm,.88-.58*storm,chance);
 float tap=pressure*impulse*(1.-smoothstep(.08,1.14,dist))*smoothstep(.12,.42,u);
 float shear=load*twist*.22*bend+tap*edge*.19;
 // Heavy rain drives a second set of off-centre impacts along the outer blade.
 // Fade them in by strength. Retiming the first set would jump on a slider drag.
 float squall=smoothstep(.70,1.,storm)*smoothstep(.58,1.,Shelter.x);
 if(squall>0. && close>0.){
  float rate2=1.63+1.16*frac(key*67.19);
  float beat2=t*rate2+key*53.7;
  float n=floor(beat2);
  float force=frac(key*17.41+n*.7548777);
  float offset=frac(key*71.79+n*.414214)-.5;
  float spot=.69+.23*frac(key*14.6+n*.3137);
  float d=length(float2((u-spot)*2.25,(side-offset)*.85));
  float delay=.29*frac(n*.5711+key*13.31);
  float dt2=(frac(beat2)-delay)/rate2-.048*min(d,1.2);
  float dip=smoothstep(0.,.039,dt2)*(1.-smoothstep(.04,.188,dt2));
  float rim=smoothstep(.36,.93,u);
  float patch=(1.-smoothstep(.09,1.16,d))*smoothstep(.3,.68,u);
  float extra=open*dip*(.38*rim+.93*patch)*smoothstep(.08,.24,force)*(.63+.53*force);
  // Transmit some of the existing dimple to the tip. Keep the lower rib still.
  float push=pressure*impulse*rim*(.48+.18*chance);
  float stronger=min(1.57,1.37*tap+push+extra);
  tap=lerp(tap,stronger,squall);
  shear+=squall*(extra*offset*.23+push*edge*.12);
 }
 """
 if broad:
  code+="""
 // The eave strikes the blade centre. Keep that contact point still while
 // the outer half fills, then press a transient dimple into the blade.
 if(Shelter.y>.5){
  float hold=smoothstep(.5,.96,u);
  sag*=hold;
  shear*=hold;
  tap*=hold;
  drift*=hold;
  float i=round(Shelter.y);
  float seed=frac(i*.618034+.23);
  float interval=1.58+seed*3.15;
  float beat=t/interval+frac(i*7.7163);
  float jitter=frac(sin(floor(beat)*7.81+i*17.7)*716.);
  float since=frac(beat)*interval-.33*jitter;
  float distHit=length(float2((u-.5)*2.,side*.47));
  float dt=since-sqrt((264.5-(68.+12.*fmod(i,4.)))/490.)-.067*distHit;
  float lane=saturate(1.+(Rate-frac(i*.75487766+.39))*20.);
  if(jitter>.12 && stopAge<=since && Rate>0.)
   tap+=lane*(.7+.27*Rate)*smoothstep(0.,.043,dt)*(1.-smoothstep(.045,.23,dt))*
        (1.-smoothstep(.05,1.04,distHit));
 }
 """
 code+="""
 float down=.24*W*bend+reach*(sag+.53*tap);
 float2 lateral=drift*flex+reach*shear*float2(cos(key*39.),sin(key*39.));
 """
 if shrub:
  code+="""
 // Each shrub actor is rooted at the tip of a woody shoot or in the soil.
 // Include the wood (unweighted leaf UVs) in the same bend as its leaves.
 float shoot=frac(dot(Base,float3(.0390625,.109375,.0615234375)));
 float lever=smoothstep(0.,31.,P.z-Base.z);
 // Sample the wind once per passing shower in each patch. A mid-sweep
 // reversal affects the next shower, never a shoot already in recovery.
 float2 patchCentre=(floor(Base.xy/240.)+.5)*240.;
 float patchShift=frac(dot(patchCentre-120.,float2(.00179,.00317)));
 float sweepTime=t+patchShift;
 float eventId=floor(sweepTime/1.26);
 float startTime=eventId*1.26;
 float2 gustAir=air.wind(startTime-patchShift+.36,patchCentre.y,patchCentre.x);
 float direction=gustAir.y<0.?-1.:1.;
 float pace=frac(eventId*.381966+patchShift+.31);
 float sweepSpan=lerp(.49,.34,saturate(abs(gustAir.y)/280.))*(.91+.09*pace);
 // A slant across the bank and a small height lead put upper twigs first.
 float2 localPos=Base.xy-patchCentre;
 float crossBank=direction*localPos.y-.36*localPos.x;
 float along=saturate(.5+.5*crossBank/(64.+.34*abs(crossBank)));
 float stagger=.065*frac(shoot*43.3+eventId*.413);
 float arrival=.17*frac(eventId*.7183+patchShift+.18)+sweepSpan*along+
               .042*saturate((180.-Base.z)/100.)+stagger;
 float dt=sweepTime-startTime-arrival;
 float strength=frac(shoot*17.71+eventId*.618034);
 // Start at maximum bend with zero velocity. Lighter shoots ring faster.
 // The next two extrema are about -26% and +18% of the initial dip.
 float releaseAge=max(0.,dt-.064);
 float phase=releaseAge*lerp(22.,27.,frac(shoot*19.73));
 float spring=exp(-.27*phase)*(cos(phase)+.27*sin(phase));
 // Ease the upward overshoot only. Zero slope at 0, pi and 2*pi keeps
 // both the impact and the smaller follow-up dip at their original peaks.
 float rebound=saturate(1.-abs(phase*.318309886-1.));
 spring+=.17*smoothstep(0.,1.,rebound);
 // Latest onset (.17 + .49 + .042 + .065) plus .48 s recovery fits in 1.26 s.
 float press=smoothstep(0.,.064,dt)*spring*(1.-smoothstep(.35,.48,dt));
 float exposed=lerp(.34,1.,smoothstep(57.,120.,Base.x));
 float hit=storm*exposed*smoothstep(.78-.53*storm,.94-.53*storm,strength);
 float nod=lever*close*hit*press*(.69+.82*strength);
 float lean=frac(shoot*67.31)-.5;
 down=.39*down+nod;
 lateral=drift*lever+.14*lateral+nod*(.33*wind+float2(.24*lean,.55*lean));
 """
 if name=='Fern':code+="down=min(down,max(0.,(P.z-Base.z)*.72));\n"
 if broad:
  code+="""
 if(drop){
  float hanging=smoothstep(.68,1.,filled);
  float active=flight>0.?1.:hanging;
  float radius=(.16+.095*capacity)*active*wet;
  float fall=490.5*flight*flight;
  radius*=1.-smoothstep(max(0.,anchor.z-down-21.),max(1.,anchor.z-down-13.),fall);
  float lengthZ=1.22+.6*active+min(3.1,flight*13.);
  float3 shape=sphere*radius*float3(1.,1.,lengthZ);
  lateral+=flight*(wind*14.+float2(.9,twist*3.));
  return float3(lateral,-down-fall-1.42*radius)+shape-.16*sphere;
 }
 """
 return code+'return float3(lateral,-down);'

def glint():
 return """
 float key=Blade.x;
 """+FILL+"""
 // Small skylight reflections travel with the water on the upper blade.
 if(Tex.x>20.){
  float rim=pow(1.-saturate(abs(dot(N,V))),2.);
  float cap=pow(saturate(dot(r,normalize(float3(.19,-.35,.92)))),6.);
  return float3(.54,.78,.89)*(.09+.24*rim+.54*cap);
 }
 float across=(frac(Tex.x)-.5)/.42;
 float pos=.39+.56*smoothstep(.29,.946,filled);
 float path=.24*sin(6.*pos+key*31.)*(1.-pos);
 float2 delta=float2((across-path)*.34,Tex.y-pos);
 float blur=clamp(length(fwidth(delta)),.003,.085);
 float rad=length(delta);
 float bead=(1.-smoothstep(.006,.014+blur,rad))*smoothstep(.05,.38,filled);
 float trail=(1.-smoothstep(.001,.005+blur,abs(delta.x)))*smoothstep(0.,.16,-delta.y)*
             (1.-smoothstep(.18,.4,-delta.y))*smoothstep(.44,.9,filled);
 sky+=float3(.49,.77,.95)*wet*Rib.y*(.36*bead+.058*trail)*(1.-smoothstep(.013,.078,blur));
 """
