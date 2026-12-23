from nocturne import *
from nocturne_util import Batch
def build():
 import city_lighting,basin_mood
 L=layout.load();b=Batch('Radiance')
 H={h['id']:layout.world(L,h['x'],h['y']) for h in L['landmarks']}
 haze=basin_mood.building_haze()
 wash='''
float sY=(P.y+15000)*.0001;
float alt=(P.z+12000)*.00001;
float3 beam=0;
float fan=.14+max(0,alt)*.34;
[unroll]for(int i=0;i<10;i++){
 float f=i-4.5;float center=f*1.50+.27*sin(i*37.4);
 float u=(sY-center)/(fan*(.85+.28*sin(i*21.2)));
 float e=exp(-u*u)*exp(-abs(alt)*1.65);
 beam+=float3(.47,1.42,1.85)*e*(1.25+.75*cos(i*3.7));}
float stripe=.84+.16*sin(P.y*.0032);
beam+=float3(.07,.69,.88)*exp(-abs(alt)*1.32)*stripe+.12*float3(.1,.9,.83);
beam*=.45+.55*saturate(-N.x);
'''
 windows=city_lighting.GLASS.replace('WARM_FRACTION','.23').replace('DISTRICT_GAIN','2.65').replace('transmission);','transmission)+beam;')
 glass=texture('Prism',haze+wash+windows)
 frame=texture('PrismFrame',haze+wash+'return lerp(air,float3(.034,.095,.103)*face,transmission)+beam*.76;')
 # A continuous illuminated print on the south facade. All coordinates in world cm.
 poster=texture('SolarTide','''
float x=(P.y+15000)/36000;float y=(P.z-114900)/36000;
float2 q=float2(x,y);
float3 col=lerp(float3(3.85,.14,.14),float3(6,.64,.31),saturate(y*.52));
float sun=1-smoothstep(.278,.298,length(q-float2(.028,1.48)));
col=lerp(col,float3(7.2,3.8,1.98),sun);
float2 c=float2(x-.13*sin((y-.52)*5),y-1.09);
float ink=1-smoothstep(.92,1.07,length(c/float2(.138,.54)));
float2 tail=float2(x+.075+.32*(y-.74),y-.55);
ink=max(ink,step(abs(tail.x),(.82-y)*.68)*smoothstep(.35,.62,y+abs(tail.x)*.8));
float fin=1-smoothstep(.94,1.0,length(float2((x+.14-.84*(y-1.06))/.082,(y-1.06)/.235)));
ink=max(ink,fin);
col=lerp(col,float3(.058,.105,.16)+float3(.45,.016,.008)*smoothstep(.55,.8,sin(x*17+y*14)),ink);
col+=float3(5.0,2.3,1.1)*(1-smoothstep(.012,.032,length(q-float2(-.07,1.445))));
for(int i=0;i<3;i++){
 float land=.6-.12*i+.08*sin(x*8+i*6.9)+.032*sin(x*24+i);
 col=lerp(col,float3(.12,.22,.38)*(3-i),1-smoothstep(land,land+.018,y));}
float cut=step(.14,y)*step(y,.32)*step(abs(x),.415);
float stamp=step(.18,frac(x*8))*step(.1,frac(y*14));
col+=cut*stamp*float3(3.4,3.4,2.9);
col+=step(abs(y-.082),.019)*float3(.14,2.2,3.8);
return col*(.90+.10*sin(P.z*.0052));''')
 aqua=texture('Turquoise','return float3(.21,4.6,5.1)*(.85+.15*sin(P.z*.00048));')
 stone=texture('PyramidCeramic',haze+'''
float2 tile=float2(P.y+P.x*.42,P.z)/float2(1040,920);
float id=frac(sin(dot(floor(tile),float2(13.86,40.12)))*31283.7);
float3 panel=float3(.016,.064,.098)*(.25+.75*id)*face;
float3 port=float3(.95,2.25,2.6)*step(.962,id)*step(.64,frac(tile.y))*step(.2,frac(tile.x));
return lerp(air,panel+port,transmission);''')
 for a in actors():
  key=group(a).split('/')[-1]
  if 'City/Landmarks/' in group(a):
   for c in comps(a):
    for i,m in ({'core':{0:glass,1:frame,3:aqua,4:poster},'obsidian':{2:aqua,3:stone,4:aqua},'lesser':{2:aqua,3:stone,4:aqua}}.get(key,{}) or {}).items():c.set_material(i,m)
  if lab(a)=='Distance haze':
   fog=a.component;fog.set_editor_property('fog_density',.0019);fog.set_editor_property('fog_inscattering_luminance',u.LinearColor(.62,1.12,1.85,1))
  if lab(a)=='Stable exposure':
   s=a.settings;s.set_editor_property('bloom_intensity',.92);s.set_editor_property('bloom_threshold',.16);a.settings=s
 def card(n,p,height,width,m,angle=None):
  x,y,z=p;b.put(n,p,(height,width,1),m,(0,90,math.degrees(math.atan2(y,x-200)) if angle is None else angle),'Plane')
 blur='float2 q=(UV-.5)*2;float r=dot(q,q);return pow(saturate(1-r),3)*'
 glow=texture('CyanScatter',blur+'float3(.25,.92,1.59);',True)
 red=texture('CoralScatter',blur+'float3(.76,.08,.028);',True)
 x,y,z=H['core']
 card('Glass scatter',(x-410,y,175),3090,2320,glow);card('Glass scatter',(x-550,y,-60),850,2410,glow)
 card('Ad scatter',(x-410,y,1660),1600,1080,red)
 for k in ['obsidian','lesser']:
  x,y,z=H[k];card('Glass scatter',(x-145,y,320 if k=='obsidian' else 79),260,220,glow)
 vapour=texture('Inversion','''
float2 q=(UV-.5)*2;
float f=.72+.17*sin(q.y*17+q.x*4+sin(q.y*9)+T*.012)+.11*sin(q.y*33-q.x*8-T*.009);
return lerp(float3(.075,.215,.32),float3(.17,.31,.69),R)*pow(saturate(1-dot(q,q)),2)*f;''',True)
 for j,(x,y,z,h,w) in enumerate([(1610,-380,-505,460,2400),(2150,700,-456,435,2800),(3080,-1530,-255,850,3850),(3340,1040,-235,770,4700),(4910,-1015,-48,1610,6600),(5150,1860,148,1600,3560),(5750,-2980,380,2350,4670),(6650,3210,830,2420,4980)]):
  card('Inversion',(x,y,z),h,w,vapour)
 for i in range(3):
  card('Ad scatter',(4050+i*190,-1740-i*72,65+i*260),780,610,red)
 x,y,z=H['halo']
 rings=texture('Signal','''
float2 p=2*UV-1;float r=length(p);float a=atan2(p.y,p.x);
float rim=1-smoothstep(.018,.06,abs(r-.74));
float spokes=step(.47,frac(a*3.18))*step(abs(r-.63),.042);
float stamp=step(abs(p.x+p.y*.6),.33)*step(abs(p.y),.38)*step(.52,frac((p.y-.4*p.x)*3.8));
float k=step(98000,P.y);
return lerp(float3(6.2,.36,.13),float3(1.6,1.66,1.18),k)*(rim+.64*spokes+.78*stamp+pow(saturate(1-r*r),3)*.24);''',True)
 for side in [-1,1]:
  card('Twin signals',(x,y+side*226,2050-side*37),353,353,rings)
 x,y,z=H['grid']
 holo=texture('Circuitry','''
float2 p=(UV-.5)*2;float fade=saturate(1-dot(p,p));float3 light=0;
[unroll]for(int i=0;i<3;i++){
 float2 cell=mul(float2x2(.82,-.573,.573,.82),p)*float2(4,7)+i*2.47;
 float v=frac(sin(dot(floor(cell),float2(13.97,61.17)))*43718.2);
 float2 f=frac(cell)-.5;float r=length(f);
 float trace=v<.52?abs(abs(f.x+f.y)-.5):abs(abs(f.x-f.y)-.5);
 float stroke=1-smoothstep(.012,.068,trace);
 float dotLight=(1-smoothstep(.042,.115,r))*step(.72,v);
 float arc=(1-smoothstep(.015,.046,abs(r-.31)))*step(.8,v);
 light+=float3(.11,.75,1.8)*(stroke*(v+.15)+arc+dotLight*2);
 p*=1.31;}
return light*fade*fade;''',True)
 card('Grid heart',(x-366,y-319,105),1140,1930,holo,35)
 card('Glass scatter',(x-351,y-309,80),1140,1790,glow,35)
 return b.counts()
