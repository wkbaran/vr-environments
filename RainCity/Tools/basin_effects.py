"""Moving water and route-following vehicles driven by the shared map."""
import math,importlib
import unreal as u
import basin_layout,scale_city_effects as fx

def apply_city_effects(report):
    importlib.reload(fx);fx.ROOT='/Game/Retreat/V2/BasinEffects'
    L=basin_layout.load();routes=[];lengths=[]
    for ident in ['meridian','sky','mono']:
        r=next(r for r in L['roads'] if r['id']==ident)
        pts=[basin_layout.world(L,x,y,max(r['elevation_m'],basin_layout.terrain_height(L,x,y)+1.8)+2) for x,y in r['points']]
        cumulative=[0]
        for a,b in zip(pts,pts[1:]):cumulative.append(cumulative[-1]+math.dist(a,b))
        out=[]
        for i in range(48):
            dist=i/47*cumulative[-1];k=next((j for j in range(len(pts)-1) if cumulative[j+1]>=dist),len(pts)-2)
            t=(dist-cumulative[k])/max(.001,cumulative[k+1]-cumulative[k]);out.append(tuple((pts[k][v]*(1-t)+pts[k+1][v]*t)*100 for v in range(3)))
        routes.append(out);lengths.append(cumulative[-1])
    vectors=','.join('float3('+','.join(f'{v:.3f}' for v in p)+')' for route in routes for p in route)
    move=f'''float3 pts[144]={{{vectors}}};
int route=(int)round(C.g*2);float lengths[3]={{{','.join(f'{v:.4f}' for v in lengths)}}};
float speed=route==2?25:15;float direction=C.b<.5?1:-1;
float phase=frac(C.r+direction*T*speed/lengths[route]);float seg=phase*47;int k=min((int)floor(seg),46)+route*48;
float3 tangent=normalize(pts[k+1]-pts[k]);float3 side=normalize(float3(-tangent.y,tangent.x,0));
float3 position=lerp(pts[k],pts[k+1],frac(seg))+side*(route==2?0:direction*350);
return position+tangent*(P.x*direction)+side*(P.y*direction)+float3(0,0,P.z)-P;'''
    mats=[fx.material('M_BasinTrafficBody','return float3(.24,.40,.52);',move,unlit=True),fx.material('M_BasinTrafficWindows','return float3(.5,.8,1);',move,unlit=True),fx.material('M_BasinTrafficHeadlights','return float3(8,6,3);',move,unlit=True),fx.material('M_BasinTrafficTaillights','return float3(4,.06,.01);',move,unlit=True)]
    water=fx.material('M_BasinCanal',r'''
float transmission=exp(-length(P.xy)/520000)*.75;
float wave=sin(P.x*.002+P.y*.0014-T*.8)+sin(P.x*.0043-P.y*.001-T*.55);
float ripple=pow(saturate(.5+.5*sin(P.x*.0075+P.y*.0012+wave-T*1.3)),5);
float district=.5+.5*sin(P.y*.0006+P.x*.00013);
float3 local=float3(.012,.028,.043)+lerp(float3(.04,.20,.32),float3(.28,.10,.02),pow(district,4))*ripple;
return lerp(float3(.48,.80,1.05),local,transmission);
''',unlit=True)
    rain=fx.material('M_BasinRain','return float3(.18,.30,.40)*(.2+.5*C.g);','float a=frac(T*.55+C.r);return float3(-25*a,0,420-1700*a);',unlit=True)
    rain.set_editor_property('blend_mode',u.BlendMode.BLEND_ADDITIVE);assert not list(fx.lib.recompile_material(rain));fx.assets.save_loaded_asset(rain)
    mesh=u.load_asset('/Game/Retreat/V2/Meshes/SM_BasinTraffic');assert mesh
    mesh.set_editor_property('positive_bounds_extension',u.Vector(900000,650000,1000));mesh.set_editor_property('negative_bounds_extension',u.Vector(1000,650000,110000));fx.assets.save_loaded_asset(mesh)
    matched=0
    for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        if actor.get_actor_label().startswith('Traffic '):
            c=actor.static_mesh_component;c.set_static_mesh(mesh);actor.set_actor_label('Traffic — Neon Basin routes')
            actor.set_actor_location(u.Vector(0,0,0),False,False);actor.set_actor_scale3d(u.Vector(1,1,1))
            for i,mat in enumerate(mats):c.set_material(i,mat)
            matched+=1
        if actor.get_actor_label().startswith('Rain '):actor.static_mesh_component.set_material(0,rain)
        if str(actor.get_folder_path())=='V2/City/Water':
            for c in actor.get_components_by_class(u.InstancedStaticMeshComponent):c.set_material(0,water)
    assert matched==1,matched
    report['distant_effects']={'traffic_cars':28,'trains':3,'routes':['meridian','sky','mono'],'route_lengths_m':lengths,'car_speed_mps':15,'train_speed_mps':25,'traffic_actors':matched,'water':'Slate River'}
