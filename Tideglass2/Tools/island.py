from math import sin,cos
def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)))
 return t*t*(3-2*t)
def deform(v):
 x,y,z=v.x-82,-v.y-141,v.z+11
 rise=max(0,z)
 swell=1+.07*(1-smooth(.4,3.8,abs(z-1.25)))+.055*sin(.62*y+.33*x)
 X=x*2.27*swell-.19*min(rise,16)+.14*y*1.73*swell
 Y=y*1.73*swell+.43*sin(x*.73+.11*rise)
 shoulder=smooth(1,11,rise)
 h=min(0,z)*1.32+rise*1.18-5.3*smooth(10,22,rise)-1.65*shoulder
 h+=shoulder*(.29*x-.16*y+.44*sin(.78*x+.49*y))
 u=X*.956-Y*.293
 cap=max(1.25,16.9-.036*(u-4)**2+.38*sin(.74*u)+.25*sin(Y))
 h=min(h,cap)-max(0,3-abs(h-cap))**2/12+.13*rise
 return (39+X,-128-Y,h-11)
