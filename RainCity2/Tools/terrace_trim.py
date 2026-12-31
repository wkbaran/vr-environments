"""Finish the west tower crowns and keep the surface normal on the loose flax covers."""
from pathlib import Path
import sys,math,unreal as u
root=Path(__file__).resolve().parents[1]
assert root.name=='RainCity2' and Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
sys.path.insert(0,str(root/'Tools'))
from nocturne import actors,comps,lab,group,M,E,mat,levels,LEVEL
from nocturne_util import Batch

def align(scene):
    # All coordinates below are basin metres. Move the entire upper assembly,
    # including independently instanced aerials. The lettering stays on the facade.
    c=comps(scene['AfterHours / M_Gunmetal'])[0]
    pivots=[]
    for i in range(c.get_instance_count()):
        t=c.get_instance_transform(i,world_space=True)
        x,y,z=(v*.01 for v in t.translation.to_tuple())
        if 6550<x<6750 and -4750<y<-4500 and abs(z-1804.6)<.5 and abs(t.scale3d.y-545.2)<.5:
            pivots.append((x,y))
    assert len(pivots)==1,pivots
    x,y=pivots[0]
    if abs(x-6588.4)<.2 and abs(y+4671.2)<.2:return
    assert abs(x-6668.4)<.2 and abs(y+4596.2)<.2,(x,y)
    moved=0
    for a in scene.values():
        if not lab(a).startswith(('Skyline / ','AfterHours / ')):continue
        for c in comps(a):
            if not isinstance(c,u.InstancedStaticMeshComponent):continue
            edits=[]
            for i in range(c.get_instance_count()):
                t=c.get_instance_transform(i,world_space=True)
                p,q,h=[v*.01 for v in t.translation.to_tuple()]
                if 6300<p<6940 and -4950<q<-4200 and 1600<h<2400:
                    t.translation=t.translation+u.Vector(-8000,-7500,0)
                    edits.append((i,t))
            if edits:
                a.modify();c.modify()
                for i,t in edits:
                    assert c.update_instance_transform(i,t,world_space=True,mark_render_state_dirty=True,teleport=True)
                    moved+=1
    assert moved==34,moved

def support(scene):
    # Reuse the approved evening windows. No new materials or luminous bands.
    steel=comps(scene['AfterHours / M_Gunmetal'])[0].get_material(0)
    glass=comps(scene['AfterHours / M_StripGlass'])[0].get_material(0)
    tag='CrownSupports'
    old={lab(a).split(' / ')[-1]:comps(a)[0] for a in scene.values() if group(a)=='V2/Nocturne/'+tag}
    batch=None if old else Batch(tag)
    counts={'Structure':0,'Windows':0}
    def add(x,y,z,d,w,h,m,angle=-6):
        name='Structure' if m==steel else 'Windows'
        if batch:batch.put(name,(x,y,z),(d,w,h),m,(0,0,angle))
        else:
            c=old[name];c.modify()
            t=u.Transform(location=u.Vector(100*x,100*y,100*z),rotation=u.Rotator(yaw=angle),scale=u.Vector(d,w,h))
            assert c.update_instance_transform(counts[name],t,world_space=True,mark_render_state_dirty=True,teleport=True)
        counts[name]+=1
    def section(x,y,depth,width,base,top,stories,cap):
        def part(dx,dy,z,d,w,h,m=steel):
            co,si=math.cos(math.radians(-6)),math.sin(math.radians(-6))
            add(x+co*dx-si*dy,y+si*dx+co*dy,z,d,w,h,m)
        h=top-base
        part(0,0,(top+base)/2,depth,width,h,glass)
        for k in (-1,1):
            for j in (-1,1):
                part(k*(depth/2-5),j*(width/2-6),(base+cap)/2,28,30,cap-base)
            part(-depth/2,k*width*.23,(base+top)/2,13,13,h)
        for z in stories:part(0,0,z,depth+29,width+31,17)
    # Tie the Nimbus setback through the sign backing and into its cross-braced lift frame.
    section(6588.4,-4671.2,287,342,1280,1624,[1447,1602],1772)
    # The distant gantry must reach its own skybridge, behind the nearer blue tower.
    section(7273.4,-3731.1,327,404,1064,1784,[1180,1445,1673,1762],1924)
    if old:assert counts=={k:c.get_instance_count() for k,c in old.items()}
    print('TRIM supports',counts)

def flax():
    m=mat('Fabric026_LooseFlax')
    assert not m.get_editor_property('tangent_space_normal')
    prop=u.MaterialProperty.MP_NORMAL
    transform=M.get_material_property_input_node(m,prop)
    assert isinstance(transform,u.MaterialExpressionTransform)
    detail=M.get_inputs_for_material_expression(m,transform)[0]
    assert isinstance(detail,u.MaterialExpressionCustom)
    # Keep the cloth projection stable, but turn gradually around a hem.
    # Use the weave samples as small perturbations on the softened shape.
    detail.set_editor_property('code',"""
// RC2 flax weave
float3 n=normalize(N);
float3 w=pow(abs(n),6);w/=max(dot(w,1),.0001);
float3 s=sign(n);
float3 grain=float3(0.,A.x*s.x,A.y)*w.x
           +float3(-B.x*s.y,0.,B.y)*w.y
           +float3(C.x,C.y*s.z,0.)*w.z;
// On the broad faces, ease the lighting normal around the rolled seam.
float3 shape=n;
shape.y*=1.-.57*smoothstep(.06,.53,abs(n.z));
float3 shell=normalize(s*pow(abs(shape),4.6));
return normalize(shell+.085*(grain-shell*dot(grain,shell)));
""")
    # Approximate diffuse light returned by the terrace. Reuse the dyed
    # fabric so the ambient term follows the moving folds and weave.
    prop=u.MaterialProperty.MP_EMISSIVE_COLOR
    bounce=M.get_material_property_input_node(m,prop)
    if not bounce:
        bounce=M.create_material_expression(m,u.MaterialExpressionCustom)
        bounce.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
        pin=u.CustomInput();pin.set_editor_property('input_name','Cloth')
        bounce.set_editor_property('inputs',[pin])
        color=M.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
        assert M.connect_material_expressions(color,'',bounce,'Cloth')
        assert M.connect_material_property(bounce,'',prop)
    assert isinstance(bounce,u.MaterialExpressionCustom)
    bounce.set_editor_property('code','return Cloth*float3(.14,.117,.102);')
    errors=list(M.recompile_material(m))
    assert not errors,errors
    assert E.save_loaded_asset(m,False)

def install():
    assert not levels.is_in_play_in_editor() and levels.get_current_level().get_path_name().split('.')[0]==LEVEL
    scene={lab(a):a for a in actors()}
    align(scene)
    support(scene)
    flax()

if __name__=='__main__':
    F=u.EditorLoadingAndSavingUtils
    assert not F.get_dirty_map_packages() and not F.get_dirty_content_packages()
    install()
    assert levels.save_current_level()
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    u.SystemLibrary.execute_console_command(world,'MAP CHECK')
    print('TRIM installed')
