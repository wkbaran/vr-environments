"""Resolution-independent PBR detail and time-varying effects for the new perch.

These HLSL strings are used by the Unreal material builder and standalone shader
compiler. World positions are Unreal centimetres; the shading coordinates below
are metres, so grain and weave retain physical scale in VR.
"""
from shaders import common, haze, rock, garden, ocean

# Soft occlusion from the fixed pieces, in metres. Loose pillows are excluded.
contact="""
float3 pos=(WorldPoint-float3(20000,0,-15000))*.01;
float2 q=pos.xy;
float ao=1.;
if(abs(pos.z-.045)<.018){
 float2 s=q-float2(-1.95,.05);
 float2 d=abs(float2(dot(s,float2(.951,.309)),dot(s,float2(-.309,.951))))-float2(.43,.72);
 float2 a=abs(q-float2(.06,-1.94))-.31;
 float2 b=abs(q-float2(-.57,1.94))-.32;
 float2 c0=abs(q-float2(-2.18,-2.16))-float2(.68,.18);
 float nearSeat=min(min(length(max(0.,a)),length(max(0.,b))),min(length(max(0.,d)),length(max(0.,c0))));
 ao*=.41+.59*smoothstep(.0,.32,nearSeat);
 ao*=.31+.69*smoothstep(.28,.61,length(q-float2(.79,1.89)));
 ao*=.49+.51*smoothstep(.06,.49,length(q-float2(-.12,.15)));
 ao*=.65+.35*smoothstep(-2.96,-2.64,q.x);
}
if(abs(pos.z-.440)<.004){
 ao*=.46+.54*smoothstep(.175,.226,length(q-float2(-.162,.055)));
 ao*=.39+.61*smoothstep(.054,.104,length(q-float2(-.285,.30)));
 float2 s=q-float2(.022,.272);
 float2 d=abs(float2(dot(s,float2(.970,-.242)),dot(s,float2(.242,.970))))-float2(.084,.061);
 ao*=.48+.52*smoothstep(.0,.023,length(max(d,0.)));
}
"""
stone=common+"""
float3 n=abs(normalize(cross(ddy(p),ddx(p))));
float2 uv=p.xy+p.z*float2(.68,.31);
float sediment=c.f(uv*5.5);float pore=c.n(uv*64+p.z*20);
float stratum=.5+.5*sin(85*p.z+9*c.f(uv*2.3)+4*p.x);
float marble=smoothstep(.68,.91,c.f(uv*3.2+stratum*.22));
float3 base=lerp(float3(.29,.328,.303),float3(.54,.567,.508),sediment);
base*=.88+.15*pore+.06*stratum;
base=lerp(base,float3(.65,.64,.56),marble*.23);
return base*(.94+.06*n.z);
"""
timber=common+"""
float3 N=abs(normalize(cross(ddy(p),ddx(p))));
float2 uv=float2(p.x+p.y*.48,p.z+p.y*.37);
if(N.z>.6)uv=p.yx;
float distortion=c.f(uv*float2(2,.26));
float g=sin(142*uv.x+12*distortion+3*sin(uv.y*2.4));
float fiber=c.n(uv*float2(112,5.5));
float grain=.5+.5*g; float knots=c.f(uv*float2(4.9,.73));
float3 base=lerp(float3(.115,.059,.025),float3(.355,.211,.101),.26+.48*grain+.22*fiber);
return base*(.68+.47*knots);
"""
metal=common+"""
float2 a=float2(p.x+p.y*.55,p.z);float grain=c.n(a*float2(48,1.8));
float weather=c.f(a*7.);
return lerp(float3(.028,.039,.046),float3(.088,.109,.116),weather)*(.84+.30*grain);
"""
def textile(color1,color2,scale=1.):
 return common+f"""
float3 ng=abs(normalize(cross(ddy(p),ddx(p))));
float2 q=ng.z>.58?p.xy:float2(p.x+p.y*.77,p.z);
q=q*{scale:.4f};
float tx=sin(q.x*1450+2*c.n(q*19));float ty=sin(q.y*1270+1.4*c.n(q*22));
float weave=.5+.25*tx+.25*ty;
float aa=saturate(1.0-max(fwidth(q.x),fwidth(q.y))*155.0);
float m=c.f(q*12.);float fine=lerp(.5,weave,aa);
return lerp(float3({','.join(str(v) for v in color1)}),float3({','.join(str(v) for v in color2)}),.28+.54*m)*(.90+.19*fine);
"""
linen=textile((.24,.038,.017),(.58,.134,.062))
sage=textile((.21,.054,.023),(.46,.114,.057))
seam=textile((.07,.082,.057),(.18,.20,.13),.85)
throw=textile((.19,.115,.06),(.45,.32,.18),.7)
rug=common+"""
float2 q=(p.xy-float2(-.87,.21))/float2(1.30,.99);
float r=length(q);float radial=atan2(q.y,q.x);float a=.5+.5*sin(r*2600+3*sin(radial*12));
float b=.5+.5*sin(radial*780+2.0*c.n(p.xy*18));
float aa=saturate(1-max(fwidth(r),.005*fwidth(radial))*145);
float fiber=lerp(.5,.65*a+.35*b,aa);float grain=c.f(p.xy*8);
return lerp(float3(.16,.20,.145),float3(.33,.37,.23),.42+.43*grain)*(.8+.35*fiber);
"""
charcoal=common+"""
float2 q=float2(p.x*8+p.z*.8,p.y*33+p.z*65);
float fissure=smoothstep(.38,.76,c.f(q));float charred=c.n(q*4.2);
return lerp(float3(.014,.009,.006),float3(.14,.061,.022),fissure)*(.6+.48*charred);
"""
ember=common+"""
float2 q=p.xy*39.+p.z*float2(8.,17.);
float n=c.n(q);float ash=c.n(q*4.7);
float fissure=1.-smoothstep(.013,.13,abs(n-.48+.072*ash));
float heat=saturate(1.12-1.78*length(p.xy-float2(.79,1.89))+.36*(ash-.5));
float pulse=.81+.16*sin(4.72*T+p.x*18.+n*6.)+.09*sin(7.2*T+p.y*23.);
return float3(.048,.024,.014)*ash+float3(2.8,.28,.012)*heat*heat*pulse*(.23+n)+float3(6.,1.45,.047)*fissure*heat*pulse;
"""
tea=common+"""
float2 q=p.xy-float2(-.257,.118);
float2 r=p.xy-float2(-.225,-.021);
float radius=saturate(min(length(q),length(r))/.039);
float rim=smoothstep(.90,1.,radius);
float3 N=normalize(float3((dot(q,q)<dot(r,r)?q:r)*rim*-8.,1.));
float3 refl=reflect(-normalize(V),N);
float fres=pow(1.-saturate(dot(N,V)),4.);
float sheen=smoothstep(-.15,.45,refl.y)*smoothstep(.2,.81,refl.z);
float sparkle=pow(saturate(dot(refl,normalize(float3(-.44,.38,.78)))),58.);
return lerp(float3(.068,.235,.012),float3(.32,.555,.042),radius*radius)+float3(.55,.72,.79)*(.22*sheen+.67*fres)+float3(2.1,1.74,.9)*sparkle;
"""
glow=common+"""
float weave=c.n(float2((p.x+p.y)*185.,p.z*320.));
float pleat=.92+.08*cos(UV.x*301.5929);
return float3(6.7,4.15,1.93)*pleat*(.66+.34*sin(UV.y*3.14159))*(.93+.14*weave);
"""
ceramic=common+"""
float2 uv=p.xy+p.z*float2(.75,.43);float m=c.f(uv*23);float speck=smoothstep(.87,.96,c.n(uv*210));
return lerp(float3(.22,.26,.25),float3(.45,.49,.43),m)*(1-speck*.38);
"""
fern=common+"""
float2 leafUV=p.xy+p.z*float2(.49,.72);
float variation=c.f(leafUV*8.);
float3 col=lerp(float3(.014,.047,.021),float3(.08,.184,.061),variation);
if(UV.x>=1. && UV.x<6. && p.z<1.5){
 float species=floor(UV.x);
 float along=frac(UV.x)/.87;
 float crossLeaf=abs(UV.y-.5)*2.;
 float3 pigment=float3(.067,.164,.031);
 if(species==2.)pigment=float3(.017,.104,.053);
 if(species==3.)pigment=float3(.112,.173,.042);
 if(species==4.)pigment=float3(.024,.119,.083);
 if(species==5.)pigment=float3(.042,.113,.036);
 float fine=c.n(leafUV*357.);
 float stripe=abs(frac(along*15.-crossLeaf*2.7)-.5);
 float veins=1.-smoothstep(.018,.12,stripe);
 float rib=1.-smoothstep(.012,.065,crossLeaf);
 float pigmentMask=saturate(1.-max(fwidth(along),fwidth(crossLeaf))*13.);
 float margin=smoothstep(.84,.985,crossLeaf);
 col=pigment*(.56+.65*variation+.36*along+.15*fine);
 col+=pigmentMask*(float3(.082,.12,.031)*rib+.21*pigment*veins);
 col+=margin*float3(.048,.052,.009);
}
return col*(.25+.75*Exposure.x);
"""
fern_sway="""
float3 p=(P-float3(20000,0,-15000))*.01;
float w=p.z<1.5?smoothstep(.37,1.23,p.z):1.-smoothstep(1.78,2.98,p.z);
return float3(sin(T*1.37+p.y*2.4),cos(T*1.08+p.x*3.1),.22*sin(T*2.31+p.z*3))*w*.91;
"""
glass=common+"""
float3 n=normalize(cross(ddy(p),ddx(p)));float3 R=reflect(-V,n);
float fres=pow(1-saturate(abs(dot(V,n))),4.6);float cloud=c.f(R.xy*4.3+R.z*.7);
float edge=1-smoothstep(.002,.028,min(UV.x,1-UV.x));
return float3(.18,.31,.36)*(.012+fres*.15+edge*.035)*(.5+cloud);
"""
gutter=common+"""
float rain=saturate(RainAmount);
float ripple=sin(142*UV.x-3.7*T+sin(UV.x*53+T)*1.6)*sin(37*UV.y+5*T);
float sheen=smoothstep(.47,.98,.5+.5*ripple)*rain;
return float3(.042,.061,.067)*(.7+.51*rain)+float3(.15,.22,.25)*sheen*.3;
"""
# The camera ray enters a closed cylindrical proxy. Integrate only inside the
# bowl, using the same world-space noise field for both eyes.
flame=common+"""
float3 start=p-float3(.79,1.89,.42);
float3 ray=-normalize(V);
float aa=max(.0001,dot(ray.xy,ray.xy));
float bb=dot(start.xy,ray.xy);
float side=(-bb+sqrt(max(0.,bb*bb-aa*(dot(start.xy,start.xy)-.473*.473))))/aa;
float cap=(ray.z>0.?.741-start.z:start.z)/max(.0001,abs(ray.z));
float dt=clamp(min(side,cap),0.,1.24)/22.;
float3 sum=0.;
[loop] for(int j=0;j<22;j++){
 float3 pos=start+ray*((j+.5)*dt);
 float z=pos.z;
 float h=saturate(z/.64);
 float2 uv=pos.xy;
 uv.x-=z*(.12+.105*sin(4.8*T-9.*z+pos.y*8.));
 uv.y+=z*.096*cos(3.37*T-11.*z+pos.x*10.);
 float lift=z*5.-T*2.87;
 float2 bend=float2(c.n(float2(uv.x*6.+uv.y*3.,lift)),c.n(float2(uv.y*7.-uv.x*2.,lift+17.)));
 uv+=(bend-.5)*(.061+.196*h);
 float rad=length(uv);
 float whorl=c.n(uv*10.+float2(lift*.39,lift*.75));
 float fine=c.n(float2(uv.x*26.-uv.y*19.,lift*2.7));
 // Five uneven, wind-bent plumes rise between the split logs.
 float jet=min(length(uv-float2(.134,-.085)),length(uv-float2(-.172,.037)));
 jet=min(jet,min(length(uv-float2(.066,.173)),length(uv-float2(-.084,-.168))));
 float plume=max(.90-jet*7.3-h*1.28,1.03-rad*6.4-h*1.04);
 float field=plume-.14+.91*(whorl-.5)+.42*(fine-.5)+.42*(bend.x-.5);
 float edge=smoothstep(.00,.22,field);
 float veil=1.-smoothstep(.18,.47,field);
 float density=edge*(.14+.86*veil)*smoothstep(.0,.066,z)*(1.-smoothstep(.49,.701,z))*(1.-smoothstep(.337,.455,length(pos.xy)));
 float white=smoothstep(.06,.49,field)*(1.-smoothstep(.08,.40,z));
 float3 col=lerp(float3(2.64,.151,.004),float3(4.92,.82,.03),edge);
 col=lerp(col,float3(7.1,3.13,.71),white);
 sum+=dt*density*col*6.7;
}
return sum;
"""

# Higher detail coast shaders add centimetre/meter surface variation while the
# coarse far-distance fog remains shared with the existing environment.
rock_hq=rock.replace('smoothstep(.48,.81,.71*crag+.23*grain+.29*normal.z+.113*wet)*wet','smoothstep(.54,.81,crag)*smoothstep(.42,.93,normal.z)*wet*.68').replace('.095,.265,.123','.109,.18,.088').removesuffix(haze)+"""
float contact=c.n(a*31.+p.z*11);float strata=.5+.5*sin(p.z*6.2+crag*8.+grain*2.);
float micro=saturate(1-max(fwidth(p.x),fwidth(p.z))*8.5);
col*=.87+.21*lerp(.5,contact,micro)+.11*strata;
col+=float3(.045,.052,.028)*green*smoothstep(.63,.86,contact)*micro;
"""+haze
garden_hq=common+"""
float3 n=normalize(cross(ddy(p),ddx(p))); n*=sign(dot(n,V));
float3 col;
float m=c.f(p.xy*2.1+p.z*.8);
if(UV.x<4.0) {
 float bark=c.f(float2((p.x+p.y)*46.,p.z*3.1));
 float grooves=smoothstep(.36,.72,bark);
 col=lerp(float3(.072,.047,.026),float3(.24,.19,.12),grooves)*(.65+.54*m);
 col=lerp(col,float3(.065,.13,.045),smoothstep(.64,.83,m)*.46);
} else {
 float along=saturate(frac(UV.x)/.92),across=abs(UV.y-.5)*2.;
 float species=step(8.,UV.x);
 float3 dark=lerp(float3(.048,.131,.039),float3(.084,.182,.045),species);
 float3 bright=lerp(float3(.19,.36,.09),float3(.24,.41,.12),species);
 float fine=c.n(p.xy*133+p.z*51);float speck=c.f(p.xy*22+p.z*12);
 float vein=1-smoothstep(.016,.045,across);
 float branches=(1-smoothstep(.018,.075,abs(frac(along*10.5-across*1.9)-.5)))*smoothstep(.06,.25,across);
 float aa=saturate(1-max(fwidth(along),fwidth(across))*11.);
 col=lerp(dark,bright,.2+.60*m+.15*speck);
 col*=.79+.25*sqrt(saturate(1-across))+.12*fine*aa;
 col=lerp(col,col*1.43+float3(.04,.04,.003),aa*(.55*vein+.17*branches));
 // Soft skylight, thin-leaf translucency and a restrained wet sheen.
 col*=.58+.63*abs(n.z)+.18*saturate(n.y);
 col+=float3(.12,.19,.06)*pow(1-saturate(dot(n,V)),5)*(.4+.25*m);
}
"""+haze
botanical_sway="""
float3 p=(P-float3(20000,0,-15000))*.01;
float a=saturate(frac(UV.x)/.92);
float w=sin(T*1.31+p.x*.74+p.y*.58)+.31*sin(T*3.41+p.z*1.54);
return UV.x<4.0?float3(0,0,0):float3(1.75*w,.73*w,.31*sin(T*2.3+p.y))*a;
"""
from shaders import lift
def breakers(code):
 return code.replace('float impact=',"""
dist=min(dist,min(length((q-float2(82,141))*float2(1.09,.82))-7.77,length(q-float2(79,153))-2.745));
float impact=""")
lift_hq=breakers(lift)
ocean_hq=breakers(ocean).removesuffix(haze)+"""
float detail=c.n(q*12.6+float2(.92*T,-.67*T));
float scale=saturate(1-max(fwidth(q.x),fwidth(q.y))*18.);
col+=float3(.10,.19,.22)*(detail-.5)*scale*F;
col+=float3(.30,.38,.41)*foam*smoothstep(.61,.87,detail)*scale;
"""+haze

# Material, roughness, metallic, emissive/additive, WPO
import storm
rock_hq=storm.rock
garden_hq=storm.leaves(garden_hq)
lift_hq=storm.rolling_swell(breakers(storm.shoal))
ocean_hq=storm.ocean(lift_hq)
glow=glow.replace('6.7,4.15,1.93','5.4,2.91,1.19').replace('.92+.08*cos','.77+.23*cos')
ceramic=ceramic.replace('return lerp(float3(.22,.26,.25),float3(.45,.49,.43),m)*(1-speck*.38);',"""
float3 glaze=lerp(float3(.023,.062,.073),float3(.078,.23,.21),m);
float mineral=smoothstep(.66,.82,c.f(uv*6.2));
glaze=lerp(glaze,float3(.41,.23,.105),mineral*.58);
if(p.z>.46 && p.z<.66 && length(p.xy)<.39)glaze=lerp(float3(.42,.38,.29),float3(.76,.73,.62),m);
return glaze*(1.-speck*.82);""")
DEFS={
 'Stone':(stone,.70,0,False,None), 'Timber':(timber,.47,0,False,None),
 'Metal':(metal,.34,.84,False,None), 'Linen':(linen,.90,0,False,None),
 'Sage':(sage,.88,0,False,None), 'Seam':(seam,.93,0,False,None),
 'Charcoal':(charcoal,.85,0,False,None), 'Ember':(ember,1,0,True,None),
 'Glow':(glow,1,0,True,None), 'Flame':(flame,1,0,True,None), 'Tea':(tea,1,0,True,None),
 'Glass':(glass,1,0,True,None), 'Fern':(fern,.78,0,False,fern_sway),
 'Ceramic':(ceramic,.43,0,False,None), 'Rug':(rug,.97,0,False,None),
 'Throw':(throw,.93,0,False,None), 'GutterWater':(gutter,.19,0,False,None),
}

# Scanned, already imported PBR maps from this project's shared material library.
# Reference them without altering the source texture packages or RainCity.
def scanned(asset,res):
 prefix=f'/Game/Retreat/V2/{asset}/Textures/{asset}_{res}_PNG_'
 return (prefix+'Color',prefix+'NormalDX',prefix+'Roughness','R')
SURFACES={
 'Stone':(scanned('Terrazzo003','4K'),(.39,.44,.46),.24,.54),
 'Timber':(scanned('Wood067','4K'),(.63,.51,.39),.82,.95),
 'Linen':(scanned('Fabric026','8K'),(.74,.18,.057),.79,1.06),
 'Sage':(scanned('Fabric026','8K'),(.085,.31,.30),.84,1.05),
 'Throw':(scanned('Fabric048','4K'),(.72,.53,.36),.73,.92),
 'Rug':(scanned('Fabric048','4K'),(.74,.63,.47),.83,1.13),
 'Seam':(scanned('Fabric026','8K'),(.36,.40,.31),.65,.58),
}
