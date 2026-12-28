"""Building-local coordinates, anti-aliased distant offices and differentiated residential windows."""
bays="""
float3 p=W*.01;
float dist=length(p.xy);
float seed=round((UV.y-.01*p.z)/.11);
float3 a=frac((seed+2.83)*float3(.1031,.311,.1917));
a+=dot(a,a.yzx+33.3);
a=frac((a.xxy+a.yzz)*a.zyx);
float floors=3.17+.73*a.z;
float2 coord=float2(UV.x*100./(1.11+.868*a.y),p.z/floors+4.*a.x);
float2 cell=floor(coord);
float2 f=frac(coord);
float2 dd=clamp(fwidth(coord),.01,.84);
float group=2.+floor(a.x*5.);
float2 unit=float2(floor((cell.x+floor(a.y*7.))/group),cell.y);
float3 key=float3(unit,seed+11.);
float3 v=frac(key*float3(.1031,.11369,.13787));
v+=dot(v,v.yzx+33.33);v=frac((v.xxy+v.yxx)*v.zyx);
float row=frac(sin(cell.y*2.187+seed*.837)*67.32);
float section=frac(sin(floor(cell.y/3.)*.934+seed*1.1)*63.91);
float active=step(.26+.36*a.y+.12*row,v.x)*step(.135,row);
float open=lerp(.18,.91,step(.16,section));
float upper=.10+.18*a.x;
float2 side=abs(f-.5);
float2 mask=1.-smoothstep(float2(.431,.5-upper)-.49*dd,float2(.431,.5-upper)+.49*dd,side);
float pane=mask.x*mask.y;
float transom=1.-smoothstep(.036,.036+dd.y,abs(f.y-.72));
float facing=saturate(dot(N,normalize(float3(-.3,-.8,.3))));
float3 glass=lerp(float3(.008,.014,.04),float3(.028,.068,.105),a.x)*(.46+.66*facing+.25*row);
float3 sky=lerp(float3(.020,.087,.179),float3(.096,.028,.112),a.z);
float3 R=reflect(-V,N);
float bend=sin(R.y*18.+R.x*10.+a.y+sin(p.z*.04)*.31);
float band=pow(saturate(bend),6.);
glass+=sky*(.11+.46*band)*(.24+.74*mask.x);
float tx=frac((cell.x+seed)*.517+v.x*2.);
float lamp=(.115+1.66*v.z*v.z)*(.31+.69*row)*(.42+.64*tx);
float temp=frac(v.y*.57+section*.35+a.z*.53);
float3 tone=lerp(float3(.232,.547,.862),float3(1.,.56,.248),smoothstep(.38,.55,temp));
tone=lerp(tone,float3(.54,.865,.793),step(.87,temp));
float corridor=step(.93,row)*step(.44,tx);
float3 light=tone*(active*open*lamp+.029+corridor*.74);
float privacy=step(.76,v.y)*smoothstep(v.z-.1,v.z+.05,f.y);

// Suites span 2-6 panes. Recess the back wall and baffles using the eye vector.
float2 eye=float2(dot(V.xy,float2(-N.y,N.x)),-V.z)/max(.24,abs(dot(N,V)));
float2 q=float2(frac((coord.x+floor(a.y*7.))/group),f.y);
float2 view=q+eye*float2(.6/group,.32);
float roller=step(.56,tx)*smoothstep(.26+.59*v.y,.31+.59*v.y,f.y);
float spotlight=exp(-length((view-float2(.22+.53*v.y,.82))*float2(7.,9.)));
float lampShade=exp(-length((view-float2(.15+.64*v.z,.49))*float2(19.,21.)));
float sideShade=.38+.62*smoothstep(0.,.21,min(view.x,1.-view.x));
float partition=step(.28,v.x)*(1.-smoothstep(.026,.081,abs(view.x-.64)))*step(view.y,.785);
float skirting=1.-smoothstep(.15,.43,view.y);
float blinds=.7+.26*cos(f.y*37.)*(1.-smoothstep(.055,.12,dd.y));
light*=lerp(sideShade*(.29+.69*f.y+spotlight*2.43+lampShade*1.52)*(1.-.76*partition)*(1.-.63*skirting),.56*blinds,roller);
light+=step(.81,v.x)*exp(-abs(f.y-.8)*23.)*float3(.57,.65,.89)*active*open*step(.35,tx);
float hall=step(.81,section)*step(.74,row);
float divider=1.-smoothstep(.052,.1+dd.x,min(f.x,1.-f.x));
glass+=float3(.02,.035,.06)*step(.57,tx)*(.25+.55*band);
float3 c=glass*(1.-.52*divider)+pane*light*(1.-.67*privacy)*(1.-.4*transom);
c+=hall*float3(.89,.376,.109)*smoothstep(.18,.74,f.y)*pane;
float strip=exp(-abs(f.y-.154)*17.)*step(.957,v.y)*active;
c+=float3(.91,.412,.11)*strip;

float fade=smoothstep(.43,1.45,max(dd.x,dd.y));
c=lerp(c,glass+.183*light,fade);
float stripe=1.-smoothstep(.17,.41+dd.x,abs(frac(coord.x/7.)-.5)*7.);
float3 tint=lerp(float3(.04,.59,1.),float3(1.,.024,.224),step(.45,a.z));
c+=tint*stripe*.036*step(.83,a.x)*step(.12,section);
c+=tint*.075*step(.94,row)*open;
float floorFog=1.-exp(-max(0.,-p.z-23.)*.009);
float depthFog=1.-exp(-max(0.,dist-275.)*.00112);
float3 air=lerp(float3(.031,.091,.207),float3(.129,.055,.177),a.z*.56);
float amber=pow(saturate(.5+.5*cos(35.*R.x+17.*R.y+sin(p.z*.013))),6.);
float3 cityLight=lerp(float3(.006,.158,.31),float3(.43,.013,.146),step(.61,sin(11.*R.y+8.*R.x)));
c+=cityLight*amber*(.11+.14*tx)*mask.x;
float corridors=step(.64,a.z)*(1.-smoothstep(.015,.038,abs(frac(coord.y/8.)-.091)));
c+=corridors*tint*.054*step(.19,v.y);
return lerp(lerp(c,air,depthFog),float3(.021,.068,.123),floorFog*.82);
"""
def local(outlook):
 code='float3 p=W*.01; float3 d=float3(0.,0.,27.58);\n'
 for name,x,y,w,h in [('garden',164,-20,17,17),('west',100,-71,21,24),('east',110,122,21,20),('arc',245,169,23,27),('centre',327,105,20,20)]:
  X,Y,Z=outlook['shifts'][name]
  code+='if(abs(p.x-%.2f)<%.2f && abs(p.y-(%.2f))<%.2f)d=float3(%.2f,%.2f,%.2f);\n'%(x,w,y,h,X,Y,Z+(19.7 if name in ('garden','east') else 27.58))
 return code+'return W-d*100.*step(8.,length(p.xy));'
# One full room per lease. Facade transoms stay aligned while shades and color temperature change by suite.
def residences(f):
 f=f.replace('float dist=length(p.xy);','float dist=length(Real.xy)*.01;')
 f=f.replace('float2 id=floor(q)',"""
 float hot=step(abs(p.x-48.),15.7)*step(abs(p.y-68.),10.65);
 float copper=step(abs(p.x-57.),13.12)*step(abs(p.y+33.),13.64);
 float flank=step(.52,abs(N.y));
 float width=lerp(1.67,lerp(1.3125,1.9375,flank),hot);
 width=lerp(width,lerp(1.5625,2.,flank),copper);
 float start=hot*(lerp(57.5,32.5,flank))+copper*(lerp(-45.5,45.,flank));
 q.x=lerp(q.x,(lerp(p.y,p.x,flank)-start)/width,saturate(hot+copper)*(1.-lounge));
 float2 id=floor(q)""")
 f=f.replace('float2 unit=floor(id/float2(3,1));','''float tower=floor(Real.x/3300.)*17.+floor(Real.y/2700.)*13.;
float plan=frac(sin(2.183*id.y+tower)*39.303);
float count=2.+floor(plan*3.99);
float align=floor(frac(3.47*plan)*count);
float2 unit=floor((id+float2(align,0.))/float2(count,1.))+float2(tower,11.*flank);''')
 f=f.replace('frac(q.x/3.)','frac((q.x+align)/count)').replace('float2(5.01,3.1126)','float2(count*width,3.1126)')
 f=f.replace('float occupancy=step(.42+.112*cos(id.y*.88+unit.x*.031)+.075*sin(unit.x*.64),seed);','float occupancy=step(.35+.33*plan+.075*sin(unit.x*.64),frac(seed*4.381));')
 f=f.replace('suite*3.82','suite*1.91').replace('float3 c=shell*.63','float3 c=shell*.53')
 f=f.replace('float nearField=1.-smoothstep(105.,211.,dist);','float nearField=1.-smoothstep(170.,300.,dist);')
 f=f.replace('dist<159.','dist<211.').replace('112.,159.,dist','166.,211.,dist')
 f=f.replace('aged*(.40+.15*clean)+lamp','aged*(.30+.15*clean)+lamp*1.24')
 f=f.replace('c=lerp(c,aged,nearField);','''float curtainGap=smoothstep(.05,.21,abs(uv.x-.39-.19*r));
float sheer=step(.65,frac(15.37*seed))*curtainGap*glow;
float fold=.58+.34*sin(uv.x*43.+2.*sin(uv.x*17.+.2*f.y));
float3 linen=lerp(float3(.037,.062,.106),float3(.53,.271,.117),occupancy)*fold;
aged=lerp(aged,linen,.72*sheer);
float rail=step(.69,plan)*(1.-smoothstep(.012,.046,abs(f.y-.755)));
float swing=step(.72,frac(31.31*bay))*(1.-smoothstep(.018,.049,abs(f.x-.67)));
aged*=1.-.6*max(rail,swing)*glow;
aged+=float3(.054,.19,.386)*glow*step(.924,plan)*(.3+.42*bay);
// Per-lease curtains, set-back dividers and a small number of late-night task lights.
float foreground=saturate(hot+copper);
float louvre=frac(35.23*seed);
float openness=frac(7.841*bay+.31*seed);
float slatHeight=.14+.67*frac(16.54*seed)+.19*(openness-.5);
float down=step(.465,louvre)*smoothstep(slatHeight-.029,slatHeight+.029,uv.y);
float pelmet=1.-smoothstep(.018,.052,abs(uv.y-slatHeight));
float3 shadeCloth=lerp(float3(.032,.044,.069),light*.175,occupancy);
float3 residence=aged*lerp(.41,1.36,smoothstep(.06,.88,openness));
residence=lerp(residence,shadeCloth*(.68+.32*openness),down*.89);
residence*=1.-.64*pelmet*step(.465,louvre);
float2 nook=uv+ray*(.39+1.07*plan);
float jamb=smoothstep(.014,.073,min(nook.x,1.-nook.x));
float console=step(.62,frac(seed*85.1))*smoothstep(.16,.23,nook.x)*(1.-smoothstep(.72,.79,nook.x))*(1.-smoothstep(.26,.32,nook.y));
float pool=exp(-length((nook-float2(.24+.41*seed,.68))*float2(9.,5.)));
residence*= (.46+.54*jamb)*(1.-.71*console);
residence+=float3(.89,.46,.184)*pool*step(.69,frac(seed*9.82))*occupancy*(1.-down);
float3 adTint=lerp(float3(.58,.047,.182),float3(.017,.34,.49),hot);
float glint=exp(-abs(.54*R.x+.27*R.y+.088*sin(q.x*.91)+.124*bay+.033*R.z-.22+.183*hot)*13.);
float streak=exp(-abs(openness-.77)*7.)*(.66+.34*cos(.112*p.z+plan));
residence+=adTint*(.021+.36*glint+.14*streak)*(.32+clean*.37+bay*.67)*(1.-.51*stain);
aged=lerp(aged,residence,foreground*glow);
c=lerp(c,aged,nearField);''')
 return f.replace('dist-99.,0.)*.0059','dist-165.,0.)*.00165').replace('-p.z-4.,0.)*.019','-Real.z*.01-16.,0.)*.008')
