"""Generate a periodic packed mask from scratch in Blender. R deposits, G runoff, B roughness."""
import struct
import numpy as np
from pathlib import Path
def generate(target):
 size=1024
 rng=np.random.default_rng(86731)
 x=np.fft.rfftfreq(size)*size
 y=np.fft.fftfreq(size)[:,None]*size
 def field(power,bias,stretch=1):
  k=np.fft.rfft2(rng.standard_normal((size,size)))
  w=(x*x+(y*stretch)**2+bias**2)**(-power*.5)
  a=np.fft.irfft2(k*w,s=(size,size))
  return (a-a.mean())/a.std()
 dust=field(1.52,3.2)
 pores=field(1.04,22.)
 drip=field(1.32,16.,6.7)
 out=np.stack([pores*.81+dust*.28,drip*.84+.28*dust+.18*pores,dust*.86+pores*.14],axis=2)
 target.parent.mkdir(exist_ok=True,parents=True)
 with target.open('wb') as fp:
  fp.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,size,size,24,32))
  fp.write(np.clip(out*57+128,0,255).astype(np.uint8).tobytes())
if __name__=='__main__':generate(Path(__file__).resolve().parents[1]/'Saved/Exchange/T_Patina.tga')
