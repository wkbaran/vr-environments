"""Solenne material modifiers. Wrap the final channels of the existing shader recipes."""
paper="""
float2 xy=P.xy-float2(-138.,6.92);
float grain=dot(xy,float2(.978,.208));
float z=P.z+.014*sin(grain*.73)+.01*sin(grain*1.741);
float slab=sin(9.13*z+.64*sin(6.47*z+.03*grain))*.037+.025*cos(15.7*z);
float fiber=.035*sin(z*52.8+sin(grain*5.2))*(1.-smoothstep(.032,.107,fwidth(z)));
float phase=z*2.15+.077*sin(5.16*z)+.036*cos(4.7*z+.09*grain);
float page=1.-smoothstep(.03,.16,abs(frac(phase)-.5));
float signatures=frac(sin(floor(phase+.5)*47.16)*734.6);
float edge=1.-smoothstep(.13,.34,fwidth(z));
return float3(.715,.488,.297)*(.92+slab+fiber+edge*(.123*(signatures-.5)-.179*page));
"""
glaze="""
// Mottled slip, subtle throwing rings and occasional iron flecks on the celadon.
float3 q=(P-float3(-134,-40.48,44.45));
float2 uv=float2(dot(q.xy,float2(.8,.57)),q.z);
float cloud=sin(dot(q,float3(.81,.55,.57)))+.61*sin(q.z*2.83+cos(q.y*1.67));
float3 tile=q*4.13;
float3 h=frac(floor(tile)*float3(.1031,.11369,.13787));
h+=dot(h,h.yzx+19.19);
h=frac((h.xxy+h.yzz)*h.zyx);
float grain=length(frac(tile)-(.25+.5*h));
float fleck=(1.-smoothstep(.065,.219,grain))*step(.77,h.z)*(1.-smoothstep(.11,.59,fwidth(q.z)));
float band=sin(uv.y*13.6+.27*sin(uv.x*.91))*(1.-smoothstep(.064,.28,fwidth(q.z)));
"""
# The cylindrical tower is centred at 75,2,-40 metres. Project weathering in arc length.
ledge="""
float3 local=P*.01-float3(75.,2.,-40.);
float r=length(local.xy);
if(r>15.||r<6.7||local.z>27.)return C;
float drum=step(6.8,r)*step(r,14.7)*step(local.z,26.9);
float2 uv=float2(atan2(local.y,local.x)*4.4563384,local.z/4.307);
float2 cell=floor(uv);
float2 f=frac(uv);
float3 h=frac(cell.xyx*float3(.1099,.1437,.13787)+float3(.43,.17,.39));
h+=dot(h,h.yzx+19.19);
h=frac((h.xxy+h.yzz)*h.zyx);
float joint=min(f.x,1.-f.x);
float arc=uv.x*14.+.085*sin(P.z*.063+cell.x);
float noise=.5+.25*sin(arc*2.7+sin(arc*4.11))+.25*cos(arc*8.7+cos(arc));
float drain=(1.-smoothstep(.017,.098,joint))*(.21+.79*noise);
float shadow=1.-smoothstep(.02,.15,abs(f.y-.016));
float drip=smoothstep(.34+.47*h.y,.98,f.y)*(.31+.69*noise);
float age=.52+.48*h.z;
float film=saturate(.39*drain+.34*drip+.19*shadow+.127*noise);
// Outlets lie at 0.616, 0.888 and 1.160 half turns, measured on ExchangeRim.
float turns=frac(atan2(local.y,local.x)/6.2831853)*2.;
float seam=abs(frac((turns-.616)/.272+.5)-.5);
float footing=abs(uv.y-round(uv.y));
float lip=1.-smoothstep(.038,.155,footing);
float outlet=exp(-seam*12.)*lip;
float floorTone=frac(sin(94.36*round(uv.y)+.97)*132.1);
float patina=lip*(.14+.49*floorTone)*(.51+.49*noise);
film=saturate(film+.35*outlet+.25*patina);
float3 weathered=lerp(float3(.67,.64,.59),float3(1.,.986,.935),age)*(1.-film*age);
float3 bronze=lerp(float3(.48,.58,.73),float3(1.22,.78,.47),floorTone);
weathered*=lerp(float3(1.,1.,1.),bronze,patina);
return C*lerp(float3(1.,1.,1.),weathered,drum)+drum*outlet*float3(.025,.014,.005)*noise;
"""
office="""
float2 q=float2(P.x+P.y,P.z)/float2(202.,394.);
float2 cell=floor(q);
float2 f=frac(q);
float3 h=frac(cell.xyx*float3(.1031,.11369,.13787)+float3(.139,.731,.29));
h+=dot(h,h.yzx+19.19);
h=frac((h.xxy+h.yzz)*h.zyx);
float nearBand=smoothstep(960.,1700.,length(P.xy))*(1.-smoothstep(11300.,16100.,length(P.xy)));
float cover=step(.43,h.y)*smoothstep(.03+h.x*.88,.055+h.x*.88,f.y);
float slats=.76+.24*smoothstep(.06,.2,frac(f.y*17.))*(1.-smoothstep(.029,.088,fwidth(q.y)));
float2 pos=f+clamp(float2(V.x-V.y,V.z),-.7,.7)*(.048+.27*h.z);
float wall=smoothstep(.015,.087,min(pos.x,1.-pos.x));
float desk=(1.-smoothstep(.10,.14,abs(pos.y-.29)))*step(.62,h.z)*smoothstep(.27,.29,pos.x);
float3 color=lerp(float3(.69,.84,1.05),float3(1.08,.924,.736),h.z);
color*=lerp(.57,1.21,smoothstep(.12,.87,h.x))*(.67+.33*wall)*(1.-.51*desk);
color=lerp(color,float3(.59,.56,.51)*slats,cover*.83);
return C*lerp(float3(1.,1.,1.),color,nearBand);
"""
bounce="""
float west=1.-smoothstep(0.,77.,abs(P.x+425.));
float north=1.-smoothstep(0.,71.,abs(P.y-198.));
float inside=step(-448.,P.x)*step(P.x,0.)*step(-286.,P.y)*step(P.y,206.)*step(0.,P.z)*step(P.z,302.);
float shelf=saturate(west+north)*smoothstep(37.,81.,P.z)*(1.-smoothstep(208.,274.,P.z));
float under=(1.-smoothstep(18.,66.,P.z))*(1.-smoothstep(55.,121.,length(P.xy-float2(-181.,-38.))));
float base=exp(-abs(P.y-168.)*.041)*exp(-abs(P.z-3.)*.092)*step(-424.,P.x)*step(P.x,-113.);
float toe=exp(-abs(P.x+393.)*.034)*exp(-abs(P.z-2.)*.096)*step(P.y,51.);
float warmth=base*(.56+.44*smoothstep(-410.,-164.,P.x))+.46*toe;
float valance=exp(-abs(P.x+260.)*.125)*exp(-abs(P.z-103.)*.082)*smoothstep(-160.,-135.,P.y)*(1.-smoothstep(18.,45.,P.y));
return C+inside*(float3(.014,.057,.099)*valance+float3(.019,.028,.041)*warmth+float3(.004,.009,.016)*shelf+float3(.0048,.0043,.0045)*under);
"""
def finish_output(k,send,h,pos,node,mat,sample_transfer):
 def wrap(color,port,pin=''):
  m=mat()
  def modify(code,size=3,**extra):
   return h(m,code,dict(P=pos(),C=color,**extra),size)
  if k=='Glaze' and port=='EMISSIVE_COLOR':
   color=modify("""
float3 p=P*.01;
if(abs(p.x-57.)>11.1 || abs(p.y+33.)>11.14 || p.z<21. || p.z>40.2 || N.y<.8)return C;
float level=(p.z-21.)/4.8;
float w=21.-3.*floor(level);
float x=(p.x-57.)/w+.5;
float2 grid=float2(x*round(w/1.56),level);
float2 f=frac(grid);
float2 id=floor(grid);
float unit=frac(sin(dot(float2(floor((id.x+id.y)/3.),id.y),float2(17.31,4.21))+.43)*936.3);
float j=frac(sin(dot(id,float2(7.11,11.73))+.15)*483.);
float pane=smoothstep(.02,.105,min(f.x,1.-f.x))*smoothstep(.12,.16,f.y)*(1.-smoothstep(.74,.801,f.y));
float2 view=f+float2(-V.x,-V.z)*(.35+.37*unit);
float closed=smoothstep(.19+.53*unit,.24+.53*unit,f.y)*step(.43,j);
float recess=.29+.71*smoothstep(-.31,.49,view.x);
float3 tone=lerp(float3(.21,.43,.71),float3(.86,.485,.26),step(.64,unit));
float3 light=tone*step(.47,unit)*(.15+.47*j)*recess*(.49+.43*f.y)*(1.-.71*closed);
float reflection=exp(-abs(.51+(p.x-57.)*.149+.17*j+V.x)*3.)*(.12+.65*j);
return C*(.46+.43*pane)+pane*(light+float3(.29,.054,.18)*reflection);
""",N=node(m,'PixelNormalWS',-995,366),V=node(m,'CameraVectorWS',-973,432))
  if k=='Gold' and port=='EMISSIVE_COLOR':
   # Oriel roof ring at 57.08 m. Below that leave only faint reflections in bronze.
   color=modify("""
if(length(P.xy-float2(32700.,10500.))>2060.)return C;
float band=1.-smoothstep(19.,50.,abs(P.z-5708.));
float crown=smoothstep(5670.,6230.,P.z);
float3 bronze=float3(.026,.038,.063)+C*(.009+.006*cos(P.z*.003+P.y*.009));
return lerp(bronze,C,max(band,.72*crown));
""")
  if k=='Linen' and port in ('BASE_COLOR','EMISSIVE_COLOR'):
   color=modify("""
float b=exp(-abs(P.x+252.8)*.42)*step(abs(P.y+58.),96.6)*step(P.z,51.);
float roll=smoothstep(0.,5.,min(abs(P.y+89.1),abs(P.y+26.2)));
return C*(1.-b*(.54+.27*roll));
""")
  if k=='Rust' and port in ('BASE_COLOR','EMISSIVE_COLOR'):
   color=modify("""
if(P.x> -380. || P.z<78. || P.z>230.)return C;
float l=dot(C,float3(.33,.49,.18));
if(P.z>184.)return l*float3(.18,.49,.61);
if(P.z>132.)return l*float3(1.17,.71,.34);
return C*float3(.71,.79,.88);
""")
  if k=='Aloe' and port in ('BASE_COLOR','EMISSIVE_COLOR'):
   color=modify("""
if(P.x> -380.)return C;
float clay=smoothstep(.045,.24,C.r)*(1.-smoothstep(.98,1.42,C.g/max(C.r,.001)));
float3 slip=P.y>0.?float3(.16,.28,.31):float3(.68,.39,.23);
return C*lerp(float3(1.,1.,1.),slip,clay*step(P.z,238.));
""")
  if k=='Pot':
   if port=='ROUGHNESS':color=modify(glaze+'return clamp(.37+.027*cloud+.022*band+.088*fleck+.12*(C-.28),.29,.5);',1)
   if port=='BASE_COLOR':color=modify(glaze+'return C*(1.+.036*cloud+.017*band-.37*fleck);')
   if port=='EMISSIVE_COLOR':color=modify(glaze+'return C*(.54+.031*cloud+.01*band);')
  if k=='Paper':
   if port=='ROUGHNESS':color=modify('return .91+0.*C+0.*P.z;',1)
   if port=='BASE_COLOR':color=modify(paper)
   if port=='EMISSIVE_COLOR':color=modify('return C*float3(.84,.59,.42)+0.*P;')
  if k in ('Warm','Lit','Dim') and port=='EMISSIVE_COLOR':
   color=modify(office,V=node(m,'CameraVectorWS',-1090,660))
  if k in ('Skin','Steel','Wet','Dark','Glaze','Panel') and port=='EMISSIVE_COLOR':
   color=modify(ledge)
  if k=='Glow' and port=='EMISSIVE_COLOR':
   color=modify("""
float shelf=step(-446.,P.x)*step(P.x,-110.)*step(-284.,P.y)*step(P.y,205.);
float eastBar=step(abs(P.y-174.5),1.12)*step(abs(frac((P.z-127.9)/52.1+.5)-.5),.021);
float westBar=step(abs(P.x+406.),1.14)*step(abs(frac((P.z-72.5)/54.+.5)-.5),.023);
float strip=max(eastBar,westBar);
float fixture=step(65.,P.z)*step(P.z,243.)*shelf*strip;
float headboard=step(abs(P.x+261.5),1.4)*step(abs(P.z-104.6),.68)*step(abs(P.y+58.),98.);
if(P.z<7.6 && P.y>166. && P.y<174. && P.x< -115.)return float3(.008,.019,.03);
float task=max(fixture,headboard);
float cove=step(285.,P.z);
float lum=dot(C,float3(.36,.49,.15));
return lerp(C,lum*float3(.53,.847,1.11),saturate(task+cove))*(1.-.63*fixture)*(1.-.76*headboard);
""")
  if k in ('Timber','Stone','Linen','Petrol','Rug') and port=='EMISSIVE_COLOR':
   color=modify(bounce)
   ao=sample_transfer()
   if ao is not None:
    color=modify('''
float shadow=saturate(A.r);
float3 flux=float3(.027,.029,.041)*A.g+float3(.005,.019,.051)*A.b;
return C*(1.-.21*(1.-max(A.g,A.b)))+flux*(.28+.72*shadow);
''',A=ao)
  return send(color,port,pin)
 return wrap
