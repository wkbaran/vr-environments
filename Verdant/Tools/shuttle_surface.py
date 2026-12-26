"""Three occupied decks and two paired drives. A single rigid, timed crossing."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/rain_film.py'))
M,E,expr,custom,setp,wire=[api[k] for k in ('M','E','expr','custom','setp','wire')]
# The tiny approach and departure are in the mist well beyond the inhabited gap.
flight="""float s=Preview>=0.?Preview:frac((T+37.)/149.);
 float side=(s-.5)*146000.;
 float fade=smoothstep(60200.,72900.,abs(side));
 return float3(0.,side,315.*sin(s*6.283185))-fade*Local;"""
finish=api['storm']('T')+"""// Rain-washed enamel, brushed spars and smoked double glazing.
 float part=floor(UV.x+.001);
 float u=saturate((frac(UV.x)-.06)/.88),v=saturate(UV.y);
 float3 p=Local*.01;
 float x=p.x,y=p.y,z=p.z;
 float3 n=normalize(N),R=reflect(-V,n);
 float rim=1.-saturate(abs(dot(n,V)));
 float footprint=max(.001,length(fwidth(p)));
 float fine=1.-smoothstep(.06,.41,footprint);
 float day=1.28-.57*cover-.084*gust;
 float skylight=saturate(.37+.59*n.z-.13*n.x+.117*n.y);
 float horizon=smoothstep(-.16,.55,R.z+.062*sin(R.y*18.+p.y*.24));
 float sheen=(.034+.27*pow(rim,3.))*(.28+.72*horizon);
 float3 sky=float3(.197,.331,.351)*horizon+float3(.009,.021,.024);
 float streak=smoothstep(.27,.77,.64*Grain.g+.36*Weather.g);
 float wash=.57*Weather.r+.43*Grain.r;
 float pits=smoothstep(.49,.81,.44*Grain.b+.56*Weather.g);
 float wear=.54*streak+.46*pits;
 float3 paint=float3(.322,.309,.23);
 if(part==1.)paint=float3(.033,.102,.091);
 if(part==2.)paint=float3(.014,.023,.024);
 if(part==3.)paint=float3(.33,.161,.054);
 if(part==12.)paint=float3(.069,.081,.079);
 float pod=step(5.48,abs(x))*step(3.3,abs(y))*step(z,1.59)*step(-4.1,z);
 float tail=step(abs(x),5.87)*step(y,-13.)*step(4.6,abs(z));
 // Flushed hatch lines follow the shell. Fade small paint details at the window.
 float2 plate=float2(.423*y-.14*z+.052*abs(x),.45*x+.82*z+.054*y);
 float2 grid=abs(frac(plate)-.5);
 float seam=1.-smoothstep(.004,.017+.047*footprint,min(grid.x,grid.y));
 float stipple=.85+.15*frac(sin(dot(floor(plate+.5),float2(13.2,38.8)))*458.1);
 float joint=1.-smoothstep(.018,.074,min(v,1.-v));
 float edge=pow(saturate(.48+.52*R.z),9.);
 float spec=pow(saturate(dot(R,float3(-.59,-.37,.716))),24.);
 float3 metal=float3(.26,.41,.46)*(.18*edge+.21*spec);
 if(part==3.)metal*=float3(1.6,.91,.37);
 float weather=(1.17-.36*wear+.24*(wash-.5))*(1.-.36*seam*fine)*stipple;
 float shade=1.-.32*joint*(.4+.6*fine);
 float shoulder=1.-smoothstep(.19,.77,abs(abs(x)-5.33));
 float under=1.-.39*shoulder*smoothstep(4.8,8.1,abs(y))*step(z,1.55);
 float3 col=paint*weather*shade*(.108+.75*skylight)*under;
 col+=sky*sheen*(.76+.42*streak)+metal*(.37+.56*wash);
 col+=float3(.043,.033,.016)*pits*(.26+.4*joint);
 // Indirect lamps under each brow. Inside the ducts light falls off quickly.
 float reveal=min(abs(z-1.49),min(abs(z-4.71),abs(z+2.08)));
 float trimGlow=exp2(-7.*reveal)*(1.-pod)*(1.-tail);
 col=col*day+float3(.098,.043,.012)*trimGlow;
 if(pod>.5){
   float aft=step(y,0.);
   float cy=lerp(8.91,-11.72,aft),rad=lerp(1.32,2.04,aft);
   float2 axis=float2(abs(x)-lerp(6.48,7.27,aft),z+lerp(2.58,.66,aft));
   float radius=length(axis)/rad;
   float longitudinal=(y-cy)/lerp(5.38,10.1,aft);
   float core=(1.-smoothstep(.62,.8,radius))*(1.-smoothstep(.37,.54,abs(longitudinal)));
   float ribs=abs(frac(22.*u)-.5);
   float vent=smoothstep(.12,.23,ribs)*smoothstep(-.04,.01,longitudinal)*(1.-smoothstep(.091,.121,longitudinal));
   col*=1.-vent*.68*fine;
   col=col*(1.-.64*core)+float3(.052,.028,.014)*core;
 }
 if(tail>.5){
   float inlay=smoothstep(.09,.18,v)*(1.-smoothstep(.81,.97,v));
   col*=1.-.15*inlay;
 }
 if(part==4.){
   float segment=abs(frac(40.*u)-.5);
   float glow=.27+.35*smoothstep(.024,.22,segment);
   col=float3(.95,.493,.162)*glow;
   if(pod>.5)col=float3(.26,.47,.46)*.61;
 }
 if(part>=5. && part<9.){
   // Parallax behind the outer mullions: cabin wall, ceiling strip, drapes,
   // and a dark low sill. A separate bridge uses dark blue instrument glazing.
   float bay=u*(part==8. ? 14. : 40.);
   float fw=min(.46,fwidth(bay));
   float seed=frac(sin(floor(bay)*73.14+part*8.41)*2143.8);
   float unit=frac(bay);
   float2 q=float2(unit,v)+float2(dot(V.xy,float2(-n.y,n.x))*.21,V.z*.31);
   float pane=smoothstep(.016,.075+.31*fw,min(unit,1.-unit))*smoothstep(.014,.089,min(v,1.-v));
   float recess=smoothstep(-.09,.12,min(q.x,1.-q.x));
   float partition=1.-smoothstep(.012,.045+.17*fw,abs(q.x-.44-.19*seed));
   float blinds=lerp(.19,1.,smoothstep(.055+.38*seed,.1+.38*seed,q.x));
   float shadeLine=.38+.6*frac(4.13*seed);
   float shutter=lerp(1.,.16,smoothstep(shadeLine-.03,shadeLine+.045,v)*step(.63,seed));
   float sill=smoothstep(.08,.36,q.y+.07*sin(9.*q.x+seed));
   float pool=exp2(-10.*abs(q.x-.73)-3.4*abs(q.y-.55));
   float pelmet=exp2(-19.*abs(q.y-.81))*smoothstep(.11,.33,min(q.x,1.-q.x));
   float lit=step(.245,seed)*(.24+.68*seed)*(.66+.34*recess);
   float3 lamp=lerp(float3(1.,.474,.158),float3(.56,.72,.68),step(.91,seed));
   float brightness=lit*(.038+sill*(.146+.154*q.y)+.32*pool+.59*pelmet);
   brightness*=shutter*blinds*(1.-.74*partition);
   float3 glass=float3(.004,.012,.016)+sky*(.071+.29*pow(rim,2.))*(.65+.35*v)*day;
   glass+=float3(.034,.067,.063)*exp2(-9.*abs(R.z-.095-.089*sin(16.*R.y)))*day;
   glass+=float3(.027,.014,.004)*exp2(-9.*abs(v-.86))*lit;
   if(part==8.){brightness=.023+.058*pool+.094*pelmet;lamp=float3(.44,.69,.76);}
   col=lerp(float3(.006,.011,.013),glass+lamp*brightness,pane);
 }
 if(part==9.)col=float3(5.2,.095,.026)*(.33+.67*pow(.5+.5*cos(3.68*T),6.));
 if(part==10.)col=float3(.046,2.7,1.52);
 if(part==11.)col=float3(3.9,3.1,1.93);
 return col;"""
def apply():
 m=u.load_asset('/Game/Verdant/Materials/M_Shuttle')
 assert m
 m.modify()
 M.delete_all_material_expressions(m)
 setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True)
 def add(kind,**kw):return expr(m,kind,-1450,0,**kw)
 time=add('Time')
 p=add('WorldPosition',world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
 local=custom(m,'return P-float3(18900.,0.,2300.);',dict(P=p))
 preview=add('ScalarParameter',parameter_name='ReviewPhase',default_value=-1.)
 move=custom(m,flight,dict(T=time,Preview=preview,Local=local))
 wire(m,move,'WORLD_POSITION_OFFSET')
 # Surface detail must move with the rigid hull, including the crossing reset.
 tex=u.load_asset('/Game/Verdant/Textures/T_Patina')
 assert tex
 def sample(code):
  at=custom(m,code,dict(P=local),2)
  t=add('TextureSample',texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
  assert M.connect_material_expressions(at,'',t,'UVs')
  return t
 wide=sample('return float2(P.y+.24*P.x,.75*P.z+.43*P.x)*.00052;')
 fine=sample('return float2(.76*P.y-.48*P.x,.69*P.z+.22*P.x+.03*P.y)*.0032;')
 color=custom(m,finish,dict(Local=local,Weather=wide,Grain=fine,N=add('PixelNormalWS'),V=add('CameraVectorWS'),UV=add('TextureCoordinate'),T=time))
 wire(m,color,'EMISSIVE_COLOR')
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
if __name__=='__main__':apply()
