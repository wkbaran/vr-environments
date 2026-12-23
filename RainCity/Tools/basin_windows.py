"""Original residential materials and the independent suite occupancy schedule."""
TENEMENTS='''
float2 world=P.xy*.01-float2(200,0);
float dist=length(world);float height=P.z*.01;
float north=abs(N.x)>abs(N.y);
float2 uv=float2(north?P.y:P.x,P.z)*.01;
float scale=lerp(1,2.9,smoothstep(2600,9300,dist));
float2 cells=uv/(float2(3.6,4.15)*scale);
float2 id=floor(cells);float2 a=abs(frac(cells)-.5);
float2 fw=clamp(fwidth(cells),.035,.95);
float2 mask=1-smoothstep(float2(.3,.25)-fw*.47,float2(.3,.25)+fw*.47,a);
float hash0=frac(sin(dot(floor(cells/float2(5,3)),float2(73.19,39.34))+31*R)*35782.6);
float room=frac(sin(dot(id,float2(19.3,7.25))+140*R)*42134.5);
float floorSeed=frac(sin(id.y*95.325+19*R)*6834.2);
float lit=step(.66-.28*R,hash0)*step(.28,room)*step(.28,floorSeed);
float3 lamp=lerp(float3(.86,1.95,2.72),float3(3.7,1.86,.69),step(.37,frac(R*19)+room*.22-.11));
float3 base=float3(.018,.044,.062)*(.72+.43*R)*(.56+.42*abs(N.y));
float power=(.22+1.32*room*room)*(.43+1.15*floorSeed)*(.34+.84*R);
float3 local=base+lamp*mask.x*mask.y*lit*power;
float2 roof=P.xy*.01/(5.9*scale);
float panel=frac(sin(dot(floor(roof),float2(51.34,31.22)))*33738.2);
local=lerp(local,base*1.2+float3(.009,.019,.022)*panel,step(.7,abs(N.z)));
float low=exp(-abs(height+990)/420);
float3 air=lerp(float3(.147,.29,.39),float3(.26,.41,.48),low);
float tr=exp(-dist/7900)*(.91-.38*low);
return lerp(air,local,tr);'''
HILLSIDESUITES='''
float2 uv=float2(abs(N.x)>.5?P.y:P.x,P.z)*.01;
float2 p=uv/float2(4.1,3.75);float2 st=frac(p);
float2 cell=floor(p);
float h=frac(sin(dot(cell,float2(18.71,79.32))+R*67)*14323.8);
float block=frac(sin(dot(floor(p/float2(3,2)),float2(25.7,18.26))+R*22)*26757.43);
float3 stone=float3(.057,.092,.112)*(.68+.32*abs(N.y));
float3 inside=lerp(float3(.42,1.25,1.84),float3(2.35,1.22,.48),step(.3,block));
float curtains=.47+.43*step(.54,frac(st.x*3+h))+.10*sin(st.x*71);
float3 rooms=lerp(float3(.009,.029,.045),inside*curtains*(.3+.64*h),step(.74,h+.51*block)*step(.4,block+h*.6));
float mask=step(.14,st.y)*step(st.y,.814)*step(.061,st.x)*step(st.x,.915)*(1-step(abs(st.x-.46),.022));
float3 local=lerp(stone*(.64+.32*h),rooms,mask);
local+=float3(.065,.138,.169)*step(.936,st.y);
return lerp(local,float3(.12,.218,.29),.18);'''

def evening(code,before,grid,level,share,width):
 # A stable hash of a particular suite. Time affects only the smooth envelope.
 assert code.count(before)==1
 rhythm=f"""
float2 suite=floor({grid}/float2({width},1));
float3 key3=frac(float3(suite,R*389.2)*float3(.1031,.1030,.0973));
key3+=dot(key3,key3.yzx+33.33);
float3 plan=frac((key3.xxy+key3.yzz)*key3.zyx);
float spanSec=lerp(230,530,plan.y);
float elapsed=frac(T/spanSec+plan.z)*spanSec;
float ramp=lerp(3.2,7.8,frac(plan.y*13.47));
float endSec=spanSec*lerp(.32,.66,frac(plan.z*19.31));
float visit=smoothstep(0,ramp,elapsed)*(1-smoothstep(endSec,endSec+ramp,elapsed));
float activeSuite=1-step({share},plan.x);
float target=lerp(.67,.085,step(.22,{level}));
{level}=lerp({level},target,visit*activeSuite);
"""
 return code.replace(before,rhythm+before)
