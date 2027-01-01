"""Rebuild the R4 mesh's two existing material slots without changing the R6 map."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
assert '-run=pythonscript' in u.SystemLibrary.get_command_line().lower()
base='/Game/Sidereal/'
E=u.EditorAssetLibrary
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
cube=u.load_asset(base+'Textures/T_TeaRoom')
assert cube
# Static hull only. Recreate the variable porthole and strip returns in the
# reflected direction, independently of the room bake and the selected field.
project="""
float3 bounds=lerp(float3(-342,-256,0),float3(234,256,334),step(0.,R));
float3 t=(bounds-P)/(R+1.e-6);
float3 hit=P+R*min(t.x,min(t.y,t.z));
return normalize(hit-float3(16.1,80.75,62.4));
"""
lights="""
float3 port=P+R*(234.-P.x)/max(.01,R.x);
float radius=length(port.yz-float2(0,180));
float window=step(.01,R.x)*(1.-smoothstep(144.,157.,radius));
float band=step(.01,R.x)*exp(-.006*(radius-171.)*(radius-171.));
float3 hit=P+R*(242.-P.z)/max(.01,R.z);
float bars=exp(-.003*pow(abs(abs(hit.y)-224.),2.))*(1.-smoothstep(100.,135.,abs(hit.x-54.)))*step(.01,R.z);
float cove=exp(-.0019*pow(abs(hit.x+112.),2.))*(1.-smoothstep(140.,199.,abs(hit.y)))*step(.01,R.z);
float3 warm=float3(1.,.64,.355)*L;
float3 room=min(Env.rgb,1.6)*(.91*L+.09*S)*(1.-window);
room+=S*window*float3(.49,.74,1.)+warm*(.055+.58*band+3.35*bars+2.45*cove);
"""
for key in ('Pot','Tea'):
 m=u.load_asset(base+'Materials/M_'+key+'R4')
 assert m
 M.delete_all_material_expressions(m)
 def param(name,y):
  return node(m,'ScalarParameter',-1520,y,parameter_name=name,default_value=1.)
 inputs=dict(P=node(m,'WorldPosition',-1820,-240),V=node(m,'CameraVectorWS',-1820,60))
 if key=='Pot':
  inputs['N']=node(m,'PixelNormalWS',-1820,310)
  direction='float3 R=reflect(-V,normalize(N));\n'
 else:
  direction="""
float2 q=P.xy-(P.y>81.?float2(14.5,87.7):float2(17.7,73.8));
float r=length(q);
float3 N=normalize(float3(-q/max(.01,r)*smoothstep(3.52,3.92,r)*1.31,1.));
float3 R=reflect(-V,N);
"""
 ray=h(m,direction+project,inputs,3,-550)
 env=node(m,'TextureSample',-620,-550,texture=cube,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL)
 plug(ray,env,'UVs')
 plug(node(m,'Constant',-1190,-590,r=3.07 if key=='Pot' else .95),env,'MipLevel')
 params=dict(**inputs,Env=env,L=param('Cabin',630),S=param('Astronomy',780))
 if key=='Pot':
  # The lid starts at 67.2 cm. The radial bound keeps the high spout ceramic.
  lid=h(m,'return step(67.24,P.z)*step(length(P.xy-float2(29.7,83.6)),5.16);',dict(P=inputs['P']),1,-410)
  brush=h(m,"""
float d=length(P.xy-float2(29.7,83.6));
return sin(46.*d+P.z)*(1.-smoothstep(.018,.092,fwidth(d)));
""",dict(P=inputs['P']),1,-355)
  grain=h(m,"""
float3 q=P*4.13;
float d=length(fwidth(q));
float3 j=frac(floor(q)*float3(.103,.124,.151));
j+=dot(j,j.yzx+26.7);
j=frac((j.xxy+j.yzz)*j.zyx);
float pore=length(frac(q)-.5-(j-.5)*.5);
float speck=smoothstep(.68,.96,j.x)*(1.-smoothstep(.14,.29+.16*d,pore));
float rings=sin(35.*P.z+.16*sin(4.*P.y));
return (speck-.048*rings)*(1.-smoothstep(.25,1.55,d));
""",dict(P=inputs['P']),1,-270)
  basecolor=h(m,"""
float3 ceramic=float3(.182,.395,.376)*(1.-.63*G+.04*sin(P.z*3.));
return lerp(ceramic,float3(.83,.322,.136)*(1.+.027*Brush),Lid);
""",dict(P=inputs['P'],G=grain,Lid=lid,Brush=brush),3,-80)
  send(basecolor,'BASE_COLOR')
  wet=h(m,"""
float2 q=P.xy-(P.y>81.?float2(14.5,87.7):float2(17.7,73.8));
return (1.-smoothstep(3.85,3.99,length(q)))*smoothstep(57.6,57.78,P.z)*(1.-smoothstep(62.34,62.59,P.z))*smoothstep(-.02,.3,N.z-dot(q,N.xy));
""",dict(P=inputs['P'],N=inputs['N']),1,80)
  send(h(m,'return lerp(clamp(.37+.13*G,.29,.50)+.24*Wet,.415+.025*Brush,Lid);',dict(G=grain,Lid=lid,Wet=wet,Brush=brush),1,215),'ROUGHNESS')
  send(h(m,'return .91*Lid;',dict(Lid=lid),1,310),'METALLIC')
  send(node(m,'Constant',-420,425,r=.39),'SPECULAR')
  send(h(m,direction+lights+"""
float rim=pow(1.-saturate(dot(V,N)),4.);
float3 fired=Base*(.045*warm+S*float3(.012,.019,.028));
float3 glaze=fired+(.054+.25*rim)*(1.-.97*Wet)*room;
float soft=pow(saturate(dot(R,normalize(float3(-108.,106.,164.)-P))),15.);
float library=pow(saturate(dot(R,normalize(float3(96.,208.,228.)-P))),19.);
float portGlow=smoothstep(.2,.92,R.x);
float3 metal=Base*(min(Env.rgb,1.25)*(.33*L+.04*S)+L*(.115+.28*soft+.19*library)+S*(.019+.092*portGlow));
return lerp(glaze,metal,Lid);
""",dict(**params,Base=basecolor,Wet=wet,Lid=lid),3,640),'EMISSIVE_COLOR')
 else:
  path=direction+"""
float3 t=refract(-normalize(V),N,.7502);
float slope=.098*t.z;
float a=dot(t.xy,t.xy)-slope*slope;
float b=dot(q,t.xy)-3.86*slope;
float c=min(-.001,dot(q,q)-3.86*3.86);
float wall=-c/max(.0001,b+sqrt(max(0.,b*b-a*c)));
float depth=min(wall,(P.z-57.8)/max(.1,-t.z));
float absorb=1.-exp(-.315*depth);
float fres=.021+.979*pow(1.-saturate(dot(V,N)),5.);
float film=.035+.78*absorb;
float opacity=film*(1.-fres)+fres;
"""
  send(h(m,path+'return opacity;',inputs,1,365),'OPACITY')
  send(h(m,path+lights+"""
float3 brew=lerp(float3(.24,.26,.045),float3(.054,.097,.012),saturate(absorb*1.16));
float2 lip=q+R.xy*(63.8-P.z)/max(.01,R.z);
float dist=length(lip);
float edge=1.-smoothstep(.045,.15+min(.4,fwidth(dist)),abs(dist-4.1));
float3 ceramic=float3(.17,.30,.27)*(L+.15*S);
room=lerp(room,ceramic,smoothstep(3.92,4.1,dist));
float3 crest=float3(1.,.78,.38)*smoothstep(3.55,3.86,r)*(.22+.78*saturate(dot(N.xy,float2(.8,-.6))));
return (brew*(L+.125*S)*film*(1.-fres)+room*fres+edge*.046*ceramic+.019*L*crest)/max(.01,opacity);
""",params,3,90),'EMISSIVE_COLOR')
 if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 print('SIDEREAL_TEA',m.get_path_name())
