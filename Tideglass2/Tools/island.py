from math import sin,cos
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)))
 return t*t*(3-2*t)
def deform(v):
 x,y,z=v.x-82,-v.y-141,v.z+11
 rise=max(0,z)
 swell=1+.07*(1-smooth(.4,3.8,abs(z-1.25)))+.055*sin(.62*y+.33*x)
 X=x*2.27*swell-.19*min(rise,16)+.14*y*1.73*swell
 Y=y*1.73*swell+.43*sin(x*.73+.11*rise)
 shoulder=smooth(1,11,rise)
 h=min(0,z)*1.32+rise*1.18-5.3*smooth(10,22,rise)-1.65*shoulder
 h+=shoulder*(.29*x-.16*y+.44*sin(.78*x+.49*y))
 u=X*.956-Y*.293
 cap=max(1.25,16.9-.036*(u-4)**2+.38*sin(.74*u)+.25*sin(Y))
 h=min(h,cap)-max(0,3-abs(h-cap))**2/12+.13*rise
 return (39+X,-128-Y,h-11)

# Same deck-space exposure in both water stages and the basalt wash.
exposure='''// Stack at (39,128) in deck metres. Incoming crests travel along -kA.
// Waterline spans -26..+29 across the swell. The eastern shoulder ends
// earlier. Fade toward the bank before its own shoaling zone starts.
float2 stackOffset=q-float2(39.,128.);
float2 offshore=normalize(kA);
float downWave=-dot(stackOffset,offshore);
float acrossWave=dot(stackOffset,float2(offshore.y,-offshore.x));
// On the flanks the wave passes parallel to rock. Taper shoaling before
// the widest point. Keep the exposed nose and the mainland shelf intact.
float sideMetres=abs(acrossWave);
float grazing=smoothstep(10.,30.,sideMetres);
float passBy=smoothstep(-24.,-6.,downWave+.12*acrossWave+24.*grazing);
float releaseToBank=1.-smoothstep(53.,79.,downWave+.48*max(0.,acrossWave));
float lee=passBy*releaseToBank*(1.-smoothstep(48.,63.,sideMetres));
'''

# Keep the material on the cliff on the same local clock as the sea.
delay="""float bankDistance=downWave+.48*max(0.,acrossWave);
float turnIn=smoothstep(-24.,9.,downWave)*(1.-smoothstep(32.,79.,bankDistance));
float phaseLag=2.72*turnIn*(1.-smoothstep(0.,47.,sideMetres));
"""

def shelter_wash(code):
 # The legacy film uses its own contact list and timer. The last two
 # strips are on the sheltered stack (Spindrift sites 15 and 16).
 # Exclude the stack from the contact search even on an already patched asset.
 film='else if(p.z < -7.6 && p.z > -12.6){'
 shore_film='else if(p.y<=90. && p.z < -7.6 && p.z > -12.6){'
 assert code.count(film)+code.count(shore_film)==1
 code=code.replace(film,shore_film)
 # Keep the original mainland wash. Replace only the stack waterline.
 if 'float stackWash=' in code:
  # Replace the previous generated block when upgrading the live graph.
  start=code.index('if(p.y>90. && p.z< -8.){')
  end=code.index('col=lerp(col,float3(.44,.72,.78)',start)
  code=code[:start]+code[end:]
 target='col=lerp(col,float3(.44,.72,.78)*(.65+.56*grain),washMask*.84);'
 assert code.count(target)==1
 return code.replace(target,'''if(p.y>90. && p.z< -8.){
''' + exposure.replace('stackOffset=q-', 'stackOffset=p.xy-').replace('normalize(kA)', 'normalize(float2(.042,.166))') + '''
''' + delay + '''
 // The island runs at the sea's .67 rate. Fresh white water climbs
 // only the exposed face. The two sheltered film strips stay disabled.
 float stackPhase=dot(p.xy,float2(.042,.166))+(T*.67)*1.296+.20*sin(p.x*.059+.11*(T*.67))-phaseLag;
 float contactRise=smoothstep(.16,.95,sin(stackPhase-.26));
 float stackLevel=.43*sin(stackPhase)+.042*sin(2.*stackPhase-1.571)+.117*sin(dot(p.xy,float2(-.078,.257))+1.623*(T*.67));
 float reach=p.z+11.-stackLevel-.46*contactRise-.35*(warp-.5);
 float freshWash=(1.-smoothstep(-.19,.34,reach+.27*(grain-.5)))*(.21+.79*contactRise)*smoothstep(.2,.67,bubbles+.17*(grain-.5));
 float stackWash=.22*bubbles*(1.-smoothstep(-.14,.15,p.z+11.-.12*sin(stackPhase)));
 washMask=lerp(freshWash,stackWash,lee);
}
''' + target)
