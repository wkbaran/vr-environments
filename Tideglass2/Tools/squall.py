"""Shader changes relative to the exported V3 graphs. Original material pins and instance controls stay connected."""
from pathlib import Path
original=Path(__file__).parent/'Original'
def source(name,prop='EMISSIVE_COLOR'):return (original/(name+'_'+prop+'.usf')).read_text()
def edit(s,a,b):
 assert a in s,a
 return s.replace(a,b)
noise=source('CloudbankV3').split('float3 ray=')[0]
# Area emitters use the same superellipse and elevations as the coastal suites.
suites=[(17,-12.3,-1.9,5.4,4.6),(17.8,-13.2,1.96,5.5,4.55),(11,-16,6.6,4.2,3.8),(28,-12.6,6,6.6,5.4),(33,-14.2,10.1,5,4),(38,-5.7,-4.3,5,4.4),(47,-4.8,-1,5,4),(53,-1,-5,4,4),(59,-7,5,5,4),(70,2,-3,4,4),(80,3,-6,4,4)]
spill="""
float washLight=0.;
if(p.x<89. && p.y<12. && p.z>-9.){
 float2 faceDelta;
 float dzRoom;
"""
for x,y,z,a,b in suites:
 spill+=f"""
 faceDelta=abs(p.xy-float2({x},{y}))/float2({a},{b});
 dzRoom=p.z-({z+1.86});
 if(max(faceDelta.x,faceDelta.y)<2.1 && abs(dzRoom)<5.){{
  float2 f2=faceDelta*faceDelta;
  float gapRoom=abs(sqrt(sqrt(dot(f2,f2)))-.95);
  washLight+=exp2(-6.4*gapRoom*gapRoom-.32*dzRoom*dzRoom)*(.55+.45*smoothstep(.2,.8,c.n(p.xy*.64)));
 }}
"""
spill+="""
}
"""
layout=original.parent.parent/'Art/villa_layout.json'
if layout.exists():
 import math,json
 spill="float washLight=0.;\nif(p.x<102. && p.y<34. && p.z>-8.){\n float2 localRoom; float2 faceDelta; float dzRoom;\n"
 for x,y,z,az,l,d,h,style in json.loads(layout.read_text()):
  cs,sn=math.cos(az),math.sin(az)
  spill+=f"localRoom=mul(float2x2({cs:.6f},{sn:.6f},{-sn:.6f},{cs:.6f}),p.xy-float2({x},{y}));\n"
  lights=[(0,0,z+h*.5,l*.5,d*.5,.61)]
  if style!=1:lights.append((-.118*l,-.25*d,z+h+1.79*min(1.,h/2.91),.4255*l,.367*d,1.47))
  for dx,dy,up,a,b,power in lights:
   spill+=f"""
   faceDelta=abs(localRoom-float2({dx},{dy}))-float2({a},{b});
   dzRoom=p.z-({up});
   washLight+={power}*exp2(-.31*dzRoom*dzRoom-.33*pow(abs(max(faceDelta.x,faceDelta.y)),2.));
   """
 spill+="washLight*=.48+.52*smoothstep(.22,.78,c.n(p.xy*.73));}\n"
air="""
float3 dir=-normalize(V);
float sunward=pow(saturate(dot(dir.xy,float2(-.9205,.3907))),13.);
float2 airCoord=float2(p.x*.014+p.y*.009,p.z*.026-p.x*.005)+T*float2(.007,-.002);
float driftFog=.235+.39*c.n(airCoord)+.14*c.n(airCoord*1.83+4.3);
float sprayAir=(1.-smoothstep(-9.,1.2,p.z))*(.22+.84*driftFog);
float curtain=smoothstep(41.,145.,D)*smoothstep(.28,.77,driftFog);
float3 skyHaze=lerp(float3(.94,1.29,1.59),float3(2.78,2.13,1.6),sunward);
float depth=exp2(-max(D-4.,0.)*.89*(.0021+.0013*driftFog+.0062*sprayAir+.0037*curtain+.0027*smoothstep(55.,175.,D)));
float3 airColor=skyHaze*(.76+.17*driftFog);
return lerp(airColor,col,depth);
"""
def outdoors(name,extra=''):
 return source(name).rsplit('float3 dir=-normalize(V);',1)[0]+extra+air
materials={}
materials['Littoral']=noise+"""
float3 n=normalize(SlopeNormal); n*=sign(dot(n,V));
float3 scan=Stone.Sample(StoneSampler,UV).rgb;
float luma=dot(scan,float3(.29,.59,.12));
float moss=smoothstep(.004,.056,scan.g-scan.r*.83)*saturate(.5+.65*n.z);
float3 wetRock=lerp(float3(.18,.24,.28)*(.16+4.1*luma),scan*float3(.78,1.35,.94),moss);
float edge=pow(1.-saturate(dot(n,V)),3.);
float light=saturate(dot(n,normalize(float3(-.56,.59,.67))));
float3 col=wetRock*(.24+.63*light+.23*n.z)*float3(.67,.91,1.02);
col+=float3(.092,.13,.16)*edge*(1.-.7*moss)*(.2+.8*light);
"""+spill+"""col+=float3(.18,.063,.017)*washLight*(.46+2.8*luma);"""+air
materials['WindGarden']=noise+"""
float3 n=normalize(SlopeNormal);n*=sign(dot(n,V));
float v=frac(UV.y);float u=abs(UV.x-.5);
float grade=floor(UV.y*.5)/3.;
float3 leaf=lerp(float3(.018,.098,.057),float3(.146,.254,.049),grade);
float light=saturate(dot(n,normalize(float3(-.43,.44,.79))));
float fineAA=1.-smoothstep(.016,.10,fwidth(UV.x));
float vein=1.-smoothstep(.009,.039,u);
float stria=.5+.5*sin((v-.32*u)*66.);
float3 col=leaf*(.25+.73*light)*(.55+.63*v)*(1.+fineAA*(.45*vein+.14*stria));
col+=float3(.08,.15,.18)*pow(1.-saturate(dot(n,V)),3.)*(.19+.81*light);
if(UV.y>=8.)col=float3(.023,.041,.016);
"""+spill+"""col+=washLight*float3(.41,.121,.019)*(.16+.84*light)*(.35+.68*v);"""+air
materials['Eaves']=noise+"""
float3 n=normalize(SlopeNormal);
float3 col=float3(.029,.048,.06)*(.56+.45*n.z)+float3(.11,.12,.13)*pow(1.-abs(dot(V,n)),4.);
if(UV.y>1.)col=float3(10.3,4.1,1.24);
"""+air
garden_wpo="""
float3 p=(P-float3(20000,0,-15000))*.01;
float gust=sin(.31*p.x+.23*p.y+T*1.21)+.55*sin(.88*p.x+.39*p.z+1.87*T);
float bend=UV.y>=8.?0.:frac(UV.y*.9999+.00001);
return float3(1.1,.51,.37)*gust*bend*bend;
"""
rock=outdoors('HeadlandHQ',spill+"""
float fracture=c.volume(p*float3(1.6,1.8,3.6)+warp*.59);
float ledgeMask=smoothstep(.22,.83,fracture+.26*n.z);
float stripe=c.volume(p*float3(2.3,2.6,.38)+warp*.42);
float glaze=(1.-smoothstep(-8.8,-3.2,p.z))*(.45+.55*stripe);
col*=.78+.54*ledgeMask+.23*stripe;
col+=float3(.042,.069,.073)*ledgeMask*(.36+.64*wet);
col+=float3(.12,.17,.21)*glaze*pow(1.-saturate(dot(nn,V)),2.)*stripe;
col+=float3(.22,.077,.018)*washLight*(.4+.94*stripe);
""")
materials['HeadlandHQ']=rock
materials['CanopyHQ']=outdoors('CanopyHQ',spill+"""
col*=float3(.91,1.01,1.04);
col+=float3(.48,.155,.026)*washLight*(.16+.84*abs(n.z))*(.38+.62*Exposure.x);
""")
materials['HabitatHQ']=outdoors('HabitatHQ',spill+"""
if(k==4 || k==9 || k==11 || k==12 || k==13)col*=float3(1.62,1.34,1.13);
if(k==1 || k==2 || k==3 || k==6 || k==10){
 float streak=c.f(float2(p.x*6.+p.y*5.,p.z*.58));
 col*=float3(.95,1.05,1.13)*(.92+.17*streak);
 col+=float3(.19,.062,.016)*washLight*(.31+.69*streak)*(.32+.68*abs(N.z));
 col+=float3(.038,.073,.095)*pow(1.-saturate(dot(V,N)),2.)*skyOcclusion;
}
""")
materials['WinterGardens']=outdoors('WinterGardens',spill+'col+=float3(.16,.045,.007)*washLight;')
materials['HeadlandGalleries']=edit(outdoors('HeadlandGalleries'),'tint*radiance*(.012+active)','tint*radiance*(.009+active*2.35)')
materials['GlazingHQ']=edit(source('GlazingHQ'),'float cloud=c.n(R.xy*8+R.z*4+.005*T);','''float beads=c.f(float2((p.x+p.y)*24.,p.z*3.1+T*.14));
float cloud=c.f(R.xy*8+R.z*4+.007*T)+.33*smoothstep(.56,.76,beads);''')
mist=edit(source('SeaFretHQ'),'fog*.047','float3(.86,1.29,1.48)*.071')
mist=edit(mist,'c.f(q*float2(2.1,1.64)+p.x*.29+float2(.082*T,.03*T))',
          '.24+.52*c.n(q*float2(1.36,1.12)+p.x*.12+float2(.05*T,.021*T))')
materials['SeaFretHQ']=mist
materials['CloudbankV3']=(original.parent/'HighSky.usf').read_text()
sea=source('SoundHQ')
sea=edit(sea,'float3 N=normalize',"""float2 wrinkles=float2(c.n(q*float2(1.74,4.1)+float2(-.32,.83)*T),c.n(q*float2(3.8,7.9)+T*float2(.34,1.63)))-.5;
slope+=wrinkles*(.089+.061*impact)*(.36+.64*aa);
float3 N=normalize""")
sea=edit(sea,'float3(.014,.066,.149),float3(.034,.34,.449)','float3(.021,.074,.112),float3(.051,.31,.327)')
sea=edit(sea,'float3(.24,.63,1.04),float3(.085,.29,.49)','float3(.74,1.09,1.33),float3(.15,.31,.41)')
sea=edit(sea,'float3 foamColor=',"""
// The leading lip steepens just before the shared phase peaks. Keep torn foam behind it.
float crestPhase=sin(a+.32*lace+.14*rip);
float fold=smoothstep(.72,1.,crestPhase)*smoothstep(.18,.63,h+.21*lace);
float surfZone=(1.-smoothstep(3.,21.,edge))*(.47+.53*bunch);
float frothy=smoothstep(.27,.71,.45*froth+.32*strand+.23*lace+.28*aa*(fine-.5));
float breakers=fold*surfZone*(.23+.89*frothy);
float retreat=exp(-edge*.215)*(.49+.51*sin(edge*.94+T*1.296+3.36*lace));
float residual=retreat*(.23+.57*frothy+.36*threads);
float streak=1.-smoothstep(.016,.096,abs(.63*strand+.37*froth-.49));
foam=saturate(foam*.91+ShoreFoam*(breakers+.51*residual+.16*streak*exp(-edge*.26)));
float glint=pow(saturate(1.-abs(N.y+.13)),11.);
col+=float3(.078,.104,.123)*glint*(.28+.72*rip)*(.48+.52*shoreShadow);
col+=float3(.035,.157,.143)*fold*surfZone;
float3 foamColor=""")
sea=edit(sea,'float3(.94,1.48,2.01),float3(3.12,2.29,1.61)','float3(.94,1.29,1.59),float3(2.78,2.13,1.6)')
sea=edit(sea,'(.004+.0018*swell)','(.005+.0024*swell+.0022*impact)')
materials['SoundHQ']=sea
spray=source('SpindriftHQ')
for a,b in [('opacity*force*.45','opacity*force*.74'),('(.25+1.17*burst)','(.32+1.39*burst)'),('lerp(.23,.85,ribbons)','lerp(.31,1.08,ribbons)'),('mist*.84','mist*1.14'),('mist*.48','mist*.62'),('1.35,2.2,elapsed','1.39,2.38,elapsed')]:spray=edit(spray,a,b)
materials['SpindriftHQ']=spray
spray_wpo=edit(source('SpindriftHQ','WORLD_POSITION_OFFSET'),'(.24+.62*min(tBreak,2.2))','(.33+.84*min(tBreak,2.2))')
spray_wpo=edit(spray_wpo,'3.1*(force-1.)+.55','3.1*(force-1.)+.89')

from weathering import refine
refine(materials,edit)

# The plant film uses the same rain switch as the roof and runs on world time.
import runpy
botany=runpy.run_path(str(original.parent/'rain_garden.py'))
garden_wpo=botany['garden']
gardens=runpy.run_path(str(original.parent/'coastal_garden.py'))
for key in ('WindGarden','CanopyHQ','HeadlandHQ','Littoral'):
 code=materials[key]
 # Replace the old symmetric distance glow with outward-facing apertures.
 start=code.index('float washLight=')
 stop=code.index('float3 dir=-normalize(V);',start)
 import re
 fixed=re.sub(r'col\+=.*?washLight.*?;', '',code[start+len(spill):stop])
 if key in ('WindGarden','CanopyHQ'):
  leaf,sky=('(UV.x>=4.?1.:0.)','saturate(.17+.92*Exposure.x)') if key=='CanopyHQ' else ('(UV.y<8.?1.:0.)','(.64+.36*light)')
  finish=botany['wet']+gardens['patina']('n',leaf,sky)
 else:
  finish=gardens['windows']('n','0.','(.38+.42*c.n(p.xy*2.3+p.z))')
 materials[key]=code[:start]+fixed+finish+code[stop:]

rock_end='return lerp(airColor,col,depth);'
materials['HeadlandHQ']=edit(materials['HeadlandHQ'],rock_end,(original.parent/'Basalt.usf').read_text()+'\n'+rock_end)

leaf_cost=runpy.run_path(str(original.parent/'pixel_cost.py'))
materials['CanopyHQ']=leaf_cost['canopy'](materials['CanopyHQ'])

moss_detail=runpy.run_path(str(original.parent/'near_moss.py'))
for key in ('HeadlandHQ','Littoral'):
 materials[key]=moss_detail[key.lower()](materials[key])
island=runpy.run_path(str(original.parent/'island.py'))
materials['HeadlandHQ']=island['shelter_wash'](materials['HeadlandHQ'])
