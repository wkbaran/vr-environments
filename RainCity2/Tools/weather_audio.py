"""Original periodic 48 kHz sound beds. Run with NumPy, no recording inputs."""
from pathlib import Path
import numpy as np,wave,json
sr=48000
out=Path(__file__).parent/'nocturne_sources'
rng=np.random.default_rng(40776)
report={}
def normalized(x):
 return x/np.sqrt(np.mean(x*x))
def noise(lo,hi):
 # Shape noise in whole loop harmonics. Endpoints join at the same phase.
 f=np.fft.rfftfreq(n,1/sr)
 a=(rng.normal(size=len(f))+1j*rng.normal(size=len(f)))
 a*=np.minimum(1,f/lo)**2/(1+(f/hi)**4)
 return normalized(np.fft.irfft(a,n))
def sin(k,phase=0):
 return np.sin(t*(2*np.pi*k/seconds)+phase)
def save(name,x,rms):
 y=normalized(x)*rms
 assert abs(y).max()<.95
 with wave.open(str(out/(name+'.wav')),'wb') as w:
  w.setparams((y.shape[1],2,sr,0,'NONE','not compressed'))
  w.writeframes(np.round(32767*y).astype('<i2').tobytes())
 report[name]=dict(seconds=seconds,rms=float(np.mean(y*y)**.5),peak=float(abs(y).max()),wrap_step=float(np.max(abs(y[0]-y[-1]))))
 print(name,report[name])
seconds=37
n=sr*seconds;t=np.arange(n)/sr
# A low mixed gas hiss, wavering combustion and small, soft pressure changes.
bed=.49*noise(76,176)+.33*noise(170,421)+.14*noise(510,1020)+.067*noise(1300,3990)
fire=bed*(.83+.065*sin(17)+.054*sin(36,.45)+.047*sin(61,.82)+.056*noise(1,5))
for _ in range(184):
 i=rng.integers(n)
 b=np.arange(int(sr*rng.uniform(.08,.23)))
 u=b/sr
 pulse=np.sin(2*np.pi*u*rng.uniform(96,330)*np.exp(-4*u))
 env=(1-np.exp(-u*410))*np.exp(-u*rng.uniform(23,56))
 fire[(i+b)%n]+=rng.uniform(.14,.84)*env*(pulse+.13*rng.normal(size=len(b)))
save('A_BlueFlame',fire[:,None],.057)
seconds=59
n=sr*seconds;t=np.arange(n)/sr
# Common low wash, with independent leaves and passing gusts on either side.
wind=.52*noise(86,217)+.31*noise(181,480)
channels=[]
for side in [-1,1]:
 g=(.52+.21*sin(5,.34*side)+.14*sin(3,1.7)+.091*sin(11,.61*side)+.039*sin(21,side))
 rustle=.23*noise(520,1270)+.115*noise(1370,3320)+.042*noise(3500,6500)
 flurry=np.clip(.58+.13*noise(1,8)+.12*noise(4,21),.11,1)
 channels.append((wind+.32*noise(156,362)+.115*noise(410,780))*(.43+g)+rustle*flurry*(.35+g*g*3))
save('A_PalmAir',np.column_stack(channels),.048)
(out/'weather_audio.json').write_text(json.dumps(report,indent=2))
