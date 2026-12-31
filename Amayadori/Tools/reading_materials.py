"""Build the reading room materials in the active renderer."""
import unreal as u,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert project in (root,root/'Saved/Probe')
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not editor.get_game_world() and editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Amayadori/Maps/L_Amayadori'
base='/Game/Amayadori/'
out=root/'Saved/Reading'
scene=json.loads((out/'reading.json').read_text())
E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def prop(o,**kw):
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
M=u.MaterialEditingLibrary
P=u.MaterialProperty
def node(m,kind,x,y,**kw):
 return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y),**kw)
def plug(src,dest,port,pin=''):
 assert M.connect_material_expressions(src,pin,dest,port),port
def send(n,port,pin=''):
 assert M.connect_material_property(n,pin,getattr(P,'MP_'+port)),port

def h(m,code,pins,size=3,y=0):
 c=node(m,'Custom',-420,y,code=code,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)),inputs=[prop(u.CustomInput(),input_name=k) for k in pins])
 for k,x in pins.items():plug(x,c,k)
 return c
def material(key):
 label='M_Read'+key
 path=base+'Materials'
 if E.does_asset_exist(path+'/'+label):
  m=u.load_asset(path+'/'+label)
  M.delete_all_material_expressions(m)
 else:m=tools.create_asset(label,path,u.Material,u.MaterialFactoryNew())
 uv=node(m,'TextureCoordinate',-1780,0)
 def sample(n,coord,mode='COLOR',y=0):
  t=u.load_asset(base+'Textures/'+n)
  assert t,n
  s=node(m,'TextureSample',-920,y,texture=t,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
  plug(coord,s,'UVs')
  return s
 def fixed(c,port):send(node(m,'Constant',-255,575,r=c),port)
 def lit(col,rough,spec=.25):
  send(col,'BASE_COLOR')
  fixed(rough,'ROUGHNESS')
  fixed(spec,'SPECULAR')
 def color(rgb):return node(m,'Constant3Vector',-850,-350,constant=u.LinearColor(*rgb,1))
 def reflection_ray(direction,params,mip):
  # Project into the actual enclosure. The garden is effectively at infinity.
  ray=h(m,direction+"""
   float3 bounds=lerp(float3(-460,-280,0),float3(0,280,265),step(0.,R));
   float3 dist=(bounds-P)/(R+1.e-6);
   float3 hit=P+max(0.,min(dist.x,min(dist.y,dist.z)))*R;
   float garden=smoothstep(-2.,-.02,hit.x)*smoothstep(64.,68.,hit.z)*(1.-smoothstep(225.,229.,hit.z))
             *smoothstep(-230.,-226.,hit.y)*(1.-smoothstep(161.,165.,hit.y));
   return normalize(lerp(normalize(hit-float3(-167.4,-50.53,51.55)),R,garden));
  """,params,3,-412)
  path=base+'Textures/T_TeaRoom'
  if not E.does_asset_exist(path):return color((.02,.024,.027))
  env=node(m,'TextureSample',-990,-412,texture=u.load_asset(path),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL)
  plug(ray,env,'UVs')
  plug(node(m,'Constant',-1350,-210,r=mip),env,'MipLevel')
  return env
 if key in scene['dyes']:
  prop(uv,u_tiling=3.3333,v_tiling=3.3333)
  alb=sample('leather_white_diff_4k',uv)
  norm=sample('leather_white_nor_dx_2k',uv,'NORMAL',320)
  rgb=[(.31,.099,.043),(.038,.125,.088),(.044,.051,.061),(.22,.038,.031),(.38,.204,.079),(.036,.079,.153)][scene['dyes'].index(key)]
  dye=node(m,'VectorParameter',-1000,-325,parameter_name='Binding dye',default_value=u.LinearColor(*rgb,1))
  send(h(m,'return Shade*clamp(dot(A,float3(.33,.65,.32)),.28,1.35);',dict(A=alb,Shade=dye)),'BASE_COLOR')
  send(h(m,'return normalize(float3(N.xy*.59,N.z));',dict(N=norm),3,288),'NORMAL')
  send(h(m,'return .56-.18*A.g+.11*abs(N.x);',dict(A=alb,N=norm),1,500),'ROUGHNESS')
  fixed(.34,'SPECULAR')
 elif key=='Needles':
  prop(m,two_sided=True)
  lit(h(m,'return lerp(float3(.008,.028,.012),float3(.133,.271,.057),(.28+.72*Tex.x)*(.31+.69*Tex.y));',dict(Tex=uv)),.65,.16)
 elif key=='Shoji':
  p=node(m,'WorldPosition',-1270,280)
  c=sample('T_Twill_C',uv)
  level=node(m,'ScalarParameter',-900,590,parameter_name='Lanterns',default_value=1.)
  shade=h(m,'float2 delta=(W.xz-float2(-80.,103.))/float2(40.,52.); return (float3(.078,.064,.048)+Power*exp(-dot(delta,delta))*float3(.22,.084,.025))*(.81+.67*A.r);',dict(W=p,A=c,Power=level))
  lit(shade,.84,.07)
  send(h(m,'return Shade*.55;',dict(Shade=shade),3,440),'EMISSIVE_COLOR')
 elif key in scene['pine']:
  c=sample('T_Reading'+key,uv)
  if key in ('Glaze','Trunk','Humus','Lichen','Pine','PineShade'):
   prop(uv,u_tiling=1.,v_tiling=1.)
   p=node(m,'WorldPosition',-1560,290)
   scale='float2(W.z*.14,(W.x+W.y)*.11)' if key=='Trunk' else 'W.xy*.051'
   xy=h(m,'return '+scale+';',dict(W=p),2,315)
   grain=sample('tree_bark_03_diff_4k' if key=='Trunk' else 'mossy_rock_diff_4k',xy,'COLOR',320)
   mix={'Trunk':'(.17+A*1.43)*G*1.14','Glaze':'float3(.041,.115,.112)*(.56+G*.77)','Humus':'G*float3(.35,.23,.12)','Lichen':'G*float3(.43,.72,.18)'}.get(key,'A*.36')
   c=h(m,'return '+mix+';',dict(A=c,G=grain))
  lit(c,.225 if key=='Glaze' else .68)
  if 'Pine' in key:prop(m,two_sided=True)
 elif key in ('Lamp','Washi'):
  prop(m,shading_model=u.MaterialShadingModel.MSM_UNLIT)
  paper=key=='Washi'
  st=h(m,'return Tex*float2(4.,4.);',dict(Tex=uv),2,-300)
  c=sample('T_Twill_C',st)
  eq='float d=(Tex.y-'+('0.' if paper else '.14')+')*'+('8.3' if paper else '11.')+'; float hot=exp(-3.3*d*d);float grain=clamp(.89+C.r*.64,.86,1.18);'
  level=node(m,'ScalarParameter',-900,590,parameter_name='Lanterns',default_value=1.)
  send(h(m,eq+'return grain*(float3(.016,.014,.010)+Power*(float3(.624,.177,.016)+float3(3.42,1.57,.54)*hot));',dict(Tex=uv,C=c,Power=level)),'EMISSIVE_COLOR')
 elif key in ('Cushion','Pillow','Notebook'):
  prop(uv,u_tiling=4.55,v_tiling=4.55)
  fabric='T_Flax' if key=='Cushion' else 'T_Twill'
  c=sample(fabric+'_C',uv)
  n=sample(fabric+'_N',uv,'NORMAL',330)
  rgb={'Cushion':(.088,.13,.118),'Pillow':(.32,.255,.157),'Notebook':(.043,.119,.14)}[key]
  if key=='Cushion':
   pos=node(m,'WorldPosition',-1300,-410)
   c=h(m,"""
   float crease=exp(-abs(P.x+18.)*.36)*exp(-abs(P.z-49.53)*.27);
   float end=exp(-min(abs(P.y+159.),abs(P.y-94.))*.19);
   float3 weave=Shade*clamp(.58+dot(A,float3(.52,1.04,.51)),.67,1.33);
   return weave*(1.-.42*crease)*(1.-.36*end);
   """,dict(P=pos,A=c,Shade=color(rgb)))
   lit(c,.81,.15)
  else:
   lit(h(m,'return Shade*clamp(.68+dot(A,float3(.4,.82,.39)),.65,1.3);',dict(A=c,Shade=color(rgb))),.81,.15)
  send(h(m,'return normalize(float3(N.xy*.16,N.z));',dict(N=n),3,262),'NORMAL')
 elif key=='Stone':
  prop(uv,u_tiling=1.2,v_tiling=1.2)
  lit(h(m,'return Moss*float3(.39,.49,.27);',dict(Moss=sample('mossy_rock_diff_4k',uv))),.54,.14)
 elif key=='Pot':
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
  send(h(m,'return float3(.182,.395,.376)*(1.-.61*S+.04*sin(P.z*3.));',dict(P=P,S=grain)),'BASE_COLOR')
  send(h(m,'return clamp(.37+.13*S,.29,.50);',dict(S=grain),1,255),'ROUGHNESS')
  fixed(.39,'SPECULAR')
  env=reflection_ray('float3 R=reflect(-V,N);',dict(P=P,V=V,N=N),3.07)
  level=node(m,'ScalarParameter',-900,590,parameter_name='Lanterns',default_value=1.)
  send(h(m,"""
   float rim=pow(1.-saturate(abs(dot(N,V))),4.);
   float3 r=reflect(-V,N);
   float warm=pow(saturate(dot(r,normalize(float3(-80.,-197.,104.)-P))),38.);
   return min(Env.rgb,1.5)*(.066+.19*rim)*lerp(.42,1.,Power)+Power*warm*float3(.087,.045,.019);
  """,dict(V=V,N=N,P=P,Env=env,Power=level),3,590),'EMISSIVE_COLOR')
 elif key=='Tea':
  # The liquid is one open surface per cup, 14 mm below its lip. Separate
  # the view through the tea from the specular return on that surface.
  prop(m,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT,refraction_method=u.RefractionMode.RM_2D_OFFSET,translucency_pass=u.MaterialTranslucencyPass.MTP_BEFORE_DOF)
  params=dict(V=node(m,'CameraVectorWS',-1890,210),P=node(m,'WorldPosition',-1890,-115))
  table=json.loads((root/'Planning/layout.json').read_text())['coffee_table']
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
  level=node(m,'ScalarParameter',-900,590,parameter_name='Lanterns',default_value=1.)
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
   float film=.62+.335*absorb;
   float alpha=film+(1.-film)*spec;
  """
  send(h(m,common+'return alpha;',params,1,390),'OPACITY')
  send(h(m,common+"""
   float2 shift=TransformWorldVectorToView(float3(T.xy+V.xy,0.)).xy;
   return shift*float2(.012,-.020)*absorb*(1.-edge)*saturate(29./max(EyeDepth,1.));
  """,dict(**params,EyeDepth=node(m,'PixelDepth',-1480,735)),2,704),'REFRACTION')
  send(h(m,common+"""
   float3 brew=lerp(float3(.117,.142,.016),float3(.042,.067,.002),absorb);
   float3 room=min(Env*6.8,1.36)*lerp(.43,1.,Power);
   float lantern=pow(saturate(dot(R,normalize(float3(-80.,-197.,104.)-P))),112.);
   room+=Power*lantern*float3(1.35,.64,.24);
   float3 hit=P+R*max(0.,(2.-P.x)/max(.01,R.x));
   float2 w=abs(hit.yz-float2(-32.5,146.))-float2(197.5,82.);
   float window=(1.-smoothstep(-3.,3.,max(w.x,w.y)))*step(0.,R.x);
   float frame=1.-.62*(1.-smoothstep(1.,2.6,abs(hit.z-231.)));
   float2 bar=abs(hit.yz-float2(-32.,182.));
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
   float3 key=normalize(float3(-59.,-44.,180.)-P);
   float acrossKey=dot(R,normalize(float3(-key.z,0.,key.x)));
   float spill=smoothstep(.90,.985,dot(key,R))*(1.-smoothstep(.018,.045,abs(acrossKey)));
   room+=spill*float3(1.12,1.45,1.55);
   // Diffuse overhead bounce and a narrower curved glint on the meniscus.
   float2 sky=R.xy/max(.08,R.z);
   float ceiling=smoothstep(.86,.97,R.z)*(1.-smoothstep(.026,.045,abs(sky.x-.058-.08*sky.y)));
   room+=float3(.83,.94,1.1)*ceiling*(1.-smoothstep(.19,.33,abs(sky.y)));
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
   float3 result=brew*film*(1.-spec)+reflected*spec+glints;
   return result/max(.01,alpha);
  """,dict(**params,Env=reflection,Power=level)),'EMISSIVE_COLOR')
 elif key=='Pages':
  prop(uv,u_tiling=4.,v_tiling=4.)
  c=sample('T_Twill_C',uv)
  lit(h(m,'return float3(.54,.421,.269)*(.88+.41*C.r);',dict(C=c)),.76,.14)
 else:
  rgb,rough,metal={
   'Piping':((.33,.38,.316),.76,0),'Pen':((.021,.032,.027),.186,.21),'Seal':((.009,.006,.004),.65,0),
   'Brass':((.59,.308,.093),.32,.65),'Metal':((.116,.064,.033),.33,.47),
   'Wicker':((.18,.066,.015),.57,0),'Edge':((.31,.22,.117),.91,0)}[key]
  lit(color(rgb),rough,.32)
  fixed(metal,'METALLIC')
  if key in ['Wicker','Brass']:send(color(tuple(v*.08 for v in rgb)),'EMISSIVE_COLOR')
 if key in 'Russet Bottle Ink Claret Ochre Indigo Brass Metal Pen Wicker Shoji Glaze Pages Edge Notebook'.split():
  import runpy
  runpy.run_path(str(root/'Tools/patina_shader.py'))['finish'](m,key,node,h,send,plug)
 if key=='Metal':
  # The tray, lid and other hardware share this batch. Isolate the entire
  # spun lid and knob at the fixed teapot center, in world centimetres.
  pp=node(m,'WorldPosition',-1940,2360)
  normal=node(m,'PixelNormalWS',-1940,2600)
  eye=node(m,'CameraVectorWS',-1940,2840)
  level=node(m,'ScalarParameter',-1940,3080,parameter_name='Lanterns',default_value=1.)
  lid=h(m,"""
   float3 q=P-float3(-153.8,-47.68,56.35);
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
   float warm=pow(saturate(dot(r,normalize(float3(-80.,-197.,104.)-P))),32.);
   float3 room=min(Env.rgb,1.8)*.53*lerp(.49,1.,Power);
   return float3(.86,.348,.135)*(room+.028+Power*(.086+.39*warm));
  """,dict(P=pp,N=normal,V=eye,Power=level,Env=env),3,3570)
  fit('EMISSIVE_COLOR','Shine',3,3880,Shine=shine)
 errs=M.recompile_material(m)
 if errs:raise ValueError((key,list(errs)))
 assert E.save_loaded_asset(m,False)
 print('READ COMPILED',key)
 return m
keys=['Shoji']+[k[4:] for k in scene['stats'] if k[4:] not in ['Linen','Ebony','Glow','Timber','Table']]
if __name__ in ('__main__','<run_path>'):
 for key in keys:material(key)
