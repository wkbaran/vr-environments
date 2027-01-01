"""Exterior-only weathering on the saved Bay 17 geometry. Units in cm.
Build the packed mask once with node Tools/oxide.cjs before first import.
Only structural slots on the surrounding architecture are eligible.
"""
from pathlib import Path
import runpy
import unreal as u
from collections import Counter
p=Path(__file__).resolve().parents[1]
assert p.name=='Undercroft' and p==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
F=u.EditorLoadingAndSavingUtils
assert not lv.is_in_play_in_editor()
if not globals().get('generated'):
 assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name()=='/Game/Undercroft/Maps/L_Undercroft.L_Undercroft'
 assert not F.get_dirty_content_packages()
 dirty=[o.get_path_name() for o in F.get_dirty_map_packages()]
 assert not dirty or (globals().get('review_edits') and dirty==['/Game/Undercroft/Maps/L_Undercroft'])
base='/Game/Undercroft/'
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
fac=u.AssetToolsHelpers.get_asset_tools()
def prop(a,**kw):
 for k,v in kw.items():a.set_editor_property(k,v)
 return a
path=base+'Textures/T_OxideField'
if not E.does_asset_exist(path):
 task=prop(u.AssetImportTask(),filename=str(p/'Art/Letterpress/T_OxideField.tga'),automated=True,destination_path=base+'Textures',replace_existing=False,save=True)
 fac.import_asset_tasks([task])
 tex=u.load_asset(path)
 assert tex
 prop(tex,srgb=False,compression_settings=u.TextureCompressionSettings.TC_MASKS)
 assert E.save_loaded_asset(tex,False)
tex=u.load_asset(path)
assert tex and not tex.get_editor_property('srgb')
def node(t,x,y,**kw):
 return prop(M.create_material_expression(m,getattr(u,'MaterialExpression'+t),x,y),**kw)
def mp(port):return getattr(u.MaterialProperty,'MP_'+port)
def source(port):return M.get_material_property_input_node(m,mp(port))
def bind(a,port):assert M.connect_material_property(a,'',mp(port))
def link(a,b,pin):assert M.connect_material_expressions(a,'',b,pin),pin
def tagged():
 seen=set();todo=[source(port) for port in ports]
 result={}
 while todo:
  a=todo.pop()
  if not a or a in seen:continue
  seen.add(a)
  if isinstance(a,u.MaterialExpressionCustom):
   t=a.get_editor_property('code').splitlines()[0]
   if t.startswith('// Quay oxide '):result[t]=a
  todo.extend(M.get_inputs_for_material_expression(m,a))
 return result
def custom(label,n,x,y,code,**pins):
 tag='// Quay oxide '+label
 s=tag+'\n'+code
 if tag in existing:
  a=existing[tag]
  if label=='bounce' and len(a.get_editor_property('inputs'))==4:
   a.modify()
   prop(a,inputs=list(a.get_editor_property('inputs'))+[prop(u.CustomInput(),input_name='P')])
   link(pins['P'],a,'P')
  if a.get_editor_property('code')!=s:
   a.modify();a.set_editor_property('code',s)
  return a
 a=node('Custom',x,y,code=s,inputs=[prop(u.CustomInput(),input_name=k) for k in pins],output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)))
 for k,v in pins.items():link(v,a,k)
 return a
# Mip-friendly fields in centimetres. Sample at architectural scale, not at the
# resolution of a watch or handrail. All surfaces are stationary.
coords=[
 'return float2(P.x+.86*P.y,-P.z+P.x*.04)/float2(521.,743.)+float2(.352,.714);',
 'return float2(P.x*.77+P.y,-P.z+P.y*.03)/float2(1852.,2230.)+float2(.19,.116);',
 'return float2(P.x-.67*P.y+.33*P.z,P.z+.72*P.y+.18*P.x)/156.+float2(.412,.257);']
exposure="""
// W.x isolated darkening around fasteners. W.y seam shoulder / reflected sky.
// W.z shade, joint recess and runoff. W.w coating fade and aggregate variation.
float x=P.x,y=P.y,z=P.z;
float up=abs(N.z);
float vertical=1.-smoothstep(.12,.78,up);
float tower=smoothstep(3400.,4800.,length(P.xy));
float a=abs(N.y)>.707?x:y;
float pier=step(953.,x)*step(x,1430.)*step(z,-45.);
float rail=pier*step(z,-47.)*step(-146.,z);
float nearRow=step(x,950.);
float2 h=lerp(float2(201.,184.),float2(330.,394.),tower);
if(pier>.5)h=float2(154.,167.5);
float2 q=float2(a,z)/h;
float2 id=floor(q);
float2 fracQ=frac(q);
float2 d=min(fracQ,1.-fracQ)*h;
float2 aa=clamp(float2(fwidth(a),fwidth(z)),.45,36.);
float2 recess=(1.-smoothstep(.0,aa+1.45,d))*min(1.,2.2/aa);
float2 edge=(1.-smoothstep(.0,aa+2.8,abs(fracQ*h-3.4)))*min(1.,3.4/aa);
float cover=vertical*(1.-rail);
float shading=cover*max(recess.x,recess.y);
float catchLight=cover*max(edge.x,edge.y);
float2 bolt=abs(d-float2(10.,9.));
float fix=cover*(1.-smoothstep(1.,3.+aa.x,length(bolt)))*min(1.,3./aa.x);
float panel=frac(sin(dot(id,float2(17.819,83.389)))*494.863);
float wash=smoothstep(.34,.79,A.g*.52+.48*B.g+.15*(A.r-.5));
float track=exp(-.052*abs(d.x-10.+4.*(A.r-.5)))*exp(-.013*(1.-fracQ.y)*h.y);
float seam=exp(-.046*d.y)*cover;
float shelter=0.;
if(x<3400. && abs(y)>815.){
 // Repeated drip edges at the actual 4 m gallery pitch.
 float drop=frac((-z-(nearRow>.5?107.:91.))/400.)*400.;
 shelter=exp(-.022*drop)+.37*exp(-.067*abs(drop-368.));
}
if(pier>.5){
 float belt=abs(frac((z+212.6)/335.+.5)-.5)*335.;
 shelter=max(shelter,.73*exp(-.026*belt));
}
if(rail>.5){
 float mid=abs(frac(y/300.)-.5)*300.;
 float v=min(mid,abs(mid-141.1));
 float below=step(z,-72.)*exp(-abs(z+72.)*.036);
 track=exp(-.13*v)*below;
 fix=max(fix,(1.-smoothstep(2.,7.,v))*below);
 shelter=exp(-abs(z+65.)*.058)+.66*exp(-abs(z+127.)*.17);
 shading=.44*exp(-.165*v);
 catchLight=.28*exp(-abs(z+64.)*.61);
}
float bloom=vertical*wash*(.38+.58*shelter+.61*seam+.39*track);
float deposits=saturate(.09+.21*shelter+.19*seam+.2*track*vertical+.41*bloom+.75*shading+.22*fix+.19*(B.r-.5)+.18*(A.r-.5));
float fade=saturate(.43+.22*(panel-.5)*cover+.49*(B.r-.5)+.46*(A.r-.5)+.25*(D.r-.5)+.12*(D.b-.5));
float stain=.27*fix*smoothstep(.44,.72,D.r*.61+.39*A.r);
// Mixed batches of replacement cladding, raised seam lips and rebate shadows.
float varied=frac(sin(dot(id,float2(13.37,25.9)))*298.512);
float weather=saturate(.33+.48*(B.r-.5)+.39*(A.r-.5)+.17*(D.r-.5)+.57*(panel-.34)*cover);
float shadows=cover*max(exp(-.123*d.x),exp(-.16*d.y));
float lip=cover*(1.-smoothstep(0.,aa.x+4.4,abs(fracQ.x*h.x-6.)))*min(1.,5./aa.x);
float rim=cover*(1.-smoothstep(0.,aa.y+5.5,abs(fracQ.y*h.y-6.)))*min(1.,6./aa.y);
// The broad return walls near the market have quieter joints than the apartments.
float isLower=1.-smoothstep(-440.,-118.,z);
float returnWall=isLower*(1.-rail);
float metalEdge=max(lip,rim)*(.61+.24*varied+.19*A.r)+.5*fix;
metalEdge=lerp(metalEdge,catchLight*.30,returnWall*.86);
weather=lerp(weather,fade,returnWall*.76);
shadows*=1.-.78*returnWall;
// Only the exposed rail fascia gets stronger vertical runoff, beneath its lip.
float dripMask=rail*vertical*exp(-.034*abs(z+72.));
deposits+=dripMask*.32*smoothstep(.26,.8,.54*B.g+.46*A.g);

return float4(stain*.36,saturate(metalEdge),saturate(.72*deposits+.44*shadows+.12*track),weather);
"""
ports=['BASE_COLOR','METALLIC','NORMAL','ROUGHNESS','EMISSIVE_COLOR']
graphite=runpy.run_path(str(p/'Tools/driving_rain.py'))['graphite']
def apply(k):
 global m,existing
 original=base+'Materials/M_'+k
 dst=base+'Materials/M_Outside'+k
 m=u.load_asset(dst) if E.does_asset_exist(dst) else E.duplicate_asset(original,dst)
 assert m,dst
 if not globals().get('refresh') and source('BASE_COLOR') and source('BASE_COLOR').get_editor_property('desc')=='Exterior wear':return m
 existing=tagged()
 if existing:
  assert len(existing)==(9 if k=='Concrete' else 10), (k,list(existing))
 m.modify()
 old={port:source(port) for port in ports}
 if existing:
  for i,uv in enumerate(coords):custom('project%d'%i,2,0,0,uv)
 if not existing:
  pos=node('WorldPosition',-1920,2270)
  normal=node('VertexNormalWS',-1920,2590)
  samples=[]
  for i,uv in enumerate(coords):
   q=custom('project%d'%i,2,-1570,2050+i*283,uv,P=pos,N=normal)
   a=node('TextureSample',-1180,2050+i*290,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
   link(q,a,'Coordinates')
   samples.append(a)
  broad,macro,fine=samples
 else:
  normal=broad=macro=fine=None
  pos=next(n for n in M.get_inputs_for_material_expression(m,existing['// Quay oxide wear']) if isinstance(n,u.MaterialExpressionWorldPosition))
 w=custom('wear',4,-694,2150,exposure,P=pos,N=normal,A=broad,B=macro,D=fine)
 rock=k=='Concrete'
 color="""
float3 c=C*( .74+.72*W.w-.65*W.z)+float3(.016,.017,.018)*W.w;
float grain=saturate(.29+.52*D.r+.4*(A.b-.5)+.21*(D.b-.5));
float3 scale=lerp(float3(.031,.011,.005),float3(.224,.074,.023),grain)*(1.-.58*W.w);
c=lerp(c,scale,W.x);
c=lerp(c,float3(.21,.22,.219)*(.42+.63*grain),W.y);
return max(0.,c);
""" if not rock else """
float3 c=C*(1.+.31*W.w-.56*W.z);
c=lerp(c,float3(.117,.055,.022)*(.47+D.r),W.x*.78);
return lerp(c,float3(.267,.235,.181),saturate(.34*W.y+.17*W.w*A.r+.05*W.z*D.r));
"""
 if k in ('Steel','Skin','Concrete','Dark'):
  # Preserve the existing grain, rust, wear and panel seams.
  body,expr=color.rsplit('return ',1)
  color=body+graphite(expr.strip().rstrip(';'))
 a=custom('rgb',3,37,2050,color,C=old['BASE_COLOR'],W=w,D=fine,A=broad)
 prop(a,desc='Exterior wear')
 bind(a,'BASE_COLOR')
 bind(custom('rough',1,37,2320,'return clamp(lerp(R+.22*(W.w-.32)-.11*W.z,.64+.12*W.w,W.x)-.28*W.y,.11,.96);',R=old['ROUGHNESS'],W=w),'ROUGHNESS')
 if not rock:
  value=old['METALLIC']
  if not value and not existing:value=node('Constant',-464,2532,r=.12)
  bind(custom('metal',1,37,2580,'return lerp(M*(1.-.97*W.x),.85,W.y);',M=value,W=w),'METALLIC')
 # Modulate the existing environment response, keeping wet highlights on exposed ridges.
 response="""
float3 local=lerp(E,dot(E,float3(.213,.715,.072)).xxx,.5*smoothstep(.01,.075,E.r-E.g));
float3 c=local*(1.-.42*W.x)*( .74+.79*W.w-.64*W.z)+float3(.011,.015,.019)*W.w*(1.-W.z);
float3 oxide=float3(.029,.0095,.0035)*(.23+.73*A.r+.48*D.b)*(1.-.64*W.w);
return c+oxide*W.x+W.y*float3(.063,.074,.085)*(.48+.74*D.r);
""" if not rock else """return E*(1.-.59*W.z)+float3(.017,.009,.005)*W.x+.029*W.w*A.r+W.y*.055;"""
 body,expr=response.rsplit('return ',1)
 bind(custom('bounce',3,37,2870,body+graphite(expr.strip().rstrip(';'),True),E=old['EMISSIVE_COLOR'],W=w,A=broad,D=fine,P=pos),'EMISSIVE_COLOR')
 # Tangent-space normal from the physical height gradient (centimetres).
 grad=custom('relief',3,-421,3220,"""
float h=(.018*W.x+.066*W.w+.39*W.y-.24*W.z)+(.017*W.x+.016*W.z)*(D.b-.5);
float3 tx=ddx(P),ty=ddy(P),u=cross(ty,N),v=cross(N,tx);
float det=dot(tx,u);
float3 g=(ddx(h)*u+ddy(h)*v)*sign(det)/max(.00032,abs(det));
return -g*rsqrt(1.+dot(g,g)*3.6);
""",W=w,D=fine,N=normal,P=pos)
 if not existing:
  bump=node('Transform',-41,3210,transform_source_type=u.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,transform_type=u.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
  link(grad,bump,'')
 else:bump=None
 bind(custom('norm',3,249,3190,'return normalize(float3(OldN.xy+Bump.xy,max(.32,OldN.z)));',OldN=old['NORMAL'],Bump=bump),'NORMAL')
 errors=M.recompile_material(m)
 assert not errors,(k,list(errors))
 assert E.save_loaded_asset(m,False)
 return m
kinds=['Steel','Skin','Rust','Dark','Concrete','Metal']
mats={k:apply(k) for k in kinds}
# Restrict overrides to structural parts. No interiors, moving meshes, signage or lights.
targets={'QuayReturns','Corbel','LineFascia','SignalPier','LocalWay','ThroughWay','Crossing','WardServices','CanalDetails','MarketDeck','Gallery0','Gallery1','Gallery2','Walkup0','Walkup1','Walkup2','Canal','PlantRoom','Exchange','Oriel','OrielPlinth','TerraceTower','Crown0','Crown1','Crown2',*('Spire'+str(i) for i in range(6))}
hits=Counter()
if not globals().get('materials_only'):
 with u.ScopedEditorTransaction('Bay 17 / exposed steel and concrete'):
  for a in A.get_all_level_actors():
   if not isinstance(a,u.StaticMeshActor):continue
   c=a.get_component_by_class(u.StaticMeshComponent)
   if not c or not c.static_mesh:continue
   name=c.static_mesh.get_name()[3:]
   if name not in targets:continue
   for j in range(c.get_num_materials()):
    mat=c.get_material(j)
    if not mat:continue
    key=mat.get_name().removeprefix('M_').removeprefix('Outside')
    if key not in mats:continue
    if name=='QuayReturns' and key not in ('Concrete','Steel','Skin'):continue
    if name=='MarketDeck' and key not in ('Steel','Concrete','Skin'):continue
    if name.startswith('Gallery') and key=='Dark':continue
    if mat!=mats[key]:
     a.modify();c.modify();c.set_material(j,mats[key])
    hits[name]+=1
 assert targets.issubset(hits),targets-set(hits)
 if globals().get('save_level'):assert lv.save_current_level()
result=(list(mats),dict(hits))
