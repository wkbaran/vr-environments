"""Floor 68. Two independent glazed lifts, occupied room captures and timed lighting."""
lift="""
float east=step(7000.,P.x);
float y=P.y-lerp(-3310.,8900.,east);
float z=P.z-lerp(2100.,1130.,east);
float lane=step(0.,y);
float x=(abs(y)-129.)/118.;
float speed=lerp(61.,78.,lane)+8.*east;
float phase=frac(T/speed+.21*lane+.38*east+.086);
float here=1.-abs(2.*phase-1.);
float floors=lerp(0.,6.,smoothstep(.026,.402,here))+7.*smoothstep(.514,.941,here);
float h=z-(-5134.+394.*floors);
float shell=smoothstep(-17.,3.,h)*(1.-smoothstep(317.,339.,h));
float edge=1.-smoothstep(.77,.94,abs(x));
float cabin=edge*smoothstep(31.,58.,h)*(1.-smoothstep(274.,296.,h));
float light=exp(-abs(h-281.)*.097)+.36*exp(-abs(h-50.)*.18);
float frame=1.-smoothstep(.036,.075,abs(x));
float3 wall=float3(.012,.026,.052)+.018*step(.91,frac((z+5134.)/394.));
float3 warm=lerp(float3(.21,.43,.64),float3(.93,.51,.21),lane);
float glint=.04+.06*pow(1.-abs(dot(N,V)),3.);
return wall+glint*float3(.27,.53,.71)+shell*warm*(.054+cabin*(.32+.37*saturate(h/282.))*(1.-frame*.74)+light*4.2);
"""
rooms="""
// Trace into a 3-bay box. A captured room is selected once per suite, then projected at the ray hit.
if(dist<159. && glow>.01){
 float3 D=normalize(float3((t/depth-.5)*2.,(wall.x-.5)*2.0,(wall.y-.5)*1.42)+float3(.00001,0.,0.));
 float variant=frac(seed*157.8);
 D.y*=lerp(-1.,1.,step(.5,frac(seed*53.)));
 float3 roomRGB=0.;
 if(variant<.29) roomRGB=TextureCubeSampleLevel(Office,OfficeSampler,D,1.45).rgb;
 else if(variant<.58) roomRGB=TextureCubeSampleLevel(Flat,FlatSampler,D,1.35).rgb;
 else if(variant<.82) roomRGB=TextureCubeSampleLevel(Suite,SuiteSampler,D,1.45).rgb;
 else roomRGB=TextureCubeSampleLevel(Lobby,LobbySampler,D,1.55).rgb;
 float3 detail=pow(saturate(roomRGB/(roomRGB+.64)),1.07);
 float pauseSeed=frac(seed*839.);
 float change=smoothstep(.83,.975,sin(.059*T+seed*83.))*step(.74,pauseSeed);
 float cinema=step(.76,variant)*(.58+.33*sin(T*.63+13.*seed)+.09*cos(1.73*T));
 float openBay=glow*(1.-.85*blind)*(1.-.81*curtains);
 float3 cast=lerp(float3(.42,.64,.96),float3(1.,.61,.33),smoothstep(.35,.74,seed));
 float3 lamp=detail*cast*(.052+occupancy*(.31+.43*r))*(1.-.90*change);
 lamp+=cinema*float3(.016,.061,.13)*detail;
 float fade=1.-smoothstep(112.,159.,dist);
 aged=lerp(aged,aged*(.25+.17*clean)+lamp*1.22,openBay*fade);
}
"""
def room_sources(E):
 return all(E.does_asset_exist('/Game/CitySampleBuildings/Material/Window/Texture/RoomInteriors/Cubes/CaptureCube_Tex_'+name)
            for name in ['Office2x2x1a','LivingRoom2x2x1a','Bedroom2x2x1a','Lobby2x2x1a'])
def room_inputs(u,m,node,base):
 pins={}
 for pin,name in [('Office','Office2x2x1a'),('Flat','LivingRoom2x2x1a'),('Suite','Bedroom2x2x1a'),('Lobby','Lobby2x2x1a')]:
  tex=u.load_asset('/Game/CitySampleBuildings/Material/Window/Texture/RoomInteriors/Cubes/CaptureCube_Tex_'+name)
  assert tex and isinstance(tex,u.TextureCube)
  pins[pin]=node(m,'TextureObject',-1250,840+210*len(pins),texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 return pins
