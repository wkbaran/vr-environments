"""Two independent loopable surf beds, 48 kHz, no sampled music."""
from pathlib import Path
import numpy as np, wave
out=Path(__file__).parent/'Sources'
rate=48000
for name,period,seed,phase in [('A_Reef',61,438,.06),('A_Breakers',73,317,.45)]:
 g=np.random.default_rng(seed);n=period*rate;t=np.arange(n)/rate
 def bed(lo,hi):
  # Independent bands of Gaussian noise with smooth rolloffs, synthesized on a circle.
  freq=np.fft.rfftfreq(n,1/rate)
  gain=(1+(freq/hi)**4)**-.5*freq/np.sqrt(freq**2+lo**2)
  x=np.fft.irfft(gain*(g.normal(size=len(freq))+1j*g.normal(size=len(freq))))
  return x/x.std()
 def surge(t0,delay,attack,decay):
  u=(t-t0-delay)%period
  return (1-np.exp(-u/attack))**2*np.exp(-u/decay)
 low=np.zeros(n);mid=low.copy();mist=low.copy()
 for i in range(round(period/7.4)):
  pos=(i+phase+g.uniform(-.12,.12))*period/round(period/7.4)
  power=g.uniform(.58,1.1)
  low+=power*surge(pos,-1.5,.96,2.9)
  mid+=power*surge(pos,0,.31,2.2)
  for j in range(4):mist+=.47*power*surge(pos,g.uniform(.1,1.65),g.uniform(.16,.72),g.uniform(1.45,3.2))
 foam=bed(600,4900)*(.028+.31*mist)
 wash=bed(120,915)*(.127+.62*mid+.21*mist)
 roll=bed(39,170)*(.23+1.32*low+.31*mid)
 x=roll+wash+foam
 x=np.tanh(x*.25)*.77
 with wave.open(str(out/(name+'.wav')),'wb') as f:
  f.setparams((1,2,rate,n,'NONE','not compressed'))
  f.writeframes((x*32767).astype('<i2').tobytes())
 print(name,period,x.std(),abs(x).max(),abs(x[0]-x[-1]))

