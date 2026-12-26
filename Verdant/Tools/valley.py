"""One fluvial gap between terraced promontories. All skyline layers are geometry."""
def arc(name,x,y,z,r,h,a,b,n):
 m=batches[name]
 def row(k):return [m.point((x+r*cos(t),y+r*sin(t),z+k*h),(i/n,k)) for i in range(n+1) for t in [a+(b-a)*i/n]]
 l,u=row(0),row(1)
 for i in range(n):m.face(l[i],l[i+1],u[i+1],u[i])
leaf_rng = random.Random(134)
def tuft(x,y,z,r,h,mat=None,lower=0):
 b=batches[mat or choice(['Leaf','Shade','Lime','Leaf'])]
 seed=rand(0,6)
 detail=x*x+y*y<215**2 and -90<z<110
 z-=lower
 if detail:crown(x,y,z,r,h)
 rings=[]
 for j,(dz,w) in enumerate([(-.41,.53),(0,1),(.36,.77),(.5,.23)]):
  ring=[]
  for k in range(8):
   a=k*tau/8+seed+j*.27
   d=r*w*rand(.77,1.14)*(.61 if detail else 1.)
   ring.append(b.point((x+d*cos(a),y+d*sin(a),z+h*(dz+rand(-.09,.09))*(.64 if detail else 1.))))
  if j:b.connect(rings[-1],ring,True)
  else:b.face(*ring[::-1])
  rings.append(ring)
 b.face(*ring)

def tree(x,y,z,H):
 p=Vector((x,y,z));q=p+Vector((rand(-.15,.15)*H,0,H*.57))
 tube('Trunk',p,q,.043*H,.019*H,7)
 for k in range(6):
  a=2.4*k;d=H*rand(.08,.32)
  end=q+Vector((d*cos(a),d*sin(a),H*rand(.18,.43)))
  tube('Trunk',q,end,H*.018,H*.005,5)
  for j in range(4):
   tuft(*(end+Vector((H*.12*cos(j*1.6),H*.12*sin(j*1.6),H*rand(-.03,.05)))),H*rand(.118,.213),H*.173)
tree=tree_pass(tree)
def curtain_seed(x,y,z,L):
 b=batches[choice(['Shade','Leaf','Lime'])]
 w=rand(.04,.33)
 last=None
 for i in range(11):
  u=i/10;v=w*(1.03-u)*rand(.44,1.2)
  px=x+.109*sin(u*7)+.32*u;py=y+.122*cos(u*9)
  pair=[b.point((px+v*s*.52,py+s*v,z-L*u)) for s in (-1,1)]
  if last:b.face(*last,*pair[::-1])
  last=pair
def curtain(x,y,z,L):
 suppress(('Leaf','Shade','Lime'),curtain_seed,x,y,z,L)
 drape(x,y,z,L,.45)
def gardens(x,y,z,r,close):
 if close:
  deck(x,y,z,r)
  return
 round_column('Slab',x,y,z-2.3,.76*r,2.3,r,46)
 round_column('Core',x,y,z,r*.94,3.77,r*.962,46)
 round_column('Rib',x,y,z+3.77,r,.72,r,46)
 for k in range(38):
  a=k*tau/38
  if rand(0,1)<.56:arc(choice(['Amber','Ivory','Amber']),x,y,z+.95,r*.964,1.54,a,a+.127,3)
  tube('Rib',(x+r*.967*cos(a),y+r*.967*sin(a),z),(x+r*.967*cos(a),y+r*.967*sin(a),z+3.8),.145,n=5)
  if k%2==0:
   t=a+.35
   tube('Rib',(x+r*.27*cos(t),y+r*.27*sin(t),z-r*1.72),(x+r*.90*cos(a),y+r*.90*sin(a),z-1.2),.48,1.36,7)
 for k in range(44):
  a=tau*k/44
  x1=x+r*.935*cos(a);y1=y+r*.935*sin(a)
  tuft(x1,y1,z+4.65,rand(1,2.55),rand(1.5,4.4))
  if k%4==0:tree(x1,y1,z+4.3,rand(4.5,12.1))
  for j in range(6 if close else 2):
   t=a+rand(-.047,.047)
   curtain(x+r*1.01*cos(t),y+r*1.01*sin(t),z+4.67,rand(2,15))
source('spires.py')
source('precinct.py')
source('courts.py')
def tower(x,y,r,top,near):
 if x in (202,212,254,394,494,289,354,262,178,266):
  court_block(x,y,r,top,{202:3,212:1,254:2,394:4,494:1,289:0,354:2,262:4,178:1,266:3}[x])
  return
 if near and x in (318,488,600,375,263):
  residence(x,y,{318:1.,488:.83,600:.98,375:.76,263:.91}[x],top,{318:0,488:1,600:2,375:1,263:2}[x])
  return
 if near and top>30:
  habitat(x,y,r,top)
  return
 low=-355
 for k in range(7 if near else 4):
  a=k*2.4;d=0 if not k else r*rand(.28,.79)
  X=x+d*cos(a);Y=y+d*sin(a)
  R=r*(.63 if not k else rand(.202,.437));H=top-(rand(17,top+132) if k else 0)
  round_column('Core',X,Y,low,R*1.15,H-low,R,20)
  for i in range(8):
   t=i*tau/8
   tube('Rib',(X+R*1.14*cos(t),Y+R*1.14*sin(t),low),(X+R*cos(t),Y+R*sin(t),H+rand(0,8)),max(.38,.075*R),.042*R,6)
  for i in range(2):round_column('Rib',X+i*3,Y,H-1,.52,rand(9,39),.14,6)
  for j in range(0,int((H-low)/3.74),1 if near else 3):
   z=H-3.74*(j+1)
   rad=R*(1.01+.15*(H-z)/(H-low))
   if near and (j%6==2 or k==0):round_column('Rib',X,Y,z,rad*1.058,.81,n=20)
   for t in range(rng.randrange(6 if near else 3)):
    start=rand(1.78,5.41)
    arc(choice(['Amber','Ivory','Amber']),X,Y,z+1.26,rad*1.018,rand(.77,1.56),start,start+rand(.07,.47),3)
 if near:
  for k in range(3):
   t=3.14+k*1.45
   gardens(x+r*.66*cos(t),y+r*.66*sin(t),top-(.29+.295*k)*(top+202),r*.66,False)
tower=trim_hidden(tower)
for i in range(23):
 a=rand(-1.72,2.48);d=rand(830,2050)
 tower(d*cos(a),d*sin(a),rand(22,68),rand(-53,238),False)
for v in [(318,15,39,126),(488,144,27,178),(600,320,50,110),(375,338,29,121),(263,-134,40,101),(110,355,51,113),(202,95,22,-38),(212,-63,19,-58),(-78,261,46,97),(134,-291,33,176)]:
 tower(*v,True)
def crag(x,y,z,r,cut=0):
 # Keep the two western ridges below the line between the roof orchards.
 # Use the same displacement on the rock and its vegetation, tapering at depth.
 m=batches['Chasm'];prior=None
 for j in range(24):
  H=z-14*j
  row=[]
  for i in range(47):
   a=tau*i/47;d=r*(1+.095*sin(a*4)+.071*sin(a*11)+rand(-.037,.044)+.013*j)
   X=x+d*cos(a);Y=y+d*sin(a)
   notch=cut*(1-.037*j)*(1+.083*sin(4*a+.83)+.051*sin(7*a))
   row.append(m.point((X,Y,H+rand(-4,4)-notch)))
   if j<10 and rand(0,1)<.52:tuft(X,Y,H,rand(3,9),rand(4,13),'Shade',notch)
  if prior:m.connect(row,prior,False)
  else:m.face(*row)
  prior=row
rng.seed(41821)
for vals in [(74,-98,13,51,104),(127,-160,68,59,209),(25,95,-27,48),(91,153,24,67),(-64,63,11,47),(32,-92,-35,50),(231,-22,-145,91),(70,28,-167,63)]:
 crag(*vals)
for x,y,z,r in [(36,-33,-10,14),(80,-39,27,19),(28,55,6,16),(21,44,-24,13),(74,92,-9,21),(-19,30,-11,11),(79,-8,-62,18),(6,-21,-19,9),(25,12,-68,14)]:
 round_column('Rib',x,y,-321,.385*r,321+z,.258*r,20)
 gardens(x,y,z,r,True)
source('falls.py')
source('escarpment.py')
source('understory.py')
source('basin.py')
for x,y,z,w,h in [(133,-14,-48,180,27),(275,120,34,174,16),(165,54,-20,180,25),(100,0,-104,281,81),(154,-45,-39,122,43),(103,83,-14,90,29),(430,100,81,435,42),(231,7,-9,232,46)]:
 b=batches['Mist']
 b.face(*(b.point((x,y+w*i,z+h*j),((i+1)/2,(j+1)/2)) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]))
# Mid-distance neighbourhoods fill the low gap without closing the sky.
for vals in [(254,-49,23,43),(394,-110,34,96),(494,-3,25,48),(289,143,20,-27),(354,195,25,-3),(262,72,15,-49),(178,23,16,-61),(266,176,23,-45)]:
 tower(*vals,False)
for vals in [(54,-23,-19,11),(103,-46,13,17),(99,64,-14,14),(54,24,-49,16)]:
 x,y,z,r=vals
 round_column('Rib',x,y,-321,.385*r,321+z,.258*r,20)
 gardens(x,y,z,r,True)
# The ravine has a second inhabited ridge across the glass return.
tower(228,258,20,108,False)
crown_line(228,258,20,108)
# Groundcover fills the visible centre of the lower canopy.
for i in range(151):
 a=2.4*i;d=.73*math.sqrt(i)
 X=21+d*cos(a);Y=44+d*sin(a)
 crown(X,Y,-19.06,ar(.79,2.43),ar(.9,2.95))
 if i%26==0:orchard(X,Y,-19.5,ar(4.1,7.2))
source('airship.py')
# Sky enclosure covers the floor and high side views as well.
round_column('Sky',0,0,-2600,6400,5600,n=64)
