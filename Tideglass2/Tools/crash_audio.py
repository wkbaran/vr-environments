"""Render a phase-aligned loop of impacts at the first two offshore rocks."""
from pathlib import Path
import numpy as np,wave
from math import tau,pi,sin,hypot
sites=[(7.01,6.6),(10.7,8.85)]
speed=.67
rate=48000
period=tau/(1.296*speed)
n=round(rate*period*12)
rng=np.random.default_rng(7053)
def band(lo,hi):
 freq=np.fft.rfftfreq(n,1/rate)
 gain=freq/np.hypot(freq,lo)/np.sqrt(1+(freq/hi)**6)
 v=np.fft.irfft(gain*(rng.normal(size=len(freq))+1j*rng.normal(size=len(freq))),n)
 return v/v.std()
t=np.arange(rate*5)/rate
body=np.zeros(n);wash=body.copy();hiss=body.copy()
def swell(arr,start,gain,attack,release):
 offset=round(start*rate)
 arr[(np.arange(len(t))+offset)%n]+=gain*(1-np.exp(-t/attack))**2*np.exp(-t/release)
for j in range(12):
 for k,(x,y) in enumerate(sites[:2]):
  hit=(j*tau+pi/2-.042*x-.166*y)/1.296
  hit-=.2*sin(.059*x+.11*hit)/1.296
  hit/=speed
  hit+=hypot(hypot(x,y),12)/343+.065
  strength=(.76+.24*sin(2.094395*j+1.72*k))*(1 if k==0 else .52)
  swell(body,hit-.025,1.55*strength,.036,.41)
  swell(wash,hit,1.3*strength,.061,.78)
  for _ in range(11):
   swell(hiss,hit+rng.uniform(.012,.54),strength*rng.uniform(.06,.17),rng.uniform(.014,.11),rng.uniform(.52,1.57))
x=band(52,194)*(.033+.291*body)+band(161,1280)*(.022+.21*wash)+band(950,6850)*(.006+.126*hiss)
x=.9*np.tanh(x)
assert .045<x.std()<.26 and np.max(abs(x))<.91
print('RMS, peak, length',x.std(),np.max(abs(x)),len(x)/rate)
with wave.open(str(Path(__file__).parent/'../Art'/'A_Breakers.wav'),'wb') as f:
 f.setparams((1,2,rate,n,'NONE','not compressed'))
 f.writeframes((x*32767).astype('<i2').tobytes())
