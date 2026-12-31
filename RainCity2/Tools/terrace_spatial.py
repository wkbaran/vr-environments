"""Mono eave wash and quiet ducted fan loops for directional playback."""
import terrace_showers as b
import numpy as np
for side,duration in [('West',43),('East',59)]:
 b.start(duration)
 spray=.58*b.band(570,2410)+.43*b.band(1600,4940)+.16*b.band(3800,8300)
 rain=spray*b.swell([4,9,15,27],.23)+.48*b.drops(84,True)
 b.save('A_Eave'+side,rain,.057)
for name,speed,duration in [('Gold',103,17),('Pearl',117,19)]:
 b.start(duration)
 phase=2*np.pi*b.t/duration
 # Slightly different shaft speeds in the four lift pods, with air turbulence.
 sound=np.zeros(b.n)
 for i,delta in enumerate([-1.25,-.22,.49,1.8]):
  p=round((speed+delta)*duration)*phase+1.1*np.sin(phase*(6+i)+i)*np.sin(phase*2)+.22*np.sin(phase*18+i)
  sound+=(.27*np.sin(p)+.24*np.sin(2*p)+.1*np.sin(4*p)+.05*np.sin(7*p))*(.8+.2*np.sin(phase*(3+i)))
 wash=.87*b.band(88,251)+.48*b.band(220,510)+.32*b.band(425,1040)+.17*b.band(1200,3200)
 b.save('A_Fan'+name,(sound+wash)*b.swell([4,7,13],.085),.065)
