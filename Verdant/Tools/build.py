"""Run as a UE 5.9 Python commandlet in Verdant only. Back up the generated map before a fresh pass."""
from pathlib import Path
import json,unreal as u,runpy,random
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert u.SystemLibrary.is_running_commandlet() if hasattr(u.SystemLibrary,'is_running_commandlet') else '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
base='/Game/Verdant/'
level=base+'Maps/L_Verdant'
layout=runpy.run_path(str(root/'Tools/layout.py'))
scene=json.loads((root/'Saved/Exchange/scene.json').read_text())
exec((root/'Tools/helpers.py').read_text())
def load(path):
 obj=u.load_asset(base+path)
 assert obj,path
 return obj
def surface(k,color):
 if k=='Drizzle':return load('Materials/M_ValleyRain')
 if k=='Pane':return load('Materials/M_PaneRain')
 name='M_WindowGlass' if k=='Glass' else 'M_'+k;folder=base+'Materials'
 m=load('Materials/'+name) if E.does_asset_exist(folder+'/'+name) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
 M.delete_all_material_expressions(m)
 def vec(c):return node(m,'Constant3Vector',-800,0,constant=u.LinearColor(*c,1))
 def scalar(v):return node(m,'Constant',-310,235,r=v)
 def sample(t,typ='COLOR'):
  return node(m,'TextureSample',-960,125,texture=load('Textures/'+t),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+typ))
 def multiply(one,two):
  x=node(m,'Multiply',-470,0);plug(one,x,'A');plug(two,x,'B');return x
 def levelpin():return node(m,'ScalarParameter',-980,350,parameter_name='Lanterns',default_value=1.)
 def reflection_ray(direction,params,mip):
  # Project into the actual enclosure. The ravine is effectively at infinity.
  ray=h(m,direction+"""
   float3 bounds=lerp(float3(-395,-281,0),float3(0,202,299),step(0.,R));
   float3 dist=(bounds-P)/(R+1.e-6);
   float3 hit=P+max(0.,min(dist.x,min(dist.y,dist.z)))*R;
   float garden=max(smoothstep(-3.,0.,hit.x),smoothstep(199.,202.,hit.y)*step(-110.,hit.x));
   return normalize(lerp(normalize(hit-float3(-141.9,-22.65,51.55)),R,garden));
  """,params,3,-412)
  path=base+'Textures/T_TeaRoom'
  if not E.does_asset_exist(path):return vec((.02,.024,.027))
  env=node(m,'TextureSample',-990,-412,texture=u.load_asset(path),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL)
  plug(ray,env,'UVs')
  plug(node(m,'Constant',-1350,-210,r=mip),env,'MipLevel')
  return env
 def clock():return node(m,'Time',-1200,200)
 def uv():return node(m,'TextureCoordinate',-1200,0)
 def pos():return node(m,'WorldPosition',-1200,-220)
 def view():return node(m,'CameraVectorWS',-1200,-470)
 def unlit():prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
 def alpha():prop(m,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,two_sided=True)
 if k in ['Fern','Shrub','FernWild','ShrubWild']:
  prefix='fern_02' if k.startswith('Fern') else 'shrub_04'
  prop(m,blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.35)
  send(sample(prefix+'_alpha_4k','MASKS'),'OPACITY_MASK','R')
  diff=sample(prefix+'_diff_4k')
  norm=sample('T_'+prefix+'_nor_gl','NORMAL')
  send(h(m,'return normalize(float3(N.xy*.69,max(.36,N.z)));',dict(N=norm)),'NORMAL')
  send(diff,'BASE_COLOR','RGB')
  if prefix=='fern_02':
   send(h(m,'return .21+.54*D.r;',dict(D=sample('T_fern_02_rough','MASKS')),1),'ROUGHNESS')
  else:send(h(m,'return clamp(.56-.74*C.g,.34,.58);',dict(C=diff),1),'ROUGHNESS')
  if k.endswith('Wild'):
   send(h(m,"""float3 p=P*.01;
 float hill=.68+.32*sin(p.x*3.11+cos(p.y*4.2)+p.z*1.8);
 float light=.26+.39*abs(dot(N,normalize(float3(.33,-.48,.86))));
 float vein=pow(saturate(dot(V,normalize(float3(-.45,-.44,-.72)))),4.);
 return D*(float3(.57,.83,.73)*light*(.59+.41*hill)+float3(.086,.13,.031)*vein);
 """,dict(D=diff,N=node(m,'PixelNormalWS',-1310,470),P=pos(),V=view())),'EMISSIVE_COLOR')
  else:send(multiply(diff,vec((.051,.082,.067))),'EMISSIVE_COLOR')
 elif k=='ReadWashi':
  unlit();prop(m,two_sided=True)
  send(h(m,"""float2 q=float2(Tex.x*54.,Tex.y);
 float paper=clamp(.74+.66*D.r,.68,1.26);
 float pleat=lerp(.83+.17*cos(6.283*q.x),.84,smoothstep(.15,.84,fwidth(q.x)));
 float ring=.68+.34*sin(3.14*saturate(q.y*1.85));
 return float3(.052,.041,.029)+Power*float3(1.69,.839,.292)*paper*pleat*ring;
 """,dict(D=sample('T_Flax_C'),Power=levelpin(),Tex=uv())),'EMISSIVE_COLOR')
 elif k=='Glow':
  unlit();send(multiply(vec((1.21,.526,.17)),levelpin()),'EMISSIVE_COLOR')
 elif k=='Glass':
  unlit();alpha()
  prop(m,two_sided=False,refraction_method=u.RefractionMode.RM_2D_OFFSET,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF,refraction_depth_bias=0.)
  v=view();p=pos()
  # Only the inner face contributes. The pane position distinguishes the glazing return at the corner.
  pp=dict(P=p,V=v)
  common="""float side=step(204.91,P.y)*step(P.x,-.1);
 float3 D=lerp(float3(-abs(V.x),-V.y,-V.z),float3(-V.x,-abs(V.y),-V.z),side);
 float c=max(.065,abs(lerp(V.x,V.y,side)));
 float border=min(min(P.z-9.65,289.5-P.z),lerp(min(min(P.y+281.,204.-P.y),abs(P.y+119.)-4.),min(P.x+109.,-P.x),side));
 float aperture=smoothstep(.15,4.6,border);
 float3 plane=lerp(float3(-395.,-281.,0.),float3(0.,202.,299.),step(0.,D));
 float3 d=(plane-P)/(D+1.e-6);
 float3 hit=P+max(0.,min(min(d.x,d.y),d.z))*D;
 float shelf=step(-394.,hit.x)*step(hit.x,-112.)*smoothstep(165.,178.,hit.y);
 float other=smoothstep(199.,202.,hit.y)*(1.-shelf)*step(.0,D.y)+step(-.1,hit.x)*step(.0,D.x);
 float ty=(171.-P.y)/(D.y+1.e-6);
 if(shelf>.5 && ty>0.) hit=P+D*ty;
 """
  ray=h(m,common+'return normalize(hit-float3(-16.,-29.,146.));',pp)
  ray.set_editor_property('material_expression_editor_x',-1500)
  env=node(m,'TextureSample',-950,-470,texture=load('Textures/T_VerdantRoom'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
  plug(ray,env,'UVs')
  grime=sample('T_Board_Roughness','MASKS')
  plug(h(m,'return float2(P.x+P.y+.22*P.z,P.z-.29*(P.x+P.y))*.009;',dict(P=p),2),grime,'UVs')
  send(h(m,common+"""float dust=pow(saturate(Grime.r),3.)*(1.-smoothstep(.0,8.,border));
 float3 reflection=clamp(Room,0.,2.1)*lerp(.23,1.,Power);
 return float3(.006,.012,.013)+reflection*(1.-saturate(other))*.92+dust*float3(.075,.063,.046);""",dict(**pp,Grime=grime,Room=env,Power=levelpin())),'EMISSIVE_COLOR')
  send(h(m,common+"""float f=pow(saturate(1.-c),5.);
 return (.078+.176*f)*(1.-.83*saturate(other))+.012*(1.-aperture);""",pp,1),'OPACITY')
  send(h(m,common+"""float3 tangent=lerp(float3(0,V.yz),float3(V.x,0,V.z),side);
 float n=1.52;
 float3 path=3.8*tangent*(1./max(.25,c)-rsqrt(n*n-dot(tangent,tangent)));
 float2 offset=TransformWorldVectorToView(path).xy*float2(.5,-.78)/max(125.,Z+330.);
 return aperture*clamp(offset,float2(-.004,-.005),float2(.004,.005));""",dict(**pp,Z=node(m,'PixelDepth',-1290,682)),2),'REFRACTION')
 elif k=='Tea':
  # The liquid is one open surface per cup, 14 mm below its lip. Separate
  # the view through the tea from the specular return on that surface.
  prop(m,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT,refraction_method=u.RefractionMode.RM_2D_OFFSET,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
  params=dict(V=node(m,'CameraVectorWS',-1890,210),P=node(m,'WorldPosition',-1890,-115))
  table=dict(center_xy=(-134.,2.4),top_cm=44.45)
  params['Top']=node(m,'Constant3Vector',-1890,480,constant=u.LinearColor(*table['center_xy'],table['top_cm'],1.))
  common="""
   float3 q=P-Top;
   float2 xy=q.xy-(q.y<-25.05?float2(-6.3,-32.):float2(-9.5,-18.1));
   float r=length(xy);
   float2 axis=xy/max(r,.001);
   float edge=smoothstep(3.29,3.86,r);
   float3 N=normalize(float3(-axis*edge*edge*.61,1.));
   float3 R=reflect(-V,N);
   float facing=saturate(dot(V,N));
   float f=.021+.979*pow(1.-facing,5.);
  """
  reflection=reflection_ray(common,params,.95)
  # Refract into liquid (IOR 1.33). Compute distance to the inside
  # porcelain and the base, including where a ray exits near the rim.
  common+="""
   float3 T=refract(-V,N,.7502);
   float a=max(dot(T.xy,T.xy),.0001);
   float b=dot(xy,T.xy);
   float pathLen=min(4.5/max(.12,-T.z),(sqrt(max(0.,b*b+a*max(0.,14.44-r*r)))-b)/a);
   float absorb=1.-exp(-.315*pathLen);
   float2 lip=xy+R.xy*(8.4-q.z)/max(.02,R.z);
   float wall=smoothstep(3.2,5.6,length(lip));
   float spec=saturate(f*1.18+.048);
   float film=.444+.483*absorb;
   float alpha=film+(1.-film)*spec;
  """
  send(h(m,common+'return alpha;',params,1,390),'OPACITY')
  send(h(m,common+"""
   float2 shift=TransformWorldVectorToView(float3(T.xy+V.xy,0.)).xy;
   return shift*float2(.012,-.020)*absorb*(1.-edge)*saturate(29./max(EyeDepth,1.));
  """,dict(**params,EyeDepth=node(m,'PixelDepth',-1480,735)),2,704),'REFRACTION')
  send(h(m,common+"""
   float3 brew=lerp(float3(.185,.211,.014),float3(.076,.112,.003),absorb);
   float3 room=min(Env*2.35,1.23)*lerp(.43,1.,Power);
   float3 hit=P+R*max(0.,(2.-P.x)/max(.01,R.x));
   float2 w=abs(hit.yz-float2(-40.,149.))-float2(244.,139.);
   float window=(1.-smoothstep(-3.,3.,max(w.x,w.y)))*step(0.,R.x);
   float frame=1.-.62*(1.-smoothstep(1.,2.6,abs(hit.y+119.)));
   float2 bar=abs(hit.yz-float2(-119.,296.));
   float softbar=1.-smoothstep(3.,7.,min(bar.x,bar.y));
   float spillbox=1.-smoothstep(9.,18.,abs(hit.z-175.));
   room+=window*frame*(1.-softbar*.71)*(.28+1.05*spillbox)*float3(.64,.84,.99);
   // Rectangular soft sources reflected in the plane of the liquid.
   float3 panel=normalize(float3(.46,.73,.53));
   float3 across=normalize(float3(1.,.20,-1.));
   float3 along=normalize(cross(panel,across));
   float2 st=float2(dot(R,across),dot(R,along));
   float box=(1.-smoothstep(.30,.36,abs(st.y)))*smoothstep(.70,.93,dot(panel,R));
   float streak=1.-smoothstep(.007,.027,abs(st.x+.013));
   float edgeLight=1.-smoothstep(.001,.006,abs(st.x+.043));
   float glow=exp(-st.x*st.x*74.);
   room+=box*((1.75*streak+.55*edgeLight)*(.42+.58*smoothstep(-.085,.05,st.y))+.32*glow)*float3(.81,.96,1.);
   float3 key=normalize(float3(-134.,3.,236.)-P);
   float acrossKey=dot(R,normalize(float3(-key.z,0.,key.x)));
   float spill=smoothstep(.90,.985,dot(key,R))*(1.-smoothstep(.018,.045,abs(acrossKey)));
   room+=Power*spill*float3(1.12,1.45,1.55);
   // Diffuse overhead bounce and a narrower curved glint on the meniscus.
   float2 sky=R.xy/max(.08,R.z);
   float ceiling=smoothstep(.86,.97,R.z)*(1.-smoothstep(.026,.045,abs(sky.x-.058-.08*sky.y)));
   room+=Power*float3(.96,.81,.61)*ceiling*(1.-smoothstep(.19,.33,abs(sky.y)));
   float3 reflected=lerp(room,float3(.08,.097,.077),wall*.54);
   reflected=lerp(reflected,float3(.12,.135,.1),smoothstep(.36,.99,edge)*.84);
   // The reflected porcelain lip is an arc clipped to the surface,
   // strongest on the part facing the window. Integrate narrow lines.
   float lipR=length(lip);
   float2 uvLip=lip/max(.01,lipR);
   float exposure=.045+.955*pow(saturate(dot(uvLip,normalize(float2(.93,.35)))),6.);
   float wid=min(.52,fwidth(lipR));
   float arc=(1.-smoothstep(.026,.089+wid,abs(lipR-3.914)))*.085/(.085+wid);
   float edgeWidth=min(.35,fwidth(r));
   float crest=(1.-smoothstep(.009,.051+edgeWidth,abs(r-3.708)))*.051/(.051+edgeWidth);
   float shine=pow(saturate(dot(axis,normalize(V.xy+float2(.11,-.34)))),9.);
   float3 glints=arc*exposure*float3(.15,.179,.17)*(1.-edge);
   glints+=crest*(.018+.37*shine)*float3(1.,.98,.81);
   float3 result=brew*lerp(.22,1.,saturate(Power))*film*(1.-spec)+reflected*spec+glints;
   return result/max(.01,alpha);
  """,dict(**params,Env=reflection,Power=levelpin())),'EMISSIVE_COLOR')
 elif k=='Lantern':
  unlit()
  send(h(m,"""float d=length(Loc.xy);
 float3 tone=lerp(float3(1.,.49,.17),float3(.71,.42,.21),smoothstep(8000.,28000.,d));
 float luminance=.60+.36*saturate(dot(N,float3(-.7,-.4,-.58)));
 return tone*luminance*lerp(1.75,.83,smoothstep(6800.,19000.,d));""",dict(Loc=pos(),N=node(m,'PixelNormalWS',-1200,320))),'EMISSIVE_COLOR')
 elif k=='Lift':
  unlit()
  # Four landings and a reverse run. Seven seconds at a stop, two seconds
  # accelerating and braking, then coast. All vertices share a single offset.
  ride="""float cycle=frac((T+6.)/132.)*6.;
 float a=floor(cycle);float b=a+1.;
 float lo=3.-abs(a-3.);float hi=3.-abs(b-3.);
 float e=clamp(frac(cycle)*22.-7.,0.,15.);
 float ramp=min(e,15.-e);
 float d=ramp<2.?ramp*ramp/4.:ramp-1.;
 float s=e<7.5?d/13.:1.-d/13.;
 float f=lerp(lo,hi,s);
 float metres=-67.4+56.1*f-18.7*max(0.,f-2.);
 """
  send(h(m,ride+'return float3(0.,0.,100.*metres);',dict(T=clock())),'WORLD_POSITION_OFFSET')
  send(h(m,ride+"""float z=Loc.z*.01-metres;
 float glass=1.-smoothstep(.97,1.57,abs(z));
 float trim=1.-smoothstep(.08,.27,abs(z-1.79));
 float crossbar=smoothstep(.065,.31,abs(Loc.y*.01+4.94));
 return float3(.009,.019,.021)+float3(1.,.55,.24)*(.57*trim+glass*(.135+.53*crossbar));""",dict(T=clock(),Loc=pos())),'EMISSIVE_COLOR')
 elif k=='CrownLight':
  # The fixture type lives in UV0. Fixed glancing light on the piers and
  # small high-luminance lenses share one opaque batch for both eyes.
  unlit();prop(m,two_sided=True)
  send(h(m,runpy.run_path(str(root/'Tools/garden_glow.py'))['extend']("""float u=Tex.x, v=saturate(Tex.y);
if (u<1.5) {
 float pulse=.90+.10*sin(T*1.12+P.y*.00021);
 return float3(22.,.18,.025)*pulse*(.75+.25*sin(v*3.14159));
}
if (u<3.5) {
 float x=abs(u-2.5)*2.;
 float beam=exp2(-2.8*x*x/(.51+1.65*v))*exp2(-5.1*v)*(1.-smoothstep(.68,1.,v));
 float edge=1.-smoothstep(.78,1.,x);
 return float3(.010,.016,.017)+float3(.61,.33,.145)*beam*edge;
}
if (u<5.5) return float3(9.,5.1,2.3);
if (u<7.5) {
 float blinds=.47+.53*smoothstep(.11,.45,abs(u-6.5)*2.);
 float glow=lerp(.46,1.,v)*(.95+.05*sin(P.z*.031));
 return float3(.54,.247,.086)*glow*blinds;
}
return float3(1.45,.68,.23);"""),dict(Tex=uv(),T=clock(),P=pos())),'EMISSIVE_COLOR')
 elif k=='Atrium':
  unlit();prop(m,two_sided=True)
  # One unit per apartment. Fade the fine divisions below the pixel footprint.
  send(h(m,"""float2 cells=Tex;
 float2 w=min(fwidth(cells),1.);float2 a=frac(cells);
 float2 inside=smoothstep(float2(.11,.19)-w*.5,float2(.19,.34)+w*.5,min(a,1.-a));
 float grid=lerp(inside.x*inside.y,.48,smoothstep(.32,.9,max(w.x,w.y)));
 float group=floor(cells.x*.46)+floor(cells.y)*71.+dot(floor(P.xy*.00018),float2(27.,13.));
 float seed=frac(sin(group*1.298)*3431.);
 float sun=saturate(dot(N,float3(-.31,.85,.53)));
 float3 tint=lerp(float3(.005,.013,.016),float3(.026,.055,.053),sun);
 float seam=1.-.56*(1.-smoothstep(.0,.24,frac(cells.y)));
 float floorTint=.71+.29*frac(453.28*sin(floor(cells.y)*14.71));
 float3 env=tint*(.58+.66*grid)*(.54+.46*seed)*seam*floorTint;
 float3 lit=lerp(float3(.85,.4,.156),float3(.44,.69,.72),step(.982,seed));
 float apart=frac(sin(73.21*floor(cells.x)+91.11*group)*472.31);
 float occupied=smoothstep(.811,.963,seed)*(.27+.73*smoothstep(.31,.71,apart));
 // Each household has its own schedule. Fade lights slowly and only in a subset of rooms.
 float resident=frac(sin(group*5.64+17.2)*234.78);
 float phase=frac(T*(.0034+.0023*resident)+resident*18.17);
 float awake=smoothstep(.03,.066,phase)*(1.-smoothstep(.58,.61,phase));
 float change=step(.75,resident);
 occupied=lerp(occupied,occupied*(.105+.895*awake),change);
 float sheer=smoothstep(.21,.28,apart)*(1.-smoothstep(.43,.51,apart));
 float reveal=smoothstep(.12,.18+w.x,a.x-.36*sheer);
 lit*=lerp(float3(.55,.36,.24),float3(1.,1.,1.),reveal);
 float mull=lerp(.72,1.,smoothstep(.021,.108,abs(a.x-.5)));
 float3 reflected=float3(.009,.016,.019)*pow(saturate(abs(N.y)),3.)*(.29+.71*grid);
 float blinds=lerp(.32,1.,smoothstep(.29,.35,a.y))*step(.77,apart)+step(apart,.77);
 float darkBank=smoothstep(.21,.52,frac(sin(floor(cells.y/4.)*11.3+73.)*172.67));
 return env*.78+reflected*.74+grid*lit*mull*occupied*(.38+.53*seed)*(.59+.41*a.y)*blinds*(.2+.8*darkBank);""",dict(Tex=uv(),P=pos(),T=clock(),N=node(m,'PixelNormalWS',-1200,420))),'EMISSIVE_COLOR')
 elif k=='Liana':
  # Final surface and rain controls are installed by rain_film.py.
  unlit();prop(m,two_sided=True);send(vec(color),'EMISSIVE_COLOR')
 elif k=='Crown':
  unlit()
  prop(m,blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.32)
  leaf=sample('T_CloudForest')
  send(leaf,'OPACITY_MASK','A')
  send(h(m,"""float3 p=Loc*.01;
 float local=.83+.20*sin(p.x*2.4+cos(p.y*2.9)+p.z)+.08*cos(p.y*4.2-p.z*1.8);
 float edge=1.-frac(Tex.y*2.);
 float patch=.5+.5*sin(p.y*.63-.31*p.x+sin(p.z*.68));
 float sun=.5+.5*cos(.27*p.y+.41*p.x+.16*p.z);
 float shade=local*lerp(.20,.88,edge*edge)*(.78+.46*patch)*(.86+.28*sun);
 return float3(.006,.012,.011)+shade*(D.rgb*.81+D.g*.24)*lerp(float3(.79,.95,1.16),float3(1.46,1.19,.83),patch*.87);""",dict(Loc=pos(),Tex=uv(),D=leaf)),'EMISSIVE_COLOR')
  send(h(m,"""float phase=Loc.x*.006+Loc.y*.004;float s=1.-frac(Tex.y*2.);
 return float3(1.5,3.2,.47)*s*s*(sin(phase+.67*T)+.45*cos(.62*phase+T*.95));""",dict(T=clock(),Loc=pos(),Tex=uv())),'WORLD_POSITION_OFFSET')
 elif k=='Suite':
  unlit();prop(m,two_sided=True)
  # Room depth is hinted by a recessed back wall behind the mullions, with
  # varying drapes and a warm ceiling bounce behind the real gallery props.
  send(h(m,"""float2 q=Tex;
 float2 width=min(fwidth(q),.4);
 float3 paneOrigin=Loc*.01-(q.x-.5)*float3(-N.y,N.x,0.)*2.40;
 float seed=dot(floor(paneOrigin*.032),float3(22.27,7.74,2.14));
 float r=frac(sin(seed)*173.314+Loc.z*.00002);
 float3 tone=lerp(float3(1.,.515,.196),float3(.53,.77,.84),smoothstep(.81,.99,r));
 float2 edge=smoothstep(.008,.056+width,min(q,1.-q));
 float2 back=q+float2(V.x*N.y-V.y*N.x,V.z)*.32;
 float partition=1.-.66*(1.-smoothstep(.016,.058+width.x,abs(q.x-.57)));
 float drape=.038+.43*r*r;
 float pleat=lerp(.89+.11*cos(68.*q.x),.89,smoothstep(.02,.12,width.x));
 float curtain=lerp(.36*pleat,1.,smoothstep(drape,drape+.03+width.x,q.x));
 float wash=.25+.48*saturate(back.y)+.24*exp(-8.*abs(back.x-.64));
 float lower=1.-.58*(1.-smoothstep(.11,.18+width.y,back.y));
 float blind=lerp(1.,.23,smoothstep(.67,.72,r)*smoothstep(.49,.53+width.y,q.y));
 float bright=(.093+.58*r)*partition*curtain*wash*lower*blind;
 float pane=.22+.78*edge.x*edge.y;
 return float3(.008,.017,.021)+tone*bright*pane;""",dict(Loc=pos(),Tex=uv(),V=view(),N=node(m,'PixelNormalWS',-1200,430))),'EMISSIVE_COLOR')
 elif k=='Beacon':
  unlit();prop(m,two_sided=True)
  send(vec((.92,.41,.112)),'EMISSIVE_COLOR')
 elif k in ('Foothill','Range','Divide'):
  unlit();prop(m,two_sided=True)
  send(h(m,'''float3 p=Loc*.01;
 float t=saturate(.36+.28*dot(N,float3(-.6,.45,.66))+.14*sin(p.y*.024+.2*sin(p.z*.01)+.009*p.x));
 float accent=.03*sin(.19*p.z+.26*sin(.052*p.x));
 return C*(.77+.52*t+accent);''',dict(C=vec(color),N=node(m,'PixelNormalWS',-1180,300),Loc=pos())),'EMISSIVE_COLOR')
 elif k in ('Banyan','Trunk'):
  unlit();prop(m,two_sided=True)
  bark=sample('mossy_rock_diff_4k')
  plug(h(m,'return float2(P.y-.71*P.x,P.z*.29+.14*P.x)*.0024;',dict(P=pos()),2),bark,'UVs')
  send(h(m,"""float3 p=P*.01;
 float facing=.5+.5*dot(N,normalize(float3(-.42,-.14,.84)));
 float top=smoothstep(-.23,.84,N.z);
 float moss=smoothstep(.064,.21,B.g+.05*top);
 float3 pigment=lerp(float3(.053,.041,.034),float3(.038,.055,.029),moss);
 float grooves=.69+.19*cos(p.x*8.+p.y*6.+.54*sin(p.z*2.))+min(.52,B.r*3.);
 float skylight=.18+.81*facing*facing+.17*top;
 return pigment*grooves*skylight+float3(.004,.007,.007);
 """,dict(B=bark,P=pos(),N=node(m,'PixelNormalWS',-1210,440))),'EMISSIVE_COLOR')
 elif k=='CascadeRock':
  # Dark waterlogged schist beneath the original moss patches. The damp edge sees the sky.
  diffuse=sample('T_Cascade_diff')
  normal=sample('T_Cascade_nor_gl','NORMAL')
  rough=sample('T_Cascade_rough','MASKS')
  send(h(m,'return normalize(float3(B.xy*.74,max(.34,B.z)));',dict(B=normal)),'NORMAL')
  pigment=h(m,"""float moss=smoothstep(.86,1.07,C.g/max(.003,C.r));
 float3 stone=lerp(C,dot(C,float3(.22,.68,.10)).xxx,.46);
 return stone*lerp(float3(.50,.72,.79),float3(.43,.94,.53),moss);
 """,dict(C=diffuse))
  send(pigment,'BASE_COLOR')
  send(h(m,'return clamp(.18+.49*R.r,.26,.62);',dict(R=rough),1),'ROUGHNESS')
  send(h(m,"""float above=saturate(N.z*.55+.49);
 float edge=pow(1.-saturate(dot(N,V)),3.);
 float slope=smoothstep(.03,.74,reflect(-V,N).z);
 float sheen=(.021+.047*edge)*slope*(1.-.73*R.r);
 float upward=smoothstep(.42,.92,above+.12*sin(Loc.x*.052+Loc.y*.019));
 float3 wash=lerp(float3(.014,.023,.025),float3(.038,.079,.038),upward);
 float grain=saturate(6.*C.g+.15*(1.-R.r));
 return C*(.12+.20*above)+wash*(.22+.84*grain)+float3(.58,.85,1.)*sheen;
 """,dict(C=pigment,Loc=pos(),R=rough,V=view(),N=node(m,'PixelNormalWS',-1300,350))),'EMISSIVE_COLOR')
 elif k=='Pool':
  unlit();prop(m,two_sided=True)
  swirl=sample('mossy_rock_diff_4k')
  plug(h(m,'return float2(P.x*.0026+.41*T,P.y*.002+.021*sin(T*3.+P.x*.012));',dict(P=pos(),T=clock()),2),swirl,'UVs')
  send(h(m,"""float q=Tex.x;float s=frac(Tex.y*.5)*2.;
 float j=sin(49.*s+T*10.+q*8.)+.5*cos(q*21.+17.*s+T*6.1);
 float d=length(float2(q*.87,(s-.428)*2.31));
 float impact=(1.-smoothstep(.33,.83,d+.064*j))*step(1.5,Tex.y);
 float foam=saturate(impact*(.58+min(.87,4.*Noise.g))+.52*(1.-smoothstep(.0,.16,s))+.17*smoothstep(.72,1.,abs(q)));
 float3 tint=lerp(float3(.009,.035,.033),float3(.05,.11,.106),saturate(Noise.g*4.4+.14*j));
 return lerp(tint,float3(.22,.32,.31),foam)*(.88+.12*j);
 """,dict(Tex=uv(),Noise=swirl,T=clock())),'EMISSIVE_COLOR')
 elif k in ('Water','Mist','Spray'):
  unlit();alpha()
  pins=dict(Tex=uv(),T=clock(),Loc=pos())
  if k=='Mist':
   fogtex=sample('mossy_rock_diff_4k')
   plug(h(m,'return float2(.44*Tex.x-.0024*T,.56*Tex.y+.00031*T);',dict(Tex=uv(),T=clock()),2),fogtex,'UVs')
   pins.update(Moss=fogtex)
   code="""float2 p=Tex*2.-1.;float x=p.x*7.+.12*T;float d=saturate(1.-dot(p,p));
 float fade=.76+.24*sin(x+6.*p.y+cos(4.*x))+.23*cos(3.2*x+sin(9.*p.y)+p.y*11.);
 return .065*d*d*fade*(.48+min(1.2,6.*Moss.g));"""
  elif k=='Spray':
   code="""float2 p=2.*Tex-1.;
 float seed=Loc.y*.031+Loc.x*.013;
 float rise=p.y*9.-2.2*T;
 float drift=.21*sin(2.16*T+seed);
 float2 q=p+float2(.08*sin(rise+seed),drift);
 float body=saturate(1.-dot(q,q));
 float froth=sin(rise+.6*sin(11.*p.x+seed))+cos(1.71*rise-6.*p.x+seed);
 return body*body*(.119+.047*froth);"""
  else:
   flow=sample('mossy_rock_diff_4k')
   plug(h(m,'return float2(.28*Tex.x+.009*cos(5.*(Tex.y-T)),.65*(Tex.y-T));',dict(Tex=uv(),T=clock()),2),flow,'UVs')
   pins.update(Noise=flow)
   code="""float seed=floor(Tex.x*.5);float q=frac(Tex.x*.5)*2.-.5;
 float t=Tex.y;float dt=t-T;float phase=seed*2.38;
 float s=sin(dt*8.+phase)+.63*sin(dt*19.43-phase)+.29*cos(dt*29.7+phase*4.);
 float run=step(55.5,seed);
 float fragile=step(.5,fmod(seed,4.));
 float turbulence=saturate(.38+Noise.g*2.7+.19*s);
 float filaments=.75+.18*cos(q*24.+phase+1.31*s)+.08*cos(q*53.+s);
 float jet=.52+.48*sin(2.61*phase+sin(dt*3.));
 float mask=1.-smoothstep(.13,.49,abs(q+.08*sin(phase+dt*5.)+.052*s));
 mask*=lerp(.58,1.15,jet);
 float mist=lerp(.95,.56,smoothstep(.17,2.9,t));
 float runoff=(1.-smoothstep(.38,1.21,t))*(.37+.19*cos(T*1.76+seed));
 return mask*(.25+.68*turbulence)*filaments*lerp(.87,.59,fragile)*lerp(mist,runoff,run);"""
  send(h(m,code,pins,1),'OPACITY')
  if k=='Water':
   send(h(m,"""float seed=floor(Tex.x*.5);
 float froth=saturate(.11+.24*Tex.y+Noise.g*1.72+.077*sin(seed*2.1));
 return lerp(float3(.045,.106,.112),float3(.195,.28,.27),froth);""",pins),'EMISSIVE_COLOR')
  else:send(vec((.25,.368,.371) if k=='Spray' else (.133,.235,.245)),'EMISSIVE_COLOR')
 elif k in ('Sky','Amber','Ivory','Core','Rib','Slab','Loggia','Chasm','Leaf','Shade','Lime','Shuttle'):
  unlit();prop(m,two_sided=True)
  if k=='Sky':
   send(h(m,"""float a=V.y*9.+T*.012;float b=V.z*21.;float q=.83+.11*sin(b+sin(a)+.28*cos(a*4.))+.05*cos(3.*b+sin(2.7*a));
 return q*float3(.098,.192,.21)*(1.-.47*abs(V.z));""",dict(V=view(),T=clock())),'EMISSIVE_COLOR')
  elif k in ('Amber','Ivory'):
   send(h(m,"""float val=frac(sin(dot(floor(Loc*.001),float3(1.7,8.1,2.2)))*247.77);
 float glass=frac((Loc.x+Loc.y)*.0061);
 float horizontal=smoothstep(0.,.075,glass)*smoothstep(1.,.91,glass);
 float activity=.11+.89*smoothstep(.29,.63,val);
 return C*(.167+val*.79)*(.14+horizontal*.86)*activity*(1.-.45*smoothstep(4900.,27000.,length(Loc)));""",dict(Loc=pos(),C=vec(color))),'EMISSIVE_COLOR')
  else:
   shade="""float3 p=Loc*.01;float light=.17+.74*saturate(dot(N,normalize(float3(-.42,.63,.8))));
 float noise=.92+.08*sin(p.z*2.+p.y+sin(p.x*2.4))+.08*cos(p.y*1.25+p.x*1.4+p.z*.74);
 return C*light*noise*float3(.73,.93,1.);"""
   if k=='Chasm':
    # A shallow rake across the bedding and gravity-aligned fractures.
    shade='''float3 p=Loc*.01;
 float shelf=smoothstep(.23,.88,N.z);
 float light=.21+.47*saturate(dot(N,normalize(float3(-.42,.63,.8))));
 return lerp(float3(.018,.034,.032),float3(.024,.057,.033),shelf)*light;'''
   if k=='Core':shade=shade.replace('return C','''float h=frac(p.z/3.74);float u=dot(p.xy,float2(.318,.417));
 float rz=frac(sin(dot(floor(float2(u*.45,p.z/3.74)),float2(24.41,9.72)))*84.66);
 float frame=step(.12,h)*step(h,.82)*step(.071,frac(u));
 float3 reflectance=lerp(float3(.006,.011,.013),float3(.014,.033,.033),rz);
 noise*=.54+.38*smoothstep(.1,.15,h);
 return reflectance*frame*.52+C''')
   lighting=h(m,shade,dict(Loc=pos(),N=node(m,'PixelNormalWS',-1230,320),C=vec(color)))
   if k=='Chasm':
    # Different projections keep the large pigment patches and fine strata independent.
    rock=sample('mossy_rock_diff_4k')
    cover=sample('mossy_rock_diff_4k')
    plug(h(m,'return float2(P.y+.73*P.x,P.z-.53*P.x+.14*P.y)*.00113;',dict(P=pos()),2),rock,'UVs')
    plug(h(m,'return float2(.92*P.x-.62*P.y,P.z+.39*P.x+.84*P.y)*.000237;',dict(P=pos()),2),cover,'UVs')
    tint=h(m,'''float3 fines=.34+min(1.6,8.*R.rgb);
 float3 patches=.43+min(1.15,6.*G.rgb);
 return fines*patches;''',dict(R=rock,G=cover))
    lighting=multiply(lighting,tint)
   if k in ('Rib','Slab','Loggia'):
    # Rain carries fine mineral stains down exposed piers. Moss establishes
    # first on upper faces, then tracks the damp patches into the returns.
    wet=sample('mossy_rock_diff_4k')
    large=sample('mossy_rock_diff_4k')
    plug(h(m,'return float2(P.y*.74+P.x*.71,P.z*.18-P.x*.04)*.0042;',dict(P=pos()),2),wet,'UVs')
    plug(h(m,'return float2(P.x-.58*P.y,P.z+.37*P.x+.81*P.y)*.00073;',dict(P=pos()),2),large,'UVs')
    lighting=h(m,"""float stain=smoothstep(.027,.164,W.g);
 float damp=smoothstep(.014,.163,G.g);
 float colonised=smoothstep(.57,.94,.69*damp+.23*stain+.36*saturate(N.z));
 float3 stone=A*(.58+.41*stain+.40*damp);
 float3 patina=lerp(float3(.009,.021,.017),float3(.029,.068,.028),stain);
 return lerp(stone,patina*(.43+.68*saturate(N.z+.3)),colonised*lerp(.105,.72,smoothstep(-.64,.45,N.z)));
 """,dict(W=wet,G=large,A=lighting,N=node(m,'PixelNormalWS',-1200,470)))
   if k in ('Leaf','Shade','Lime'):
    tex=sample('mossy_rock_diff_4k')
    plug(h(m,'return float2(P.y+.43*P.x,P.z-.37*P.x)*.0019;',dict(P=pos()),2),tex,'UVs')
    lighting=multiply(lighting,h(m,'return .51+min(float3(1.25,1.35,1.38),7.*D.rgb);',dict(D=tex)))
   send(lighting,'EMISSIVE_COLOR')
 else:
  rough=None
  if k in ('Linen','Twill','Throw','Pillow'):
   # All wear follows the fabric UVs, including the movable cushion instances.
   tiling={'Linen':.74,'Twill':.62,'Throw':1.16,'Pillow':.69}[k]
   coord=node(m,'TextureCoordinate',-1860,-180,u_tiling=tiling,v_tiling=tiling)
   def cloth(name,kind='COLOR'):
    t=sample(name,kind);plug(coord,t,'UVs');return t
   wool=k in ('Twill','Throw')
   c=cloth('T_Twill_C' if wool else 'T_Basket_Color')
   norm=cloth('T_Twill_N' if wool else 'T_Basket_NormalDX','NORMAL')
   r=cloth('T_Twill_R' if wool else 'T_Basket_Roughness','MASKS')
   dye={'Linen':(.157,.208,.223),'Pillow':(.275,.286,.251),'Twill':(.060,.086,.091),'Throw':(.231,.216,.176)}[k]
   depth=node(m,'PixelDepth',-1330,712)
   send(h(m,'float f=lerp(.38,.073,smoothstep(32.,129.,Z));return normalize(float3(N.xy*f,max(.4,N.z)));',dict(N=norm,Z=depth)),'NORMAL')
   grain='clamp(.27+1.26*C.r,.46,1.51)' if wool else 'clamp(.72+1.49*C.r,.64,1.36)'
   contact=''
   if k=='Linen':
    contact="""
 float welt=exp(-abs(P.z-43.)*2.65);
 float bed=1.-smoothstep(.35,6.4,abs(P.x+252.4));
 float ruck=1.-smoothstep(16.,24.,abs(P.y+219.));
 float ledge=1.-smoothstep(.3,6.,abs(P.y+250.));
 occlusion=(1.-.48*welt)*(1.-.58*bed*step(-157.,P.y)*step(P.y,41.));
 occlusion*=1.-.47*ruck*step(-81.,P.x)*smoothstep(41.,49.,P.z);
 occlusion*=1.-.32*ledge*step(-81.,P.x);
 float rub=exp(-.0012*pow(abs(P.x+218.),2.)-.00032*pow(abs(P.y+58.),2.));
 aged+=.032*rub*step(47.,P.z);
 """
   n=h(m,"""float g="""+grain+""";
 float fade=smoothstep(52.,236.,Z);
 float pattern=lerp(g,1.,.07+.39*fade);
 float nap=pow(1.-saturate(abs(dot(V,N))),2.3);
 float aged=(D.r-.5)*.084;
 float occlusion=1.;
 """+contact+"""
 return Dye*max(.13,pattern+aged+nap*.32)*occlusion;""",
    dict(C=c,Z=depth,N=node(m,'PixelNormalWS',-1270,330),V=view(),D=r,Dye=vec(dye),P=pos()))
   rough=h(m,'return clamp(.485+.43*R.r,.59,.92);',dict(R=r),1)
   send(scalar(.185),'SPECULAR')
  elif k=='Timber':
   # Keep distinct cuts of grain on the floor, vertical slats, drawers and shelves.
   uvs=h(m,"""float plank=floor((P.y+285.)/35.);
 float2 deck=float2(P.x*.0048+frac(plank*.379),P.y*.0076+frac(plank*.731));
 if(P.z<.46 || P.z>298.)return deck;
 if(P.x< -394. && P.y<54.)return float2(-P.z*.0055,P.y*.0104+frac(floor((P.y+284.)/19.5)*.32));
 if(P.y < -280.)return float2(P.z*.005,P.x*.0071);
 if(P.y>164. && P.z<68.)return float2(P.x*.006,P.z*.009+frac(floor((P.z-10.)/27.5)*.36));
 return Tex*.61;""",dict(Tex=uv(),P=pos()),2)
   def board(suffix,mode):
    tex=sample('T_Board_'+suffix,mode);plug(uvs,tex,'UVs');return tex
   c=board('Color','COLOR');r=board('Roughness','MASKS');norm=board('NormalDX','NORMAL')
   walnut=sample('T_Walnut_C')
   send(h(m,'return normalize(float3(N.xy*.81,N.z));',dict(N=norm)),'NORMAL')
   n=h(m,"""float key=floor((P.y+285.)/35.);
 float gain=P.z<.45?lerp(.82,1.16,frac(sin(key*13.13)*459.17)):1.;
 float edge=min(min(abs(P.y+281.),abs(P.x+395.)),min(abs(P.x+11.),abs(P.y-166.)));
 float path=exp(-pow(abs(P.x+109.)*.022,2.))*step(P.z,.3);
 float joints=1.-smoothstep(.015,.16,abs(frac((P.y+285.)/35.+.5)-.5));
 float residue=(1.-smoothstep(0.,13.,edge))*(.58+.42*R.r);
 float wear=.056*path+.02*residue-.085*joints*step(P.z,.3);
 float shelf=step(164.,P.y)*smoothstep(68.,73.,P.z);
 float support=min(min(abs(P.x+331.),abs(P.x+227.)),abs(P.x+116.));
 float contact=1.-shelf*(.43*exp(-.35*support)+.21*smoothstep(188.,202.,P.y));
 float3 grain=C*float3(1.79,2.18,2.72)+W*float3(.09,.07,.052);
 return gain*contact*(grain*(1.+wear)+residue*float3(.004,.003,.002));""",dict(C=c,W=walnut,P=pos(),R=r))
   rough=h(m,"""float path=exp(-pow(abs(P.x+109.)*.022,2.))*step(P.z,.35);
 float pulls=step(164.,P.y)*step(P.z,68.)*exp(-.17*abs(frac((P.z-4.5)/27.5)-.5)*27.5);
 float recess=1.-smoothstep(1.,12.,abs(P.x+395.));
 return clamp(.17+.58*R.r-.081*path-.06*pulls+.07*recess,.265,.71);""",dict(P=pos(),R=r),1)
  elif k in ('Stone','Metal','Brass','Hide','Seal','Pages','Oxide','Porcelain'):
   uvD=h(m,'return float2(P.x+.62*P.z,P.y-.84*P.z)*.014;',dict(P=pos()),2)
   wear=sample('T_Board_Roughness','MASKS');plug(uvD,wear,'UVs')
   if k=='Stone':
    grain=sample('mossy_rock_diff_4k')
    plug(h(m,'return float2(P.x+.45*P.z,P.y+.64*P.z)*.009;',dict(P=pos()),2),grain,'UVs')
    n=h(m,"""float2 d=abs(P.xy-float2(-134.,3.))-float2(18.9,44.9);
 float rim=abs(length(max(d,0.))+min(max(d.x,d.y),0.)-9.1);
 float worn=(1.-smoothstep(.17,2.86,rim))*step(43.,P.z)*step(P.z,44.6);
 float fleck=clamp((D.r+D.g+D.b)*1.46,.08,.91);
 float penumbra=1.-.22*exp(-.16*abs(P.z-39.25))*step(-164.,P.x)*step(P.x,-104.);
 return (C*(.85+.26*fleck+.13*worn)+worn*.004)*penumbra;""",dict(C=vec(color),P=pos(),D=grain))
    rough=h(m,"""float2 d=abs(P.xy-float2(-134.,3.))-float2(18.9,44.9);
 float rim=abs(length(max(d,0.))+min(max(d.x,d.y),0.)-9.1);
 return clamp(.266+.32*W.r-.108*(1.-smoothstep(0.,2.6,rim)),.25,.58);""",dict(P=pos(),W=wear),1)
   else:
    baseR=dict(Metal=.343,Brass=.307,Hide=.515,Porcelain=.204,Seal=.674,Pages=.77,Oxide=.54)[k]
    if k=='Hide':
     n=h(m,"""float2 e=abs(P.xy-float2(-132.,31.3))-float2(10.25,15.4);
 float rim=1.-smoothstep(.08,1.4,abs(max(e.x,e.y)));
 float2 q=P.xy-float2(-140.2,21.6);
 float pen=length(q-clamp(dot(q,float2(.963,.268)),0.,14.8)*float2(.963,.268));
 float shadow=1.-.52*exp(-1.13*pen)*step(47.,P.z);
 return C*shadow*(.81+.39*W.r+.18*rim);""",dict(P=pos(),C=vec(color),W=wear))
    else:
     n=h(m,"""float up=smoothstep(.68,.97,N.z);
 float dust=up*saturate(W.r*1.5-.32);
 float seam=exp(-.7*abs(P.z-9.6))*step(-12.,P.x);
 return C*(.903+.185*W.r-.15*seam)+float3(.009,.007,.004)*dust;""",dict(P=pos(),N=node(m,'PixelNormalWS',-1280,400),C=vec(color),W=wear))
    rough=h(m,'return saturate(Base+.17*(W.r-.47));',dict(Base=scalar(baseR),W=wear),1)
  elif k=='Creeper':
   n=h(m,"""float v=sin(.65*P.z+.27*P.x+sin(P.y*.52));
 float s=sin(P.x*13.+P.z*17.+4.*sin(P.y*2.));
 return lerp(float3(.014,.051,.017),float3(.108,.213,.039),.48+.37*v+.09*s);""",dict(P=pos()))
  elif k=='Pot':
   # Soft iron variation in the glaze, kiln-darkened foot and paler rim.
   n=h(m,"""float clouds=sin(P.x*1.16+.73*sin(P.z*.89))*cos(P.y*1.21+P.z*.78);
 float glaze=1.+.044*clouds+.015*sin(P.z*13.3+.6*cos(P.y));
 float lip=(1.-smoothstep(.11,.58,abs(P.z-52.85)))*smoothstep(135.,137.,-P.x);
 return C*glaze+float3(.052,.054,.039)*lip;""",dict(C=vec(color),P=pos()))
  else:n=vec(color)
  # Analytic occlusion for fixed contact surfaces. Keep the shading stable under head motion.
  if k in ('Stone','Metal','Timber','Pot'):
   contacts={
    'Stone':"""float2 q=abs(p.xy-float2(-132.,31.3))-float2(10.3,15.4);
 float a=min(length(p.xy-float2(-134.,-22.))-19.6,length(max(q,0.))+min(max(q.x,q.y),0.));
 return 1.-.63*(1.-smoothstep(-.8,2.5,a))*(1.-smoothstep(.04,.4,abs(p.z-44.45)));""",
    'Metal':"""float a=length(p.xy-float2(-128.3,-19.8))-5.2;
 a=min(a,length(p.xy-float2(-143.5,-15.7))-5.);
 a=min(a,length(p.xy-float2(-140.3,-29.6))-5.);
 return 1.-.78*(1.-smoothstep(-1.,3.,a))*(1.-smoothstep(.05,.4,abs(p.z-45.35)));""",
    'Timber':"""float2 b=abs(p.xy-float2(-134.,3.))-float2(18.,41.);
 float2 c=abs(p.xy-float2(-222.,-58.))-float2(30.,97.);
 float2 d=abs(p.xy-float2(-41.,-166.))-float2(34.,90.);
 float2 e=abs(p.xy-float2(-390.,111.))-float2(42.,62.);
 float a=min(min(max(b.x,b.y),max(c.x,c.y)),min(max(e.x,e.y),max(d.x,d.y)));
 a=min(a,min(169.-p.y,min(p.y+285.,min(-p.x,p.x+395.))));
 float floorAO=lerp(.18,1.,smoothstep(-4.,22.,a));
 float tray=min(length(p.xy-float2(-143.5,-15.7)),length(p.xy-float2(-140.3,-29.6)));
 float cups=lerp(.24,1.,smoothstep(2.55,4.9,tray));
 float edge=frac((p.z-72.3)/46.8);
 float shelf=lerp(.47,1.,smoothstep(.0,.15,min(edge,1.-edge)))*lerp(1.,.66,smoothstep(187.,201.,p.y));
 return p.z<.2?floorAO:((p.y>168.&&p.z>69.)?shelf:cups);""",
    'Pot':"""return lerp(.53,1.,smoothstep(45.4,49.6,p.z));""",
  }
   n=multiply(n,h(m,contacts[k],dict(p=pos()),1))
  send(n,'BASE_COLOR')
  send(rough if rough is not None else scalar(dict(Pot=.23,Tea=.114,Stone=.41,Metal=.368,Timber=.48,Brass=.243,Hide=.42,Creeper=.36).get(k,.76)),'ROUGHNESS')
  if k in ('Metal','Brass'):send(scalar(.52 if k=='Metal' else .61),'METALLIC')
  if k in ('Throw','Creeper'):prop(m,two_sided=True)
  if k=='Hide':send(multiply(sample('T_Flax_N','NORMAL'),vec((.066,.066,1.))),'NORMAL')
  send(multiply(n,vec((.051,.056,.061))),'EMISSIVE_COLOR')
 if k=='Pot':
  P=node(m,'WorldPosition',-1910,200)
  V=node(m,'CameraVectorWS',-1910,470)
  N=node(m,'PixelNormalWS',-1910,710)
  grain=h(m,"""
   float3 q=P*4.13;
   float d=length(fwidth(q));
   float3 cell=floor(q);
   float3 j=frac(cell*float3(.103,.124,.151));
   j+=dot(j,j.yzx+26.7);
   j=frac((j.xxy+j.yzz)*j.zyx);
   float pore=length(frac(q)-.5-(j-.5)*.5);
   float speck=smoothstep(.68,.96,j.x)*(1.-smoothstep(.14,.29+.16*d,pore));
   float rings=sin(35.*P.z+.16*sin(4.*P.y));
   return (speck-.048*rings)*(1.-smoothstep(.25,1.55,d));
  """,dict(P=P),1,-260)
  # Shelf vases share M_Pot. Retain their original finish off the tray.
  mask=h(m,'return step(length(P.xy-float2(-134.,-22.)),21.)*step(abs(P.z-52.),8.);',dict(P=P),1)
  def blend(port,finish,size,default):
   original=M.get_material_property_input_node(m,getattr(u.MaterialProperty,'MP_'+port))
   if original is None:original=scalar(default)
   send(h(m,'return lerp(Old,Finish,Tray);',dict(Old=original,Finish=finish,Tray=mask),size,1400),port)
  blend('BASE_COLOR',h(m,'return float3(.182,.395,.376)*(1.-.61*S+.04*sin(P.z*3.));',dict(P=P,S=grain)),3,0.)
  blend('ROUGHNESS',h(m,'return clamp(.37+.13*S,.29,.50);',dict(S=grain),1,255),1,.23)
  blend('SPECULAR',scalar(.39),1,.5)
  env=reflection_ray('float3 R=reflect(-V,N);',dict(P=P,V=V,N=N),3.07)
  level=node(m,'ScalarParameter',-900,590,parameter_name='Lanterns',default_value=1.)
  blend('EMISSIVE_COLOR',h(m,"""
   float rim=pow(1.-saturate(abs(dot(N,V))),4.);
   float3 r=reflect(-V,N);
   float warm=pow(saturate(dot(r,normalize(float3(-134.,3.,236.)-P))),38.);
   return float3(.182,.395,.376)*(.019+.044*Power)*(1.-.55*grain)+min(Env.rgb,1.5)*(.077+.19*rim)*lerp(.42,1.,Power)+Power*warm*float3(.087,.045,.019);
  """,dict(V=V,N=N,P=P,Env=env,Power=level,grain=grain),3,590),3,0.)
 if k=='Metal':
  # The tray, lid and other hardware share this batch. Isolate the entire
  # spun lid and knob at the fixed teapot center, in world centimetres.
  pp=node(m,'WorldPosition',-1940,2360)
  normal=node(m,'PixelNormalWS',-1940,2600)
  eye=node(m,'CameraVectorWS',-1940,2840)
  level=node(m,'ScalarParameter',-1940,3080,parameter_name='Lanterns',default_value=1.)
  lid=h(m,"""
   float3 q=P-float3(-128.3,-19.8,56.35);
   float r=length(q.xy);
   float brush=sin(46.*r+q.z)*(1.-smoothstep(.018,.092,fwidth(r)));
   return float2(step(r,5.52)*step(abs(q.z-1.45),1.7),brush);
  """,dict(P=pp),2,2510)
  def fit(port,expr,size,y,**pins):
   original=M.get_material_property_input_node(m,getattr(u.MaterialProperty,'MP_'+port))
   if original is None:original=node(m,'Constant3Vector',-1200,y,constant=u.LinearColor(0,0,0,1))
   send(h(m,'return lerp(Source,'+expr+',Lid.x);',dict(Source=original,Lid=lid,**pins),size,y),port)
  fit('BASE_COLOR','float3(.83,.322,.136)*(1.+.026*Lid.y)',3,2750)
  fit('ROUGHNESS','.302+.025*Lid.y',1,3010)
  fit('METALLIC','.91',1,3280)
  env=reflection_ray('float3 R=reflect(-V,N);',dict(P=pp,N=normal,V=eye),2.64)
  shine=h(m,"""
   float3 r=reflect(-V,N);
   float warm=pow(saturate(dot(r,normalize(float3(-134.,3.,236.)-P))),32.);
   float3 room=min(Env.rgb,1.8)*.53*lerp(.49,1.,Power);
   return float3(.86,.348,.135)*(room+.028+Power*(.086+.39*warm));
  """,dict(P=pp,N=normal,V=eye,Power=level,Env=env),3,3570)
  fit('EMISSIVE_COLOR','Shine',3,3880,Shine=shine)
 assert E.save_loaded_asset(m,False)
 return m
mats={k:surface(k,v) for k,v in dict(scene['materials'],Fern=[],Shrub=[],FernWild=[],ShrubWild=[]).items()}
print('VERDANT FINISHES',len(mats))
def place(key,pos=(0,0,0),yaw=0,scale=1,material=None,label=None):
 o=spawn(u.StaticMeshActor,label or key,pos,yaw)
 c=o.get_component_by_class(u.StaticMeshComponent)
 if key=='Pillow':
  c.set_mobility(u.ComponentMobility.MOVABLE)
  prop(o,tags=[u.Name('LoosePillow')])
 c.set_static_mesh(load('Meshes/SM_'+key))
 c.set_material(0,material or mats[key])
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 o.set_actor_scale3d(u.Vector(scale,scale,scale))
 prop(c,cast_shadow=key in ('Porcelain','Seal','Timber','Stone','Pillow','Linen','Twill','Pot','Metal','Pages','Creeper','Throw','Hide'))
 if key=='Pane':prop(c,translucency_sort_priority=4)
 if key=='Glass':prop(c,translucency_sort_priority=3)
 if key=='Lift':prop(c,bounds_scale=46.)
 if key=='Shuttle':prop(c,bounds_scale=132.)
 if key=='Water':prop(c,translucency_sort_priority=1)
 if key=='Spray':prop(c,translucency_sort_priority=2)
 if key in ('Crown','Liana'):prop(c,bounds_scale=1.01)
 if key in ('Liana','Drizzle','Banyan','Crown','CrownLight','Shuttle','CascadeRock'):c.set_collision_profile_name('NoCollision')
 return o
for key in scene['stats']:
 if key not in ('Pillow','Shuttle','Drizzle'):place(key)
place('Shuttle',(18900,0,2300))
place('Drizzle',(0,0,-126),material=load('Materials/M_ValleyRain'))
for i,(x,y,angle) in enumerate([(-390,78,-4),(-41,-104,3),(-219,8,-5)]):
 place('Pillow',(x,y,59.9),angle,1,mats['Twill' if i%2 else 'Pillow'],'Loose %d'%i)
rng=random.Random(622)
for j,(x,y,z,s) in enumerate([(-95,-269,81,.86),(-124,-265,81,.61),(-153,184,269,.64),(-251,186,269,.52),(-354,187,269,.58),(-147,183,129,.47),(-251,184,175.8,.43)]):
 for i in range(4):
  kind='Fern' if i else 'Shrub'
  place(kind+rng.choice('ABCD'),(x+rng.uniform(-7,7),y+rng.uniform(-4,4),z),rng.randrange(360),s*rng.uniform(.66,1),mats[kind],'Garden %d.%d'%(j,i))
# Fern spill at the end of the library and against the dark return.
for j,(x,y,z,sz) in enumerate([(-130,182,269,1.1),(-131,183,222,.77),(-133,185,175,.65),(-34,-264,81,1.16),(-105,-263,81,1.35),(-196,182,82,.81)]):
 for i in range(5):
  kind='Shrub' if i<2 else 'Fern'
  place(kind+rng.choice('ABCD'),(x+rng.uniform(-5,5),y+rng.uniform(-5,5),z),rng.randrange(360),sz*rng.uniform(.73,1.1),mats[kind],'Canopy %d.%d'%(j,i))
# Use the local Poly Haven meshes with their authored UVs and measured textures.
import math
growth=random.Random(240812)
def sprout(kind,x,y,z,scale,model,idx):
 o=place(kind+model,(x,y,z),growth.uniform(-180,180),scale,mats[kind+'Wild'],'Frond %03d'%idx)
 component=o.get_component_by_class(u.StaticMeshComponent)
 prop(component,cast_shadow=(x<100 and y<300))
j=0
for side in (0,1):
 for i in range(18 if not side else 13):
  r=growth.uniform
  fern=i%3==0
  g=r(.68,1.13) if fern else r(.97,1.77)
  u0=(i+.5)/(18 if not side else 13)
  t=r(43,64)
  if side:X,Y,Z=-101+84*u0,205+t,28.4
  else:X,Y,Z=t,-274+127*u0,33.5
  sprout('Fern' if fern else 'Shrub',X,Y,Z,g,growth.choice('AD' if fern else 'ABC'),j)
  j+=1
# Accessibly sized silhouettes near the spill, breaking the outer rim into individual leaves.
for X,Y,Z,R in [(36,-33,-5.5,14),(28,55,10.5,16),(21,44,-19.5,13),(6,-21,-14.5,9),(-19,30,-6.5,11)]:
 a=math.atan2(-Y,-X)
 for k in range(16):
  t=a+growth.uniform(-1.29,1.29)
  radius=R*growth.uniform(.961,1.001)
  x,y=100*(X+math.cos(t)*radius),100*(Y+math.sin(t)*radius)
  fern=k%4!=1
  sprout('Fern' if fern else 'Shrub',x,y,Z*100+6,growth.uniform(1.75,3.56) if fern else growth.uniform(2.6,4.5),growth.choice('ACD' if fern else 'AB'),j)
  j+=1
# Instantaneous lighting follows actual luminaires. Windows admit cool daylight.
# The plugin scales tagged point lights (including spots), Glow, ReadWashi and WindowGlass.
def lamp(label,pos,lumens,reach,size,tint,shadow=False,down=False,span=0.,day=False,strip=False):
 actor=spawn(u.SpotLight if down else u.PointLight,label,pos,0,-90 if down else 0)
 if not day:prop(actor,tags=[u.Name('VerdantLantern')])
 c=actor.get_component_by_class(u.PointLightComponent)
 c.set_mobility(u.ComponentMobility.MOVABLE)
 prop(c,intensity=lumens,intensity_units=u.LightUnits.LUMENS,light_color=u.Color(r=tint[0],g=tint[1],b=tint[2],a=255),
      source_radius=size,soft_source_radius=.54*size,source_length=span,attenuation_radius=reach,cast_shadows=shadow,
      shadow_bias=.4,shadow_slope_bias=.49,shadow_sharpen=0.,shadow_resolution_scale=1.,specular_scale=.29 if not day else .155)
 if down:prop(c,inner_cone_angle=37.,outer_cone_angle=74.)
 if strip:prop(c,use_inverse_squared_falloff=False,light_falloff_exponent=2.35,specular_scale=.095)
lamp('Tea pendant',(-134,3,236),46,405,20,(255,211,164),True,True)
lamp('Celadon lamp',(-130.4,183,95.9),10,185,10,(255,179,108),True)
lamp('Sill lamp',(-56,-264,104.6),15,211,10,(255,183,117))
for i in range(5):
 for j,x in enumerate((-367,-276,-178)):
  lamp('Shelf strip %d.%d'%(i,j),(x,166,109+46.8*i),2.78,122,5,(255,188,124),strip=True)
for j in range(4):
 lamp('Door wash %d'%j,(-386,-228+79*j,288),4.7,248,6,(255,201,148),False,True,strip=True)
# The three cool aperture sources stay independent of the lamp dimmer.
lamp('Main glazing',(-8,-43,184),97,557,51,(162,206,226),True,day=True)
# The lower part of the long pane admits diffuse light at the end of the window seat.
lamp('Bench glazing',(-6,-223,122),41,346,39,(175,205,213),day=True)
lamp('Return glazing',(-49,201,156),48,346,38,(154,205,226),day=True)
sun=spawn(u.DirectionalLight,'Overcast',(300,0,900),-165,-24)
lc=sun.get_component_by_class(u.DirectionalLightComponent)
lc.set_mobility(u.ComponentMobility.MOVABLE)
prop(lc,intensity=.61,light_color=u.Color(r=158,g=201,b=217,a=255),cast_shadows=True,specular_scale=.34,light_source_angle=4.6,dynamic_shadow_distance_movable_light=1670.,dynamic_shadow_cascades=3,shadow_bias=.39,shadow_slope_bias=.54)
fog=spawn(u.ExponentialHeightFog,'Basin fog')
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fc.set_fog_density(.031 * .25)
fc.set_fog_height_falloff(.008)
fc.set_fog_inscattering_color(u.LinearColor(.054,.114,.128,1))
fc.set_start_distance(910)
pp=spawn(u.PostProcessVolume,'Fixed exposure')
st=pp.get_editor_property('settings')
prop(st,override_auto_exposure_method=True,auto_exposure_method=u.AutoExposureMethod.AEM_MANUAL,override_auto_exposure_apply_physical_camera_exposure=True,auto_exposure_apply_physical_camera_exposure=False,override_auto_exposure_bias=True,auto_exposure_bias=0.,override_bloom_intensity=True,bloom_intensity=.23,override_vignette_intensity=True,vignette_intensity=.08)
prop(pp,unbound=True,settings=st)
a={};A=actors;prefix='Verdant | '
sounds()
for i,(x,y,z,pitch,yaw,_,_) in enumerate(layout['seats']):
 cam=spawn(u.CameraActor,'Seat %d'%i,(x,y,z),yaw,pitch)
 prop(cam.get_component_by_class(u.CameraComponent),field_of_view=90.,constrain_aspect_ratio=False)
spawn(u.PlayerStart,'Start',(-222,-58,129),28)
assert F.save_map(world,level)
print('VERDANT SAVED',world.get_path_name(),len(actors.get_all_level_actors()))

# Finish with the cloud deck, weather response and animated daylight.
for step in ('storm_materials.py','storm_daylight.py','rain_film.py','surface_wear.py','shuttle_surface.py','garden_spill.py','window_spill.py','ravine_light.py','throw_border.py'):
 runpy.run_path(str(root/'Tools'/step),run_name='__main__')
