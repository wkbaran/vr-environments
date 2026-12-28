"""Original slow-changing LED campaigns. Sampling a panel and nearby reflected light shares a palette."""
palette=[(.99,.021,.142),(.012,.51,1.),(1.,.351,.079),(1.,.056,.134),(.041,.46,1.),(.39,.047,.83),(.006,.83,.538),(.383,.059,.91),(.94,.325,.037),(.79,.012,.51),(.11,.251,.78),(.035,.49,1.)]
def rgb(i):
 return "float3(%.4f,%.4f,%.4f)"%palette[i]
display="""
float id=floor((UV.x+.01)*.5);
float2 uv=float2(UV.x-2.*id,UV.y);
float3 ink=float3(.024,.29,.65);
"""+''.join('if(abs(id-%.1f)<.1)ink=%s;\n'%(i,rgb(i)) for i in range(len(palette)))+"""
float cycle=.16*T+id*6.13;
float u=uv.x;float v=uv.y;
float2 q=(uv-.5)*float2(1.,3.56);
float3 ice=float3(.63,.82,1.);
float3 back=ink*(.15+.24*v);
float3 film=ink;
float ang=atan2(q.y+.0001,q.x);
float mode=fmod(id,4.);
if(mode<.5){
 // Layers of mountain haze below a moving sun.
 float disc=1.-smoothstep(.419,.451,length(q-float2(.117*sin(cycle),.67)));
 float hill=.33+.058*sin(u*5.+cycle)+.026*sin(u*13.)+.015*cos(u*19.);
 float backHill=.48+.06*cos(u*4.1+.5*cycle);
 film=ink*(.47+1.61*(1.-v));
 film+=disc*float3(1.02,.278,.098);
 film=lerp(film,ink*.35+.073*ice,1.-smoothstep(backHill,backHill+.022,v));
 film=lerp(film,back*.51,1.-smoothstep(hill,hill+.018,v));
 film+=.38*ink*exp(-abs(v-hill)*57.);
}else if(mode<1.5){
 // Caustics and floating sheets of color.
 float a=sin(v*13.+sin(4.*u+cycle)+cycle)+.41*cos(7.*u-4.*v);
 float b=.33*sin(2.4*u+v*19.-cycle)+.6*cos(v*5.+u+cycle);
 film=ink*(.24+.41*v+.33*a*a)+ice*.38*exp(-abs(a+b)*4.7);
 film+=float3(.101,.037,.31)*smoothstep(.0,.42,b);
}else if(mode<2.5){
 float rr=length(q*float2(1.22,.65));
 float arc=sin(18.*rr+ang*2.-cycle);
 float bloom=.5+.5*sin(ang*5.+cycle+6.*rr);
 film=back+ink*(.25+.72*pow(bloom,2.)+.73*pow(abs(arc),6.));
 film+=.68*ice*exp(-abs(rr-.325)*17.);
}else{
 float ribbon=.42*sin(q.y*3.+.55*cos(q.y*4.+cycle)+cycle);
 film=back+ink*(.24+1.53*exp(-abs(q.x-ribbon)*3.4));
 film+=float3(.049,.063,.46)*(.61+.56*cos(q.y*6.-cycle));
}
float border=smoothstep(.012,.093,min(v,1.-v));
float product=step(.18,v);
float cell=1.-.115*(1.-smoothstep(.011,.04,abs(frac(10.*v)-.5)))*(1.-smoothstep(.009,.039,fwidth(v)));
float3 result=lerp(ink*.116,film,border*(.31+.69*product));
float hasCopy=1.-max(1.-step(.1,abs(id-2.)),1.-step(.1,abs(id-9.)));
float printArea=hasCopy*smoothstep(.14,.29,v)*(1.-smoothstep(.77,.89,v));
float neutral=lerp(1.,.43,printArea);
if(id==6.)neutral*=.71;
if(id==0.)neutral*=.78;
float haze=lerp(1.,.125,smoothstep(34000.,71500.,length(W.xy)));
if(id>10.5){
 float2 deltaMoon=(uv-float2(.744,.61))*float2(2.08,1.);
 float radius=length(deltaMoon);
 float sun=1.-smoothstep(.24,.263,radius);
 float wake=.35+.038*sin(11.*u+cycle)+.015*sin(21.*u-cycle);
 float crest=.234+.047*cos(8.*u-.8*cycle);
 float3 water=lerp(float3(.012,.045,.19),ink*.92,smoothstep(.06,1.,v));
 water+=ice*(.134*exp(-4.*radius)+sun*.85);
 water=lerp(water,ink*.64,1.-smoothstep(wake,wake+.027,v));
 water=lerp(water,float3(.017,.09,.36),1.-smoothstep(crest,crest+.02,v));
 water+=ice*.58*exp(-abs(v-crest)*46.);
 return water*(.27+1.46*smoothstep(.34,.72,u))*cell*haze;
}
return result*(1.57+.41*v)*cell*(.927+.073*sin(cycle))*neutral*haze;
"""
def bounce(root):
 import json,math
 screens=json.loads((root/'Art/Outlook/sources.json').read_text())
 # MIRA, SORA, Kasumi are installed separately on the original buildings.
 screens.extend([(229.9,175.,19.2,.21,1.11,9),(341.,3.,34.,0.,1.,1),(96.4,-55.,-43.8,-1.57,.63,6)])
 s="""
float3 p=W*.01;
float3 bleed=0.;
if(p.x<50. || p.x>410. || abs(p.y)>285. || abs(p.z)>153.)return C;
float gloss=.36+.64*abs(N.z);
"""
 for x,y,z,a,scale,i in screens:
  s+="""
{
 float3 d=p-float3(%.4f,%.4f,%.4f);
 if(dot(d,d)<3564.){
  float2 dir=float2(%.5f,%.5f);
  float along=dot(d.xy,dir);
  float edge=abs(dot(d.xy,float2(-dir.y,dir.x)));
  float2 delta=max(float2(0.,0.),float2(edge,abs(d.z))-%s*%.4f);
  float side=dot(N.xy,dir);
  float fall=exp(-length(float3(delta,along)*float3(.087,.099,.082)));
  float wrap=lerp(1.,.48,smoothstep(4.,18.,along));
  float wet=exp(-abs(edge-4.3)*.21)*exp(-abs(d.z)*.034);
  bleed+=%s*(fall*wrap*(.265+.47*gloss)+.106*wet*fall)*(.85+.15*abs(side));
 }
}
"""%(x,y,z,math.cos(a),math.sin(a),'float2(11.77,5.66)' if i==11 else 'float2(4.35,14.)',scale,rgb(i))
 return s+"""
// Resolve the breaks in the reflected image only while a bay spans multiple pixels.
float2 paneUV=float2((p.x+p.y)*.56,p.z*.258);
float2 tile=floor(paneUV);
float2 local=frac(paneUV);
float noise=frac(sin(dot(tile,float2(13.8,53.2)))*817.1);
float2 inset=min(local,1.-local);
float pane=smoothstep(.019,.115,min(inset.x,inset.y));
float clarity=1.-smoothstep(.08,.51,max(fwidth(paneUV.x),fwidth(paneUV.y)));
float reflection=lerp(.79,.28+pane*(.28+1.06*noise),clarity);
// Window film breaks into rivulets below mullions. Fade high frequencies before they shimmer.
float2 slope=float2(p.x+p.y,p.z);
float3 ray=reflect(-normalize(V),normalize(N));
float2 q=frac((tile.xy+tile.yx*1.73)*float2(.1031,.1777));
float seed=frac(dot(q,q.yx+17.79));
float sheet=.5+.5*cos(6.283*(local.x+.17*seed+.057*sin(slope.y*1.4+seed*5.)));
float run=.5+.5*sin(15.*local.x+5.*seed+.57*sin(2.8*local.y+noise*9.));
float stain=smoothstep(.4,.89,run)*smoothstep(.1,.44,sheet);
float flash=exp(-abs(ray.y*.53+ray.x*.32+.29*(seed-.52)+.33*sin(slope.x*.31)-.05*local.y)*16.);
float apron=smoothstep(.33,.88,abs(N.z));
float drip=exp(-9.*abs(local.x-.18-.63*seed))*(1.-smoothstep(.01,.89,local.y));
float glass=lerp(.36,1.65,smoothstep(.18,.92,seed))*(.69+.61*stain+.43*drip+.91*flash);
float edge=pow(saturate(.51+.49*sin(slope.x*1.11+sin(p.y*.74)+6.*ray.z)),3.);
float metal=.31+edge*2.35+stain*.49;
float varnish=lerp(glass,metal,apron);
reflection*=lerp(1.,clamp(varnish,.16,2.75),clarity);
float lip=lerp(1.,1.75,apron);
// Soft reflected strips in the wet west return and Vesper's parapet.
float3 west=p-float3(100.,-71.,-9.);
float3 east=p-float3(110.,122.,-27.);
float wmask=1.-smoothstep(21.,30.,length(west.xy));
float emask=1.-smoothstep(21.,30.,length(east.xy));
float3 spec=0.;
if(wmask+emask>.001){
 float3 r=reflect(-normalize(V),normalize(N));
 float edgeWet=.34+.66*pow(1.-saturate(abs(dot(N,V))),2.);
 float rain=.54+.46*noise;
 float pink=exp(-abs(west.x-4.+2.1*r.y)*.23)*exp(-abs(west.z)*.069);
 float teal=exp(-abs(east.x+6.-1.8*r.x)*.135)*exp(-abs(east.z)*.101);
 float rim=pow(saturate(N.z),3.);
 float3 a=float3(.79,.037,.181)*wmask*pink*(.22+.78*abs(N.y));
 float3 b=float3(.021,.626,.86)*emask*teal*(.45+.55*abs(N.y));
 spec=(a+b)*rain*(.58*edgeWet+.57*rim)*(.08+.98*reflection);
 // Thin colored highlights on the exposed ends of wet horizontal members.
 spec+=(a+b)*(.37*edge*rim+.22*flash*pane)*clarity;
 float runoff=exp(-abs(.16+.63*seed-local.x+.032*sin(6.*local.y)) * 13.);
 float seamShade=.28*(1.-pane)*(.42+.58*stain)+.21*drip;
 float mask=saturate(wmask+emask)*clarity;
 float3 light=wmask*float3(.47,.071,.196)+emask*float3(.018,.36,.54);
 spec+=light*mask*(.13+.72*rim)*(.09+.54*edge+.24*flash)*(.31+.63*noise+.44*runoff);
 C*=1.-mask*seamShade*(1.-rim);
 // Mask bounced light at the returns and separate wet edge highlights from the glass.
 float alongE=lerp((p.y-111.5)/1.3125,(p.x-94.5)/1.9375,step(.5,abs(N.y)));
 float2 lite=frac(float2(alongE,(p.z+33.3)/3.94));
 float clearPane=smoothstep(.025,.135,min(lite.x,1.-lite.x))*smoothstep(.061,.166,min(lite.y,1.-lite.y));
 float pick=lerp(.16,1.14,smoothstep(.13,.79,noise));
 float response=lerp(.116,pick,clearPane)+.54*rim;
 float cut=emask*clarity;
 spec*=lerp(1.,response,cut);
 bleed*=lerp(1.,response,cut);
}
return C+bleed*reflection*lip+spec;
"""
