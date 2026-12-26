"""The pressure front repeats seamlessly. Wind shear and foliage flutter run independently."""
from math import sin,cos,pi
period=113
def field(t):
 a=t*2*pi/period
 c=.51+.23*cos(a*2-.63)+.145*sin(a*3+.68)+.088*cos(5*a-1.2)
 g=max(0,min(1,.33+.36*c+.253*sin(7*a+.58)+.19*cos(11*a-1.77)+.104*sin(19*a+.42)))
 return c,g
def gain(t):
 c,g=field(t)
 return 1.28-.57*c-.084*g
# Algebra shared with the sound envelopes and four daylight sources.
def storm(t):
 return """float frontAngle=("""+t+""")*.0556034098;
 float cover=.51+.23*cos(2.*frontAngle-.63)+.145*sin(3.*frontAngle+.68)+.088*cos(5.*frontAngle-1.2);
 float gust=saturate(.33+.36*cover+.253*sin(7.*frontAngle+.58)+.19*cos(11.*frontAngle-1.77)+.104*sin(19.*frontAngle+.42));
 float squall=saturate(.22+.48*cover+.38*gust);
 """
