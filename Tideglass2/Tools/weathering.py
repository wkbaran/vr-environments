"""Wet rock in world metres. Triplanar projection, filtered wave slopes and dispersing foam."""
def refine(m,edit):
 rock=m['HeadlandHQ']
 rock=edit(rock,'float band=p.z*1.67',"""
// Surface coverage from the same three metre scan on the cliff, ledges and offshore stack.
float3 axes=pow(abs(n),float3(5.,5.,5.));
axes/=max(.001,axes.x+axes.y+axes.z);
float3 stRock=(p+.128*warp)/3.0;
float3 rockRGB=axes.x*Fault.Sample(FaultSampler,stRock.yz).rgb+
 axes.y*Fault.Sample(FaultSampler,stRock.xz).rgb+axes.z*Fault.Sample(FaultSampler,stRock.xy).rgb;
float relief=dot(rockRGB,float3(.24,.64,.12));
float fissure=smoothstep(.033,.21,relief);
float colony=smoothstep(.014,.082,rockRGB.g-.77*rockRGB.b);
moss=saturate(moss*(.55+.72*colony)+.24*colony*wet);
float band=p.z*1.67""")
 rock=edit(rock,'// Wet run-up',"""
float3 striation=lerp(float3(.55,.63,.72),float3(.45,.84,.39),moss)*rockRGB;
col=lerp(col,striation*(.47+.54*wet),.51)*(.52+.63*fissure);
float3 pxR=ddx(p),pyR=ddy(p);
float3 tR=cross(pyR,n),bR=cross(n,pxR);
float detR=dot(tR,pxR);
float3 derivR=(ddx(relief)*tR+ddy(relief)*bR)*sign(detR);
float3 bumpR=normalize(n-.042*derivR/max(.000001,abs(detR)));
n=normalize(lerp(n,bumpR,.84*(1.-smoothstep(.045,.21,pixel))));
// Wet run-up""")
 rock=edit(rock,'float3(.042,.069,.073)*ledgeMask','float3(.017,.034,.034)*ledgeMask*fissure')
 rock=edit(rock,'col*=.78+.54*ledgeMask+.23*stripe;', 'col*=.79+.39*ledgeMask+.17*stripe;')
 m['HeadlandHQ']=rock
 m['Littoral']=edit(m['Littoral'],'float3 col=wetRock*(.24+.63*light+.23*n.z)*float3(.67,.91,1.02);','''float lichen=smoothstep(.25,.65,c.f(p.xy*.67+p.z*.24)+.18*n.z);
 float3 col=lerp(wetRock*1.54,float3(.052,.127,.069)*(.56+3.4*luma),lichen*.81)*(.48+.54*light+.17*n.z)*float3(.78,.99,1.02);''')
 m['WindGarden']=edit(m['WindGarden'],'float3(.146,.254,.049)','float3(.094,.227,.066)')
 m['WindGarden']=edit(m['WindGarden'],'(.25+.73*light)','(.41+.72*light)')
 m['SoundHQ']=edit(m['SoundHQ'],'(.36+.64*aa)','(.11+.89*aa)')
 sea=m['SoundHQ']
 for a,b in [('float3(.74,1.09,1.33)','float3(.59,.93,1.18)'),('float3(.078,.104,.123)*glint','float3(.045,.066,.079)*glint'),('float threads=1.-smoothstep(.009,.064+.04*(1.-aa),cellular);','''float laceAA=saturate(fwidth(strand)*1.7);
float threads=(1.-smoothstep(.012,.098+.026*(1.-aa),cellular))*(.19+.81*smoothstep(.3,.68,froth));
threads=lerp(threads,.16,laceAA);'''),('float streak=1.-smoothstep(.016,.096,abs(.63*strand+.37*froth-.49));','''float streak=(1.-smoothstep(.022,.126,abs(.63*strand+.37*froth-.49)))*(.23+.77*frothy);
float boil=smoothstep(.35,.68,c.f(wash*float2(.77,1.32)+eddy*1.84+float2(-.078,.23)*T));
float ribbons=smoothstep(.26,.72,.55*froth+.45*strand+.39*(boil-.5));
residual*=.57+.83*boil;
breakers+=.33*surfZone*fold*(.28+.72*ribbons);
col=lerp(col,float3(.069,.245,.263)*(.73+.48*rip),.33*exp(-edge*.143));
'''),('foam*.91+ShoreFoam*(breakers+.51*residual+.16*streak*exp(-edge*.26))','foam*.87+ShoreFoam*(breakers+.43*residual+(.14*streak+.29*ribbons+.18*boil)*exp(-edge*.22))')]:
  sea=edit(sea,a,b)
 m['SoundHQ']=sea
 # Preserve light in occupied homes through the fog. Keep dark bays between them.
 m['HeadlandGalleries']=edit(m['HeadlandGalleries'],'active*2.35','active*2.77')
 m['HabitatHQ']=edit(m['HabitatHQ'],'float3(1.62,1.34,1.13)','float3(1.92,1.52,1.23)')
 for key in ('Littoral','CanopyHQ','HeadlandHQ','WindGarden','HabitatHQ','WinterGardens','HeadlandGalleries','Eaves'):
  m[key]=edit(m[key],'.0062*sprayAir','.0047*sprayAir')
  m[key]=edit(m[key],'.0021+.0013*driftFog','.0017+.00105*driftFog')


 # Let metre-scale bedding, damp clefts and mossy shelves survive texture
 # minification. Share this projection between the loft and the rock scans.
 for key in ('HeadlandHQ','Littoral'):
  m[key]=edit(m[key],'return lerp(airColor,col,depth);',"""
float outerCoast=smoothstep(48.,71.,p.x)*(1.-smoothstep(65.,88.,p.y));
if(outerCoast>.001){
 float2 plane=float2(.51*p.x+.82*p.y+.127*p.z,p.z-.19*p.x+.078*p.y);
 float seamWarp=c.n(plane*.29);
 float rift=c.n(plane*float2(.42,.064)+.41*seamWarp);
 float beds=c.n(plane*float2(.14,.79)+.63*seamWarp);
 float rainTrace=c.n(plane*float2(1.68,.108)+.37*beds);
 float dark=smoothstep(.29,.7,rift*.76+rainTrace*.24);
 float ledges=saturate(.28+.63*n.z+.65*(beds-.43)+.34*(seamWarp-.5));
 float green=smoothstep(.33,.78,ledges)*smoothstep(-9.1,-4.6,p.z);
 float shade=saturate(dot(n,normalize(float3(-.52,.74,.49))));
 float3 basalt=col*(.47+.65*shade+.49*beds+.28*rainTrace);
 basalt+=float3(.105,.154,.175)*ledges*(.26+.74*shade);
 basalt=lerp(basalt,float3(.062,.145,.068)*(.42+shade+.47*rainTrace),green*.72);
 // Air enters the open shelves more readily than the deep vertical joints.
 float protectedFace=dark*(.55+.45*(1.-ledges));
 float reliefShade=.86+.14*shade+.115*beds-.225*protectedFace;
 airColor*=lerp(1.,reliefShade,outerCoast);
 col=lerp(col,basalt*(1.-.44*protectedFace),outerCoast);
 if(p.z< -7.){
  float phaseRock=dot(p.xy,float2(.042,.166))+T*1.296+.20*sin(p.x*.059+.11*T);
  float heightRock=.445*sin(phaseRock)+.042*sin(2.*phaseRock-1.571)+.117*sin(dot(p.xy,float2(-.078,.257))+1.623*T);
  // Water advances fast and drains slowly. Delay the returning front at
  // low elevations until the film above has had time to reach the toe.
  float arrivalAge=frac((phaseRock-1.5707963)*.159154943+.064)*4.8481368-.31028;
  float arrivalTime=T-arrivalAge;
  float train=.5+.27*sin(dot(p.xy,float2(.065,.049))+.223*arrivalTime)+.23*cos(dot(p.xy,float2(-.093,.028))+.164*arrivalTime);
  float driveRock=saturate(.16+.51*train+.21*saturate(dot(n.xy,float2(.245,.969)))+.17*sin(dot(p.xy,float2(-.078,.257))+1.623*arrivalTime));
  float heightLift=.49+2.42*driveRock;
  float upRock=smoothstep(-.22,.43,arrivalAge);
  float downRock=smoothstep(.47,2.43,arrivalAge);
  float reservoir=upRock*(1.-downRock);
  float bubblesRock=c.n(p.xy*3.44+float2(.26,-.39)*T+p.z*2.25);
  float frontRock=lerp(heightRock,heightLift,reservoir)+.35*(rainTrace-.5);
  float surge=p.z+11.-frontRock;
  float wetToe=1.-smoothstep(.06,1.36,surge+rainTrace*.33);
  float releaseRock=arrivalAge-sqrt(max(0.,heightLift-(p.z+11.))*.20387);
  float2 channels=float2(p.x*3.32+p.y*2.51+seamWarp*.67,releaseRock*3.1);
  float rivulet=smoothstep(.36,.72,c.n(channels)+.17*rainTrace);
  float residualRock=smoothstep(.52,.89,releaseRock)*(1.-smoothstep(1.18,2.84,releaseRock));
  float residue=residualRock*rivulet*(1.-smoothstep(-.16,.24,p.z+11.-heightLift));
  col=lerp(col,col*.51+float3(.081,.159,.187)*shade,wetToe*outerCoast);
  col+=float3(.71,1.17,1.37)*residue*outerCoast*(.29+.77*bubblesRock);
  float rimFoam=(1.-smoothstep(-.14,.37,surge))*smoothstep(.19,.69,bubblesRock)*(.39+.61*reservoir);
  col=lerp(col,float3(.82,1.17,1.31),.84*rimFoam*outerCoast);
 }
}
return lerp(airColor,col,depth);""")

 # Slow only the foreshore clock. Sky, foliage and drainage use real seconds.
 import re
 for key in ('HeadlandHQ','Littoral'):
  code=m[key]
  if key=='HeadlandHQ':
   i=code.index('float arrival=')
   j=code.index('float3 nn=',i)
   segment=re.sub(r'\bT\b','(T*.67)',code[i:j])
   code=code[:i]+segment.replace('frac(phase)*4.8481368','frac(phase)*(4.8481368/.67)')+code[j:]
  i=code.index('float phaseRock=')
  j=code.index('float upRock=',i)
  m[key]=code[:i]+re.sub(r'\bT\b','(T*.67)',code[i:j])+'arrivalAge/=.67;\n  '+code[j:]
