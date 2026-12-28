"""Generate a city in depth. Absolute metres, the same axes as scene.py."""
from pathlib import Path
import runpy,json
p=Path(__file__).resolve().parents[2]/'AssetLibrary/Meridian'
src=(p/'lantern_city.py').read_text(encoding='utf-8-sig')
# Reuse the mesh helpers, glyph outlines and per-face UV writer.
exec(src[:src.index("exec(src)")].replace("p=Path(__file__).resolve().parent",""))
src=src.replace("materials.update(HazeA","materials.update(LED='f5ddd7',Bays='273349',Edge='aeb3e2',HazeA")
src=src.replace("root=Path(__file__).resolve().parent","root=p")
exec(src)
out=p.parents[1]/'Solenne/Art/Outlook'
out.mkdir(exist_ok=True)
src=(p/'lantern_city.py').read_text(encoding='utf-8-sig')
exec(src[src.index('def quad'):src.index('def mounting')])
target=runpy.run_path(str(p.parents[1]/'Solenne/Tools/survey.py'))['target']
r=random.Random(1116)
avoid=[]
for k,(loc,sc,yaw) in target.items():
 if k.startswith(('Triptych','Spire','Twins','Crown','TerraceTower','Rotunda','Oriel','Rialto','Exchange ','Crossing')):
  avoid.append((loc[0]/100,loc[1]/100,17 if not k.startswith(('Oriel','Twins','Crossing')) else 21))
def ring(X,Y,w,d,n,phase,dx=0,dy=0):
 if n==4:arr=[(-1,-1),(1,-1),(1,1),(-1,1)]
 elif n==10:arr=[(-1,-.68),(-.62,-1),(.75,-1),(1,-.47),(1,.55),(.54,1),(-.71,1),(-1,.54)]
 else:arr=[(cos(tau*(i+.5)/n),sin(tau*(i+.5)/n)) for i in range(n)]
 return [(X+dx+x*w*cos(phase)-y*d*sin(phase),Y+dy+y*d*cos(phase)+x*w*sin(phase)) for x,y in arr]
def hull(base,top,z,h,k,seed=0):
 b=batches[k];bottom=[];roof=[];u=0.
 for j,(x,y) in enumerate(base):
  nx,ny=base[(j+1)%len(base)]
  a,bx=top[j];c,e=top[(j+1)%len(base)]
  v=u+math.hypot(nx-x,ny-y)
  def pt(X,Y,Z,S):return b.point((X,Y,Z),(S*.01,Z*.01+seed))
  quad1=[pt(x,y,z,u),pt(nx,ny,z,v),pt(c,e,h,v),pt(a,bx,h,u)]
  b.face(*quad1);bottom.append(quad1[0]);roof.append(quad1[3]);u=v
 b.face(*bottom[::-1]);b.face(*roof)
def strip(loop,z,thick,k,gain=1.007):
 x=sum(a for a,b in loop)/len(loop);y=sum(b for a,b in loop)/len(loop)
 pts=[(x+(a-x)*gain,y+(b-y)*gain) for a,b in loop]
 hull(pts,pts,z,z+thick,k)
neon=['Azure','Violet','Jade','Dawn','Orchid','Ribbon','Amethyst','Cyan']
built=[]
def tower(X,Y,base,w,d,style,seq):
 stack=[];built.append(((X,Y,base,w,d,style,seq),stack))
 # A podium, several intersecting setbacks and a distinctive crown.
 z=-241.;phase=r.choice([0,0,0,.115,-.18,.32]);dx=dy=0.
 tone=neon[seq%8]; far=X>630
 levels=[
  [(4,1,-70),(8,.92,-32),(20,.84,0)],
  [(10,1,-64),(10,.93,-31),(4,.61,0)],
  [(8,1,-82),(4,.83,-36),(8,.73,-14),(6,.48,0)],
  [(4,1,-58),(4,.91,0)],
  [(18,.9,-77),(18,1,-52),(18,.77,-19),(18,.91,0)],
  [(6,1,-48),(6,.89,0)],
  [(10,1,-90),(10,.85,-28),(4,.56,0)],
  [(4,1,-79),(8,.91,-63),(4,.74,-17),(4,.58,0)]][style]
 if far:levels=levels[-2:]
 for ix,(n,scale,offset) in enumerate(levels):
  h=base+offset
  if h<z+4:continue
  if style in (3,7) and ix:dx+=w*.21;dy+=d*r.choice([-.28,.28])
  if style==6:phase+=.16
  lower=ring(X,Y,w*scale,d*scale,n,phase,dx,dy)
  f=.63 if style==5 and ix else (.81 if style==2 else 1.)
  upper=ring(X,Y,w*scale*f,d*scale*f,n,phase,dx,dy)
  stack.append((z,h,lower,upper))
  hull(lower,upper,z,h,'Bays',seq%97*.11)
  strip(upper,h-.92,1.07,'Edge',1.042)
  if ix==len(levels)-1 and seq%7 in (0,1,4):
   strip(upper,h-.82,.59 if far else .33,tone,1.058)
  if style in (2,4) and not far and ix==len(levels)-1 and seq%7==1:
   for j in range(1,2):strip(upper,h-.8-j*1.23,.21,tone,1.064)
  z=h
 if style==3:
  side=ring(X,Y,w*.41,d*.55,4,phase,-w*.52,-d*.57)
  hull(side,side,-237,base-21,'Bays',.72);strip(side,base-22,.41,'Edge',1.039)
 if not far and seq%4==1:
  for j in range(1+seq%3):
   x=X+dx+(j-1)*2.44;y=Y+dy+1.;h=r.uniform(7,27)
   round_column('Edge',x,y,z,.41,h,.112,n=6);round_column('Rose',x,y,z+h,.35,.76,n=6)
 if style in (0,4) and not far:
  loop=ring(X,Y,w*.59,d*.56,20,0)
  hull(loop,loop,z+.02,z+5.42,'Bays',1.79)
  strip(loop,z+5.4,.33,tone,1.05)
 avoid.append((X,Y,max(w,d)*1.17))
# Landmark profiles framing the gold crown. Towers paired with dedicated graphic signage.
sites=[(190,-74,33,16,13,0),(212,27,-4,15,14,3),(196,100,-38,13,12,2),(280,51,38,15,17,5),(303,219,87,18,19,4),(253,-18,12,13,12,7),(189,182,32,16,14,6),(285,-118,81,18,16,1),(246,242,-32,13,17,3),(372,65,91,14,18,3)]
for i,s in enumerate(sites):tower(*s,i+1)
for phase,(x0,x1,low,high,amount) in enumerate([(96,213,-173,-75,34),(217,458,-108,30,81),(460,824,-97,115,190),(826,1400,-42,198,310)]):
 count=0
 for attempt in range(amount*16):
  x=r.uniform(x0,x1);y=r.uniform(-.88,1.92)*x
  size=r.uniform(8,14) if phase<2 else r.uniform(11,21)
  if any((x-a)**2+(y-b)**2<(size*1.28+d+6)**2 for a,b,d in avoid):continue
  h=r.uniform(low,high)
  if phase>=2 and count%10==3:h+=r.uniform(52,131)
  if phase<=1 and -.17<y/x<.48:h-=20
  tower(x,y,h,size,size*r.uniform(.54,1.09),r.randrange(8),count+phase*51)
  count+=1
  if count==amount:break
 print('BLOCK',phase,count)
finish('Boulevard')
# Hardware and neon for individual towers. Work in the normal of the chosen face.
def position(mark,ox,oy,theta):
 for k,b in batches.items():
  for j in range(mark[k],len(b.v)):
   x,y,z=b.v[j]
   b.v[j]=(ox+x*cos(theta)+y*sin(theta),-oy-x*sin(theta)+y*cos(theta),z)
def start():return {k:len(b.v) for k,b in batches.items()}
def faceat(index,z):
 X,Y,_,_,_,_,_=built[index][0]
 layers=built[index][1]
 for z0,z1,base,top in layers:
  if z0<=z<z1:break
 t=max(0.,min(1.,(z-z0)/(z1-z0)))
 loop=[(a+(c-a)*t,b+(d-b)*t) for (a,b),(c,d) in zip(base,top)]
 def coord(k):
  x,y=loop[k-1];b,c=loop[k]
  h=math.hypot(b-x,c-y)
  n=((c-y)/h,(x-b)/h)
  return (x+b)*.5,(y+c)*.5,math.atan2(-n[1],-n[0]),h
 return max((coord(k) for k in range(len(loop))),key=lambda v:(cos(v[2])*X+sin(v[2])*Y))
for index in range(10):
 X,Y,base,w,d,style,seq=built[index][0]
 for z0,z1,lo,hi in built[index][1]:
  # Mullions and thin rain gutters, discontinuous runs of louvers and maintenance rails.
  for j,((x,y),(a,b)) in enumerate(zip(lo,hi)):
   if x*X+y*Y>X*X+Y*Y+600:continue
   def interp(z):
    t=(z-z0)/(z1-z0);return (x+(a-x)*t,y+(b-y)*t,z)
   tube('Edge',interp(z0),interp(z1),.20,n=5)
   if j%5==2 and z1>0 and index==6:
    tube(['Azure','Orchid','Ribbon'][index%3],interp(max(z0,z1-4)),interp(z1),.247,n=6)
  for m in range(1,int((z1-z0)/4.)):
   z=z1-m*4.
   if z< -112 or m%4 not in (0,1):continue
   t=(z-z0)/(z1-z0)
   loop=[(a+(c-a)*t,b+(e-b)*t) for (a,b),(c,e) in zip(lo,hi)]
   strip(loop,z,.29,'Edge',1.024)
   if m%8==0:
    strip(loop,z-1.18,.89,'Seal',1.014)
    strip(loop,z-.32,.12,['Warm','Lit','Dim'][index%3],1.03)
 for n in range(3):
  round_column('Edge',X,Y+n*1.65,base+.05,.286,3+n*2.44,.12,n=6)
 for num in range(8):
  zz=base-14-num*10.4
  ox,oy,ang,length=faceat(index,zz)
  mark=start()
  for j in range(4):
   block('Edge',-.38,0,zz+j*.482,1.1,length*.87,.181)
  block('Steel',-.16,0,zz-1.1,.86,length*.91,1.1)
  for j in range(7):
   block('Dim' if j%4 else 'Warm',-.64,length*(j-3)*.122,zz-.44,.22,length*.08,.16)
  position(mark,ox,oy,ang)
# Three-dimensional pylons. Offset the mount for curved or faceted glass.
# UV.x encodes the campaign, UV.y is continuous along the panel.
lights=[]
def screen(x,z,w,h,design):
 b=batches['LED'];row=[]
 for i,j in [(0,0),(0,1),(1,1),(1,0)]:
  row.append(b.point((x,(i-.5)*w,z+(j-.5)*h),(design*2+i,j)))
 b.face(*row)
def pylon(index,z,s,title,latin,tone,light,mode):
 ox,oy,ang,width=faceat(index,z)
 mark=start()
 extra={1:5.9,2:3.4,3:3.1,6:3.6,7:3.4}.get(index,.9)
 ox-=extra*cos(ang);oy-=extra*sin(ang)
 lights.append([ox-2.4*cos(ang),oy-2.4*sin(ang),z,ang,s,index])
 if index==1:
  lights[-1][4:]=[1.,11]
  block('Seal',-1.48,0,z-5.85,1.54,23.9,11.7)
  for j in (-1,1):
   for h in (z+3,z-3):
    tube('Steel',(-1.5,7*j,h),(4.+extra,7*j,h),.32,n=6)
    tube('Steel',(-1.5,7*j,h-2.),(3.+extra,7*j,h),.23,n=6)
  screen(-2.42,z,23.55,11.32,11)
  letters('Snow',-2.61,-5.,z+.7,10.4,2.22,'M I Z U')
  letters('Snow',-2.6,-5.3,z-1.72,8.5,.76,'S O U N D')
  aura('A',-2.91,0,z,42,24)
  position(mark,ox,oy,ang)
  return
 block('Seal',-1.48,0,z-16*s,1.54,9.32*s,32*s)
 for j in (-1,1):
  block('Edge',-2.3,4.6*s*j,z-16*s,.75,.49*s,32*s)
  block('Edge',-2.72,4.62*s*j,z-15.75*s,.15,.134*s,31.5*s)
  for q in range(4):
   h=z+s*(q*9-13.5)
   tube('Steel',(-1.5,2.47*s*j,h),(4.+extra,2.47*s*j,h),.34,n=6)
   tube('Steel',(-1.5,2.47*s*j,h-2.),(3.+extra,2.47*s*j,h),.21,n=6)
 screen(-2.42,z,8.79*s,31.41*s,index)
 if title:
  for j in range(len(title)):
   letters('Snow',-2.61,0,z+s*(7.24-6.79*j),5.32*s,5.56*s,title[j],True)
 else:
  letters('Snow',-2.63,0,z+10.9*s,6.8*s,1.04*s,'S T U D I O')
 letters('Snow',-2.78,0,z-11.15*s,6.71*s,1.39*s,latin)
 block('Snow',-2.64,0,z-13.73*s,.18,6.44*s,.28*s)
 aura(light,-2.91,0,z,36*s,63*s)
 aura(light,-3.,0,z,19*s,38*s)
 position(mark,ox,oy,ang)
for entry in [(0,-10,1.03,'夜光社','YAKO','Orchid','B',0),(1,-25,.87,'水音','MIZU','Azure','A',1),(2,-68,.86,'','HALO','Ribbon','C',2),(3,11,.72,'宵月','LUNA','Dawn','B',1),(6,-4,1.21,'星雲堂','NEBULA','Jade','A',0),(7,22,1.25,'霞色','KASUMI','Violet','D',1),(8,-63,1.14,'灯火','HIKARI','Ribbon','C',1),(9,61,.98,'','ION','Orchid','D',2)]:
 pylon(*entry)
# Small secondary lightboxes, rooftop restaurants and mechanical access crowns.
for index,z,s,title,tone,light in [(0,21,.94,'R O U X','Ribbon','C'),(2,-48,.86,'K I R I','Azure','A'),(4,49,1.3,'A L T A','Dawn','B'),(5,-11,1.,'N A M I','Jade','A'),(6,21,.91,'M O O N','Orchid','B'),(7,62,1.5,'O N Y X','Jade','A'),(8,-41,1.36,'P O R T','Violet','D'),(9,9,1.4,'V E L O','Azure','A')]:
 if index in (2,6,7):continue
 ox,oy,ang,width=faceat(index,z);mark=start()
 block('Seal',-.84,0,z-2.36*s,2.98,17.1*s,4.72*s)
 letters(tone,-2.43,0,z,15.*s,2.85*s,title)
 aura(light,-2.55,0,z,33*s,18*s)
 position(mark,ox,oy,ang)
# Additional LED media façades farther down the avenue.
for index,(_,layers) in enumerate(built):
 if index<10:continue
 X,Y,zt,w,d,style,seq=built[index][0]
 if X>870 or X<230 or zt< -78 or index%4!=0:continue
 z=zt-23.
 ox,oy,ang,width=faceat(index,z)
 mark=start()
 wide=index%3==1
 W,H=(w*1.36,8.8) if wide else (w*.75,26.)
 block('Edge',-1.8,0,z-H*.5-.45,4.2,W+.82,H+.9)
 screen(-3.98,z,W,H,index%11)
 aura('ABDC'[index%7%4],-4.2,0,z,W*2.2,H*2.6)
 position(mark,ox,oy,ang)
finish('Marquee')
(out/'sources.json').write_text(json.dumps(lights,indent=1))
(out/'district.json').write_text(json.dumps(stats,indent=1))
print(stats)
bpy.context.window.scene=scene
bpy.data.scenes.remove(bpy.data.scenes['Scene'])
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Outlook.blend'),compress=True)
