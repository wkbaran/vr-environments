"""Filtered duct and blade noise from electric lift fans. Run with Blender's numpy."""
import wave,math,runpy
from pathlib import Path
folder=Path(__file__).resolve().parents[1]/'Art/Airway'
# Source level, pitch ratio, distance onset and cut-off in metres, window low pass.
mix={'Saffron':(.144,1.,47,111,610),'Parcel':(.079,1.24,51,104,495),'Claret':(.134,.77,47,115,498)}
def save(path,data):
 import numpy as np
 with wave.open(str(path),'wb') as f:
  f.setframerate(48000);f.setnchannels(1 if data.ndim==1 else data.shape[1]);f.setsampwidth(2)
  f.writeframes(np.rint(np.clip(data,-1.,1.)*32767).astype('<i2').tobytes())
def render():
 import numpy as np
 rate=48000;length=8;N=length*rate
 rng=np.random.default_rng(9037)
 freq=np.fft.rfftfreq(N,1./rate)
 t=np.arange(N)/rate
 def band(center,width):
  x=np.fft.rfft(rng.normal(size=N))
  x*=np.exp(-.5*((freq-center)/width)**2)*np.minimum(freq/64.,1.)**3
  x=np.fft.irfft(x)
  return x/np.sqrt(np.mean(x*x))
 # Phase modulation and turbulent flow have an exact, sample-periodic wrap.
 wash=.47*band(119,60)+.195*band(228,89)+.077*band(409,130)
 rotor=np.zeros(N)
 for i,spin in enumerate([91.5,93.125,95.375,88.25]):
  phase=2*np.pi*t*spin+.28*np.sin(2*np.pi*(5+i)*t/length+i)+i
  rotor+=.104*np.sin(phase)+.079*np.sin(phase*2+.5)+.026*np.sin(phase*4+i)
 noise=wash+.55*band(93,10)+.14*band(186,11)+rotor
 noise*=1+.04*np.sin(2*np.pi*t/length)+.031*np.cos(6*np.pi*t/length)
 noise*=.17/np.sqrt(np.mean(noise**2))
 save(folder/'A_DuctedFan.wav',noise)
 print('source peak',float(max(abs(noise))))
if __name__=='__main__':render()
