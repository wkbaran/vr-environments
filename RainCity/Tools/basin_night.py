"""Night lighting for the basin's office and transit districts."""
SKY="""
float3 d=-normalize(V);float h=saturate(d.z*1.93+.03);
float2 p=d.xy*float2(2.5,4)+float2(T*.001,0)+float2(.54,.87)*d.z*6;
float clouds=0,amp=.52;
[unroll]for(int i=0;i<5;i++){
 float2 a=floor(p);float2 f=frac(p);f=f*f*(3-2*f);
 float4 v=frac(sin(dot(a,float2(17.13,39.37))+float4(0,17.13,39.37,56.5))*45758.21);
 clouds+=lerp(lerp(v.x,v.y,f.x),lerp(v.z,v.w,f.x),f.y)*amp;
 p=mul(float2x2(1.76,1.23,-1.23,1.76),p)+7.2;amp*=.48;}
float3 sunset=lerp(float3(.075,.114,.234),float3(.24,.116,.138),smoothstep(.14,.88,d.y));
float3 air=lerp(sunset,float3(.014,.021,.047),smoothstep(0,.96,h));
float3 glow=lerp(float3(.078,.104,.243),float3(.24,.132,.071),smoothstep(.1,.56,d.y));
return air*(.24+1.9*clouds)+glow*pow(saturate(1-h*1.36),2)*(.28+clouds)+float3(.10,.056,.13)*smoothstep(.34,.79,clouds);
"""
STEEL="""
float3 v=P*.01;
float rooms=step(.9,frac(v.z*.061));
float face=.42+.47*abs(N.x)+.17*N.y;
float3 steel=lerp(float3(.019,.032,.059),float3(.048,.079,.099),R)*face;
float mist=1-smoothstep(-880,-327,v.z);
return steel+.028*rooms+float3(.012,.024,.035)*saturate((v.x-1800)*.0002)+float3(.091,.156,.207)*mist;
"""
GLASS="""
float2 uv=float2(N.x*N.x>.49?P.y:P.x,P.z)*.01;
float2 f=uv/float2(9,7.5);
float2 id=floor(f);float2 p=abs(frac(f)-.5);
float band=frac(sin(floor(f.y*.25)*3.63+R*35)*7827.9);
float hash=frac(sin(dot(id,float2(44.1,39.7)))*3781.6);
float2 fw=clamp(fwidth(f)*.54,.03,.51);
float2 mask=1-smoothstep(float2(.41,.32)-fw,float2(.41,.32)+fw,p);
float3 cool=lerp(float3(.175,1.52,2.56),float3(2.9,1.32,.413),step(.58,frac(R*9)+.15*band));
float lit=smoothstep(.38,.84,.49*hash+.83*band)*(.33+.74*hash);
float3 reflection=float3(.013,.037,.078)+float3(.091,.034,.13)*pow(.5+.5*sin(uv.x*.045+R*32),6);
return lerp(reflection+mask.x*mask.y*cool*lit,float3(.133,.225,.304),.68*(1-smoothstep(-900,-310,P.z*.01)));
"""
NEON="""
float y=P.y*.01;
float3 hue=(y<-3600)?float3(.46,3.52,5.8):(y<-2090)?float3(6.9,.16,1.1):(y<-810)?float3(4.5,1.1,.16):(y<1200)?float3(.23,3.85,5.1):(y<2560)?float3(.38,1.23,6.9):(y<3500)?float3(7,1.41,.42):float3(.82,3.94,3.65);
if(P.x>630000 && P.x<634000 && abs(y+150)<790)hue=float3(.18,1.3,1.9);
if(P.z<-44000)hue*=.51;
return hue*(.6+.52*R);
"""
TYPE="""
float y=P.y*.01;
float3 c=y<-3700?float3(6.2,12.1,15.8):y<-2000?float3(15.2,1.62,3.1):y<-850?float3(15.2,5.3,.63):y<150?float3(12.4,9.6,6.2):y<1800?float3(.53,7.6,9.7):y<3000?float3(6.2,9.2,16.6):y<3600?float3(15.3,5.36,1.31):float3(1.27,9.67,5.12);
return c*(y>3600?.58:y<-800&&y>-2100?.73:.94);
"""
SPILL="""
float2 q=(UV-.5)*2;
float3 glow=P.y<-360000?float3(.15,.57,.91):P.y<-180000?float3(1.5,.047,.21):P.y<-80000?float3(1.12,.32,.034):P.y<150000?float3(.092,.68,.9):P.y<300000?float3(.14,.27,1.32):P.y<360000?float3(1.16,.37,.04):float3(.075,.82,.51);
return glow*pow(saturate(1-dot(q,q)),3)*.46;
"""
# Colour advertisements on three distinct frontages with a common scan speed.
BANNER="""
float y=P.y*.01;float z=P.z*.01;
float2 q=float2((y+2852)/139,(z-841)/550);
float2 uv=q*float2(.9,3.5);
float phase=T*.115;
float3 c=float3(.036,.016,.099);
if(y<-2000){
 float w=uv.y+sin(uv.x*3-uv.y*2+phase)*.19;
 float sun=length(float2(uv.x,w-.79));
 float3 gradient=lerp(float3(.14,.021,.38),float3(4.95,.039,.63),smoothstep(-2.95,2.6,w));
 c+=gradient*(.32+.57*smoothstep(-.77,.51,cos(w*3.8+uv.x*2)));
 c+=float3(6.81,2.78,1.38)*(1-smoothstep(.632,.69,sun))*smoothstep(.035,.16,frac(w*6));
 float2 v=uv*float2(1.6,.77);v.y+=.58;
 float path=abs(length(v)-.78-.11*sin(atan2(v.y,v.x)*5+T*.59));
 c+=float3(.2,2.69,4.9)*exp(-path*6);
 c+=float3(4.8,.19,.86)*step(abs(w+2.31),.29)*step(.34,frac(uv.x*7.4));
}else if(y>3000){
 q=float2((y-3350)/83,(z-469)/545);
 float dist=length(float2(q.x,(q.y-.12)*4.5));
 float pulse=cos(9*dist-T*.82);
 c+=lerp(float3(.13,.012,.31),float3(.34,1.92,4.81),smoothstep(.42,.88,pulse));
 c+=float3(6.74,1.63,.32)*(1-smoothstep(.32,.46,dist));
 c+=float3(2.58,.045,.63)*step(.48,frac(q.y*10))*step(.71,abs(q.y));
}else{
 float2 st=float2((y-2086)/98,(z-781)/758);
 float2 hex=st*float2(2.1,14);
 hex.y+=.5*fmod(abs(floor(hex.x)),2);
 float2 uv2=abs(frac(hex)-.5);
 float d=max(uv2.y,dot(uv2,float2(.87,.5)));
 float m=pow(saturate(.5+.5*cos(st.y*7+T*.26+st.x)),3);
 c+=float3(.42,.061,1.64)*m+float3(.37,2.02,5.95)*(1-smoothstep(.014,.083,abs(d-.4)))*(.21+.9*m);
 c+=float3(2.92,.053,.63)*pow(saturate(.5+.5*cos(3.2*st.y-T*.38)),4);
}
return c*(.96+.04*cos(z*.66));
"""
VAPOUR="""
float2 q=float2(UV.y-.5,UV.x);float h=q.y;
float2 p=P.yz*.00015+R*73;p.y-=T*.081;
float t=.55+.23*sin(p.x*2.9+p.y*2.2+sin(3.4*p.y))+.16*cos(5.4*p.x-3.8*p.y+T*.17);
float x=q.x-.18*h*h+.037*h*sin(10*h-T*.28+R*33);
float e=x/(.033+.28*h);
float b=exp(-e*e*1.51)*smoothstep(.0,.071,h)*pow(1-h,1.61);
return lerp(float3(.85,.526,.315),float3(.31,.55,.91),R)*b*t*1.26;
"""
