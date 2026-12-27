"""Small differences in albedo and gloss from use, damp air and salt exposure."""
import runpy
from pathlib import Path
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('coast_import.py'))).items() if not k.startswith('__')})

# RGB = reflectance multiplier, roughness offset, warm surface residue.
noise="""
struct Grain {
 float hash(float2 a){
  float3 p=frac(a.xyx*float3(.1031,.103,.0973));
  p+=dot(p,p.yzx+33.33);
  return frac((p.x+p.y)*p.z);
 }
 float n(float2 a){
  float2 i=floor(a),t=frac(a); t=t*t*(3.-2.*t);
  return lerp(lerp(hash(i),hash(i+float2(1,0)),t.x),
              lerp(hash(i+float2(0,1)),hash(i+1.),t.x),t.y);
 }
};
Grain g;
float3 p=(Site-float3(20000,0,-15000))*.01;
float2 s=p.xy+p.z*float2(.57,.93);
"""
grain="""
float resolve=1.-smoothstep(.0015,.006,length(fwidth(s)));
float cloud=.64*g.n(s*4.7)+.36*g.n(s*17.2);
float fleck=resolve*(g.n(s*141.)-.5);
float salt=smoothstep(.56,.83,cloud+.29*fleck);
"""
fabric="""
float rub=smoothstep(.31,.79,cloud+.23*fleck);
return float3(.968+.066*rub,.044*(cloud-.55)-.029*rub,.005*salt);
"""
finish={
'Timber':"""
float floorMask=1.-smoothstep(.007,.023,abs(p.z-.04));
float joint=abs(frac((p.y+2.431)/.143+.5)-.5)*.143;
float seam=floorMask*(1.-smoothstep(.001,.008,joint))*resolve;
float path=floorMask*exp2(-1.7*(p.x-.83)*(p.x-.83));
float top=1.-smoothstep(.003,.012,abs(p.z-.44));
float ring=abs(length(p.xy-float2(.095,.078))-.033);
float mark=top*(1.-smoothstep(.0003,.0026,ring))*smoothstep(.35,.63,cloud+fleck)*resolve;
float2 grainDir=float2(s.x+.18*s.y,s.y-.18*s.x);
float drag=smoothstep(.74,.94,g.n(grainDir*float2(12.,404.)))*resolve;
float rub=path*(.38+.57*cloud)+top*.43;
float scratch=drag*(.45+rub);
float age=.69*seam+salt*(.22+.54*floorMask);
return float3(1.+.10*(cloud-.5)-.19*age-.12*mark+.15*scratch,
 .099*age-.072*rub+.12*scratch+.093*mark+.054*(cloud-.5),.005*age+.009*scratch);
""",
'Metal':"""
float palm=exp2(-208.*(p.z-1.04)*(p.z-1.04))*smoothstep(.19,.81,cloud);
float spots=salt*smoothstep(.05,.40,fleck);
float drip=smoothstep(.55,.9,g.n(float2(p.x+p.y,p.z)*float2(122.,6.)))*resolve;
return float3(1.+.12*palm-.062*salt,.095*salt+.045*drip-.067*palm,.009*spots+.002*drip);
""",
'Stone':"""
float foot=1.-smoothstep(.035,.19,p.z);
float dirt=smoothstep(.47,.8,cloud+.17*fleck)*(.43+.57*foot);
return float3(1.-.18*dirt+.068*fleck,.093*dirt+.04*fleck,.004*salt);
""",
'Ceramic':"""
float dotting=smoothstep(.29,.48,fleck)*salt;
return float3(1.-.075*dotting,.055*(cloud-.5)+.091*dotting,.0005*salt);
""",
'Rug':"""
float path=smoothstep(.36,.83,cloud+.12*fleck)*smoothstep(-.21,.6,p.x);
return float3(1.-.068*path+.045*fleck,-.066*path,.003*salt);
""",
**dict.fromkeys(('Sage','Linen','Seam','Throw'),fabric)
}
def pin(mat,node,key,kind,x,y):
 pins=list(node.get_editor_property('inputs'))
 for i,desc in enumerate(pins):
  if str(desc.get_editor_property('input_name'))==key:
   return M.get_inputs_for_material_expression(mat,node)[i]
 child=M.create_material_expression(mat,kind,x,y)
 connect(mat,node,key,child)
 return child
def connect(mat,node,key,child):
 pins=list(node.get_editor_property('inputs'))
 desc=u.CustomInput();desc.set_editor_property('input_name',key)
 node.modify();node.set_editor_property('inputs',pins+[desc])
 assert M.connect_material_expressions(child,'',node,key)
def put(node,key,value):
 if node.get_editor_property(key)!=value:
  node.modify();node.set_editor_property(key,value)
def dimmer(mat,node):
 dim=pin(mat,node,'PerchLightOffset',u.MaterialExpressionScalarParameter,-1230,910)
 put(dim,'parameter_name',u.Name('PerchLightOffset'))
 put(dim,'use_custom_primitive_data',True)
 put(dim,'primitive_data_index',12)
def patch(node,expr):
 code=node.get_editor_property('code')
 if '// Unworn: ' in code:
  head,tail=code.split('// Finish mix\n')
  code=head+tail.split('// Unworn: ')[1]
 head,value=code.rsplit('return ',1)
 value=value.strip().rstrip(';')
 put(node,'code',head+'// Finish mix\nfloat3 fresh='+value+';\nreturn '+expr+';\n// Unworn: return '+value+';')
def save(mat):
 errors=list(M.recompile_material(mat))
 assert not errors,(mat.get_name(),errors)
 assert E.save_loaded_asset(mat,False)
prop=u.MaterialProperty
for name,shader in finish.items():
 mat=actors['Perch '+name].static_mesh_component.get_material(0)
 assert mat.get_name()=='M_Perch'+name
 mat.modify()
 base=M.get_material_property_input_node(mat,prop.MP_BASE_COLOR)
 pat=pin(mat,base,'Patina',u.MaterialExpressionCustom,-1070,450)
 put(pat,'desc','Salt and handling')
 if shader==fabric:
  pin(mat,pat,'ClothUV',u.MaterialExpressionTextureCoordinate,-1400,450)
  coord=noise.split('float3 p=(Site')[0]+'float2 s=ClothUV;\n'
 else:
  pin(mat,pat,'Site',u.MaterialExpressionWorldPosition,-1400,450)
  coord=noise
 put(pat,'code',coord+grain+shader)
 if name=='Timber':
  dimmer(mat,base)
  put(base,'code',base.get_editor_property('code').replace('dye+=float3(.32','dye+=max(0.,1.+PerchLightOffset)*float3(.32'))
 patch(base,'fresh*Patina.x+float3(1.,.91,.76)*Patina.z')
 gloss=M.get_material_property_input_node(mat,prop.MP_ROUGHNESS)
 if isinstance(gloss,u.MaterialExpressionConstant):
  old=gloss
  gloss=M.create_material_expression(mat,u.MaterialExpressionCustom,-390,730)
  connect(mat,gloss,'Initial',old)
  put(gloss,'code','return float3(Initial,Initial,Initial);')
  assert M.connect_material_property(gloss,'',prop.MP_ROUGHNESS)
 if not any(str(p.get_editor_property('input_name'))=='Patina' for p in gloss.get_editor_property('inputs')):
  connect(mat,gloss,'Patina',pat)
 patch(gloss,'clamp(fresh+Patina.y,.09,.98)')
 save(mat)
glow=actors['Perch Glow'].static_mesh_component.get_material(0)
glow.modify()
bulb=M.get_material_property_input_node(glow,prop.MP_EMISSIVE_COLOR)
dimmer(glow,bulb)
code=bulb.get_editor_property('code')
for prefix in ('float3(10.2','float3(5.4'):
 code=code.replace('return '+prefix,'return max(0.,1.+PerchLightOffset)*'+prefix)
put(bulb,'code',code)
save(glow)
for label in ['Perch Glow','Perch Timber']+['Canopy | Downlight %02d'%i for i in range(1,7)]:
 a=actors[label]
 tag='PerchDimmer' if label.startswith('Perch') else 'PerchDownlight'
 if not a.actor_has_tag(tag):
  a.modify();a.set_editor_property('tags',list(a.tags)+[u.Name(tag)])
if D.get_dirty_map_packages():assert L.save_current_level()
L.editor_invalidate_viewports()
u.log('PERCH FINISH COMPLETE')
