"""Local window projection and rain response adapted from Verdant's film and spill passes."""
from pathlib import Path
import math,json
root=Path(__file__).resolve().parents[1]

def windows(normal,leaf,water):
 # Six houses fit in a short list. No runtime texture indirection or light actors.
 shader="""
struct BayLighting {
 float2 pane(float3 d,float3 norm,float3 ray,float2 halfSize,float spacing,float reach,float leaves){
  float f=d.y;
  float2 margin=abs(d.xz)-halfSize;
  float cutoff=d.z>0.?.61:1.44;
  float penumbra=.27+.29*max(0.,f);
  float beam=smoothstep(-.29,.16,f)*(1.-smoothstep(.79,reach,f))
     *(1.-smoothstep(-.24,penumbra,margin.x))*(1.-smoothstep(.03,cutoff,margin.y));
  float3 L=float3(clamp(-d.x,-.51,.51),-max(.09,f),-d.z+clamp(d.z,-halfSize.y*.74,halfSize.y*.74));
  float nl=dot(norm,L)*rsqrt(max(.025,dot(L,L)));
  float diffuse=lerp(.055+.945*saturate(nl),.39+.61*abs(nl),leaves);
  float2 projection=d.xz+ray.xz*f/max(.075,-ray.y);
  float2 miss=max(0.,abs(projection)-.88*halfSize);
  float blur=max(.15,.21+.24*f);
  float slot=abs(frac((projection.x+halfSize.x)/spacing+.5)-.5)*spacing;
  float mullion=.53+.47*smoothstep(.018,.13+.11*max(0.,f),slot);
  float lobe=exp2(-dot(miss,miss)/(blur*blur))*smoothstep(.04,.48,-ray.y);
  return beam*float2(diffuse/(1.+lerp(.28,.105,leaves)*f*f),lobe*mullion*(.23+.77*abs(nl)));
 }
 float2 bays(float3 d,float3 norm,float3 ray,float2 dims,float height,float sc,float annex,float leaves){
  float2 energy=0.;
  float2 offset=dims*float2(-.118,-.25);
  float2 halfSize=dims*float2(.4255,.367)-float2(.64,.61)*sc;
  float3 upper=d-float3(offset,height+1.785*sc);
  if(annex<.5){
   energy+=pane(upper-float3(0,halfSize.y,0),norm,ray,float2(halfSize.x,1.52*sc),1.46*sc,7.9,leaves);
   float side=upper.x<0.?-1.:1.;
   energy+=pane(float3(upper.y,abs(upper.x)-halfSize.x,upper.z),float3(norm.y,side*norm.x,norm.z),
    float3(ray.y,side*ray.x,ray.z),float2(halfSize.y,1.52*sc),1.46*sc,6.9,leaves);
  }
  // Continuous partitions in the solid lower hull interrupt the warm light.
  float2 span=dims*.5-min(1.7*sc,.207*dims.y);
  float2 halfBay=span/max(1.,round(span/(2.45*sc)));
  float2 bay=frac(float2(d.x,d.y)/max(halfBay*2.,.1)+span/(2.*halfBay))-.5;
  float dz=d.z-.5*height;
  float2 limits=float2(1.,1.)*(height*.5-.38*sc)*(annex>.5?.83:.47);
  float2 face=float2(d.y,-d.x)-dims.yx*.5+.233*sc;
  float2 ends=1.-smoothstep(span,span+.53,abs(d.xy));
  energy+=.71*ends.x*pane(float3(bay.x*2.*halfBay.x,face.x,dz),norm,ray,float2(.81*halfBay.x,limits.x),1.36,3.8,leaves);
  energy+=.71*ends.y*pane(float3(bay.y*2.*halfBay.y,face.y,dz),float3(norm.y,-norm.x,norm.z),
    float3(ray.y,-ray.x,ray.z),float2(.81*halfBay.y,limits.y),1.36,3.8,leaves);
  return energy;
 }
};
[branch] if(p.x>13. && p.x<109. && p.z>-9. && p.z<26. && p.y<40.){
 BayLighting source;
 float3 windowNormal="""+normal+""";
 float3 reflectedEye=reflect(-V,windowNormal);
 float leafFactor="""+leaf+""";
 float2 spillEnergy=0.;
"""
 for x,y,z,a,l,d,h,style in json.loads((root/'Art/villa_layout.json').read_text()):
  cs,sn=math.cos(a),math.sin(a)
  sc=min(1.,h/2.92) if x<80 else .70
  r=.5*math.hypot(l,d)+6.6
  shader+=f"""
 [branch] if(abs(p.x-{x})<{r:.3f} && abs(p.y-({y}))<{r:.3f} && abs(p.z-({z+.5*h:.3f}))<6.9){{
  float2x2 rot=float2x2({cs:.6f},{sn:.6f},{-sn:.6f},{cs:.6f});
  float3 site=p-float3({x},{y},{z});
  spillEnergy+=source.bays(float3(mul(rot,site.xy),site.z),
    float3(mul(rot,windowNormal.xy),windowNormal.z),float3(mul(rot,reflectedEye.xy),reflectedEye.z),
    float2({l},{d}),{h},{sc:.5f},{float(style==1)},leafFactor);
 }}
"""
 return shader+"""
 float3 tint=lerp(float3(.74,.65,.51),float3(.61,.97,.31),leafFactor);
 float brokenLight=.55+.65*c.n(p.xy*2.39+p.z*.93);
 col+=float3(1.,.463,.14)*brokenLight*((.44+.57*leafFactor)*tint*spillEnergy.x
   +.66*spillEnergy.y*("""+water+"""));
}
"""

# Compensate the micro-normal for leaf flex using its rest coordinates.
def patina(normal,leaf,exposure):
 return """
float plantMask="""+leaf+""";
float3 foliageN="""+normal+""";
float skyAccess="""+exposure+""";
float2 botUV=float2(.71*p.x+.53*p.y,p.z+.35*p.y);
float wax=c.n(botUV*8.7);
float waterFilm=film*skyAccess*(.57+.43*abs(foliageN.z));
float localAA=1.-smoothstep(.013,.078,max(length(ddx(p)),length(ddy(p))));
float beads=c.n(botUV*64.+.61*wax+float2(.11,.39)*T);
float sparkle=smoothstep(.65,.91,beads)*localAA;
float3 skyDir=normalize(float3(.56,.62,.71));
float3 Nwet=normalize(foliageN+float3(.13,-.17,.08)*(wax-.5)+.09*localAA*(beads-.5));
float shine=pow(saturate(dot(Nwet,normalize(V+skyDir))),32.);
float edgeShine=pow(1.-saturate(abs(dot(Nwet,V))),3.);
float backlight=saturate(dot(-V,skyDir)*.67+.33)*abs(dot(Nwet,skyDir));
col*=1.-waterFilm*(.11+.19*wax);
col+=float3(.048,.154,.047)*skyAccess*plantMask*(.16+.69*backlight+.28*wax);
col+=float3(.22,.32,.39)*waterFilm*(.14*edgeShine+.85*shine+.41*sparkle)*(.49+.63*wax);
"""+windows('Nwet','plantMask','waterFilm*(.41+.74*wax)')

def villa(code,wet):
 leaves="""
float movingPlant=step(.001,Bend.x);
[branch] if((k==8 || movingPlant>.5) && p.x<110.){
 float bladeMask=step(.001,Blade.x);
 float rib=1.-smoothstep(.014,.072+fwidth(Blade.y),abs(Blade.y-.5));
 float ribs=Blade.x*7.2-abs(Blade.y-.5)*3.;
 float aaLeaf=1.-smoothstep(.11,.49,fwidth(ribs));
 float vein=aaLeaf*(.46*rib+.2*(1.-smoothstep(.025,.14,abs(frac(ribs)-.5))));
 float hue=frac(Bend.y*8.51);
 float3 pigment=lerp(float3(.017,.107,.067),float3(.127,.214,.036),hue);
 float shadeLeaf=(.45+.56*sunlit)*(.55+.59*Blade.x)*(.72+.51*grain);
 col=lerp(float3(.044,.034,.015)*(.5+rain),pigment*shadeLeaf*(1.+vein),bladeMask)*w;
"""+wet.replace('float rain=1.-Dry;','')+patina('N','bladeMask','(.48+.52*sunlit)')+"""
}else if((k==1 || k==3) && p.x<110.){
"""+windows('N','0.','(.061+.27*(1.-Dry)*rain)')+"""
}
"""
 return code.replace('float3 dir=-normalize(V);',leaves+'float3 dir=-normalize(V);')
