"""One-sided area lighting from Verdant residential windows."""
from pathlib import Path
import runpy
root=Path(__file__).resolve().parents[1]
garden=runpy.run_path(str(root/'Tools/garden_spill.py'))
keys=garden['keys']+('Loggia',)
asset='/Game/Verdant/Textures/T_WindowGrid'
tag='Verdant window spill'

def shader(k):
 foliage=k in ('Crown','FernWild','ShrubWild')
 tint={'Crown':'float3(.12,.14,.056)+min(Base.rgb*8.,float3(.87,1.02,.4))',
       'FernWild':'float3(.79,.81,.31)','ShrubWild':'float3(.76,.84,.33)',
       'Shade':'float3(.58,.61,.26)','Banyan':'float3(.72,.51,.26)',
       'Loggia':'float3(.62,.53,.37)'}.get(k,'float3(.91,.84,.72)')
 facing='(.28+.72*abs(ndl))' if foliage else '(.055+.945*saturate(ndl))'
 spec='(.18+.82*abs(ndl))' if foliage else 'saturate(ndl*4.)'
 return """// Paged window lists. Loc includes leaf motion. V is per eye.
 float3 P=Loc*.01;
 int3 page=(int3)floor(P/18.)+int3(2,16,8);
 [branch] if(any((uint3)page>=uint3(32,32,16)))return Base.rgb;
 int addr=page.x+32*page.y+1024*page.z;
 float4 header=round(Bank.Load(int3(addr&1023,addr>>10,0))*255.);
 [branch] if(header.w==0.)return Base.rgb;
 int3 c=(int3)floor(P/3.);
 int3 subcell=c-(page-int3(2,16,8))*6;
 addr=(int)dot(header.xyz,float3(1,256,65536))+subcell.x+6*subcell.y+36*subcell.z;
 float4 entries=round(Bank.Load(int3(addr&1023,addr>>10,0))*255.);
 [branch] if(entries.w==0.)return Base.rgb;
 int start=(int)dot(entries.xyz,float3(1,256,65536));
 float3 delta=P-(float3(c)*3.+1.5);
 float3 R=reflect(-V,N);
 float3 pigment="""+tint+""";
 float3 total=0.;
 [loop] for(int i=0;i<(int)entries.w;++i){
   int pos=start+i*3;
   float4 pane=round(Bank.Load(int3(pos&1023,pos>>10,0))*255.);
   float3 d=delta-(pane.xyz-128.)*.0625;
   pos++;
   float4 shape=round(Bank.Load(int3(pos&1023,pos>>10,0))*255.);
   float2 normal=(shape.xy-128.)/127.;
   float2 tangent=float2(-normal.y,normal.x);
   float2 extent=shape.zw*.0125;
   float outDist=dot(normal,d.xy);
   float2 offset=float2(dot(tangent,d.xy),d.z);
   float2 edge=abs(offset)-extent;
   float reach=pane.w*.025;
   float limit=d.z>0. ? .48 : (reach<3. ? 1.38 : .83);
   if(outDist<-.1 || outDist>reach || edge.x>1.55 || edge.y>limit)continue;
   float front=smoothstep(-.10,.36,outDist)*(1.-smoothstep(.58,reach,outDist));
   float penumbra=.27+.25*outDist;
   float border=1.-smoothstep(-.34,penumbra,edge.x);
   float envelope=front*(.15*(1.-smoothstep(.0,1.55,edge.x))+.85*border)
                      *(1.-smoothstep(.03,limit,edge.y));
   pos++;
   float4 colour=round(Bank.Load(int3(pos&1023,pos>>10,0))*255.);
   float power=colour.x/255.;
   float cool=colour.y/255.;
   [branch] if(colour.w<255.){
     // Match the per-room light cycle and floor mask of M_Atrium.
     float col=colour.x-64.,row=colour.y-128.;
     float group=colour.z+colour.w*256.-16384.;
     float seed=frac(sin(group*1.298)*3431.);
     float apart=frac(sin(73.21*col+91.11*group)*472.31);
     float occupied=smoothstep(.811,.963,seed)*(.27+.73*smoothstep(.31,.71,apart));
     float resident=frac(sin(group*5.64+17.2)*234.78);
     float phase=frac(T*(.0034+.0023*resident)+resident*18.17);
     float awake=smoothstep(.03,.066,phase)*(1.-smoothstep(.58,.61,phase));
     occupied=lerp(occupied,occupied*(.105+.895*awake),step(.75,resident));
     float bankMask=smoothstep(.21,.52,frac(sin(floor(row/4.)*11.3+73.)*172.67));
     power=occupied*(.38+.53*seed)*(.2+.8*bankMask)*.72;
     cool=step(.982,seed);
   }
   float3 tone=lerp(float3(1.,.486,.163),float3(.49,.74,.89),cool);
   float2 target=clamp(offset,-extent*.64,extent*.64);
   float3 L=float3(tangent*target.x,target.y)-d;
   float ndl=dot(N,L)*rsqrt(max(.08,dot(L,L)));
   float diffuse="""+facing+"""/(1.+.46*outDist*outDist);
   // Project the reflected eye ray onto the window, soften distant edges.
   float toward=-dot(normal,R.xy);
   float2 projection=offset+float2(dot(R.xy,tangent),R.z)*outDist/max(.075,toward);
   float2 miss=max(0.,abs(projection)-extent*.85);
   float blur=.22+.29*outDist+.27*(1.-Wet);
   float mullion=.64+.36*smoothstep(.018,.12+.11*outDist,abs(projection.x-.14*extent.x));
   float lobe=exp2(-dot(miss,miss)/max(.09,blur*blur))*smoothstep(.035,.45,toward);
   float glint=Wet*lobe*mullion*"""+spec+""";
   total+=tone*(power*envelope)*(.36*pigment*diffuse+glint*.59);
 }
 return Base.rgb+total;"""

def import_grid():
 garden['import_data'](root/'Saved/Exchange/T_WindowGrid.tga',asset)

def install(selection=keys):
 return garden['attach'](selection,asset,tag,shader,window=True)

if __name__=='__main__':
 import_grid()
 install()
