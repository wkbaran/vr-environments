"""Local garden lighting for Verdant's mixed unlit and forward-shaded exterior."""
from pathlib import Path
from math import floor
from itertools import product
import struct,json,runpy

root=Path(__file__).resolve().parents[1]
keys=('Crown','FernWild','ShrubWild','Slab','Rib','Shade','Banyan')
asset='/Game/Verdant/Textures/T_GardenGrid'
tag='Verdant garden spill'
# 4 m cells. One 2x2 block holds a signed cell address, count and four
# relative RGB positions. The last position uses the three spare alphas.
def bake(records,target):
 cells={}
 for kind,x,y,z,h,r,base,mat in records:
  pos=x,y,z+h
  for cell in product(*(range(floor((v-3.65)/4),floor((v+3.65)/4)+1) for v in pos)):
   delta=[v-4*i-2 for i,v in zip(cell,pos)]
   if sum(max(0,abs(d)-2)**2 for d in delta)>=3.65**2:continue
   # The quantization lattice continues across cell boundaries (5 cm).
   cells.setdefault(cell,[]).append([round(d*20)+128 for d in delta])
 pixels=bytearray(512*512*4)
 seen=set()
 def write(index,rgb,a):
  r,g,b=rgb
  pixels[index:index+4]=bytes([b,g,r,a])
 for (x,y,z),lamps in cells.items():
  address=8*(((x+12*z)&255)+512*((y+84*z)&255))
  assert address not in seen,('Choose a new grid projection',x,y,z)
  seen.add(address)
  assert len(lamps)<=4,(x,y,z,len(lamps))
  write(address,(x+32,y+64,z+64),len(lamps))
  entries=lamps+[[0]*3]*(4-len(lamps))
  for j,offset in enumerate((4,2048,2052)):
   write(address+offset,entries[j],entries[3][j])
 target.write_bytes(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,512,512,32,40)+pixels)
 return len(cells)

def shader(k):
 foliage=k in ('Crown','FernWild','ShrubWild')
 # The scanned shrubs are lit by UE, so their prior emissive may be black.
 tint={'Crown':'float3(.11,.13,.045)+min(Base.rgb*10.,float3(.84,1.02,.39))',
       'FernWild':'float3(.83,.84,.32)','ShrubWild':'float3(.77,.81,.29)',
       'Shade':'float3(.61,.65,.28)','Banyan':'float3(.72,.51,.26)'}.get(k,'float3(.94,.86,.73)')
 normal='(.21+.79*abs(ndl))' if foliage else '(.045+.955*saturate(ndl))'
 gloss='(.22+.78*abs(ndl))' if foliage else 'saturate(ndl*3.)'
 # Rain spreads the reflection along the sightline on the paving.
 streak="""
   float side=R.x*L.y-R.y*L.x;
   float ridge=exp2(-68.*side*side-6.5*rough);
   reflection+=ridge*saturate(2.5*N.z-1.5)*(.32+.86*Wet);
 """ if k in ('Rib','Shade','Slab') else ''
 return """// Garden grid. World coordinates include wind displacement, in metres.
 float3 p=Loc*.01;
 int3 cell=(int3)floor(p*.25);
 int2 at=((cell.xy+cell.z*int2(12,84))&255)*2;
 float4 meta=round(Bank.Load(int3(at,0))*255.);
 [branch] if(meta.w<.5 || any(meta.xyz!=float3(cell+int3(32,64,64)))) return Base.rgb;
 float3 localPos=p-(float3(cell)*4.+2.);
 float3 R=reflect(-V,N);
 float3 albedo="""+tint+""";
 float3 sumLight=0.;
 float3 tail=0.;
 [loop] for(int i=0;i<(int)meta.w;++i){
   float3 packedPos=tail;
   if(i<3){
     int j=i+1;
     float4 record=Bank.Load(int3(at+int2(j&1,j>>1),0));
     packedPos=record.rgb;
     tail[i]=record.a;
   }
   float3 D=(packedPos*255.-128.)*.05-localPos;
   float d2=dot(D,D);
   if(d2>=12.96) continue;
   float3 L=D*rsqrt(max(.001,d2));
   float ndl=dot(N,L);
   float falloff=(1.-smoothstep(4.2,12.96,d2))/(1.25+d2);
   // Suppress light through the deck below the fixture.
   falloff*=1.-smoothstep(1.68,2.48,D.z);
   float diffuse="""+normal+""";
   float facing="""+gloss+""";
   float align=saturate(dot(R,L));
   float rough=1.-align;
   float reflection=exp2(-rough*(19.+34.*Wet))+.19*exp2(-rough*5.);
   """+streak+"""
   float3 pool=float3(.44,.222,.067)*diffuse*albedo;
   float3 glint=float3(2.53,1.48,.57)*reflection*Wet*facing;
   sumLight+=falloff*(pool+glint);
 }
 return Base.rgb+sumLight;"""

def import_grid():
 import unreal as u
 assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
 out=root/'Saved/Exchange'
 file=out/'T_GardenGrid.tga'
 count=bake(json.loads((out/'garden_lamps.json').read_text()),file)
 import_data(file,asset)
 return count

def import_data(file,asset):
 import unreal as u
 assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
 assert file.is_file(),file
 task=u.AssetImportTask()
 for k,v in dict(filename=str(file),destination_path='/Game/Verdant/Textures',automated=True,replace_existing=True,save=False).items():
  task.set_editor_property(k,v)
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
 assert any(p.split('.')[0]==asset for p in task.get_editor_property('imported_object_paths'))
 t=u.load_asset(asset)
 for name,v in dict(srgb=False,compression_settings=u.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,
        mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,never_stream=True,filter=u.TextureFilter.TF_NEAREST).items():
  t.set_editor_property(name,v)
 assert u.EditorAssetLibrary.save_loaded_asset(t,False)

def install(selection=keys):
 return attach(selection,asset,tag,shader)

def attach(selection,asset,tag,shader,window=False):
 import unreal as u
 api=runpy.run_path(str(root/'Tools/rain_film.py'))
 M,E,expr,custom,setp=[api[k] for k in ('M','E','expr','custom','setp')]
 tex=u.load_asset(asset)
 assert tex and not tex.get_editor_property('srgb')
 def pins(m,node):
  inputs=node.get_editor_property('inputs')
  linked=M.get_inputs_for_material_expression(m,node)
  assert len(inputs)==len(linked)
  return {str(p.get_editor_property('input_name')):v for p,v in zip(inputs,linked)}
 for k in selection:
  assert k in keys or (window and k=='Loggia')
  m=u.load_asset('/Game/Verdant/Materials/M_'+k)
  original=next(n for n in (u.find_object(m,'MaterialExpressionCustom_'+str(i)) for i in range(64))
                if n and str(n.get_editor_property('desc'))=='Monsoon sheen')
  prior=pins(m,original)
  # Keep the exterior lighting inputs ahead of the rain film and surface wear.
  host,port=original,'Dry'
  if window and k in keys:
   host,port=prior['Dry'],'Base'
   assert str(host.get_editor_property('desc'))=='Verdant garden spill'
  dry=pins(m,host)[port]
  m.modify()
  if str(dry.get_editor_property('desc'))==tag:
   dry.modify()
   setp(dry,code=shader(k))
  else:
   bank=expr(m,'TextureObject',-1870,1140,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
   loc=expr(m,'WorldPosition',-1870,980)
   args=dict(Bank=bank,Loc=loc,N=prior['N'],V=prior['V'],Wet=prior['Wet'],Base=dry)
   if window:args['T']=prior['T']
   node=custom(m,shader(k),args)
   setp(node,desc=tag)
   host.modify()
   assert M.connect_material_expressions(node,'',host,port)
  assert str(pins(m,host)[port].get_editor_property('desc'))==tag
  M.recompile_material(m)
  assert E.save_loaded_asset(m,False)
 return selection

if __name__=='__main__':
 import_grid()
 install()
