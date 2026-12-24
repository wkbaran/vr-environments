"""Final room layer. Run after the glass and wet forest passes, with Play stopped."""
import runpy, unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Tailor'
fit=runpy.run_path(str(root/'Tools/fit_room.py'),run_name='tailor')
a,get,prop,base,E=[fit[k] for k in ('a','get','prop','base','E')]
z=runpy.run_path(str(root/'Tools/wet_materials.py'),run_name='tailor')
M,node,h,plug,send,tools=[z[k] for k in ('M','node','h','plug','send','tools')]
sms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
def textures(pattern='*.png'):
 for f in sorted(out.glob(pattern)):
  t=fit['lib']['asset'](f,'Textures')
  col=f.stem.endswith('_Color')
  norm=f.stem.endswith(('_NormalDX','_N'))
  comp=u.TextureCompressionSettings
  prop(t,srgb=col,compression_settings=comp.TC_DEFAULT if col else comp.TC_NORMALMAP if norm else comp.TC_MASKS)
  assert E.save_loaded_asset(t,False)
def model(stem):
 group='Meshes/Tailored'
 if stem in ('Canopy','Sky'):group+='/Crowns'
 if stem in ('ReadCushion','ReadTimber'):group+='/Apron'
 if stem=='ReadPillow':group+='/Panels'
 if stem in ('Saplings','Forest'):group+='/Branches'
 if stem in ('Forest','Sprays','Bog','Canopy','Sky','ReadEbony','Catchment','Ridge'):group='Meshes/Tailored/Ridge'
 if stem in ('Forest','Sprays','Bog','Canopy','Underwood','Ridge'):group='Meshes/Tailored/Ridge/Flanks'
 if stem=='Ridge':group='Meshes/Tailored/Ridge/Silhouettes/UV'
 if stem=='FoldedQuilt':group='Meshes/Tailored/Bedding'
 m=fit['mesh'](out/('SM_'+stem+'.fbx'),group)
 if stem=='ReadPillow':
  if not sms.get_simple_collision_count(m):
   assert sms.add_simple_collisions(m,u.ScriptCollisionShapeType.BOX)>=0
   assert E.save_loaded_asset(m,False)
  assert sms.get_simple_collision_count(m)==1
 return m
def swap(key,stem):
 c=a[key].get_component_by_class(u.StaticMeshComponent)
 old=c.get_material(0)
 mesh=model(stem)
 c.modify()
 c.set_static_mesh(mesh)
 c.set_material(0,old)
def cloth(name,swatch,dye,scale,seat=False):
 path=base+'Materials/Tailored'
 if E.does_asset_exist(path+'/'+name):
  m=u.load_asset(path+'/'+name)
  M.delete_all_material_expressions(m)
 else:m=tools.create_asset(name,path,u.Material,u.MaterialFactoryNew())
 uv=node(m,'TextureCoordinate',-1650,0,u_tiling=scale,v_tiling=scale)
 def sample(suffix,mode,y):
  tex=u.load_asset(base+'Textures/T_Weave'+swatch+'_'+suffix)
  assert tex
  expr=node(m,'TextureSample',-970,y,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
  plug(uv,expr,'UVs')
  return expr
 col=sample('Color','COLOR',0)
 n=sample('NormalDX','NORMAL',310)
 r=sample('Roughness','MASKS',620)
 # Normalize each scan before dyeing. Only the fixed back and side joins
 # get a crease, so movable throws never leave a shadow at their home.
 grain='clamp(.45+3.1*C.r,.24,1.8)' if swatch=='026' else '(.16+.99*C.r)'
 pins=dict(C=col)
 if seat:
  pins['Pt']=node(m,'WorldPosition',-1200,-345)
  grain+='*(1.-.47*exp(-abs(Pt.x+18.)*.28-abs(Pt.z-49.53)*.35))*(1.-.25*exp(-min(abs(Pt.y+159.),abs(Pt.y-94.))*.19))'
 send(h(m,'return float3'+str(dye)+'*'+grain+';',pins),'BASE_COLOR')
 send(h(m,'return normalize(float3(N.xy*.63,N.z));',dict(N=n),3,290),'NORMAL')
 send(h(m,'return .46+.47*R.r;',dict(R=r),1,585),'ROUGHNESS')
 send(node(m,'Constant',-375,786,r=.18),'SPECULAR')
 runpy.run_path(str(root/'Tools/patina_shader.py'))['finish'](m,'Fabric',node,h,send,plug)
 err=M.recompile_material(m)
 assert not err,list(err)
 assert E.save_loaded_asset(m,False)
 return m
def room():
 for key,stem in [('Ebony','ReadEbony'),('Timber','ReadTimber'),('Seam','Seam'),('Throw','Bolsters'),('Reading Cushion','ReadCushion'),('Reading Piping','ReadPiping')]:
  swap(key,stem)
 def dress(key,m):
  c=a[key].get_component_by_class(u.StaticMeshComponent)
  c.modify()
  c.set_material(0,m)
 dress('Reading Cushion',cloth('M_ReadCushion','026',(.105,.155,.136),2.44,True))
 dress('Linen',cloth('M_WetSeat','026',(.10,.126,.149),2.32))
 dress('Throw',cloth('M_WetBolsters','026',(.156,.168,.133),2.44))
 dress('Reading Piping',cloth('M_ReadPiping','026',(.18,.159,.104),2.7))
 dress('Seam',cloth('M_WetCushion','026',(.211,.19,.145),2.7))
 linen=cloth('M_ReadPillow','026',(.39,.29,.178),2.14)
 quilt=cloth('M_Quilt','048',(.26,.257,.202),1.94)
 pillow=model('ReadPillow')
 for key,x,y,z,yaw,pitch,m in [
  ('Reading Pillow',-46.5,-146,65.53,87,0,linen),
  ('Window Pillow',-46.5,80,65.53,-87,0,quilt),
  ('Upright Pillow',-292.5,-127,65.53,0,0,linen),
  ('Rest Pillow',-263.5,-132,60.65,0,90,quilt)]:
  o=get(key,u.StaticMeshActor,(x,y,z))
  c=o.get_component_by_class(u.StaticMeshComponent)
  o.modify()
  c.modify()
  c.set_mobility(u.ComponentMobility.MOVABLE)
  c.set_static_mesh(pillow)
  c.set_material(0,m)
  c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  prop(c,cast_shadow=True)
  prop(o,tags=[u.Name('LoosePillow')])
  o.set_actor_location_and_rotation(u.Vector(x,y,z),u.Rotator(pitch=pitch,yaw=yaw,roll=0),False,True)
def grove():
 for side in ('','West ','East '):swap(side+'Bark','Forest')
 for key in ('Underwood','Saplings'):swap(key,key)
 for key in ('Forest','Sprays','Underwood','Saplings'):z['material'](key)
def apply():
 textures()
 room()
 grove()

if __name__ in ('<run_path>','__main__'):
 apply()
