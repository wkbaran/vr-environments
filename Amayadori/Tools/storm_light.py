"""Keep the room dark beyond the pools of lamplight. Run after storm_place."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
s=runpy.run_path(str(root/'Tools/storm_place.py'),run_name='lighting')
a,prop=s['a'],s['prop']
assert 'PaneRain' in a
# Lumens, cutoff cm, source cm, sRGB tint, specular, shadow, optional center.
lights={
 'Sill lantern':(12.8,189,7,(255,166,82),.31,False,None),
 'Paper lamp':(12.5,194,12,(255,179,106),.47,True,None),
 'Window spill':(101,544,43,(141,184,226),.12,True,(-59,-44,180)),
 'Linen bounce':(80,422,48,(201,204,216),.135,False,(-242,-60,179)),
 'Sill bounce':(19,316,44,(166,197,225),.12,False,(-106,-71,126)),
 'Reading light bounce':(35,256,41,(255,196,143),.13,False,(-106,192,141)),
 'Tea bounce':(25,232,26,(255,207,161),.31,True,(-156.5,25.52,138)),
 'Wet foliage':(135,607,46,(121,203,213),.27,False,(181,92,288)),
 'Understory':(344,1170,64,(120,189,203),.11,False,None)}
for name,(power,radius,src,col,spec,casts,pos) in lights.items():
 obj=a[name]
 c=obj.get_component_by_class(u.PointLightComponent)
 obj.modify()
 if name in ('Sill lantern','Paper lamp','Reading light bounce','Tea bounce'):
  prop(obj,tags=list(dict.fromkeys([*obj.get_editor_property('tags'),u.Name('AmayaLantern')])))
 c.modify()
 if pos:obj.set_actor_location(u.Vector(*pos),False,True)
 prop(c,intensity=power,attenuation_radius=radius,source_radius=src,soft_source_radius=src*.65,
      light_color=u.Color(r=col[0],g=col[1],b=col[2],a=255),specular_scale=spec,
      cast_shadows=casts,shadow_bias=.36,shadow_slope_bias=.44,shadow_sharpen=0.,
      shadow_resolution_scale=1.16 if casts else 1.)
sun=a['Cloud cover'].get_component_by_class(u.DirectionalLightComponent)
sun.modify()
prop(sun,intensity=.57,light_source_angle=4.6,dynamic_shadow_distance_movable_light=2680.,
     dynamic_shadow_cascades=4,cascade_distribution_exponent=2.54,cascade_transition_fraction=.19,
     shadow_bias=.39,shadow_slope_bias=.5)
pp=a['Fixed exposure']
pp.modify()
st=pp.get_editor_property('settings')
for k,v in dict(bloom_intensity=.255,vignette_intensity= .084,ambient_occlusion_intensity=.81,
                ambient_occlusion_radius=21.,ambient_occlusion_radius_in_ws=True,ambient_occlusion_bias=1.1,
                ambient_occlusion_power=1.32,color_saturation=u.Vector4(1,1,1,.93)).items():
 st.set_editor_property('override_'+k,True)
 st.set_editor_property(k,v)
prop(pp,settings=st)
