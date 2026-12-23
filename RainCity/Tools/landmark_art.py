"""Display art for Vantage Terrace. Metric screen coordinates keep circles round on portrait panels."""
ORBIT="""
float2 p=float2(UV.x-.5,.5-UV.y)*float2(2.15,6.56);
float2 a=p-float2(0,.94);
float2 q=mul(float2x2(.94,-.341,.341,.94),a);
float r=length(q), aa=clamp(fwidth(r),.008,.09);
float z=sqrt(saturate(1-dot(q,q)));
float lon=atan2(q.x,max(.0001,z))+T*.085;
float lat=asin(clamp(q.y,-.999,.999));
float2 m=float2(lon,lat);
float3 base=float3(.041,.106,.157)+float3(.019,.12,.235)*exp(-.74*r*r);
float2 grid=abs(frac(m*float2(2.54648,2.54648)+.5)-.5);
float2 footprint=clamp(fwidth(m)*2.54648,.025,1);
float2 net=1-smoothstep(.021,.021+footprint,grid);
float3 v=float3(cos(lon)*cos(lat),sin(lon)*cos(lat),sin(lat));
float continents=0,amp=.60;
[unroll]for(int j=0;j<4;j++){
 continents+=amp*dot(sin(v*4+cos(v.yzx*3.7)),cos(v.zxy*2.81+.71));
 v=v.yzx*1.87+2.17;amp*=.47;}
float coast=1-smoothstep(.06,.36,abs(continents-.23));
float land=smoothstep(.15,.31,continents);
float sun=saturate(dot(float3(q,z),float3(-.56,.71,.43)));
float cities=frac(sin(dot(floor(m*21),float2(43.17,17.89)))*12302.6);
float3 water=float3(.012,.084,.265)+float3(.007,.43,.93)*sun;
float3 atlas=water+float3(.015,1.25,1.22)*land*(.31+sun)+float3(.12,1.23,1.98)*coast;
atlas+=float3(6.1,3.7,1.3)*step(.81,cities)*land*(1-sun*.55);
atlas+=float3(.12,.72,1.25)*dot(net*(1-footprint),float2(1,1));
float horizon=abs(r-.992);
float3 c=lerp(base,atlas,1-smoothstep(.99-aa*.52,.99+aa*.52,r));
c+=float3(.22,3.96,6.8)*(exp(-horizon*9)*.42+1-smoothstep(.009,.01+aa,horizon));
float2 e=mul(float2x2(.804,-.595,.595,.804),a);
float arc=abs(length(e/float2(1.205,.342))-1);
float nearSide=smoothstep(.0,.08,-e.y);
float trail=(1-smoothstep(.011,.011+max(.02,fwidth(arc)),arc))*max(nearSide,step(.996,r));
c+=float3(5.25,1.46,.41)*trail;
float time=T*.34;
float2 sat=e-float2(cos(time)*1.205,sin(time)*.342);
c+=float3(14,6.7,2.4)*exp(-dot(sat,sat)*285)*max(.09,max(nearSide,smoothstep(.96,1.01,r)));
float scan=pow(saturate(.5+.5*cos(6.28*frac(p.y*.49-T*.092))),16);
c+=float3(.03,.22,.41)*scan;
float x=abs(p.x),y=p.y;
float arc2=abs(length(float2(p.x*.93,(p.y+1.96)*1.2))-.74);
float ticks=step(.34,frac(atan2(p.x,p.y+1.96)*6.37));
c+=float3(.6,2.92,4.6)*(1-smoothstep(.016,.016+aa,arc2))*ticks;
float strips=step(.29,frac(11*p.x))*step(x,.88);
c+=float3(5.8,2.4,.71)*strips*step(abs(y-2.44),.056);
float top=2.28-.1*x;
c+=float3(.3,1.38,2.4)*step(abs(y-top),.019)*step(x,.91);
float level=-1.29+.18*cos(p.x*3.4+T*.36)+.06*sin(p.x*12-T*.48);
c+=float3(.23,1.78,3.27)*step(abs(y-level),.24)*step(.34,frac(15*p.x))*step(x,.89);
float edge=step(1.012,x)*step(x,1.055)*step(.33,frac(y*3.8));
return c+float3(.23,1.37,2.74)*edge;"""
MEDUSA="""
float2 p=float2(-UV.x/.38,(.43-UV.y)*13.6);
float cyc=T*1.43;
float pulse=sin(cyc+.31*sin(cyc));
p.y-=.22*sin(T*.73)+.065*pulse;
p.x-=.08*sin(T*.56+p.y*.24);
float2 q=float2(p.x/(.8+.067*pulse),(p.y-1.53)/(.89-.094*pulse));
float r=length(q);
float aa=clamp(fwidth(r),.012,.14);
float u=abs(q.x);
float hem=q.y+.04+.077*cos(15*q.x+T*.7)-.08*u;
float skirt=smoothstep(-.24,-.02,hem);
float cap=skirt*(1-smoothstep(.97-aa,1+aa,r));
float3 c=float3(.053,.084,.184)+float3(.11,.29,.62)*exp(-.63*r*r);
float lobe=cos(24*atan2(q.x,q.y+.16)+pulse*.18);
float ribs=pow(saturate(.5+.5*lobe),6);
float fringe=1-smoothstep(.019,.04+aa,abs(hem));
float rim=1-smoothstep(.01,.04+aa,abs(r-.94));
float3 opal=lerp(float3(.39,3.3,5.7),float3(2.17,.62,3.85),saturate(.48-.65*q.y+.35*q.x+.18*pulse));
c+=opal*(cap*(.27+.28*(1-r)+.57*ribs+.34*pow(r,3))+rim*skirt*.97);
c+=float3(3.14,6.76,7.6)*(fringe+exp(-abs(hem)*7)*.36)*step(u,1.03);
c+=float3(2.9,.84,2.95)*exp(-9*dot(q-float2(0,.23),q-float2(0,.23)));
float d=1.53-p.y;
[unroll]for(int i=0;i<11;i++){
 float a=(i-5)*.18;
 float reach=2.12+1.57*frac(i*.617+.37)+.94*(1-abs(a));
 float f=saturate(d/reach);
 float wave=sin(4.3*d-cyc+i*2.41);
 float cord=a*(.75+.061*pulse-.49*f)+(.044+.094*f)*wave+.19*sin(2.98*d-T*1.12)*f+.065*sin(9*d+i+cyc)*f;
 float w=.008+.037*(1-f)*(1-abs(a))+.014*sin(i*7+3*d-cyc);
 float mask=smoothstep(-.21,.02,d)*(1-smoothstep(.69,1.0,f));
 float dx=abs(p.x-cord);
 float shine=pow(saturate(.5+.5*cos(7.1*d-2.24*T+i)),9);
 c+=lerp(float3(1.62,.43,2.96),float3(.14,2.18,3.8),.5+.5*cos(i*1.6))*
 mask*((1-smoothstep(max(.004,w),max(.004,w)+aa*.62,dx))*(.47+1.17*shine)+exp(-dx*10)*.19);
}
float2 bubbles=float2(p.x*4+.12*sin(T*.46+p.y),p.y*3.8-T*.39);
float seed=frac(sin(dot(floor(bubbles),float2(19.32,51.12)))*8134.8);
float b=length(frac(bubbles)-.5+.45*(frac(seed*float2(19,37))-.5));
c+=float3(.68,2.23,3.6)*step(.79,seed)*exp(-b*b*52);
return c;"""
MARQUEE="""
float2 p=UV-.5;
float3 ink=float3(.069,.116,.154);
float2 cell=floor(UV*float2(3,12));
float h=frac(sin(dot(cell,float2(7.13,82.14))+R*3)*33563.71);
float a=abs(p.x+.23*sin(p.y*8+R*31+T*.15));
float slash=step(a,.12)*step(abs(p.y),.39);
float bands=step(.4,frac(UV.y*9))*step(abs(p.x),.38);
float arc=1-smoothstep(.022,.057,abs(length(float2(p.x,p.y*1.37))-.311));
float f=R<.27?slash+.25*bands:R<.5?arc+.58*step(abs(p.y),.03):R<.74?bands*step(.56,h):.26+.36*cos(p.y*9+R*7);
float3 tone=lerp(float3(2.95,.58,.24),float3(.12,1.38,2.05),step(.3,frac(R*11)));
return ink+tone*f*(.44+.46*R);"""
