"""Weighted fronds, shrubs and attached runoff in the two exterior planters."""
FILL="""
 float elapsed=max(0.,T-ChangedAt);
 float stopAge=Rain>0.?0.:elapsed;
 float water=Exposure+Rain*elapsed;
 float period=(2.48+3.46*frac(key*37.31))/max(.52,shelter);
 float split=.38+.24*frac(key*73.7);
 float pairTime=frac(.5*water/period+frac(key*19.73));
 float span=pairTime<split?split:1.-split;
 float filled=(pairTime<split?pairTime:pairTime-split)/span;
 float age=filled*(2.*period*span)/max(.001,Rate)+stopAge;
 float capacity=.78+.22*frac(key*57.13);
 float wet=sqrt(saturate(W))*(1.-smoothstep(.12,4.4,stopAge));
"""

def offset(key,storm):
 drop=key=='TipRain'
 code="""
 float3 P=Loc;
 float2 baseXY=round(Base.xy);
 float isFern="""+('1.' if key=='FernWild' else '0.')+""";
 float distToEye=length(P-Eye);
 float close=(1.-smoothstep(410.,580.,distToEye))*(1.-smoothstep(340.,460.,length(Base)));
 """
 if drop:
  code="""
 float j=round(UV.x);
 float3 offset=float3(j==0?.215:(j==2?-.215:0.),j==1?.215:(j==3?-.215:0.),j==4?.29:(j==5?-.29:0.));
 float3 P=Loc-offset;
 float2 baseXY=Planter;
 float isFern=Rib.y<0.?1.:0.;
 float distToEye=length(P-Eye);
 float close=1.-smoothstep(410.,580.,distToEye);
 """
 else:
  code+=storm('T-P.y*.00091+P.x*.00022')+"""
 // Distant vegetation keeps the inexpensive wind path.
 float s=saturate((P.z-Base.z)*.013);
 float a=P.y*.014+P.x*.018;
 float sway=gust*(1.5+3.3*sin(3.*frontAngle-.8))+(.65+2.76*gust)*sin(T*1.55+a);
 float3 distant=s*s*float3(-.22*sway,sway,-.11*abs(sway)-W*.94);
 if(close<.001)return distant;
 """
 code+="""
 // Quantised planter origins keep the attached drop and leaf clocks identical.
 float key=frac(Blade.x+dot(baseXY,float2(.0390625,.109375)));
 float u=saturate(Blade.y);
 float side=Rib.x;
 float height=P.z-(baseXY.y>140.?28.4:33.5);
 float shelter=lerp(.57,1.,smoothstep(3.,17.,height));
 float open=shelter;
 """+FILL
 code+=("float flight=age<.34?age:0.;" if drop else "float flight=0.;")
 code+="""
 float t=T-flight;
 float flex=smoothstep(.09,1.,u);
 float twist=2.*frac(key*81.32)-1.;
 float storm=Rain>0.?Rain:W*(1.-smoothstep(.02,.34,stopAge));
 float reach=lerp(1.19,3.65,isFern)*abs(Rib.y);
 // A growing pocket cups the blade beyond its attachment. The rim turns
 // down last. Unload travels back from the tip in a single, damped lift.
 float onset=.085*(1.-u);
 float unload=smoothstep(onset,onset+.155+.115*key,age);
 float loadFraction=lerp(1.,filled*(.45+.55*filled),unload);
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
 float heavyImpacts=smoothstep(.70,1.,storm)*smoothstep(.58,1.,shelter);
 if(heavyImpacts>0. && close>0.){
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
  tap=lerp(tap,stronger,heavyImpacts);
  shear+=heavyImpacts*(extra*offset*.23+push*edge*.12);
 }

 """
 if drop:code+="if(flight>0.)sag=capacity*wet*lerp(.58,1.,open)*(bend+.29*cup+tilt);"
 # Evaluate a detached bead at its release time, independent of leaf recovery.
 code+="{"+storm('t-P.y*.00091+P.x*.00022')+"""
 float phase=P.y*.014+P.x*.018;
 float f=t-.00091*P.y+.00022*P.x-.11;
 float burst=smoothstep(-.48,.84,sin(1.43*f+.63*sin(.71*f))+.28*sin(2.7*f+.63));
 float wind=(.68*gust+.65*burst*(.48+.52*gust))*(.38+.74*sin(3.*frontAngle-.8)+.16*cos(5.*frontAngle));
 float air=3.2*wind+(.56+2.35*gust)*sin(t*1.55+phase)+.44*sin(t*3.9+.8*phase);
 float gustFlex=lerp(.64*smoothstep(0.,29.,height),.84*flex,isFern);
 float2 lateral=air*gustFlex*float2(-.22,1.)+reach*shear*float2(cos(key*39.),sin(key*39.));
 float down=gustFlex*(.095*abs(air)+.43*W)+reach*(sag+.63*tap);
 down=min(down,max(0.,height*.76));
 float3 shift=float3(lateral,-down);
 """
 if drop:
  code+="""
 float fall=490.5*flight*flight;
 float travel=UV.y*64.;
 float radius=wet*(flight>0.?1.:smoothstep(.72,1.,filled))*(1.-smoothstep(.78*travel,travel,fall));
 radius*=1.-smoothstep(360.,510.,distToEye);
 float3 stretch=float3(.87,.87,1.08+.76*smoothstep(0.,.12,flight));
 return shift+float3(0.,flight*wind*4.,-min(fall,travel)-.18)+offset*(radius*stretch-1.);}
 """
 else:code+="return lerp(distant,shift,close);}"
 return code
