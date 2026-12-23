"""Garden extensions. Run from the Tideglass editor or V3 build."""
import unreal as u
def foliage(b):
    path=b.ASSET+'/M_Bracken'
    E,M,T=b.E,b.M,b.T
    mat=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset('M_Bracken',b.ASSET,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat)
    mat.set_editor_property('two_sided',True)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    mat.set_editor_property('opacity_mask_clip_value',.38)
    prop=u.MaterialProperty
    for j,(kind,fmt,compression,sampler,target,out) in enumerate([
        ('Color','jpg','TC_DEFAULT','COLOR',prop.MP_BASE_COLOR,'RGB'),
        ('Mask','png','TC_MASKS','MASKS',prop.MP_OPACITY_MASK,'R'),
        ('Normal','png','TC_NORMALMAP','NORMAL',prop.MP_NORMAL,'RGB')]):
        name='T_Bracken'+kind
        if not E.does_asset_exist(b.ASSET+'/'+name):
            task=u.AssetImportTask()
            task.filename=str(b.SOURCE/(name+'.'+fmt));task.destination_path=b.ASSET
            task.automated=True;task.save=True
            T.import_asset_tasks([task])
        tex=u.load_asset(b.ASSET+'/'+name);assert tex,name
        tex.set_editor_property('compression_settings',getattr(u.TextureCompressionSettings,compression))
        tex.set_editor_property('srgb',kind=='Color')
        if kind=='Normal':tex.set_editor_property('flip_green_channel',True)
        assert E.save_loaded_asset(tex,False)
        node=M.create_material_expression(mat,u.MaterialExpressionTextureSample,-640,j*320)
        node.set_editor_property('texture',tex)
        node.set_editor_property('sampler_type',getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+sampler))
        assert M.connect_material_property(node,out,target)
        if kind=='Color':
            bounce=M.create_material_expression(mat,u.MaterialExpressionMultiply,-300,150)
            bounce.set_editor_property('const_b',.32)
            assert M.connect_material_expressions(node,'RGB',bounce,'A')
            assert M.connect_material_property(bounce,'',prop.MP_EMISSIVE_COLOR)
    rough=M.create_material_expression(mat,u.MaterialExpressionConstant,-300,470);rough.r=.53
    assert M.connect_material_property(rough,'',prop.MP_ROUGHNESS)
    errors=list(M.recompile_material(mat));assert not errors,str(errors)
    assert E.save_loaded_asset(mat,False)
    return mat
def install(b):
    code=b.s.common+"""
float3 N=normalize(cross(ddy(p),ddx(p)));N*=sign(dot(N,V));
int k=int(UV.x+.5);
float2 st=abs(N.z)>.64?p.xy:float2(abs(N.x)>.7?p.y:p.x,p.z);
float wear=c.f(st*float2(13.,1.86));
float2 cell=frac(st*float2(.66,2.2));
float seam=1.-smoothstep(.002,.017+fwidth(st.x),min(abs(cell.x-.5),abs(cell.y-.5)));
float3 col=lerp(float3(.37,.47,.47),float3(.71,.74,.68),wear)*(1.-.39*seam);
float glint=pow(saturate(dot(N,normalize(V+float3(-.73,.41,.53)))),23.);
if(k==2)col=float3(.022,.038,.044);
if(k==3)col=lerp(float3(.13,.047,.014),float3(.59,.29,.093),wear);
if(k==6)col=lerp(float3(.05,.121,.115),float3(.21,.34,.29),wear);
if(k==7)col=float3(.59,.122,.043)*(.85+.26*c.n(st*217.));
col*=float3(.29,.46,.61)*(.76+.32*N.z)+float3(.95,.67,.38)*saturate(dot(N,float3(-.86,.31,.34)));
col+=float3(.67,.52,.33)*glint;
if(k==4)col=float3(8.,3.23,.85);
if(k==8)col=float3(2.3,.57,.11)*(.17+.48*wear+.38*sin(st.x*4.)*sin(st.x*4.))*(.41+.59*smoothstep(.02,.08,abs(frac(st.x*1.3)-.5)));
if(k==9)col=lerp(float3(.028,.094,.078),float3(.16,.39,.33),smoothstep(.447,.54,p.z)+.17*c.n(st*222.))*(.48+.47*N.y+.3*N.z)+float3(1.,.65,.26)*glint;
"""+b.storm.air
    for name,label,mat in [('WinterGardens','Winter gardens',b.make_material('M_WinterGardens',code,unlit=True,two_sided=True)),('Bracken','Western ferns',foliage(b))]:
        mesh=b.import_mesh('SM_'+name)
        actors=[a for a in b.A.get_all_level_actors() if a.get_actor_label()==label]
        if actors:
            c=actors[0].static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,mat)
        else:b.spawn(label,mesh,mat,'CoastV3')
    b.A.clear_actor_selection_set()
