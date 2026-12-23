"""Original looped sound beds, each tone phase locked at the loop boundary."""
import numpy as np, wave
from scipy.signal import butter,sosfilt
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'Art'
sr=32000
rng=np.random.default_rng(319)
for bus,duration,peak in [('Engines',24,.19),('Air',31,.11),('Water',28,.19),('Music',120,.32)]:
 t=np.arange(sr*duration)/sr
 f=lambda hz:np.sin(2*np.pi*round(hz*duration)*t/duration)
 noise=lambda a,b:sosfilt(butter(3,[a,b],fs=sr,btype='band',output='sos'),rng.standard_normal(len(t)))
 y=0*t
 if bus=='Engines':
  y=(f(55)+.39*f(55.13)+.15*f(82.4)+.21*f(110)+.053*f(164.83))*(1+.04*f(.13))+noise(30,170)*3
 if bus=='Air': y=(noise(100,540)+noise(1300,4100)*.062)*(.9+.1*f(.097))
 if bus=='Water':
  y=noise(270,2600)*.08
  for i in range(500):
   n=int(sr*rng.uniform(.09,.31));a=np.arange(n)/sr;hz=rng.uniform(335,1800)
   y[(rng.integers(len(t))+np.arange(n))%len(t)]+=rng.uniform(.015,.17)*np.sin(2*np.pi*hz*a*(1+.17*a))*(1-np.exp(-a*360))*np.exp(-a*29)
 if bus=='Music':
  for i,chord in enumerate([[38,45,52,57,61,66],[35,42,50,57,62,66],[31,38,47,54,59,64],[33,40,50,57,59,64],[35,42,49,54,57,62],[31,38,45,54,59,62],[38,45,52,57,61,69],[33,40,47,52,59,64]]):
   a=np.arange(30*sr)/sr
   for j,m in enumerate(chord):
    hz=440*2**((m-69)/12)
    b=np.pi*2*hz*a
    tone=(np.sin(b+.26*np.sin(a*1.9))+.52*np.sin(b*1.0021)+.16*np.sin(b*2.001)+.028*np.sin(b*3.01))
    y[(int((i*15+j*.67)*sr)+np.arange(len(a)))%len(y)]+=tone*(np.sin(np.pi*a/30)**2)*(.82 if j<3 else .4)
 if bus!='Music':
  n=sr//3;y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n)
 with wave.open(str(out/('A_'+bus+'.wav')),'wb') as w:
  w.setparams((1,2,sr,len(t),'NONE','none'));w.writeframes(np.int16(y*(peak*32767/max(abs(y)))).tobytes())
 print(bus,duration)
