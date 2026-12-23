"""Volume density in kilometres, actual 3D position and curved atmospheric shell."""
import unreal as u
def clouds(code,env):
 mat=code['material']('CloudSea')
 add=code['add'];prop=code['prop']
 prop(mat,material_domain=u.MaterialDomain.MD_VOLUME,blend_mode=u.BlendMode.BLEND_ADDITIVE,used_with_volumetric_cloud=True)
 code['col'](mat,'BASE_COLOR',(.93,.95,.989))
 shape=add(mat,'TextureObject',-1100,380,texture=u.load_asset('/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseShape128'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
 small=add(mat,'TextureObject',-1100,660,texture=u.load_asset('/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseErosion32'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
 shape_code="""
float3 p=P*.00001;
float height=AltitudeN;
// Repeated banks pass the canopy. Altitudes are relative to the observation deck.
float3 r=p+float3(-.004,-.013,0.)*T;
float distanceFade=smoothstep(17.,61.,length(p.xy));
float2 xy=r.xy;
r.xy=float2(dot(xy,float2(.819,.574)), dot(xy,float2(-.574,.819)));
r.xy+=float2(.47*sin(r.y*.61),.53*cos(r.x*.71));
float4 a=Texture3DSampleLevel(Shape,ShapeSampler,r*.042+float3(.37,.74,.11),0);
float4 b=Texture3DSampleLevel(Shape,ShapeSampler,r*.10+float3(.26,.71,.46),0);
float4 d=Texture3DSampleLevel(Fine,FineSampler,r*.237+float3(.2,.5,.3),0);
float4 e=Texture3DSampleLevel(Fine,FineSampler,r*.62+float3(.2,.4,.1),0);
float4 f=Texture3DSampleLevel(Fine,FineSampler,r*1.54,0);
float4 h=Texture3DSampleLevel(Fine,FineSampler,r*4.23,0);
float4 j=Texture3DSampleLevel(Fine,FineSampler,r*11.6,0);
float relief=1.6*(a.x-.5)+1.15*(b.x-.5)+.58*(b.y-.5);
float detail=1.08*(d.x-.53)+.62*(e.x-.52)+.36*(f.x-.52)+.185*(h.x-.54)+.084*(j.x-.51)+.038*(Texture3DSampleLevel(Fine,FineSampler,r*29.,0).r-.5);
// Distinct rounded crowns at two scales. Offsetting the grids avoids a regular lattice.
struct CrownField {
 float cap(float2 pt, float scale, float2 seed){
  float2 uv=pt/scale+seed;
  float2 idx=floor(uv);
  float2 jitter=frac(sin(float2(dot(idx,float2(41.17,13.53)),dot(idx,float2(71.3,25.91))))*951.79);
  float2 delta=frac(uv)-.5-(jitter-.5)*.32;
  float width=.28+.15*jitter.x;
  float dome=sqrt(saturate(1.-dot(delta,delta)/(width*width)));
  return scale*(.29+.19*jitter.y)*dome*dome*(1.72-.72*dome);
 }
}; CrownField crowns;
float2 tuft=r.xy+.29*(b.zw-.5)+.14*(d.xy-.5)+.065*(e.xy-.5);
float2 turn=float2(.8*tuft.x-.6*tuft.y,.6*tuft.x+.8*tuft.y);
float big=max(crowns.cap(tuft,1.73,float2(.12,.93)),crowns.cap(turn,1.32,float2(1.25,-.32)));
float small=max(crowns.cap(tuft,.58,float2(.23,.4)),crowns.cap(turn,.393,float2(.69,-.19)));
float curls=max(crowns.cap(tuft,.216,float2(.62,-.71)),crowns.cap(turn,.165,float2(.39,.31)));
float banks=.62*big+1.14*small+1.26*curls;
float tuftNoise=.44*(f.y-.52)+.255*(h.y-.5)+.115*(j.y-.5);
float deck=-2.67+relief*.82+banks+.95*detail+tuftNoise-p.z;
float3 q=float3(p.xy-float2(.004,.013)*T,p.z);
q.xy+=.21*(b.xy-.5)+.136*(d.xy-.5);
q.y=frac((q.y+10.)/20.)*20.-10.;
q.x=frac((q.x+4.)/17.)*17.-4.;
struct Bank {
 float head(float3 q,float3 c,float3 s){return (1.-length((q-c)/s))*min(s.x,s.z);}
}; Bank bank;
float billow=bank.head(q,float3(4.8,-2.6,-1.72),float3(1.43,1.75,1.83));
billow=max(billow,bank.head(q,float3(4.36,-1.65,-1.01),float3(1.12,1.07,1.04)));
billow=max(billow,bank.head(q,float3(3.22,-2.32,-1.27),float3(.86,1.14,.94)));
billow=max(billow,bank.head(q,float3(5.1,-3.22,-.75),float3(.89,1.05,.88)));
billow=max(billow,bank.head(q,float3(6.6,3.1,-1.92),float3(2.05,2.42,1.61)));
billow=max(billow,bank.head(q,float3(6.67,4.02,-1.08),float3(1.51,1.27,1.23)));
billow=max(billow,bank.head(q,float3(5.11,3.27,-1.22),float3(.83,.97,1.14)));
billow=max(billow,bank.head(q,float3(3.23,.1,-1.86),float3(1.05,1.43,1.2)));
billow=max(billow,bank.head(q,float3(2.82,.72,-1.33),float3(.73,.81,.69)));
billow=max(billow,bank.head(q,float3(1.62,-6.68,-1.63),float3(1.64,1.47,1.42)));
billow=max(billow,bank.head(q,float3(-.28,-7.61,-1.52),float3(1.17,1.32,1.16)));
billow=max(billow,bank.head(q,float3(-2.3,4.1,-1.62),float3(1.6,2.,1.55)));
// Keep the observation deck clear at all phases of the wind cycle.
float dist=length(p.xy);
float rolloff=1.-smoothstep(7.5,16.,dist);
float caul=1.03*detail+.42*(b.z-.5)+.15*sin(.024*T+1.6*r.y+.8*r.x);
float towers=billow+caul-1.24+.69*banks+tuftNoise-1.95*(1.-rolloff);
float body=max(deck,towers);
body=min(body,-p.z-1.98+.98*smoothstep(.8,5.2,dist)-.93*smoothstep(8.,18.,dist)+.76*detail+.27*banks+tuftNoise);
float v=smoothstep(-.038-.118*distanceFade,.077+.148*distanceFade,body)*smoothstep(.01,.14,height)*(1.-smoothstep(.952,1.,height));
float density=.0365*v*(1.-.51*distanceFade);
"""
 inputs={'P':'WorldPosition','T':'Time','Shape':shape,'Fine':small,'AltitudeN':'CloudSampleAttribute'}
 code['custom'](mat,shape_code+'return density.xxx;',inputs,'SUBSURFACE_COLOR',240)
 code['custom'](mat,shape_code+'return density*lerp(float3(.043,.063,.083)*(.51+height)*clamp(1.+.78*tuftNoise+.42*detail+.44*(banks-.31),.51,1.62),float3(.196,.259,.32),distanceFade);',inputs,'EMISSIVE_COLOR',930)
 adv=add(mat,'VolumetricAdvancedMaterialOutput',-140,540,multi_scattering_approximation_octave_count=1,const_multi_scattering_contribution=.53,const_multi_scattering_occlusion=.31,const_phase_g=.26,const_phase_g2=-.22,const_phase_blend=.17)
 # Cheap outer envelope for the clear air above the moving banks.
 bound="""float3 p=P*.00001;
float dist=length(p.xy);
float ceiling=-1.98+.98*smoothstep(.8,5.2,dist)-.93*smoothstep(8.,18.,dist);
return float4(step(p.z,ceiling+1.05),0.,0.,0.);"""
 mask=add(mat,'Custom',-492,1530,code=bound,output_type=u.CustomMaterialOutputType.CMOT_FLOAT4,inputs=[prop(u.CustomInput(),input_name='P')])
 assert u.MaterialEditingLibrary.connect_material_expressions(add(mat,'WorldPosition',-875,1530),'',mask,'P')
 assert u.MaterialEditingLibrary.connect_material_expressions(mask,'',adv,'ConservativeDensity')
 code['finish'](mat)
 vc=env['present']['XP | Cumulus'].get_component_by_class(u.VolumetricCloudComponent)
 prop(vc,layer_bottom_altitude=2.15,layer_height=5.0,view_sample_count_scale=10.,shadow_view_sample_count_scale=3.5)
 vc.set_material(mat)
 return mat
