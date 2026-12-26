"""Bake a periodic storm cloud layer and its optical depth. Run with Blender Python."""
import numpy as np
from pathlib import Path
import struct
N=1024
gen=np.random.default_rng(738120)
def noise(lobes,falloff=2.06):
 q=np.fft.fftfreq(N)*N
 power=(lobes**2+q[:,None]**2+q[None,:]**2)**(-falloff*.5)
 power*=np.exp(-.000018*(q[:,None]**2+q[None,:]**2))
 v=np.fft.ifft2(np.fft.fft2(gen.normal(size=(N,N)))*power).real
 return ((v-v.mean())/v.std()).astype('f')
clip=lambda x:np.clip(x,0,1)
# Integrate short lines of sight through a turbulent slab. Overlapping heights
# cast soft shadows down and away from the diffuse high patch in the sky.
bulk=noise(3.4,2.24)
curl=noise(12,2.04)
whorl=noise(32,1.86)
detail=noise(74)
layers=[]
for i,z in enumerate(np.linspace(1,-1,24)):
 shape=bulk*.65+.51*np.roll(curl,round(20*z),0)+.26*np.roll(whorl,round(z*12),1)+.10*np.roll(detail,i,0)
 layers.append(clip((shape+1.33-z*z*2.33)*1.92))
shadow=0.
light=np.zeros_like(bulk)
depth=np.zeros_like(light)
for i,d in enumerate(layers):
 if i:shadow=np.roll(shadow,(2,4),(0,1))*.96
 shadow=shadow+d*.22
 a=1.-np.exp(-d*.16)
 light=light*(1.-a)+a*(.11+.88*np.exp(-shadow))
 depth=1-(1.-depth)*(1.-a)
tex=np.stack([clip(.49+.18*curl+.092*whorl+.031*detail),clip(light*1.92),depth],axis=-1)
folder=Path(__file__).resolve().parents[1]/'Saved/Exchange'
folder.mkdir(exist_ok=True,parents=True)
with (folder/'T_CloudDeck.tga').open('wb') as stream:
 stream.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,N,N,24,32))
 stream.write((tex*255+.5).astype('uint8').tobytes())
print('CLOUD DECK baked',N,tex.mean(axis=(0,1)))