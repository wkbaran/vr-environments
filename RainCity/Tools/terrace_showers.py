"""Original loopable terrace weather stems. Offline NumPy synthesis at 48 kHz."""
from pathlib import Path
import json,wave
import numpy as np
sr=48000
root=Path(__file__).parent/'nocturne_sources'
rng=np.random.default_rng(312025)
report={}
def start(seconds):
 global n,t,hz
 n=seconds*sr
 t=np.arange(n)/sr
 hz=np.fft.rfftfreq(n,1/sr)
def norm(a):return a/np.sqrt(np.mean(a*a))
def band(lo,hi):
 z=rng.normal(size=len(hz))+1j*rng.normal(size=len(hz))
 # Butterworth-like skirts, generated on loop harmonics.
 return norm(np.fft.irfft(z*np.minimum(1,hz/lo)**2/(1+(hz/hi)**4),n))
def swell(steps,depth):
 a=2*np.pi*t*sr/n
 v=sum(np.sin(a*k+rng.uniform(0,6.283))*rng.uniform(.65,1) for k in steps)
 return 1+depth*np.tanh(v*.54)
def save(name,y,rms):
 y=norm(y)*rms
 peak=np.max(np.abs(y))
 if peak>.86:y*=.86/peak
 assert np.max(abs(y[0]-y[-1]))<.45
 with wave.open(str(root/(name+'.wav')),'wb') as w:
  w.setparams((1 if y.ndim==1 else y.shape[1],2,sr,0,'NONE','not compressed'))
  w.writeframes(np.round(32767*y).astype('<i2').tobytes())
 sec=np.sqrt(np.mean(y.reshape(n//sr,-1)**2,axis=1))
 report[name]=dict(duration=n/sr,peak=float(abs(y).max()),rms=float(np.mean(y*y)**.5),range_db=float(20*np.log10(max(sec)/min(sec))))
 print(name,report[name],flush=True)
def drops(rate,roof):
 # Individual impacts excite short, damped resonances. Clusters wrap around the seam.
 a=np.zeros(n)
 activity=swell([3,7,11,19,33],.78)*swell([39,57,91],.57)
 starts=rng.integers(0,n,int(rate*n/sr*3))
 starts=starts[rng.random(len(starts))*3<activity[starts]]
 for i in starts:
  heavy=rng.random()<(.076 if roof else .23)
  size=rng.uniform(.6,1.3)*(1.64 if heavy else 1)
  tau=rng.uniform(.004,.013)*size
  s=np.arange(int(6*sr*tau))
  u=s/sr; env=(1-np.exp(-u*4100))*np.exp(-u/tau)
  raw=rng.standard_normal(len(u))
  f=rng.uniform(580,1950)/size
  if roof:
   # Dry membrane taps above the listener, with a softer wood resonance.
   body=np.sin(6.283*u*f)*.52+np.sin(6.283*u*(374+rng.uniform(-55,60)))*.31
   x=body+.87*np.convolve(raw,[.23,.37,.27,.13],mode='same')
  else:
   # Rising bubble resonance, splashes and occasional short strings of runoff.
   phase=6.283*u*f*(1+.09*u/tau)
   x=.75*np.sin(phase)+.23*np.sin(phase*1.46)+.64*np.convolve(raw,[.16,.35,.33,.16],mode='same')
   if heavy:
    a[(i+s+int(sr*rng.uniform(.041,.128)))%n]+=.4*x*env
  a[(i+s)%n]+=x*env*size**1.3*rng.uniform(.35,1)
 return np.tanh(norm(a)*.24)
if __name__=='__main__':
 start(67)
 common=band(310,1650)*.52
 wash=swell([2,4,9],.17)
 sides=[]
 for side in range(2):
  soft=common+.72*band(390,2750)
  spray=.48*band(2300,6900)+.14*band(5400,9600)
  sides.append(wash*(soft*swell([6,13,24],.13)+spray*swell([3,7,12,21],.36)))
 save('A_BasinRain',np.column_stack(sides),.066)
 start(47)
 roof=drops(230,True)+(.083*band(710,3760)+.041*band(1800,6250))*swell([3,9,21],.38)
 save('A_CanopyRain',roof,.046)
 for seconds,side in [(41,'West'),(53,'East')]:
  start(seconds)
  flow=swell([3,6,17,28],.45)
  trickle=(.07*band(480,1300)+.052*band(1600,4200))*flow
  save('A_Runoff'+side,drops(26,False)+trickle,.045)
 start(71)
 low=.64*band(76,203)+.31*band(167,418)
 gust=swell([4,7,13,22],.29)
 sides=[]
 for side in range(2):
  air=low+.23*band(158,395)+.15*band(330,930)
  leaves=.26*band(740,1900)+.11*band(1800,3960)+.065*band(3750,7600)
  flicker=np.clip(.84+.26*band(1,8)+.1*band(4,26),.13,1.48)
  sides.append(air*gust+leaves*flicker*gust**2*swell([9,15,26,49],.68))
 save('A_TerraceAir',np.column_stack(sides),.047)
 (root/'terrace_showers.json').write_text(json.dumps(report,indent=2))
