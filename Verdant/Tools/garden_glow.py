"""Extend the existing exterior light material. UV0 ranges 10 and up are reserved for gardens."""
marker='// Opal garden globes'
detail="""// Opal garden globes
if (u>=16.) return float3(5.2,2.82,1.10);
if (u>=14.) {
 float2 q=float2(u-14.5,v-.5)*2.;
 float rr=dot(q,q);
 float glow=exp2(-4.9*rr)*(1.-smoothstep(.52,.94,rr));
 float grain=.94+.06*sin(P.x*.24+sin(P.y*.31));
 float3 paving=float3(.044,.039,.029)+float3(.30,.156,.056)*glow;
 return paving*grain*(.66+.34*smoothstep(.0,.066,rr));
}
if (u>=12.) {
 float rim=.5+.5*cos(6.2831853*(u-12.)+.6);
 float bronze=.075+.27*pow(rim,4.)+.68*pow(v,3.);
 return float3(.011,.016,.017)+float3(.26,.127,.043)*bronze;
}
if (u>=10.) {
 float bulb=.65+.35*sin(v*3.14159);
 float3 opal=lerp(float3(1.,.36,.069),float3(1.,.60,.225),v);
 return opal*bulb*(6.0+4.8*(u-10.));
}
"""
def extend(code):
 a=code.index('if (u<1.5)')
 return (code[:code.index(marker)] if marker in code else code[:a])+detail+code[a:]
def install():
 import unreal as u
 M=u.MaterialEditingLibrary
 m=u.load_asset('/Game/Verdant/Materials/M_CrownLight')
 node=M.get_material_property_input_node(m,u.MaterialProperty.MP_EMISSIVE_COLOR)
 code=str(node.get_editor_property('code'))
 assert 'float u=Tex.x' in code and 'float pulse=' in code
 code=extend(code)
 m.modify();node.modify()
 node.set_editor_property('code',code)
 M.recompile_material(m)
 assert u.EditorAssetLibrary.save_loaded_asset(m,False)
