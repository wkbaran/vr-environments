"""Original periodic mono water noise. Use Blender Python with NumPy, no samples.
The two SoundWave basenames select the existing valley and runoff mixer buses.
"""
import numpy as np
from pathlib import Path
import wave
base=Path(__file__).resolve().parents[1]/'Saved/Exchange/Falls'
base.mkdir(exist_ok=True,parents=True)
def water(name,seconds,seed,impact):
 rng=np.random.default_rng(seed)
 rate=32000
 count=rate*seconds
 hz=np.fft.rfftfreq(count,1/rate)
 t=np.arange(count)/count
 def bed(lo,hi):
  envelope=(hz/lo)**2/(1+(hz/lo)**2)/(1+(hz/hi)**2)
  x=np.fft.irfft((rng.normal(size=len(hz))+1j*rng.normal(size=len(hz)))*envelope)
  return x/x.std()
 def surge(cycles):
  return sum(np.cos(2*np.pi*i*t+rng.uniform(0,6.28)) for i in cycles)/len(cycles)
 # Roar, foam and aerated hiss have independent fluctuations. Periodic
 # envelopes and FFT bins keep the end-to-start join continuous.
 y=bed(43,237)*(.64+.14*surge([4,7,11]))+bed(158,959)*(.36+.12*surge([5,9,21]))
 y+=bed(916,4200)*(.13+.045*surge([3,17,39]))
 if impact:
  y=y*.66+bed(534,2295)*(.45+.21*surge([13,16,27,47]))+bed(2450,6560)*(.18+.12*surge([14,22,39,78]))
 pcm=np.round(y*(.134/y.std())*32767).clip(-32766,32766).astype('<i2')
 with wave.open(str(base/(name+'.wav')),'wb') as w:
  w.setparams((1,2,rate,0,'NONE','not compressed'))
  w.writeframes(pcm.tobytes())
 print('Verdant falls',name,seconds,'s peak',max(abs(pcm)),'join',abs(int(pcm[-1])-int(pcm[0])))
water('A_BasinRain',31,88421,False)
water('A_RunoffWest',23,3412,True)
