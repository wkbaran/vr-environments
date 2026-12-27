"""Shared G16 corner cache for the original CoastNoise function."""

def cached_fbm(code):
 first=code.index(' float f(float2 x)')
 last=code.index('};',first)
 fbm=code[first:last].replace('float f(float2 x)','float f(Texture2D cells, SamplerState grid, float2 x)').replace('*n(', '*cached(cells,grid,')
 lookup=""" float cached(Texture2D cells, SamplerState grid, float2 p) {
  float2 a=frac(p); a=a*a*(3.-2.*a);
  float4 taps=cells.GatherRed(grid,(floor(p)+1025.)*(1./2048.));
  return lerp(lerp(taps.w,taps.z,a.x),lerp(taps.x,taps.y,a.x),a.y);
 }
"""
 assert fbm.count('*cached(')==4 and 'c.f(' in code
 return (code[:first]+lookup+fbm+code[last:]).replace('c.f(','c.f(SurfCorners,SurfCornersSampler,')


def water(code):
 return cached_fbm(code)

def canopy(code):
 # Use the original multi-octave weights for bark, broad colour and mottling.
 # Pores and veins remain procedural. Suppress detail smaller than a pixel.
 code=cached_fbm(code)
 for old,new in [
  ('float pores=(fine-.5)*(1.-smoothstep(.003,.018,length(dxL)));',
   'float pores=(fine-.5)*(1.-smoothstep(.003,.012,max(length(dxL),length(dyL))));'),
  ('float branches=(1-smoothstep', 'float branches=(1.-smoothstep(.13,.5,fwidth(arc)))*(1-smoothstep'),
  ('float wetGloss=pow(saturate(dot(H,n)),68.);',
   """// Broaden the reflection over tiny, curved blades while conserving its integrated brightness.
 float sharpness=lerp(38.,68.,1.-smoothstep(.035,.22,max(fwidth(UV.x),fwidth(UV.y))));
 float wetGloss=pow(saturate(dot(H,n)),sharpness)*((sharpness+1.)/69.);""")]:
  assert code.count(old)==1,old
  code=code.replace(old,new)
 return code
