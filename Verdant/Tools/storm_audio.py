"""Re-envelope the project's original local rain loops. Run with Python 3.10-3.12."""
import audioop,wave,runpy,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
weather=runpy.run_path(str(root/'Tools/storm_clock.py'))
period=weather['period']
folder=root/'Saved/Exchange/Showers'
folder.mkdir(exist_ok=True,parents=True)
for name,lag,response,side in [('BasinRain',-1.6,.77,0),('RainExterior',.11,1.,0),('CanopyRain',.58,.93,0),('EaveEast',2.6,.73,1),('EaveWest',3.4,.73,-1),('RunoffWest',5.6,.55,0)]:
 src=root/'Saved/SquallSources'/('A_'+name+'.wav')
 dest=folder/src.name
 with wave.open(str(src)) as f:
  channels,bits,rate,n=f.getparams()[:4]
  assert bits==2 and rate==48000
  pcm=f.readframes(n)
 # Blend the final seconds into the uninterrupted lead-in at the loop point.
 width=channels*2
 size=rate//100
 def chunk(i):
  offset=(i*size)%n*width
  return pcm[offset:offset+width*size]
 def amount(t):
  c,g=weather['field'](t-lag)
  if lag>1:g=(g+weather['field'](t-lag-2)[1])*.5
  pan=side*.188*math.sin((t*3/period)*2*math.pi-.8)
  return .98+response*(.63*(c-.53)+.48*(g-.54)+pan)
 peak=audioop.max(pcm,2)
 norm=min(1.,30000/max(1,peak*1.49))
 total=period*100
 with wave.open(str(dest),'wb') as f:
  f.setparams((channels,2,rate,0,'NONE','not compressed'))
  for i in range(total):
   v=chunk(i)
   if i>=total-460:
    a=(i-total+460)/460*math.pi*.5
    v=audioop.add(audioop.mul(v,2,math.cos(a)),audioop.mul(chunk(i-total),2,math.sin(a)),2)
   f.writeframesraw(audioop.mul(v,2,norm*amount(i/100)))
 print(name,channels,round(norm,3),[round(fn(amount(i/10) for i in range(period*10)),3) for fn in (min,max)])
