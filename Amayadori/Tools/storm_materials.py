"""Weather shaders. Clock and StopAt use the same game-time basis."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
s=runpy.run_path(str(root/'Tools/wet_materials.py'),run_name='storm_helpers')
prop,node,send,h,plug,M,E,base,tools=[s[k] for k in ('prop','node','send','h','plug','M','E','base','tools')]
def surface(name):
 path=base+'Materials'
 if E.does_asset_exist(path+'/'+name):
  m=u.load_asset(path+'/'+name)
  M.delete_all_material_expressions(m)
 else:m=tools.create_asset(name,path,u.Material,u.MaterialFactoryNew())
 prop(m,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
 return m,dict(Tex=node(m,'TextureCoordinate',-1360,0),Clock=node(m,'Time',-1360,230),
               RainDensity=node(m,'ScalarParameter',-1360,880,parameter_name='RainDensity',default_value=1.),
               DryStart=node(m,'ScalarParameter',-1360,670,parameter_name='DryStart',default_value=0.),
               StopAt=node(m,'ScalarParameter',-1360,460,parameter_name='StopAt',default_value=-1.))
def finish(m):
 errors=M.recompile_material(m)
 assert not errors,list(errors)
 assert E.save_loaded_asset(m,False)
def rgba(m,code,pins):
 shade=h(m,code,pins,4)
 for mask,port,y in [('rgb','EMISSIVE_COLOR',0),('a','OPACITY',250)]:
  c=node(m,'ComponentMask',-165,y,**{i:i in mask for i in 'rgba'})
  plug(shade,c,'')
  send(c,port)
elapsed='float age=DryStart>.5?60.:(StopAt<0.?0.:max(0.,Clock-StopAt));\n'
def pane():
 m,p=surface('M_PaneRain')
 # Real centimetres in pane space. Moving trails gather and clear beads as they pass.
 rgba(m,elapsed+"""
 float2 q=Tex*float2(395.,192.);
 float px=max(.018,length(fwidth(q))*.52);
 float lane=floor(q.x/10.);
 float seed=frac(sin(lane*37.71+1.3)*1837.27);
 float run=10.+12.*seed;
 float cycle=(Clock-age)/run+seed*7.;
 float stamp=floor(cycle);
 float t=frac(cycle)+age/run;
 float nonce=frac(sin(stamp+lane*105.9)*3845.);
 float x0=lane*10.+1.3+nonce*7.4;
 float path=x0+.31*sin(.31*q.y+lane)+.12*sin(.87*q.y+seed*19.);
 float dx=q.x-path;
 float start=41.+nonce*76.;
 float fall=saturate((t-.21)*1.55);
 float head=start+(202.-start)*(.46*fall+.54*fall*fall)+.63*sin(fall*31.+seed)*fall;
 float behind=head-q.y;
 float trail=smoothstep(0.,3.,q.y-start)*smoothstep(-.2,1.,behind)*(1.-smoothstep(4.,61.,behind));
 float pathMask=1.-smoothstep(.10,.46+px,abs(dx));
 // Thin stable lanes and cells. Keep full-sized drops and uninterrupted time.
 float laneWet=saturate(1.+(RainDensity-frac(lane*.75487766+.39))*20.);
 float wet=(1.-smoothstep(12.,31.,age))*laneWet*saturate(RainDensity*50.);
 float rivulet=trail*(1.-smoothstep(.035,.094+px,abs(dx)))*wet;
 float shade=0., alpha=0.;
 for(int i=0;i<3;i++){
  float spacing=i==0?2.85:1.21;
  float2 g=q/spacing+float(i)*8.65;
  float2 id=floor(g);
  float3 rnd=frac(float3(id.xyx)*float3(.1031,.11369,.13787));
  rnd+=dot(rnd,rnd.yzx+19.19);
  rnd=frac((rnd.xxy+rnd.yzz)*rnd.zyx);
  float2 v=(frac(g)-.17-.66*rnd.xy)*spacing;
  float radius=(i==0?.075+.135*rnd.z:.039+.065*rnd.z);
  float vis=smoothstep(.21,.4,rnd.z)*smoothstep(13.,84.,q.y+29.*rnd.y);
  float life=frac((Clock-age)*(.018+.034*rnd.x)+rnd.y);
  radius*=.52+.48*smoothstep(0.,.7,life);
  vis*=smoothstep(0.,.16,life)*(1.-smoothstep(.91,1.,life));
  vis*=1.-smoothstep(3.+20.*rnd.x,12.+21.*rnd.x,age);
  vis*=saturate(1.+(RainDensity-frac(rnd.x*7.31+rnd.y*17.47))*20.);
  vis*=1.-pathMask*trail*laneWet;
  if(i==2){
   radius=.39*(.3+.7*smoothstep(0.,.22,t));
   v=float2(dx,-behind/(1.+fall*.85));
   vis=smoothstep(.01,.12,t)*(1.-smoothstep(.84,.97,t))*wet;
  }else v.y*=.86;
  float d=length(v);
  float coverage=(1.-smoothstep(max(0.,radius-.64*px),radius+.66*px,d))*saturate(radius/px);
  float2 n=v/max(radius,.01);
  float glint=exp(-dot(n+float2(.32,.43),n+float2(.32,.43))*14.);
  float rim=exp(-pow(abs(length(n)-.74)*4.,2.))*smoothstep(-.23,.61,n.y);
  float a=coverage*vis*smoothstep(.32,.96,radius/px);
  // Preserve the view through each drop and collect light at a single rim.
  float meniscus=smoothstep(.19,.84,length(n));
  shade+=a*(.004+.85*glint+.28*rim);
  alpha+=a*(.095+.47*meniscus+.29*glint);
 }
 float ledge=smoothstep(185.,192.,q.y)*(1.-smoothstep(12.,31.,age))*RainDensity;
 float3 sheen=float3(.49,.73,.89);
 // forest_hours adds the lamp term from the live room level after this layer.
 float3 color=sheen;
 float haze=.023*ledge;
 float strength=saturate(alpha+.26*rivulet+haze);
 return float4(color*((shade+.065*rivulet+haze*.067)/max(.001,strength)),strength);
 """,p)
 finish(m)
def shower():
 m,p=surface('M_ForestRain')
 air=runpy.run_path(str(root/'Tools/forest_air.py'))
 geom=dict(Tex=p['Tex'],Clock=p['Clock'],
           P=node(m,'WorldPosition',-1650,-340,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS),
           Seeds=node(m,'TextureCoordinate',-1650,-530,coordinate_index=1),
           Path=node(m,'TextureCoordinate',-1650,-710,coordinate_index=2))
 send(h(m,air['FALL'],geom),'WORLD_POSITION_OFFSET')
 send(h(m,elapsed+air['LIGHT'],dict(p,Seeds=geom['Seeds'],Path=geom['Path'],P=node(m,'WorldPosition',-1670,-90)),1,280),'OPACITY')
 send(node(m,'Constant3Vector',-240,570,constant=u.LinearColor(.32,.51,.63,1)),'EMISSIVE_COLOR')
 finish(m)
def cascade():
 m,p=surface('M_Cascade')
 # Time is offset by source, with irregular secondary drops. Simulate gravity from
 # the eave lip to the same local anchor used by the splash and ring geometry.
 eq=elapsed+"""
 float i=floor(Tex.x), k=floor(Tex.y);
 float2 xy=(frac(Tex)-.5)*4.;
 float seed=frac(i*.618034+.23);
 float height=264.5-((fmod(i,7.)==3.)?68.+12.*fmod(i,4.):13.9);
 float duration=sqrt(height/490.);
 float period=1.58+seed*3.15;
 float beat=Clock/period+frac(i*7.7163);
 float cycle=floor(beat);
 float jitter=frac(sin(cycle*7.81+i*17.7)*716.);
 float t=frac(beat)*period-.33*jitter;
 float limit=0.;
 float enabled=((StopAt<0. || age<=t+limit) && jitter>.12)?1.:0.;
 float dt=t-duration;
 float angle=k*2.4+i*1.73;
 float wind=.5+.5*sin(1.43*(Clock-t-.00105*(i*8.2-316.)));
 float2 drift=float2(-1.6,4.8)*wind*float(fmod(i,7.)!=3.);
 float u=saturate(t/duration);
 """
 send(h(m,eq+"""
 if(k<.5)return float3(drift*u*u,max(0.,height-490.*max(t,0.)*max(t,0.))+xy.y*(1.12-1.84*saturate(t/duration)));
 if(k<4.5){
  float s=clamp(dt,0.,.24);
  return float3(drift+float2(cos(angle),sin(angle))*48.*s,max(0.,s*(64.+k*12.-490.*s)));
 }
 return float3(drift,0.);
 """,p,3,40),'WORLD_POSITION_OFFSET')
 send(h(m,eq+"""
 float d=length(xy);
 float a=(1.-smoothstep(.37,1.,d))*(.56+.34*seed);
 if(k<.5) a*=smoothstep(-.14,.01,t)*step(t,duration);
 else if(k<4.5) a*=step(0.,dt)*(1.-smoothstep(.046,.13+k*.023,dt));
 else a=.21*(1.-smoothstep(.028,.083,abs(d-dt*2.8)))*step(0.,dt)*(1.-smoothstep(0.,.35,dt));
 // Drop, impacts and ring all use the same emitter index.
 return enabled*a*saturate(1.+(RainDensity-frac(i*.75487766+.39))*20.);
 """,p,1,350),'OPACITY')
 send(node(m,'Constant3Vector',-240,570,constant=u.LinearColor(.39,.61,.72,1)),'EMISSIVE_COLOR')
 finish(m)
if __name__ in ('<run_path>','__main__'):
 pane()
 shower()
 cascade()
