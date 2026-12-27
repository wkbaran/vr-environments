"""Cross-sections in metres (shoreward advance, lift). From trough to rear.
Each column follows one surface parcel through the life of a breaker.
Quadratic splines round the lip without ringing or a dynamic array lookup.
"""
profiles = (
 # facePhase  -.60       -.48        -.36        -.24       -.12        .00        .12        .24       .36       .48      .60
 ((0,0),(.00,-.04),(.04,-.09),(.13,-.07),(.32,.09),(.37,.28),(.31,.25),(.19,.13),(.08,.06),(.03,.02),(0,0)), # gather
 ((0,0),(.02,-.07),(.10,-.227),(.34,-.07),(1.20,.53),(1.57,.85),(1.09,.61),(.53,.27),(.22,.12),(.06,.04),(0,0)), # stand
 ((0,0),(.04,-.12),(.12,-.37),(.36,-.13),(2.49,.86),(2.65,1.28),(1.28,.72),(.62,.32),(.28,.12),(.08,.04),(0,0)), # pitch
 ((0,0),(.04,-.22),(.09,-.48),(.42,-.05),(3.53,.46),(3.28,1.39),(1.46,.79),(.64,.34),(.29,.12),(.09,.04),(0,0)), # hook
 ((0,0),(.10,-.22),(.36,-.41),(.93,-.19),(4.02,-.24),(3.76,.89),(1.96,.58),(.91,.33),(.37,.16),(.12,.05),(0,0)), # land
 ((0,0),(.29,.03),(.77,.17),(1.33,.36),(1.74,.32),(1.74,.19),(1.43,.15),(.92,.12),(.46,.08),(.17,.03),(0,0)), # spread
)
# Narrower intervals shorten the violent part of the fold.
intervals=((21.,12.8),(12.8,9.4),(9.4,6.65),(6.65,5.3),(5.3,2.4))
def profile():
 assert len(profiles)==len(intervals)+1 and all(len(row)==11 for row in profiles)
 out=['''// Approximate distance from the moving crest, keeping the lip and
// foot in the same stage over a sloping shelf. Skew the break along its length.
float shelfStage=dist-4.85*facePhase/frequency+1.49*peelLine+1.34*(.5-setWave);
float2 rollShape=0.;
float knot=facePhase/.12+5.;''']
 for i,(far,near) in enumerate(intervals):
  out.append(f'float blend{i}=1.-smoothstep({near},{far},shelfStage);')
 for i,col in enumerate(zip(*profiles)):
  point='float2'+str(col[0])
  for j,v in enumerate(col[1:]):
   point=f'lerp({point},float2{v},blend{j})'
  out.append(f'''{{
 float r=abs(knot-{i}.);
 float l=max(0.,1.5-r);
 float weight=r<.5?.75-r*r:.5*l*l;
 rollShape+=weight*{point};
}}''')
 out.append('''rollShape*=rise*bar*(.59+.47*setWave);
float slide=rollShape.x;
float lipChurn=bar*rise*blend3*(1.-smoothstep(.18,.62,abs(facePhase+.16)));
float ripples=.63*sin(dot(q,float2(4.8,7.9))+clockSea*7.4)+.37*cos(dot(q,float2(-7.5,4.4))+clockSea*5.1);
float crestHeight=rollShape.y+.075*lipChurn*ripples;''')
 return '\n'.join(out)
