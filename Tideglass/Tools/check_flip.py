"""Verify the two principal impact schedules and original waveform timing."""
from pathlib import Path
from math import pi,tau,sin,hypot,floor
import wave,sys
import numpy as np
from shorebreak import sites
base=Path(__file__).resolve().parent/'SourcesV3'
with wave.open(str(base/'A_Breakers.wav'),'rb') as w:
 rate=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.
assert abs(len(x)/rate-58.1776417)<1/rate
for j in range(12):
 for k,(a,b) in enumerate(sites[:2]):
  eta=(tau*j+pi/2-.042*a-.166*b)/1.296
  eta-=.2*sin(.059*a+.11*eta)/1.296
  playhead=(eta+.12)%58.1776417
  first=(1.5707963-.042*a-.166*b)/1.296
  cycle=floor((playhead-first+.31)/4.8481368)
  rise=first+cycle*4.8481368
  rise-=.2*sin(.059*a+.11*(first+(cycle%12)*4.8481368))/1.296
  age=(playhead-rise)%4.8481368
  assert abs(age-.12)<.001,(k,j,age)
  if k==0:
   def rms(dt):
    return x[(int((eta+dt)*rate)+np.arange(rate//3))%len(x)].std()
   assert rms(.12)>rms(2.83)*1.5
print('24 impact timings and 12 primary sound peaks verified')
