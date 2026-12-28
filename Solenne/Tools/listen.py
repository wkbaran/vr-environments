"""Offline audition from the daybed using the three attached mono emitters. Does not include rain."""
from pathlib import Path
import numpy as np,runpy,wave
root=Path(__file__).resolve().parents[1]
fan=runpy.run_path(str(root/'Tools/rotor.py'))
air=runpy.run_path(str(root/'Tools/lanes.py'))
with wave.open(str(root/'Art/Airway/A_DuctedFan.wav'),'rb') as f:
 a=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)/32768.
t=np.arange(48000*14)/48000+.66
mix=np.zeros((len(t),2))
for i,(name,model,offset,r,rows) in enumerate(air['routes']):
 if name not in fan['mix']:continue
 gain,speed,inner,outer,cutoff=fan['mix'][name]
 sample=np.arange(0,16,.01)
 x,y,z=np.array([air['at'](i,s) for s in sample]).T-np.array([[-2.22],[-.58],[1.29]])
 strength=np.clip((outer-np.sqrt(x*x+y*y+z*z))/(outer-inner),0,1)*gain
 pan=np.clip((.956*y-.2924*x)/np.sqrt(x*x+y*y),-.99,.99)
 # Loop and pitch at playback rate, then approximate Unreal's window low-pass.
 phase=(t*48000*speed)%len(a)
 sig=np.interp(phase,np.arange(len(a)),a,period=len(a))
 freq=np.fft.rfftfreq(len(sig),1/48000)
 sig=np.fft.irfft(np.fft.rfft(sig)/(1+1j*freq/cutoff)**2)
 for ch,sign in enumerate([-1,1]):
  mix[:,ch]+=sig*np.interp(t,sample,strength*np.sqrt(.5+.5*sign*pan))
 print(name,float(strength.max()))
mix*=np.clip((t-.66)/.17,0.,1.)[:,None]*np.clip((14.46-t)/.27,0.,1.)[:,None]
print('native approximate peak',np.max(np.abs(mix)))
fan['save'](root/'Saved/FlybyStudy.wav',mix[:662400]*3.)
