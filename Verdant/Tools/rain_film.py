"""Rain response for the exterior. Run after storm_materials in the Verdant editor."""
import runpy, unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/storm_materials.py'))
M,E,expr,custom,storm,setp=[api[k] for k in ('M','E','expr','custom','storm','setp')]
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert not ed.get_game_world() and ed.get_editor_world().get_name()=='L_Verdant'
near=('FernWild','ShrubWild')
leaves=('Crown','Leaf','Lime','Shade')
bark=('Banyan','Trunk')
rock=('Chasm','CascadeRock')
city=('Slab','Loggia','Rib','Core')
bed=('Stone','Seal')
groups=[(('Liana',),3.,17.),(near+('TipRain',),1.85,12.),(leaves,3.,17.),(bark,13.,65.),(rock,8.,48.),(city,4.,27.),(bed,5.,34.)]
timing={k:(on,off) for group,on,off in groups for k in group}
prefix='/Game/Verdant/Materials/M_'
def prop(key):return getattr(u.MaterialProperty,'MP_'+key)
def wire(m,x,key):assert M.connect_material_property(x,'',prop(key)),key
def source(m,key):return M.get_material_property_input_node(m,prop(key))
# Shader time and pawn world time both pause in the settings overlay if gameplay pauses.
film="""float tau=Goal>Initial?Absorb:Drain;
return saturate(Goal+(Initial-Goal)*exp(-max(0.,T-Epoch)/max(.01,tau)));"""
# Use undeformed positions, including on the reverse of a frond. The same wave
# and release phase drive the leaf crest and its separate drop mesh.
motion="""
float phase=P.y*.014+P.x*.018;
float leaf=dot(P,float3(.141,.276,.113));
float cluster=.5+.5*sin(phase*6.1+P.z*.047);
float period=P.y>140.?4.97:5.83;
float tick=T/period+phase*.56+P.z*.007+.089*sin(T*.38+phase);
float cycle=frac(tick);
float since=(cycle-.78)*period;
float eventSeed=frac(sin(floor(tick)*12.19+floor(phase*2.1))*53.41);
float flowing=smoothstep(.028,.74,W)*(.47+.53*squall);
float strength=flowing*(.65+.35*cluster);
float baseZ=P.y>140.?28.4:33.5;
float petiole=saturate((P.z-baseZ)*.026);
float flex=petiole*petiole;
float wind=gust*(.38+.74*sin(3.*frontAngle-.8)+.16*cos(5.*frontAngle));
float bend=3.2*wind+(.56+2.35*gust)*sin(T*1.55+phase)+.44*sin(T*3.9+.8*phase);
float flick=sin(leaf+T*5.3)*sin(phase*5.1+T*3.7);
float hit=frac(T*1.41+phase*4.2+.21*sin(leaf)+P.z*.034);
float pulse=sin(15.*hit)*exp(-7.*hit);
float tap=Rain*squall*smoothstep(.27,.83,.5+.5*sin(leaf*.55+T*2.7))*pulse;
float mass=smoothstep(.04,.77,cycle)*(1.-smoothstep(.775,.805,cycle));
float spring=sin(22.*max(0.,since))*exp(-6.*max(0.,since));
float3 shift=float3(-.22*bend+.26*flick*gust,bend+.36*flick*gust,
 -.11*abs(bend)-W*(.41+.48*cluster)-1.02*strength*mass+.42*strength*spring-1.04*tap);
"""
def wpo(k):
 if k=='TipRain':
  return """float j=round(UV.x);
 float3 offset=float3(j==0?.215:(j==2?-.215:0.),j==1?.215:(j==3?-.215:0.),j==4?.29:(j==5?-.29:0.));
 float3 P=Loc-offset;
 """+storm('T-P.y*.00091+P.x*.00022')+motion+"""
 float enabled=smoothstep(eventSeed-.04,eventSeed+.04,flowing)*saturate(12.*flowing);
 float age=max(0.,since);
 float path=490.5*age*age;
 float travel=UV.y*64.;
 float size=enabled*smoothstep(.19,.79,cycle)*(1.-smoothstep(travel*.78,travel,path));
 size*=1.-smoothstep(360.,510.,length(Eye-P));
 float3 stretch=float3(.87,.87,1.08+.76*smoothstep(.0,.12,age));
 float3 fall=float3(0.,.16*age*wind,-min(path,travel)-.18);
 return shift*flex+fall+offset*(size*stretch-1.);"""
 if k in near:
  return """float3 P=Loc;
 float dist=length(Eye-P);
 float close=(1.-smoothstep(410.,580.,dist))*(1.-smoothstep(340.,460.,length(Base)));
 """+storm('T-P.y*.00091+P.x*.00022')+"""
 if(close<.001){
   float s=saturate((P.z-Base.z)*.013);
   float phase=P.y*.014+P.x*.018;
   float sway=gust*(1.5+3.3*sin(3.*frontAngle-.8))+(.65+2.76*gust)*sin(T*1.55+phase);
   return s*s*float3(-.22*sway,sway,-.11*abs(sway)-W*.94);
 }
 """+motion+"""
 float young="""+('1.14' if k=='FernWild' else '.74')+""";
 shift.z+=young*(.39*flick*gust-.54*tap-.26*W*mass);
 float s=saturate((P.z-Base.z)*.013);
 float sway=gust*(1.5+3.3*sin(3.*frontAngle-.8))+(.65+2.76*gust)*sin(T*1.55+phase);
 return lerp(s*s*float3(-.22*sway,sway,-.11*abs(sway)-W*.94),shift*flex,close);"""
 if k=='Crown':
  return """float tip=1.-frac(UV.y*2.);
 float a=dot(Loc,float3(.009,.011,.003));
 float detailed=1.-smoothstep(2000.,3200.,length(Loc-Eye));
 float shiver=Rain*detailed*sin(a*2.+T*5.1)*sin(a*.73-T*2.)*.63;
 return Prior+float3(.13*shiver,.42*shiver,shiver-W*(.57+.36*sin(a)))*tip*tip;"""
 return """float dist=length(Loc-Eye);
 float a=dot(Loc,float3(.0053,.0031,.0016));
 float taper=1.-smoothstep(1800.,3400.,dist);
 float flex=taper*(.34+.28*sin(a*1.4)+.16*cos(a*3.));
 float v=sin(1.44*T+a)+.32*sin(2.75*T+a*2.);
 return flex*float3(-.34*v,1.23*v,-.56*W+.21*Rain*sin(a*6.7+T*4.8));"""
# World centimetres before wind displacement lock drops to the moving surface.
# Filter the sub-centimetre population in screen space and soften the last visible lobe.
beads="""
float3 cell=P*1.36;
float footprint=length(fwidth(cell));
float fade=(1.-smoothstep(.29,1.04,footprint))*(1.-smoothstep(340.,510.,length(Eye-P)));
float3 result=0.;
if(fade>.001){
 float3 a=floor(cell);
 float3 h=frac(a*float3(.1031,.103,.0973));
 h+=dot(h,h.yzx+33.33);
 h=frac((h.xxy+h.yzz)*h.zyx);
 float3 d=frac(cell)-.5-(h-.5)*.36;
 float rr=.129+.195*h.y;
 float rad=length(d);
 float b=(1.-smoothstep(.34*rr,rr+.14*footprint,rad))*smoothstep(.1,.9,W)*fade;
 result=float3(d.xy/max(.14,rr),1.)*b;
}
return result;"""
# Cloud-bright sky gradients approximate the reflection on the unlit distant
# geometry. Keep highlights broad as the towers approach the horizon.
def wet_code(k):
 if k in bed:
  mask="""float front=step(6.5,P.x)*step(P.x,87.)*step(-281.,P.y)*step(P.y,-138.);
 float side=step(207.,P.y)*step(P.y,292.)*step(-111.,P.x)*step(P.x,-8.);
 float exposed=saturate(front+side)*step(P.z,34.)*step(-27.,P.z);"""
 elif k in near:
  mask="""float close=1.-smoothstep(420.,590.,length(P-Eye));
 float height=saturate((P.z-(P.y>140.?28.4:33.5))*.036);
 float exposed=lerp(.8,.36+.64*height,close);"""
 else:mask='float exposed=1.;'
 # First term is intercepted rain, second is gravity-fed runnels. W is a
 # continuous, retained film. Windward bark and steep wet rock retain more.
 face,top,scale=(.24,.76,.084) if k in near else (.24,.76,.007)
 if k in leaves:face,top,scale=.22,.78,.012
 if k in bark:face,top,scale=.47,.53,.055
 if k in city:face,top,scale=.055,.945,.0038
 if k in rock:face,top,scale=.36,.64,.017
 if k in bed:face,top,scale=.14,.86,.21
 up='abs(N.z)' if k in near+leaves else 'saturate(N.z)'
 return mask+f"""
 float3 q=P*{scale};
 float streak=.5+.5*sin(q.x*2.27+q.y*3.41+.28*sin(q.z*.76+q.y));
 float val=.5+.5*sin(q.z+q.x*1.3+sin(q.y*1.73));
 float shelter=.56+.30*val+.14*streak;
 float face={face}*(.42+.58*streak)*smoothstep(-.78,-.05,N.z)+{top}*{up};
 return saturate(W*exposed*shelter*(.16+face));"""
def sheen(k):
 pigment,spec=(.32,.058)
 if k in city:pigment,spec=.31,.046
 if k in bark:pigment,spec=.44,.022
 if k in rock:pigment,spec=.39,.055
 if k in bed:pigment,spec=.19,.033
 if k in leaves:pigment,spec=.24,.027
 if k in near:pigment,spec=.46,.168
 # Never add a specular contribution to the dark undersides of a balcony.
 body=storm('T-.00051*P.y+.00016*P.x')+"""
 float3 R=reflect(-V,N);
 float horizon=smoothstep(-.18,.43,R.z);
 float grazing=1.-saturate(abs(dot(N,V)));
 float glint=saturate(dot(R,normalize(float3(.39,-.32,.86))));
 float cloudy=1.28-.57*cover-.084*gust;
 float bright=.073+.54*grazing*grazing+glint*glint*glint*glint*.79;
 float3 light=float3(.57,.83,1.)*(cloudy*horizon*bright);
 """
 if k in near:
  body+="""
 // A leaf can turn several degrees without its geometric normal following
 // vertex offset. Bend the sky response with the same travelling gust.
 float phi=P.y*.014+P.x*.018;
 float roll=.14*gust*sin(T*1.55+phi)+.055*sin(T*3.7+phi*5.1);
 float3 turn=normalize(N+float3(roll*.48,roll,-.03*gust));
 float3 refl=reflect(-V,turn);
 float sky=pow(saturate(dot(refl,normalize(float3(.63,.21,.75)))),7.);
 float strip=exp2(-21.*(refl.z-.44)*(refl.z-.44));
 light+=float3(.68,.895,1.)*cloudy*(.62*sky+.26*strip)*(.33+.67*abs(N.z));
 float bead=Bead.z;
 float rim=pow(saturate(.47+.57*Bead.x-.73*Bead.y),4.);
 light+=bead*float3(.83,.92,1.)*cloudy*(.47+rim*4.9);
 """
 return body+f"""
 return Dry.rgb*(1.-{pigment}*Wet)+light*({spec}*Wet);"""
# One two-sided opaque batch. UV0 has a real area on every triangle.
# U below one identifies bark. Other islands are young through mature leaves.
vine_color="""float leaf=step(1.,UV.x);
 float shade=abs(dot(normalize(float3(-.36,-.52,.92)),N));
 float facet=.64+.53*shade;
 float3 p=P*.01;
 float pocket=.76+.17*sin(p.z*.92+.6*p.y+sin(.82*p.x))+.11*cos(p.y*.67-p.x*.97);
 float d=abs(frac(UV.x)-.5);
 float vein=1.-smoothstep(.008,.058+min(.2,fwidth(UV.x)),d);
 float fresh=saturate((floor(UV.x)-1.)*.333);
 float3 green=lerp(float3(.032,.097,.039),float3(.153,.218,.061),fresh);
 float folds=.75+.32*smoothstep(.0,.59,UV.y)+.16*vein-.22*d;
 float3 twig=lerp(float3(.066,.071,.039),float3(.124,.167,.067),.5+.5*sin(.95*UV.y+p.y));
 float3 pigment=lerp(twig,green*folds,leaf);
 float wet=Water*(.47+.51*abs(N.z));
 float sky=saturate(reflect(-V,N).z);
 float gloss=.022*wet*sky*sky*(.33+.67*leaf);
 return (pigment*pocket*facet*(1.-.25*wet)+float3(.61,.83,.98)*gloss)*Day;"""
vine_sway=storm("T-.00091*P.y+.00022*P.x")+"""
 float tip=step(1.,UV.x)*saturate(UV.y);
 float ripple=sin(3.2*T+dot(P,float3(.012,.021,.011)));
 float sway=tip*tip*(.36+1.95*gust)*ripple*(1.-smoothstep(7400.,18400.,length(Eye-P)));
 return float3(-.21*sway,sway,.54*sway-.48*Water*tip);"""
def climber(m,T,P,N,V,Eye,W,add):
 uv=add('TextureCoordinate')
 day=custom(m,storm("T-.00051*P.y+.00016*P.x")+'return 1.28-.57*cover-.084*gust;',dict(T=T,P=P),1)
 wire(m,custom(m,vine_color,dict(P=P,UV=uv,N=N,V=V,Water=W,Day=day)),'EMISSIVE_COLOR')
 wire(m,custom(m,vine_sway,dict(T=T,UV=uv,P=P,Eye=Eye,Water=W)),'WORLD_POSITION_OFFSET')
def edit(k):
 path=prefix+k
 m=u.load_asset(path) if E.does_asset_exist(path) else None
 if not m:
  assert k in ('TipRain','Liana')
  m=u.AssetToolsHelpers.get_asset_tools().create_asset('M_'+k,'/Game/Verdant/Materials',u.Material,u.MaterialFactoryNew())
 assert m,k
 m.modify()
 def add(name,**kw):return expr(m,name,-1530,510,**kw)
 def scalar(n,v):return add('ScalarParameter',parameter_name=n,default_value=v)
 def tag(c,n):return setp(c,desc='Monsoon '+n)
 # Retuning a generated pass updates source in place. Retain original
 # material connections, including the masked alpha and normal samples.
 if k in ('TipRain','Liana'):
  M.delete_all_material_expressions(m)
  setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True)
 else:
  existing={str(c.get_editor_property('desc')):c for c in (u.find_object(m,'MaterialExpressionCustom_'+str(i)) for i in range(64)) if c}
  if 'Monsoon film' in existing:
   for label,fn in [('film',lambda:film),('motion',lambda:wpo(k)),('exposure',lambda:wet_code(k)),('sheen',lambda:sheen(k)),('beads',lambda:beads)]:
    c=existing.get('Monsoon '+label)
    if c:c.modify();setp(c,code=fn())
   if k in ('Crown','Banyan'):runpy.run_path(str(root/'Tools/vine_wind.py'))['attach'](m)
   M.recompile_material(m)
   assert E.save_loaded_asset(m,False)
   return
 T=add('Time')
 P=add('WorldPosition',world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
 V=add('CameraVectorWS')
 Eye=add('CameraPositionWS')
 N=add('PixelNormalWS')
 on,off=timing[k]
 target=scalar('FilmTo',1.)
 W=tag(custom(m,film,dict(T=T,Goal=target,Initial=scalar('FilmFrom',1.),Epoch=scalar('FilmAt',0.),Absorb=scalar('SoakTime',on),Drain=scalar('DrainTime',off)),1),'film')
 if k in near+leaves+('TipRain',):
  pins=dict(T=T,Loc=P,Eye=Eye,W=W,Rain=target)
  if k in near:pins['Base']=add('ActorPositionWS')
  if k in ('Crown','TipRain'):pins['UV']=add('TextureCoordinate',coordinate_index=1 if k=='TipRain' else 0)
  if k=='Crown':pins['Prior']=source(m,'WORLD_POSITION_OFFSET')
  wire(m,tag(custom(m,wpo(k),pins),'motion'),'WORLD_POSITION_OFFSET')
 if k=='Liana':climber(m,T,P,N,V,Eye,W,add)
 elif k=='TipRain':
  color=custom(m,"""float edge=1.-abs(dot(V,N));
 float glint=pow(saturate(dot(reflect(-V,N),normalize(float3(.28,-.43,.83)))),6.);
 return float3(.58,.87,1.)*(.093+.44*edge*edge+.83*glint);""",dict(V=V,N=N))
  wire(m,color,'EMISSIVE_COLOR')
 else:
  Wet=tag(custom(m,wet_code(k),dict(P=P,N=N,Eye=Eye,W=W),1),'exposure')
  pins=dict(P=P,N=N,T=T,V=V,Wet=Wet)
  if k in near:
   bead=tag(custom(m,beads,dict(P=P,Eye=Eye,W=W)),'beads')
   normal=custom(m,'return normalize(float3(Dry.xy+.94*Bead.xy,Dry.z));',dict(Dry=source(m,'NORMAL'),Bead=bead))
   wire(m,normal,'NORMAL')
   pins['Bead']=bead
  if k in near+bed+('CascadeRock',):
   dry=source(m,'BASE_COLOR')
   wire(m,custom(m,'return Dry.rgb*lerp(float3(1.,1.,1.),float3(.63,.76,.70),Wet);',dict(Dry=dry,Wet=Wet)),'BASE_COLOR')
   r=source(m,'ROUGHNESS')
   wire(m,custom(m,'return max(.17,Dry*(1.-.67*Wet));',dict(Dry=r,Wet=Wet),1),'ROUGHNESS')
  pins['Dry']=source(m,'EMISSIVE_COLOR') or add('Constant3Vector',constant=u.LinearColor(0,0,0,1))
  wire(m,tag(custom(m,sheen(k),pins),'sheen'),'EMISSIVE_COLOR')
 if k in ('Crown','Banyan','Liana'):runpy.run_path(str(root/'Tools/vine_wind.py'))['attach'](m)
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
def install_drops():
 name='Verdant | TipRain'
 a=next((o for o in A.get_all_level_actors() if o.get_actor_label()==name),None)
 if not a:
  a=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0),u.Rotator())
  a.set_actor_label(name)
 c=a.get_component_by_class(u.StaticMeshComponent)
 mesh=u.load_asset('/Game/Verdant/Meshes/SM_TipRain')
 assert mesh and mesh.get_num_vertices(0)>0
 c.set_static_mesh(mesh)
 c.set_material(0,u.load_asset(prefix+'TipRain'))
 setp(c,cast_shadow=False,bounds_scale=3.)
 c.set_collision_profile_name('NoCollision')
 c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
 assert u.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),'/Game/Verdant/Maps/L_Verdant')
if __name__=='__main__':
 for k in timing:edit(k)
 install_drops()
