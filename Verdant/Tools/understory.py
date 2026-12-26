"""Bifurcating umbrella trees and folded fan leaves along the near escarpment."""
bot=random.Random(18843)
fr=bot.uniform
def umbrella(x,y,z,H):
 stem=Vector((x,y,z));joint=stem+Vector((H*.12,-.09*H,H*.68))
 tube('Trunk',stem,joint,.046*H,.021*H,9)
 for k in range(11):
  a=2.4*k;rad=fr(.23,.61)*H
  p=joint+Vector((rad*.53*cos(a),rad*.53*sin(a),.105*H))
  high=joint+Vector((rad*cos(a),rad*sin(a),.35*H-.24*rad))
  tube('Trunk',joint,p,.018*H,.012*H,6)
  tube('Trunk',p,high,.012*H,.005*H,5)
  for i in range(6):
   t=i*2.4
   crown(*(high+Vector((.106*H*cos(t),.106*H*sin(t),fr(-.032,.048)*H))),H*.17,H*.119)
umbrella=tree_pass(umbrella)
def pandanus(x,y,z,H):
 for i in range(15):
  b=batches[bot.choice(['Lime','Leaf','Shade','Leaf'])]
  a=i*2.4;L=fr(.37,1.21)*H
  h=fr(.28,.82)*H
  prev=None
  for j in range(8):
   t=j/7
   w=.106*H*(.048+sin(pi*t)**.74)
   row=[b.point((x+L*t*cos(a)-s*w*sin(a),y+L*t*sin(a)+s*w*cos(a),
          z+h*sin(t*1.92)-.27*L*t*t+.33*abs(s)*w)) for s in (-1,0,1)]
   if prev:
    for k in range(2):b.face(prev[k],row[k],row[k+1],prev[k+1],smooth=True)
   prev=row
for x,y,z,H in [(33,-24,-5.5,11.3),(28,48,10.5,9.3),(25,36,-19.5,9.4),(67,59,9,8.4),(53,-17,-14.5,10.3),(5,-16,-14.5,7.8)]:
 umbrella(x,y,z,H)
for x,y,z,r in [(36,-33,-5.5,14),(28,55,10.5,16),(21,44,-19.5,13),(6,-21,-14.5,9),(-19,30,-6.5,11),(54,-23,-14.5,11)]:
 for j in range(17):
  a=j*2.4
  X=x+r*.96*cos(a);Y=y+r*.96*sin(a)
  pandanus(X,Y,z,fr(1.05,2.73))
  if j%2==0:
   spill(x+r*1.016*cos(a),y+r*1.016*sin(a),z+.43,fr(6,19),fr(.57,1.27))

# Rooted foliage on projecting stone beside the main fall.
for i in range(43):
 y=fr(43.8,49.9)
 x=fr(58.9,62.9)
 z=fr(-22,4)
 round_column('Chasm',x,y,z-11,1.24,11,fr(1.1,2.15),7)
 crown(x-.87,y,z+.4,fr(1.5,2.6),fr(2,5))
 if i%2==0:spill(x-2,y,z+.7,fr(4.3,11.6),fr(.38,1.04))
