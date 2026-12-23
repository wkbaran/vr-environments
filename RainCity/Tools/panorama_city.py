"""A deliberately composed, open skyline. Author dimensions in metres.

The terrace is the origin; the street datum is 1 km below it. Low districts,
sparse landmarks and atmospheric extinction create depth without changing VR scale.
"""
import unreal as u
import math, random

def build_panorama(shape, materials, meshes, material, report):
    rng=random.Random(9104)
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
    materials['pan_city']=material('M_PanoramaFacades',(.02,.04,.05),unlit=True,code=windows+haze+'return lerp(air,local,transmission);')
    materials['pan_roof']=material('M_PanoramaRoofs',(.03,.04,.05),unlit=True,code=haze+'''
float3 local=float3(.025,.045,.055)*(0.7+R*.6);
return lerp(air,local,transmission);
''')
    materials['pan_green']=material('M_PanoramaRoofGardens',(.03,.06,.05),unlit=True,code=haze+'return lerp(air,float3(.015,.055,.038),transmission);')
    materials['pan_glass']=material('M_PanoramaPyramidGlass',(.015,.07,.09),unlit=True,code=windows+haze+'return lerp(air,local*float3(.4,1.3,1.5),transmission);')
    materials['pan_cyan']=material('M_PanoramaCyan',(.05,.6,.8),unlit=True,code=haze+'return lerp(air,float3(.12,2.8,3.6),max(.3,transmission));')
    materials['pan_amber']=material('M_PanoramaAmber',(1,.4,.1),unlit=True,code=haze+'return lerp(air,float3(3.0,.95,.18),max(.3,transmission));')
    materials['sidewall']=material('M_PanoramaShelterWall',(.045,.055,.048),rough=.9)

    def put(label,xyz,size,mat='pan_city',mesh='Cube',rot=(0,0,0),group='Districts'):
        # Invert the common builder's city scale/offset. This module uses metres.
        pos=((xyz[0]*100-50000)/20,xyz[1]*5,(xyz[2]*100+64000)/20)
        shape(label,pos,tuple(v*5 for v in size),mat,mesh,rot,'V2/City/'+group)

    buildings=[]
    def block(x,y,w,d,h,kind=0,group='Districts'):
        z=-1000
        put('Low city block',(x,y,z+h/2),(d,w,h),mesh='TaperedTower' if kind%11==0 else 'Cube',group=group)
        put('Readable rooftop',(x,y,z+h+2),(d+4,w+4,4),'pan_roof',group=group)
        if kind%3==0:
            put('Recessed roof garden',(x,y,z+h+5),(d*.7,w*.65,3),'pan_green',group=group)
        if kind%4==0:
            put('Mechanical penthouse',(x+d*.2,y-w*.2,z+h+12),(d*.22,w*.26,20),'pan_roof',group=group)
        if kind%5==0:
            put('Roof light well',(x,y,z+h+5),(d*.32,w*.25,2),'pan_amber',group=group)
        buildings.append({'x':x,'y':y,'height':h,'top':z+h,'kind':group})

    # Broad terraces of low roofs, all below eye level; no near-wall of skyscrapers.
    for row,xbase in enumerate([1700,2150,2700,3350,4100,5000,6100,7400,9000]):
        for col in range(39):
            x=xbase+rng.uniform(-130,130); y=(col-19)*(260+row*22)+rng.uniform(-75,75)
            if abs(y)<160 or rng.random()<.16:continue
            # Leave a view corridor between the two pyramids and towards the central beacon.
            h=rng.uniform(420,760) if row<3 else rng.uniform(180,480)+min(row,5)*35
            block(x,y,rng.uniform(80,190),rng.uniform(85,200),h,col+row*39)
    # Lower, densely packed historic roofs fill gaps rather than increasing the skyline.
    for i in range(220):
        x=rng.uniform(2200,8200);y=rng.uniform(-5500,5500)
        if abs(y)<150:continue
        block(x,y,rng.uniform(35,85),rng.uniform(40,100),rng.uniform(75,230),i,'LowRoofs')

    # Only eight distant silhouettes; large gaps remain between them.
    for i,(x,y,h,w) in enumerate([(11200,-8800,2300,650),(12300,-6100,2600,500),
            (11800,-3800,2050,680),(13000,-1900,2200,430),(13800,1700,2400,600),
            (12400,4300,2700,700),(13700,6900,2150,450),(11900,9200,2350,620)]):
        block(x,y,w,w*.8,h,i,'FarSilhouettes')

    # Twin pyramids: broad, dark sloping faces with cyan terrace bands.
    pyramids=[]
    for x,y,width,height in [(4400,-1050,680,1680),(5700,1250,760,2050)]:
        put('Pyramid body',(x,y,-1000+height/2),(width,width,height),'pan_glass','Pyramid',group='Pyramids')
        for t in [.36,.69,.84]:
            span=width*(1-t);z=-1000+height*t
            for side in [-1,1]:
                put('Pyramid light belt',(x+side*span/2,y,z),(3,span,4),'pan_cyan',group='Pyramids')
                put('Pyramid light belt',(x,y+side*span/2,z),(span,3,4),'pan_cyan',group='Pyramids')
        put('Pyramid beacon',(x,y,-1000+height+8),(8,8,16),'pan_cyan',group='Pyramids')
        pyramids.append({'x':x,'y':y,'height':height,'width':width})

    # One central beacon, a broad roofed left landmark, and a rounded right landmark.
    x,y=8800,-350
    for offset,height,width in [(-210,3500,250),(0,4500,380),(270,3850,240)]:
        put('Central beacon',(x,y+offset,-1000+height/2),(560,width,height),'pan_city','TaperedTower',group='Landmarks')
        put('Beacon luminous seam',(x-283,y+offset,-1000+height*.62),(4,8,height*.65),'pan_cyan',group='Landmarks')
    put('Beacon spire',(x,y,3760),(18,18,600),'pan_cyan',group='Landmarks')
    x,y=6800,-3100
    put('Broad left landmark',(x,y,300),(620,780,2600),'pan_city',group='Landmarks')
    put('Floating crown roof',(x,y,1630),(900,1150,60),'pan_roof',group='Landmarks')
    for yy in [-440,-180,180,440]:
        put('Crown underside lamp',(x-455,y+yy,1595),(5,90,7),'pan_amber',group='Landmarks')
    put('Crown aerial',(x,y,1820),(15,15,340),'pan_roof',group='Landmarks')
    x,y=8000,3500
    for tier in range(5):
        width=720-tier*75;z=-1000+300+tier*500
        put('Rounded garden tower',(x,y,z),(width,width,570),'pan_city','Cylinder',group='Landmarks')
        put('Rounded roof',(x,y,z+290),(width+130,width+130,18),'pan_roof','Cylinder',group='Landmarks')
        put('Round rooftop garden',(x,y,z+305),(width+90,width+90,10),'pan_green','Cylinder',group='Landmarks')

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
    materials['holo_globe']=hologram('M_PanoramaHolographicGlobe',globe)
    materials['holo_sigil']=hologram('M_PanoramaHolographicSigil',sigil)
    materials['holo_banner']=hologram('M_PanoramaHolographicBanner',banner)
    put('Floating navigation globe',(4100,1600,120),(1,1050,750),'holo_globe','HoloPanel',group='Holograms')
    put('Floating amber emblem',(6400,-1800,1750),(1,460,460),'holo_sigil','HoloPanel',group='Holograms')
    put('Beacon vertical display',(8490,-350,1350),(1,235,1900),'holo_banner','HoloPanel',group='Holograms')
    put('Left landmark display',(6475,-3100,700),(1,250,1100),'holo_banner','HoloPanel',group='Holograms')
    report['panorama']={'low_buildings':sum(b['top']<0 for b in buildings),
        'low_roof_top_range_metres':[min(b['top'] for b in buildings if b['top']<0),max(b['top'] for b in buildings if b['top']<0)],
        'far_silhouettes':8,'pyramids':pyramids,'hero_groups':3,'holographic_displays':4,
        'haze_extinction_metres':5200,'side_wall_opening_degrees':2*math.degrees(math.atan2(240,435)),
        'buildings':buildings}
