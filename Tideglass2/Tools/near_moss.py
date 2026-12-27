"""Fine moss for the visible upper splash zone. Both rock materials use metres."""
def insert(source, anchor, detail):
    assert source.count(anchor) == 1, anchor
    return source.replace(anchor, detail + '\n' + anchor)


def headlandhq(source):
    source = insert(source, 'float3 col=lerp(stone,carpet,moss)', '''
// Retain the large fault lines. Reproject the lichen scan at tuft scale,
// rotating it off the large seams. Keep gradients outside the near branch.
float3 tuftUV=float3(.8*p.x-.6*p.y,.6*p.x+.8*p.y,p.z)/.63;
float3 tuftDx=ddx(tuftUV),tuftDy=ddy(tuftUV);
float nearShelf=(1.-smoothstep(16.,32.,D))*(1.-smoothstep(.009,.029,pixel))
 *smoothstep(-10.55,-9.13,p.z+.21*grain)*(1.-smoothstep(-1.5,1.,p.z));
float nap=0.;
[branch] if(nearShelf>0.){
 float3 rockAxis=abs(float3(.8*n.x-.6*n.y,.6*n.x+.8*n.y,n.z));
 rockAxis*=rockAxis;
 rockAxis*=rockAxis;
 rockAxis/=max(.001,rockAxis.x+rockAxis.y+rockAxis.z);
 float3 fleck=rockAxis.z*Fault.SampleGrad(FaultSampler,tuftUV.xy,tuftDx.xy,tuftDy.xy).rgb
  +rockAxis.y*Fault.SampleGrad(FaultSampler,tuftUV.xz,tuftDx.xz,tuftDy.xz).rgb
  +rockAxis.x*Fault.SampleGrad(FaultSampler,tuftUV.yz,tuftDx.yz,tuftDy.yz).rgb;
 float tuft= smoothstep(.038,.245,fleck.g+.42*(fleck.g-fleck.b)+.12*(tufts-.5));
 float matEdge=.61*tuft+.24*velvet+.15*grain;
 float cover=smoothstep(.24,.76,.47*moss+.25*saturate(n.z)+.62*matEdge-.15);
 moss=lerp(moss,cover,nearShelf);
 nap=nearShelf*moss;
 carpet=lerp(carpet,lerp(float3(.025,.068,.041),float3(.184,.302,.085),matEdge)
  *(.64+.58*tuft+.28*tips),nearShelf);
 relief+=.053*nap*(tuft-.5);
}''')
    return insert(source, '// The closest outcrop', '''
// Cool diffuse light reflected from the surf reaches shaded ledges, too.
// Apply before the moving water film so the wash still covers the moss.
col+=nap*carpet*float3(.41,.57,.68)*(.50+.50*saturate(nn.z));''')


def littoral(source):
    return insert(source, 'col+=float3(.092,.13,.16)*edge', '''
// The satellite boulders use an atlas. Anchor fine tufts in world space
// so growth crosses atlas seams without sampling a neighbouring island.
float pebblePixel=max(length(ddx(p)),length(ddy(p)));
float growth=(1.-smoothstep(16.,32.,D))*(1.-smoothstep(.009,.028,pebblePixel))
 *smoothstep(-10.55,-9.13,p.z)*(1.-smoothstep(-1.5,1.,p.z));
[branch] if(growth>0.){
 float2 bed=p.xy+float2(.54,-.62)*p.z;
 float clump=c.f(bed*4.1);
 float cushion=c.n(bed*23.+clump);
 float shoots=lerp(.5,c.n(bed*87.+cushion),1.-smoothstep(.003,.012,pebblePixel));
 float nap=smoothstep(.21,.78,.58*cushion+.42*shoots);
 float pocket=smoothstep(.15,.82,.33*moss+.21*lichen+.38*saturate(n.z)+.47*clump+.28*nap-.16);
 float3 napColor=lerp(float3(.026,.060,.032),float3(.085,.202,.069),.68*nap+.32*clump);
 float3 skyBounce=lerp(float3(.054,.067,.075)*(.44+.74*clump+.44*nap),napColor,pocket);
 col+=growth*skyBounce*(.93+.44*light+.41*saturate(n.z));
}''')
