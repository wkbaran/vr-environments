"""Late shift footsteps on the landing and a muffled latch. Baked mono, no recorded speech or music."""
from pathlib import Path
import wave, math, random, array, sys
rng=random.Random(171905)
rate=24000
pcm=array.array('h',[0])*(rate*117)
def thud(start,level,pitch,decay,crunch):
 slow=0.
 for j in range(int(rate*decay*9)):
  t=j/rate
  slow=.72*slow+.28*rng.uniform(-1,1)
  def ring(f):
   return math.sin(t*math.tau*f)
  v=(1-math.exp(-t*940))*math.exp(-t/decay)*(.43*ring(pitch)+.27*ring(pitch*2.14)+.09*ring(pitch*4.08)+crunch*slow)
  idx=int(start*rate)+j
  pcm[idx]=max(-32000,min(32000,pcm[idx]+int(32760*level*v)))
for start,n,direction in [(13.9,9,1),(78.3,12,-1)]:
 t=start
 for i in range(n):
  l=(i if direction==1 else n-i)/n
  level=(.025+.111*l)*rng.uniform(.86,1.14)
  thud(t,level,86+9*(i%2),.046,1.71)
  thud(t+.094,.56*level,169,.028,2.14)
  thud(t+.161,.14*level,346,.154,.69)
  t+=rng.uniform(.422,.548)
for t in [19.,76.8]:
 thud(t,.124,484,.026,1.78)
 thud(t+.114,.098,348,.047,1.97)
 thud(t+.77,.197,79,.108,1.39)
 thud(t+.793,.115,286,.034,1.34)
with wave.open(str(Path(__file__).resolve().parents[1]/'Art/A_LateShift.wav'),'wb') as f:
 f.setparams((1,2,rate,0,'NONE','NONE'))
 if sys.byteorder!='little':pcm.byteswap()
 f.writeframes(pcm.tobytes())
