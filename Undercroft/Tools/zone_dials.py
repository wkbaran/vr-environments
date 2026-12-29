"""Original two-zone rotary switches. Run with background Blender."""
from pathlib import Path
source_text=Path(__file__).with_name('galley.py').read_text(encoding='utf-8-sig')
exec(source_text[:source_text.index('def mug(')])
for k in ('HobBlack','HobRim','BayInk'):
 mats[k]=bpy.data.materials.new('NL_'+k)
 batches[k]=Batch(k)
for zone,y in enumerate((1.077,.945)):
 x=.224
 turned('HobRim',x,y,.9035,[(.026,0),(.026,.003),(.024,.004)],40)
 turned('HobBlack',x,y,.907,[(.021,0),(.022,.002),(.022,.014),(.020,.016),(.019,.0165)],40)
 for j in range(24):
  a=tau*j/24
  disc('HobBlack',x+.0218*cos(a),y+.0218*sin(a),.909,.0008,.011)
 b('BayInk',x-.011,y,.9235,.014,.002,.00035)
 for j in range(-10,11):
  a=j*tau/28
  t=mark()
  b('BayInk',-.031,0,.9041,.003 if j%2 else .006,.0013,.00028)
  transform(t,lambda X,Y,Z:(x+X*cos(a)-Y*sin(a),y+X*sin(a)+Y*cos(a),Z))
 for i in (0,1):
  py=y+.012*(.5-i)
  if i==zone:disc('BayInk',x+.034,py,.9041,.004,.0004)
  else:bead('BayInk',x+.034,py,.9044,.0035,.0006,20)
finish('ZoneDials')
