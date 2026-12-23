"""Reusable city material library, extracted from the preserved panorama builder."""
import unreal as u

def setup(materials,meshes,material,report):
    lib=u.MaterialEditingLibrary
    root='/Game/Retreat/V2'
    for key in ['Pyramid','HoloPanel','TaperedTower']:
        meshes[key]=u.load_asset(root+'/Meshes/SM_'+key)
        assert meshes[key]
    haze='''
float distance=length(P.xy);
float valley=0.32*exp(-pow((P.z+55000)/50000,2));
float transmission=exp(-distance/520000)*(1-valley);
float3 air=float3(.48,.80,1.05);
'''
    windows='''
float s=abs(N.x)>abs(N.y)?P.y:P.x;
float2 cell=float2(s/420,(P.z+100000)/420);
float2 footprint=max(fwidth(cell),float2(.025,.025));
float2 lo=cell-footprint*.5, hi=cell+footprint*.5;
float2 span=float2(.34,.38),start=float2(.25,.25);
float2 a=floor(lo)*span+clamp(frac(lo)-start,0,span);
float2 b=floor(hi)*span+clamp(frac(hi)-start,0,span);
float2 coverage=saturate((b-a)/footprint);
float2 zone=floor(cell/float2(2,3));
float hash=frac(sin(dot(zone,float2(12.9898,78.233))+R*319)*43758.5453);
float lamps=coverage.x*coverage.y*(.15+.85*step(.68,hash))*(1-step(.6,abs(N.z)));
float3 local=float3(.012,.024,.035)*(0.75+0.5*R);
local+=lerp(float3(5.4,2.4,.72),float3(.6,3.3,4.35),step(.78,hash))*lamps;
'''
    materials['pan_city']=material('M_BasinFacades',(.02,.04,.05),unlit=True,code=windows+haze+'return lerp(air,local,transmission);')
    materials['pan_roof']=material('M_BasinRoofs',(.03,.04,.05),unlit=True,code=haze+'''
float3 local=float3(.025,.045,.055)*(0.7+R*.6);
return lerp(air,local,transmission);
''')
    materials['pan_green']=material('M_BasinRoofGardens',(.03,.06,.05),unlit=True,code=haze+'return lerp(air,float3(.015,.055,.038),transmission);')
    materials['pan_glass']=material('M_BasinPyramidGlass',(.015,.07,.09),unlit=True,code=windows+haze+'return lerp(air,local*float3(.4,1.3,1.5),transmission);')
    materials['pan_cyan']=material('M_BasinCyan',(.05,.6,.8),unlit=True,code=haze+'return lerp(air,float3(.12,2.8,3.6),max(.3,transmission));')
    materials['pan_amber']=material('M_BasinAmber',(1,.4,.1),unlit=True,code=haze+'return lerp(air,float3(3.0,.95,.18),max(.3,transmission));')
    materials['sidewall']=material('M_BasinShelterWall',(.045,.055,.048),rough=.9)

    # Original animated displays: transparent line art, not opaque billboard pictures.
    def hologram(name,code):
        path=root+'/Materials/'+name
        asset=u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,root+'/Materials',u.Material,u.MaterialFactoryNew())
        lib.delete_all_material_expressions(asset)
        asset.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE)
        asset.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        asset.set_editor_property('two_sided',True)
        custom=lib.create_material_expression(asset,u.MaterialExpressionCustom)
        custom.set_editor_property('code',code)
        custom.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
        inputs=[]
        for name_ in ['UV','T']:
            entry=u.CustomInput();entry.set_editor_property('input_name',name_);inputs.append(entry)
        custom.set_editor_property('inputs',inputs)
        uv=lib.create_material_expression(asset,u.MaterialExpressionTextureCoordinate)
        time=lib.create_material_expression(asset,u.MaterialExpressionTime)
        assert lib.connect_material_expressions(uv,'',custom,'UV')
        assert lib.connect_material_expressions(time,'',custom,'T')
        assert lib.connect_material_property(custom,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
        opacity=lib.create_material_expression(asset,u.MaterialExpressionConstant);opacity.set_editor_property('r',.75)
        lib.connect_material_property(opacity,'',u.MaterialProperty.MP_OPACITY)
        errors=list(lib.recompile_material(asset));assert not errors,str(errors)
        report['material_errors'][asset.get_name()]=errors
        u.EditorAssetLibrary.save_loaded_asset(asset)
        return asset
    globe='''
float2 p=(UV-.5)*2; p.x*=1.45;
float r=length(p); float aa=max(fwidth(r)*1.2,.008);
float rim=1-smoothstep(.008,.008+aa,abs(r-.75));
float lines=0;
for(int i=-2;i<=2;i++){
 float yy=i*.22;
 float edge=sqrt(max(.75*.75-yy*yy,0));
 lines+= (1-smoothstep(.006,.006+aa,abs(p.y-yy)))*step(abs(p.x),edge);
 float k=.18+abs(i)*.22;
 float ellipse=length(float2(p.x/k,p.y));
 lines+=(1-smoothstep(.008,.008+aa*2,abs(ellipse-.75)))*.7;
}
float orbit=1-smoothstep(.006,.006+aa,abs(length(float2(p.x*.85,p.y*1.5))-.79));
float nodes=0;
for(int j=0;j<6;j++){
 float a=j*1.047+T*.045;
 nodes+=1-smoothstep(.018,.018+aa,length(p-float2(cos(a)*.72,sin(a)*.46)));
}
float frame=(1-smoothstep(.005,.005+aa,abs(max(abs(p.x)/1.35,abs(p.y)/.92)-1)))*.5;
float scan=.9+.1*sin(UV.y*180-T*1.1);
return float3(.10,1.35,2.25)*(rim+lines*.5+orbit*.55+nodes*2+frame)*scan;
'''
    sigil='''
float2 p=(UV-.5)*2;float aa=max(length(fwidth(p)),.008);
float r=length(p);
float ring=1-smoothstep(.009,.009+aa,abs(r-.72));
float ring2=1-smoothstep(.005,.005+aa,abs(r-.83));
float diamond=abs(p.x)+abs(p.y);
float mark=1-smoothstep(.018,.018+aa,abs(diamond-.45));
float cross=(1-smoothstep(.015,.015+aa,abs(p.x)))*step(abs(p.y),.32);
return float3(2.0,.38,.11)*(ring+ring2*.35+mark+cross)*(.95+.05*sin(T*.3));
'''
    banner='''
float2 p=UV;float2 aa=max(fwidth(p),.003);
float border=(1-smoothstep(.008,.008+aa.x,abs(p.x-.07)))+(1-smoothstep(.008,.008+aa.x,abs(p.x-.93)));
float row=floor(p.y*9);float2 q=float2(p.x,frac(p.y*9));
float glyph=(1-smoothstep(.035,.035+aa.x,abs(q.x-(.3+.1*sin(row*2.5))))) * step(.2,q.y)*step(q.y,.78);
glyph+=step(.25,q.x)*step(q.x,.72)*(1-smoothstep(.035,.035+aa.y*9,abs(q.y-.28)));
glyph+=step(.4,q.x)*step(q.x,.76)*(1-smoothstep(.035,.035+aa.y*9,abs(q.y-.70)));
float scan=.9+.1*sin(p.y*240-T*.5);
return float3(2.1,.18,.23)*(glyph+border*.35)*scan;
'''
    materials['holo_globe']=hologram('M_BasinHolographicGlobe',globe)
    materials['holo_sigil']=hologram('M_BasinHolographicSigil',sigil)
    materials['holo_banner']=hologram('M_BasinHolographicBanner',banner)
    return hologram
