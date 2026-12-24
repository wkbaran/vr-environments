"""Build wet forest and interior materials in the active renderer."""
import unreal as u,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert project in (root,root/'Saved/Probe')
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not editor.get_game_world() and editor.get_editor_world().get_path_name().split('.')[0]=='/Game/Amayadori/Maps/L_Amayadori'
base='/Game/Amayadori/'
out=root/'Saved/WetForest'
scene=json.loads((out/'wet.json').read_text())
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
 label='M_Wet'+key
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
 if key in ['Drape','Sprays','Underwood','Saplings','Leaves','Drizzle']:prop(m,two_sided=True)
 if key in ['Drape','Bolsters','Seat','Cushion','Plaster']:
  # The flax scan is blue. Mix its luminance into the dye instead of doubling the blue cast.
  swatch,scale,dye={'Drape':('T_Twill',1.,(.22,.226,.203)),'Bolsters':('T_Twill',2.8,(.29,.275,.213)),
    'Seat':('T_Flax',2.47,(.103,.123,.135)),'Cushion':('T_Flax',1.72,(.27,.226,.165)),'Plaster':('T_Walnut',1.1,(.26,.228,.193))}[key]
  prop(uv,u_tiling=scale,v_tiling=scale)
  c=sample(swatch+'_C',uv)
  n=sample(swatch+'_N',uv,'NORMAL',310)
  r=sample(swatch+'_R',uv,'MASKS',640)
  color='float3'+str(dye)
  send(h(m,"float l=dot(Albedo,float3(.28,.56,.16)); return "+color+"*clamp(.53+1.46*l,.72,1.32);",dict(Albedo=c)),'BASE_COLOR')
  send(h(m,'return normalize(float3(N.xy*.18,N.z));',dict(N=n),3,274),'NORMAL')
  send(h(m,'return .56+.4*R.r;',dict(R=r),1,584),'ROUGHNESS')
  fixed(.19,'SPECULAR')
 elif key in ['Joinery','Charcoal']:
  # Break up continuous planar UVs per plank while retaining the true floor seams.
  p=node(m,'WorldPosition',-1880,340)
  layout=json.loads((root/'Planning/layout.json').read_text())
  x,y=layout['coffee_table']['center_xy']
  top=layout['coffee_table']['top_cm']
  detail=node(m,'Constant3Vector',-1500,800,constant=u.LinearColor(x,y,top,1.))
  local=h(m,'float3 d=abs(P-Top);return (d.x<30. && d.y<63. && d.z<8.)?1.:0.;',dict(P=p,Top=detail),1,-735)
  coords=h(m,"float board=floor((WorldP.y+280.0)/20); return abs(WorldP.z)<.6 ? float2(WorldP.x*.0049+frac(board*.1287),WorldP.y*.007+frac(board*.671)) : Tex*lerp(.66,1.18,Small);",dict(WorldP=p,Tex=uv,Small=local),2,-370)
  c=sample('Wood067_4K-PNG_Color',coords)
  n=sample('Wood067_4K-PNG_NormalDX',coords,'NORMAL',310)
  r=sample('Wood067_4K-PNG_Roughness',coords,'MASKS',640)
  walnut=sample('T_Walnut_C',uv,'COLOR',970)
  gain='1.0' if key=='Joinery' else '.41'
  send(h(m,'float plank=floor((WorldP.y+280.)/20.);float vary=abs(WorldP.z)<.6 ? .79+.39*frac(plank*.678):.88; float d=length(WorldP.xy-Top.xy+float2(0.,24.4));float contact=1.-.56*(1.-smoothstep(18.7,22.4,d))*(1.-smoothstep(.05,.55,abs(WorldP.z-Top.z)));return contact*saturate((grain*float3(2.65,3.20,4.25)+walnut*float3(.14,.10,.072))*vary*'+gain+');',dict(grain=c,walnut=walnut,WorldP=p,Top=detail)),'BASE_COLOR')
  send(h(m,'return normalize(float3(N.xy*lerp(1.65,.52,Small),N.z));',dict(N=n,Small=local),3,250),'NORMAL')
  # A little hand polish along the front lip. Water and dust collect less
  # evenly toward the glass. Keep all other wood, floor and tea finishes intact.
  send(h(m,"""
   float wear=0.;
   if(P.x> -21. && P.x<2. && abs(P.y+32.5)<197.5 && P.z>64.8 && P.z<65.3){
    float held=1.-smoothstep(.25,4.6,abs(P.x+20.2));
    float back=smoothstep(-5.,1.5,P.x);
    float patches=.65+.35*sin(P.y*.082+sin(P.y*.13)+W.g*4.);
    wear=patches*(.062*back-.084*held)+clamp(W.r-W.b,-.25,.25)*.046;
   }
   return saturate(.24+.76*R.r+wear);
  """,dict(R=r,P=p,W=walnut),1,480),'ROUGHNESS')
  fixed(.24,'SPECULAR')
 elif key=='Canopy':
  prop(m,two_sided=True,blend_mode=u.BlendMode.BLEND_MASKED)
  # Lobed outline of a pendant cedar fan. Collapse the smallest gaps
  # at distance rather than relying on temporal dither in MSAA stereo.
  send(h(m,"""
   float id=floor(T.x);
   float v=T.y;
   float x=frac(T.x)*2.-1.;
   float r=abs(x);
   float f=v-.24*r-.11*r*r;
   float branch=17.*f+.54*step(0.,x)+.36*sin(19.*f+id)+.22*sin(34.*v+id);
   float pen=frac(branch);
   float j=floor(branch)+id;
   float reach=.71+.19*sin(j*12.31)+.084*cos(j*5.4);
   float needles=pen+.139*sin(x*88.+j*3.)+.071*cos(x*192.-v*80.);
   float fine=saturate(fwidth(branch)*1.2);
   float lobe=.41-.30*r+.12*sin(43.*f+id)+.18*fine;
   float body=min(lobe-abs(needles-.5),reach-r);
   float tail=1.-v-.37*r+.04*sin(37.*x+id);
   float spine=.089-.07*v-r;
   float mask=min(max(spine,min(body,f+.13)),tail);
   return (id<.5 || mask>0.)?1.:0.;
  """,dict(T=uv),1,330),'OPACITY_MASK')
  tint=h(m,"""
   float id=floor(T.x);
   if(id<.5)return float3(.054,.038,.022);
   float x=frac(T.x)*2.-1.;
   float v=T.y;
   float r=abs(x);
   float3 c=lerp(float3(.014,.033,.028),float3(.049,.071,.034),frac(.371*id));
   float rib=sin((v-.23*r)*77.+id);
   float scatter=sin(x*39.+v*15.+id)*sin(81.*v+id);
   return c*(.35+.64*v+.26*r+.18*rib+.15*scatter);
  """,dict(T=uv))
  lit(tint,.86,.075)
  send(h(m,"return C*float3(.079,.125,.156);",dict(C=tint),3,570),'EMISSIVE_COLOR')
 elif key=='FoldedQuilt':
  fabric=h(m,'return T*float2(1.71,1.67);',dict(T=uv),2,-520)
  color=sample('T_Twill_C',fabric)
  normal=sample('T_Twill_N',fabric,'NORMAL',300)
  rough=sample('T_Twill_R',fabric,'MASKS',600)
  send(h(m,"""
   float2 t=saturate(T);
   float2 e=min(t,1.-t);
   float hem=min(e.x,e.y);
   float dx=clamp(fwidth(hem),.0004,.018);
   float2 diamonds=7.*float2(t.x+t.y,t.x-t.y);
   float2 stitch=abs(frac(diamonds+.5)-.5);
   float2 width=clamp(fwidth(diamonds),.001,.15);
   float2 seam=1.-smoothstep(.008,.018+width,stitch);
   float valley=max(seam.x,seam.y)*smoothstep(.025,.044,hem);
   float stripe=1.-smoothstep(.006,.006+dx,abs(hem-.046));
   float thread=1.-smoothstep(.001,.001+dx,abs(hem-.063));
   float binding=1.-smoothstep(.017,.018+dx,hem);
   float3 flax=float3(.304,.249,.161);
   float3 indigo=float3(.061,.102,.127);
   float3 dye=lerp(flax,indigo,saturate(binding+.93*stripe+.65*thread));
   float yarn=clamp(.49+dot(A,float3(.45,.92,.34)),.6,1.46);
   return dye*yarn*(1.-.24*valley);
  """,dict(T=uv,A=color)),'BASE_COLOR')
  send(h(m,'return normalize(float3(N.xy*.24,N.z));',dict(N=normal),3,318),'NORMAL')
  send(h(m,'return .51+.40*R.r;',dict(R=rough),1,642),'ROUGHNESS')
  fixed(.18,'SPECULAR')
 elif key=='Ridge':
  prop(m,two_sided=True)
  prop(uv,coordinate_index=1)
  col=h(m,'float3 c=lerp(float3(.083,.062,.044),float3(.024,.067,.044),step(1.,T.x));return c*(.61+.65*frac(T.x)+.27*T.y);',dict(T=uv))
  lit(col,.87,.08)
  send(h(m,'return C*float3(.085,.127,.149);',dict(C=col),3,520),'EMISSIVE_COLOR')
 elif key=='Forest':
  traits=node(m,'TextureCoordinate',-1620,280,coordinate_index=1)
  depth=node(m,'PixelDepth',-1520,790)
  coords=h(m,"return Tex*lerp(.78,1.59,frac(Tree.x*5.37));",dict(Tex=uv,Tree=traits),2,-320)
  c=sample('tree_bark_03_diff_4k',coords)
  n=sample('T_Sugi_N',coords,'NORMAL',340)
  masks=sample('T_Sugi_R',coords,'MASKS',650)
  col=h(m,"""
  float a=Tree.x;
  float family=frac(a*3.07+.021);
  float3 cedar=lerp(float3(.51,.193,.081),float3(.94,.39,.166),frac(8.7*a));
  float3 silver=lerp(float3(.55,.48,.41),float3(1.28,1.10,.89),frac(6.19*a));
  float3 tint=lerp(cedar,silver,smoothstep(.24,.64,family));
  float hue=frac(a*9.23);
  float farFade=smoothstep(480.,1720.,Depth);
  float contrast=lerp(1.74,2.38,hue)*(1.-.48*farFade);
  float l=dot(Albedo,float3(.38,.52,.10));
  float value=max(.019,.36+(l-.366)*contrast);
  float3 bark=tint*value*lerp(.58,1.,Mask.g);
  float moss=smoothstep(.015,.13,Albedo.g-Albedo.b*.92-Albedo.r*.31);
  float damp=1.-smoothstep(.05,.76,Tree.y+.46*(l-.35));
  float3 growth=float3(.106,.123,.037)*value;
  return saturate(lerp(bark,growth,saturate(.27*damp+moss*.69))*(1.-.32*damp));
  """,dict(Albedo=c,Tree=traits,Mask=masks,Depth=depth))
  send(col,'BASE_COLOR')
  # Low diffuse sky fill for the perpetually shaded faces under the canopy.
  send(h(m,"return C*float3(.112,.109,.103)*(.59+.41*Tree.y);",dict(C=col,Tree=traits),3,-120),'EMISSIVE_COLOR')
  send(h(m,"return normalize(float3(N.xy*lerp(.65,1.18,frac(Tree.x*6.61))*(1.-.76*smoothstep(500.,1560.,Depth)),N.z));",dict(N=n,Tree=traits,Depth=depth),3,342),'NORMAL')
  send(h(m,"return clamp(Mask.r+.09*Tree.y,.49,.91);",dict(Mask=masks,Tree=traits),1,610),'ROUGHNESS')
  fixed(.14,'SPECULAR')
 elif key=='Bog':
  # Terrain UV0 runs at 0.55 repeats/m. Warp all three maps together.
  coords=h(m,"""float2 q=Tex/(.55*3.2);
  return q+.037*sin(q.yx*3.87+sin(q.xy*3.4));""",dict(Tex=uv),2,-440)
  c=sample('T_Litter_C',coords)
  n=sample('T_Litter_N',coords,'NORMAL',315)
  orm=sample('T_Litter_ORM',coords,'MASKS',660)
  col=h(m,"""
   float patch=.5+.5*sin(Tex.x*2.41+sin(Tex.y*2.6)+Tex.y*1.17);
   float3 stain=lerp(float3(.65,.72,.5),float3(1.14,.94,.76),patch);
   return C*stain*(.55+.45*ORM.r)*lerp(.76,1.12,ORM.b);
  """,dict(C=c,ORM=orm,Tex=uv))
  send(col,'BASE_COLOR')
  send(h(m,'return normalize(float3(N.xy*.54,N.z));',dict(N=n),3,255),'NORMAL')
  send(h(m,'return .22+.66*ORM.g;',dict(ORM=orm),1,480),'ROUGHNESS')
  send(h(m,'return .46+.54*ORM.r;',dict(ORM=orm),1,680),'AMBIENT_OCCLUSION')
  send(h(m,"return C*float3(.068,.064,.047);",dict(C=col),3,875),'EMISSIVE_COLOR')
  fixed(.19,'SPECULAR')
 elif key in ['Underwood','Saplings','Leaves','Sprays']:
  if key=='Sprays':
   prop(m,blend_mode=u.BlendMode.BLEND_MASKED)
   # A core twig with alternating overlapping tips. Ease the gaps at distance.
   send(h(m,"""float x=Tex.x*2.-1., y=Tex.y;
x-=.118*sin(4.2*y);
float r=abs(x); float f=y-.29*r-.076*r*r;
float blade=f*13.+step(0.,x)*.48+sin(f*16.)*.16+sin(f*38.+x)*.096;
float reach=(.65+.225*sin(floor(blade)*17.21+step(0.,x)))*(1.-.89*y*y);
float side=abs(frac(blade)-.5);
float soften=saturate(fwidth(blade)*.75);
float mask=min(reach-r, (.29-.23*r+.28*soften)-side);
return max(.073-.061*y-r,min(mask,f+.038))>0.?1.:0.;""",dict(Tex=uv),1,240),'OPACITY_MASK')
   tone=node(m,'TextureCoordinate',-1620,350,coordinate_index=1)
   col=h(m,'float3 c=lerp(float3(.013,.024,.021),float3(.107,.118,.032),frac(3.07*Tree.x+.021));return c*(.63+.42*Tex.y+.095*sin(Tex.y*74.-abs(Tex.x-.5)*33.));',dict(Tex=uv,Tree=tone))
  elif key in ('Saplings','Underwood'):
   # Choose an interior patch of one of three photographed shrub leaves.
   # The blade geometry supplies the silhouette and central fold.
   coord=h(m,"""
   float v=saturate(Tex.y);
   float u=(frac(Tex.x)-.5)*.072;
   float k=frac(floor(Tex.x)*.371);
   float2 p=lerp(float2(.449,.894),float2(.424,.713),v);
   float2 q=lerp(float2(.294,.871),float2(.28,.666),v);
   float2 r=lerp(float2(.606,.839),float2(.586,.701),v);
   return (k<.33?p:(k<.66?q:r))+float2(u,0);
   """,dict(Tex=uv),2,-298)
   leaf=sample('shrub_04_diff_4k',coord,'COLOR',-411)
   col=h(m,"""
   float f=frac(floor(Tex.x)*.673);
   float l=dot(Leaf,float3(.25,.65,.10));
   float3 t=lerp(float3(.018,.070,.036),float3(.119,.241,.091),f*f);
   float rib=1.-smoothstep(.0,.026+min(.06,fwidth(Tex.x)),abs(frac(Tex.x)-.5));
   float w=smoothstep(.05,.98,Tex.y);
   return t*clamp(.22+4.86*l,.39,1.72)*(.52+.68*w+.14*rib);
   """,dict(Leaf=leaf,Tex=uv))
  else:
   palette={'Leaves':('float3(.064,.029,.008)','float3(.405,.174,.052)'),'Underwood':('float3(.012,.038,.019)','float3(.064,.185,.072)'),'Saplings':('float3(.016,.081,.024)','float3(.098,.235,.083)')}[key]
   col=h(m,'float v=(floor(Tex.x)+.5)/16.; float r=abs(frac(Tex.x)-.50); float vein=1.-smoothstep(.004,.024,r); float crossVein=1.-smoothstep(.01,.075,abs(frac(Tex.y*7.-r*2.6)-.5)); float blot=sin(Tex.y*21.+r*12.+v*36.)*cos(r*27.-Tex.y*14.); return lerp('+palette[0]+','+palette[1]+',v*v)*(.63+.32*Tex.y+.086*blot+.276*vein+.09*crossVein-.25*r);',dict(Tex=uv))
  if key=='Leaves':
   # Borrow a broad leaf's fine venation from the atlas on each folded blade.
   coord=h(m,'float t=saturate(Tex.y); return float2(.425-.024*t+(frac(Tex.x)-.5)*.1,.914-.21*t);',dict(Tex=uv),2,-260)
   blade=sample('shrub_04_diff_4k',coord,'COLOR',-410)
   col=h(m,'return Tint*clamp(.52+Leaf.g*2.48,.56,1.28)*float3(.85,.92,.86);',dict(Leaf=blade,Tint=col))
  lit(col,.47 if key=='Leaves' else .77,.165 if key=='Leaves' else .062)
  send(h(m,'return Shade*'+dict(Leaves='.112',Underwood='.13',Saplings='(.12+.18*saturate(Shade.g*5.))',Sprays='.145')[key]+';',dict(Shade=col),3,375),'EMISSIVE_COLOR')
 elif key=='Drizzle':
  prop(m,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
  tm=node(m,'Time',-1660,310)
  pins=dict(Tex=uv,Clock=tm)
  eq='float seed=frac(Tex.x*43.17); float z=frac(Tex.x-Clock*(.77+seed*.54)); '
  send(h(m,eq+'return float3(0.,(z-Tex.x)*7.,(z-Tex.x)*550.);',pins,3,0),'WORLD_POSITION_OFFSET')
  send(h(m,eq+'return (.135+seed*.137)*saturate(1.-abs(Tex.y*2.-1.))*smoothstep(.04,.18,z)*(1.-smoothstep(.77,.97,z));',pins,1,270),'OPACITY')
  send(node(m,'Constant3Vector',-240,510,constant=u.LinearColor(.25,.425,.56,1)),'EMISSIVE_COLOR')
 else:raise ValueError(key)
 if key in 'Joinery Charcoal Plaster Drape'.split():
  import runpy
  runpy.run_path(str(root/'Tools/patina_shader.py'))['finish'](m,key,node,h,send,plug)
 errs=M.recompile_material(m)
 if errs:raise ValueError((key,list(errs)))
 assert E.save_loaded_asset(m,False)
 print('WET COMPILED',key)
 return m
keys=list(scene['stats'])+['Seat','Cushion','Plaster','Joinery','Charcoal']
if __name__=='__main__' or __name__=='<run_path>':
 for key in keys:material(key)
