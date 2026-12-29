"""Hand-contact wear, by actual surface. Extends local materials without rebuilding their texture networks."""
from pathlib import Path
import unreal as u
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==p
M=u.MaterialEditingLibrary
F=u.EditorLoadingAndSavingUtils
if not globals().get('generated'):
 assert not u.get_editor_subsystem(u.LevelEditorSubsystem).is_in_play_in_editor()
 assert not F.get_dirty_content_packages() and not F.get_dirty_map_packages()
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name()=='/Game/Undercroft/Maps/L_Undercroft.L_Undercroft'
def node(kind,x,y,**args):
 a=M.create_material_expression(m,getattr(u,'MaterialExpression'+kind),x,y)
 for name,value in args.items():a.set_editor_property(name,value)
 return a
def custom(code,pins,n,x=140,y=580):
 inputs=[]
 for key in pins:
  ip=u.CustomInput();ip.set_editor_property('input_name',key);inputs.append(ip)
 a=node('Custom',x,y,code=code,inputs=inputs,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)))
 for key,source in pins.items():assert M.connect_material_expressions(source,'',a,key)
 return a
def input_for(port):return M.get_material_property_input_node(m,getattr(u.MaterialProperty,'MP_'+port))
def bind(a,port):assert M.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+port))
def previous(port,tag):
 stack=[input_for(port)];seen=set()
 while stack:
  a=stack.pop()
  if not a or a in seen:continue
  if isinstance(a,u.MaterialExpressionCustom) and a.get_editor_property('code').startswith(tag):return a
  seen.add(a);stack.extend(M.get_inputs_for_material_expression(m,a))
def write(a,code):
 a.modify();a.set_editor_property('code',code)
patches={}
patches['Timber']="""
if(abs(P.z)<.09 && P.x<0.){
 float lane=min(abs(P.x+366.+15.*sin(.027*P.y)),abs(P.y+249.+9.*cos(.02*P.x)));
 float path=(1.-smoothstep(8.,57.,lane))*(.54+.57*stain);
 float seam=min(abs(frac((P.y+420.)/30.)-.5),.5);
 float cut=abs(frac((2.5-P.x)/163.)-.5);
 float rim=smoothstep(.456,.498,seam)+smoothstep(.485,.499,cut);
 float swap=step(-486.75,P.x)*step(P.x,-324.25)*step(-150.,P.y)*step(P.y,-120.);
 c*=lerp(float3(1.,1.,1.),float3(.64,.73,.78),swap);
 c*=1.-.28*stain-.42*rim*chips;
 c=lerp(c,c*float3(1.52,1.66,1.73)+float3(.012,.009,.006),path);
 r+=.13*stain-.22*path+.12*rim;
}
if(P.z>39.18 && P.z<44.52 && abs(P.x+134.)<28.1 && abs(P.y+15.48)<54.1){
 float2 q=abs(P.xy+float2(134.,15.48))-float2(19.1,45.1);
 float inset=8.9-length(max(q,0.));
 float wear=(1.-smoothstep(.22,2.7,inset))*(.42+.49*chips+.16*sin(1.08*P.y));
 float raw=(1.-smoothstep(.15,1.4,inset))*chips;
 float side=1.-smoothstep(41.4,44.2,P.z);
 c*=1.-.17*stain-.34*side;
 c=lerp(c,float3(.335,.204,.109),.58*wear);
 c=lerp(c,float3(.103,.046,.021),.81*raw);
 r+=.24*raw-.115*wear;
}
if(abs(P.z-85.7)<.09 && P.y< -344.04 && P.y> -416.2 && abs(P.x+433.3)<153.1){
 float lip=1.-smoothstep(.24,3.5,-344.1-P.y);
 float spot=1.-smoothstep(4.,21.,length(P.xy-float2(-498.,-380.)));
 float scorch=1.-smoothstep(.4,1.35,abs(length(P.xy-float2(-524.,-390.))-8.2));
 float spill=saturate(.44*stain+.36*spot+.52*scorch*chips);
 c*=1.-spill;
 c=lerp(c,float3(.33,.18,.084),lip*chips*.88);
 r+=.31*spill-.17*lip;
}
if(abs(P.z-87.9)<.09 && P.x< -748.4 && abs(P.y-.7)<179.2){
 float splash=1.-smoothstep(0.,14.,length(max(abs(P.xy+float2(781.,15.3))-float2(23.,34.),0.)));
 float burn=1.-smoothstep(0.,12.,length(max(abs(P.xy-float2(-782.,83.4))-float2(27.,34.),0.)));
 c*=1.-.42*stain-.26*burn-.21*splash;r+=.15*burn-.17*splash;
}
"""
patches['Rug']="""
float2 q=abs(P.xy-(P.x< -400.?float2(-503.,146.):float2(-199.,-55.)));
float2 d=(P.x< -400.?float2(87.,94.5):float2(121.5,149.5))-q;
float selvage=1.-smoothstep(.2,6.5,min(d.x,d.y));
float lane=min(abs(P.x+298.+4.*sin(P.y*.16)),abs(P.y-72.));
float path=(1.-smoothstep(4.,42.,lane))*(.67+.56*stain);
float fade=saturate(path*.63+selvage*(.19+.72*chips)+.29*stain);
c=lerp(c,c*float3(1.39,1.57,1.84)+float3(.029,.021,.012),fade);
c*=1.-.31*chips*selvage;
r-=.23*fade;
"""
patches['Linen']="""
if(P.z>28. && P.z<49.66 && P.x<0.){
 float sitting=min(length((P.xy+float2(222.,58.))/float2(24.,51.)),length((P.xy+float2(55.,179.))/float2(29.,41.)));
 float load=1.-smoothstep(.36,1.31,sitting);
 float piping=1.-smoothstep(.3,2.,abs(P.z-43.));
 float border=1.-smoothstep(.7,4.4,abs(P.z-47.8));
 float nap=saturate((border*.62+load*.54)*(.29+.91*chips)+.24*stain);
 c=lerp(c,c*.94+float3(.073,.066,.045),nap);
 c*=1.-.31*piping-.23*stain;r-=.2*load+.11*nap;
}
"""
fronts="""
float grab=0., seam=999.;
if(abs(P.x+749.65)<.24 && P.z>9.59 && P.z<79.4 && abs(P.y-.7)<175.){
 float local=frac((P.y-.7)/58.3)*58.3-29.15;
 seam=min(28.7-abs(local),min(79.3-P.z,P.z-9.6));
 // Vertical pulls sit 45 mm either side of the meeting edge.
 float paired=abs(frac((P.y-.7)/116.6+.5)-.5)*116.6;
 float2 gap=max(abs(float2(paired-4.5,P.z-65.65))-float2(.8,6.85),0.);
 grab=1.-smoothstep(1.,10.,length(gap));
}
if(abs(P.x+780.)<.27 && P.z>162.9 && P.z<215.1 && abs(P.y+2.3)<175.){
 float y=frac((P.y+46.3)/88.)*88.-44.;
 seam=min(21.-abs(abs(y)-21.5),min(215.-P.z,P.z-163.));
 grab=1.-smoothstep(1.,10.,length(max(abs(float2(abs(y)-3.9,P.z-172.85))-float2(.75,5.85),0.)));
}
if(seam<50.){
 float edge=1.-smoothstep(.13,1.54,seam);
 float frequent=1.-smoothstep(22.,110.,abs(P.y+38.));
 float rubbed=saturate((.46*grab+.89*edge)*(.25+.75*frequent));
 float damage=.68+.17*sin(1.23*P.y+.29*P.z)+.17*sin(.066*P.y-.25*P.z);
 float chip=smoothstep(.35,.73,chips*rubbed*damage+.21*stain);
 c*=1.-.43*stain-.26*grab;
 c=lerp(c,float3(.212,.126,.073),chip*.93);
 r+=.23*chip-.18*grab;
}
"""
for k in ['Enamel','Rust','Skin','Petrol']:patches[k]=fronts
if 'targets' in globals() and 'DoorPaint' in targets:patches['DoorPaint']=fronts
for k in ['Enamel','Skin']:
 patches[k]+="""
if(abs(P.x+814.55)<.27 && P.z>88.9 && P.z<157.5){
 float low=1.-smoothstep(89.,124.,P.z);
 float hob=1.-smoothstep(8.,54.,abs(P.y-83.4));
 float grout=smoothstep(.39,.49,max(abs(frac((P.y-.7)/17.6)-.5),abs(frac((P.z-89.)/13.7)-.5)));
 c*=1.-.48*grout-.32*low*stain-.31*hob*stain;
 c*=lerp(float3(1.,1.,1.),float3(.99,.85,.68),hob*(.45+stain*.53));
 r+=.19*grout+.14*hob;
}
"""
patches['Concrete']="""
if(P.x<0. && P.z>0. && P.z<439.){
 float base=1.-smoothstep(10.,65.,P.z);
 float joint=1.-smoothstep(.4,8.,abs(frac(P.z/101.+.5)-.5)*101.);
 float tide=saturate(.52*stain+.47*base+.26*joint);
 c*=1.-tide*.68;
 c=lerp(c,float3(.139,.084,.05),smoothstep(.39,.87,chips*stain)*.43);
 r+=.21*tide;
}
"""
patches['Guard']="""
float collar=abs(frac((P.y+279.7)/120.+.5)-.5)*120.;
float joint=(1.-smoothstep(4.,16.,collar))*(.23+.78*chips);
float polish=smoothstep(107.,112.,P.z)*(1.-smoothstep(32.,98.,abs(P.y-12.)));
c=lerp(c,float3(.159,.051,.016),joint*.69);r+=.32*joint-.13*polish;c*=1.+.37*polish;
"""
# Last-mile repairs. Each wear pattern is cut off by its own physical part.
patches['Timber']+="""
if(abs(P.z)<.09 && P.x< -110. && P.x> -820. && P.y> -420. && P.y<390.){
 float2 boards=floor(float2((2.5-P.x)/163.,(P.y+420.)/30.));
 float randBoard=frac(dot(boards,float2(.42632,.71758)));
 float2 local=float2((2.5-P.x)-boards.x*163.,P.y+420.-boards.y*30.);
 float end=min(local.x,163.-local.x);
 float screwDistance=length(float2(end-2.81,abs(local.y-15.)-10.3));
 float exposed=smoothstep(.54,.96,randBoard);
 float head=1.-smoothstep(.24,.55,screwDistance);
 float bleed=exp(-screwDistance*.58)*(.61+.53*chips);
 c*=1.-exposed*(.71*bleed+.29*head);
 float clean=step(abs(boards.y-9.),.01)*step(abs(boards.x-2.),.01);
 c=lerp(c,c*float3(1.73,2.1,2.34)+.011,clean);
 float traffic=1.-smoothstep(15.,116.,length((P.xy+float2(355.,165.))*float2(1.,.56)));
 float raw=traffic*smoothstep(.47,.87,stain+.39*chips);
 c=lerp(c,c*float3(1.6,1.7,1.82)+float3(.029,.013,.005),raw);
 r+=.18*raw;
}
if(P.z>44.33 && P.z<44.51 && abs(P.x+134.)<28.1 && abs(P.y+15.48)<54.1){
 float2 q=P.xy-float2(-153.,27.4);
 float v=abs(q.x+.078*q.y+.18*sin(q.y*1.04)+.082*sin(q.y*3.71));
 float aa=max(.041,.59*fwidth(P.x)+.14*fwidth(P.y));
 float fracture=(1.-smoothstep(.092-aa,.092+aa,v))*min(1.,.164/aa) * smoothstep(-6.,-1.,q.y);
 float2 bow=abs(q-float2(.03,1.47));
 float joint=1.-smoothstep(-aa,aa,max(bow.x-2.43,bow.y-.54-.292*bow.x));
 c=lerp(c,float3(.042,.016,.007),.84*fracture*(1.-joint));
 float grain=sin(15.*q.y+.38*sin(3.3*q.y+q.x))*(1.-smoothstep(.05,.28,fwidth(q.y)));
 c=lerp(c,float3(.07,.028,.011)*(.96+.126*grain+.17*chips),joint);
 r+=.14*joint;
}
"""
patches['Rust']+="""
if(abs(P.x+90.4)<.3 && abs(P.y+179.)<28. && P.z>3.5 && P.z<27.){
 float d=length(max(abs(P.yz-float2(-179.,19.5))-float2(9.93,3.75),0.));
 float nick=1.-smoothstep(.05,2.2,d);
 c=lerp(c,float3(.265,.151,.067),nick*(.22+.71*chips));r-=.14*nick;
}
"""
# Loss of varnish along the aisle and turning areas, restricted to the top face of the planks.
patches['Timber']+="""
// Follow the entire stepped walnut deck, including the lift return and shelving.
if(abs(P.z)<.12 && P.x<0. && P.x> -820. && P.y> -420. && P.y<390. && (P.x> -600. || P.y> -186.)){
 float2 p=P.xy;
 float2 id=floor(float2((2.5-p.x)/163.,(p.y+420.)/30.));
 float2 q=float2(2.5-p.x,p.y+420.)-id*float2(163.,30.);
 float tint=frac(dot(id,float2(.75691,.47127)));
 float end=min(q.x,163.-q.x);
 float edge=min(q.y,30.-q.y);
 float margin=min(edge,end);
 float2 st=p+float2(7.*sin(p.y*.028),6.*sin(p.x*.037));
 float aisle=abs(st.x+365.+.061*st.y);
 float bench=length(float2(max(0.,abs(st.x+383.)-99.),st.y+270.));
 float desk=length(float2(max(0.,abs(st.x+344.)-67.),st.y-246.));
 float pantry=length(float2(max(0.,abs(st.x+519.)-104.),st.y+63.+.17*(st.x+473.)));
 float turn=length((st+float2(466.,109.))*float2(.94,.72));
 float dist=min(min(aisle,bench),min(pantry,min(desk,turn)));
 // Footfall along the kickboard, with turns at the basin and hob.
 float cookline=length(float2(st.x+688.,max(0.,abs(st.y-2.)-127.)));
 float prep=min(length(st-float2(-706.,-16.)),length(st-float2(-701.,83.)));
 float shelves=length(float2(max(0.,abs(st.x+632.)-83.),st.y-291.));
 float walk=length(float2(st.x+655.+.13*(st.y-206.),max(0.,abs(st.y-212.)-64.)));
 dist=min(dist,min(min(cookline+20.,prep+9.),min(shelves+15.,walk+25.)));
 float traffic=1.-smoothstep(3.,75.,dist+12.*(stain-.5));
 float feather=smoothstep(.1,2.15,margin);
 float worn=saturate((.47+.55*traffic)*(.21+1.12*chips+.38*stain+.35*tint));
 float2 gp=p*float2(.047,.112)+tint*31.;
 float fleck=0.;
 [unroll] for(int j=0;j<4;j++){
  float2 grid=floor(gp),f=frac(gp); f=f*f*(3.-2.*f);
  uint2 o=asuint(int2(grid));
  uint4 h=(o.x+uint4(0u,1u,0u,1u))*1597334677u+(o.y+uint4(0u,0u,1u,1u))*3812015801u;
  h=(h^(h>>16u))*2246822519u;
  float4 H=float4(h^(h>>13u))*(1./4294967296.);
  fleck+=(lerp(lerp(H.x,H.y,f.x),lerp(H.z,H.w,f.x),f.y)-.5)*exp2(-.53*float(j));
  gp=gp*float2(2.24,2.75)+4.9;
 }
 float streaks=sin(p.y*4.38+fleck*8.+3.*tint)*(1.-smoothstep(.14,.51,fwidth(p.y)));
 float split=smoothstep(.53,.77,.57*traffic+.13*worn+.04*streaks+.83*fleck+.12*chips);
 float wear=feather*saturate(.13*worn+.82*split+.27*traffic*worn);
 float3 raw=float3(.33,.252,.18)*(.84+.11*tint+.065*streaks+.30*fleck+.23*chips);
 c=lerp(c*float3(.85,.82,.78),raw,wear);
 c*=1.+.34*fleck-.54*(1.-smoothstep(.09,1.57,margin))*(.68+.62*stain);
 // Isolated heel pivots and sparse dragged mineral scratches. Each terminates at the plank edge.
 float2 cell=floor(p/float2(24.,14.));
 float2 local=p-(cell+.5)*float2(24.,14.);
 float seed=frac(dot(cell,float2(.7187,.34291))+cell.x*cell.y*.091);
 float tilt=.82*seed-.43;
 local.y+=local.x*tilt+3.*sin(77.*seed);
 float arc=abs(length(local-float2(0.,8.))-8.);
 float aa=max(.045,.57*fwidth(p.y));
 float heel=(1.-smoothstep(.01,.29+aa,arc))*(1.-smoothstep(1.,5.,abs(local.x)));
 float score=(1.-smoothstep(.012,.083+aa,abs(local.y)))*(1.-smoothstep(2.,9.,abs(local.x)));
 float contact=traffic*feather;
 c*=1.-.69*heel*step(.78,seed)*contact;
 c+=float3(.157,.117,.073)*score*step(seed,.28)*contact;
 r=lerp(r,.69+.14*chips,wear);
 r+=.14*(1.-feather);
}
"""
prelude="""// Bay wear v1
float3 c=C; float r=R;
float stain=saturate(.16+.59*A+.51*B+.068*sin(U.x*15.6+sin(U.y*12.9))+.073*cos(U.y*19.7));
float chips=saturate(.13+.77*B+.94*A+.19*sin(U.x*76.+2.4*sin(U.y*51.))+.17*cos(U.y*89.+sin(U.x*182.)));
"""
def age(k):
 code=prelude+patches[k]+'\nreturn float4(max(c,0.),clamp(r,.08,.99));'
 prior=previous('BASE_COLOR','// Bay wear v1')
 if prior:write(prior,code);return
 uv=node('TextureCoordinate',-1260,1210)
 masks=[]
 for i,asset in enumerate(['Crevice_Breakup','Drip_MediumBreakup']):
  tex=u.load_asset('/Game/Undercroft/Textures/T_OxideField')
  assert tex
  a=node('TextureSample',-511,1110+i*290,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
  scale=1.26 if i==0 else .72
  if k in ['Linen','Rug']:scale*=.43
  if k=='Guard':scale*=2.
  offset=(sum(map(ord,k))%37)*.017
  q=custom(f'return U*float2({scale},{-scale})+float2({offset},.327);',{'U':uv},2,-881,1144+i*290)
  assert M.connect_material_expressions(q,'',a,'Coordinates')
  masks.append(custom('return T.'+('r' if i==0 else 'g')+';',{'T':a},1,-211,1110+i*290))
 a=custom(code,dict(C=input_for('BASE_COLOR'),R=input_for('ROUGHNESS'),P=node('WorldPosition',-773,933),U=uv,A=masks[0],B=masks[1]),4)
 for rgb,port in [(True,'BASE_COLOR'),(False,'ROUGHNESS')]:
  c=node('ComponentMask',459,695 if rgb else 898,r=rgb,g=rgb,b=rgb,a=not rgb)
  assert M.connect_material_expressions(a,'',c,'')
  bind(c,port)
def commit():
 M.recompile_material(m)
 assert u.EditorAssetLibrary.save_loaded_asset(m,False)
def sky():
 import runpy
 tag='// Bay clouds v1'
 wind=runpy.run_path(str(p/'Tools/driving_rain.py'))['wind']
 code=tag+'\n'+wind('T')+"""
float3 ray=-normalize(V);
float2 p=ray.xy/max(.22,ray.z);
// Two wind shear layers. Advect the field continuously, never multiply elapsed time by instantaneous gust.
float2 base=p*3.65+float2(.014*ts+.024*sin(frontAngle*3.),-.033*ts+.084*cos(frontAngle*2.));
float2 veil=p*2.15+float2(.005,-.011)*ts+float2(28.,17.);
float2 sum=0.;
[unroll] for(int n=0;n<7;n++){
 float2 pt=n<4?base:veil;
 float2 i=floor(pt),f=frac(pt);f=f*f*(3.-2.*f);
 // Hash integer coordinates so adjacent cells share bit-identical samples after shader optimization.
 uint2 j=asuint(int2(i));
 uint4 bits=(j.x+uint4(0u,1u,0u,1u))*1597334677u+(j.y+uint4(0u,0u,1u,1u))*3812015801u;
 bits=(bits^(bits>>16u))*2246822519u;
 float4 h=float4(bits^(bits>>13u))*(1./4294967296.);
 float val=lerp(lerp(h.x,h.y,f.x),lerp(h.z,h.w,f.x),f.y);
 float2 nextPt=float2(1.68*pt.x-1.23*pt.y,1.23*pt.x+1.68*pt.y)+3.6;
 if(n<4){sum.x+=val*(.534*exp2(-float(n)));base=nextPt;}
 else{sum.y+=val*(.572*exp2(4.-float(n)));veil=nextPt;}
}
float low=smoothstep(.32,.72,sum.x+.087*(cover-.5)+.08*(sum.y-.5));
float high=smoothstep(.16,.84,sum.y);
float3 blue=float3(.055,.111,.173);
float3 bank=lerp(float3(.027,.059,.102),float3(.093,.166,.24),.28*high+.72*low);
return lerp(blue,bank,.90*smoothstep(.19,.92,ray.z));
"""
 m.set_editor_property('is_sky',True)
 prior=previous('EMISSIVE_COLOR',tag)
 if prior:write(prior,code)
 else:bind(custom(code,dict(V=node('CameraVectorWS',-1200,0),T=node('Time',-1200,180)),3),'EMISSIVE_COLOR')
def tea():
 a=input_for('EMISSIVE_COLOR')
 code=a.get_editor_property('code')
 assert 'float3 tea=' in code
 write(a,code.split('float3 tea=')[0]+"""
float3 tea=lerp(float3(.032,.045,.006),float3(.112,.166,.029),(.45*depth*depth+.55*sunward)*sunward);
float grazing=pow(1.-saturate(V.z),3.);
return min(.46,Env)*(.073+.21*grazing)+tea*(1.-.63*lip)+float3(.029,.055,.076)*smoothstep(.18,.26,ray.y)*smoothstep(.1,.8,ray.x)+float3(.53,.8,1.)*(band*.065+.19*glint)+.09*sheen+edge*float3(.41,.26,.079)*(.5+.49*cos(atan2(q.y,q.x)*3.));
""")
def rain(k):
 tag='// Bay near eye'
 prior=previous('OPACITY',tag)
 # Retain rainfall density, wind and the existing delayed drainage controls.
 code=tag+'\nreturn A*'+('smoothstep(47.,208.,Z);' if k=='Rain' else '(.56*smoothstep(65.,265.,Z)+.44*smoothstep(175.,405.,Z));')
 if prior:write(prior,code)
 else:bind(custom(code,dict(A=input_for('OPACITY'),Z=node('PixelDepth',-850,1020)),1),'OPACITY')
def apron():
 a=input_for('EMISSIVE_COLOR')
 tag='// Bay supper'
 code=a.get_editor_property('code').split(tag)[0]
 assert 'float3 steel=' in code
 write(a,code.split('return lerp(steel,shadow')[0]+tag+"""
if(abs(P.z+1042.3)<.16 && P.x<1813. && P.x>1688. && abs(P.y-147.)<290.){
 float2 hit=P.xy+R.xy*(155./max(.25,R.z));
 float d=hit.y-147.;
 float pool=1.-smoothstep(61.,232.,abs(d));
 float falloff=smoothstep(1688.,1714.,P.x)*(1.-smoothstep(1776.,1813.,P.x));
 float grain=.5+.13*sin(.43*P.x+1.6*sin(P.y*.173)+.71*sin(.33*P.x+.14*P.y))+.14*cos(P.x*.17+1.84*sin(P.y*.073));
 float glint=exp(-.03*abs(abs(d)-166.));
 steel+=float3(.152,.051,.015)*falloff*(pool*.75+glint*1.4)*(.26+.86*grain);
}
return lerp(steel,shadow*(.018+.073*abs(R.z)+.075*C+.27*neon),tray);
""")
done=[]
for k in list(patches)+['Sky','Tea','Rain','Gutter','Steel']:
 if 'targets' in globals() and k not in targets:continue
 m=u.load_asset('/Game/Undercroft/Materials/M_'+('ValleyRain' if k=='Rain' else k))
 assert m
 m.modify()
 if k in ('Rain','Gutter'):rain(k)
 elif k=='Steel':apron()
 elif k=='Sky':sky()
 elif k=='Tea':tea()
 else:age(k)
 commit()
 done.append(k)
