"""In isolated Blender, load Art/Verdant.blend and run after the exterior export.
Read only the authored glazing and structure. The result is a sparse light list in UE metres.
"""
import bpy, math, struct, numpy as np
from math import floor, ceil, sin, atan2, hypot, tau
from mathutils import Vector
from pathlib import Path
from collections import Counter, defaultdict
from itertools import product
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Exchange'
out.mkdir(exist_ok=True,parents=True)
ob={o.name[3:]:o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('SM_')}
assert all(k in ob for k in ('Atrium','CrownLight','Suite','Core'))
rooms=[]
eye=Vector((-.5,0,1.3))
def accept(k,p,n,w,h,power,cool=0.,cycle=0.,address=None):
 x,y,z=p
 if not (-18<x<528 and -267<y<267 and -132<z<132):return
 # Skip rear faces and rooms buried in a neighbouring wing. Preserve partial
 # views under overhangs by testing just the actual wall and core geometry.
 if n.x*x+n.y*y>hypot(x,y)*.19:return
 start=Vector((x+.22*n.x,-y-.22*n.y,z))
 v=eye-start
 for key in ('Atrium','Core'):
  if ob[key].ray_cast(start,v.normalized(),distance=v.length-.3)[0]:return
 rooms.append((k,x,y,z,atan2(n.y,n.x),min(w,5.),min(h,3.1),power,cool,cycle,address))

def frac(x):return float(x)-floor(x)
def sm(a,b,v):
 t=max(0.,min(1.,(v-a)/(b-a)))
 return t*t*(3.-2.*t)
def hsh(v,scale):
 return frac(np.float32(sin(float(np.float32(v))))*np.float32(scale))
def panels(k):
 m=ob[k].data
 uv=m.uv_layers.active.data
 for f in m.polygons:
  if len(f.vertices)!=4:continue
  if k=='CrownLight' and not 5.9<uv[f.loop_start].uv.x<7.1:continue
  pts=[]
  for i,j in zip(f.vertices,f.loop_indices):
   x,y,z=m.vertices[i].co
   u,v=uv[j].uv
   pts.append((z,u,1.-v,Vector((x,-y,z))))
  lo,hi=sorted(pts)[:2],sorted(pts)[2:]
  a,b=sorted(lo,key=lambda t:t[1])
  c,d=sorted(hi,key=lambda t:t[1])
  if a[0]+.5>c[0] or a[1]+.0001>b[1]:continue
  n=f.normal.copy();n.y=-n.y;n.z=0;n.normalize()
  yield a,b,c,d,n

# Suite arcs use a continuous 0..1 coordinate across several coplanar strips.
for k in ('Suite','CrownLight'):
 for a,b,c,d,n in panels(k):
  if k=='Suite' and not a[1]<=.5<b[1]:continue
  t=(.5-(a[1]%1))/(b[1]-a[1]) if k=='Suite' else .5
  p=a[3].lerp(b[3],t).lerp(c[3].lerp(d[3],t),.5)
  w=(b[3]-a[3]).length/(b[1]-a[1])
  if k=='Suite':
   seed=np.float32(floor(p.x*.032)*22.27+floor(p.y*.032)*7.74+floor(p.z*.032)*2.14)
   r=frac(hsh(seed,173.314)+p.z*.002)
   # Average across the drapes and the ceiling wash in M_Suite.
   power=(.093+.58*r)*(.93-.21*r*r)*(1.-.37*sm(.67,.72,r))
   accept(k,p,n,w,c[0]-a[0],power,sm(.81,.99,r))
  else:accept(k,p,n,w,c[0]-a[0],.435)
# Evaluate M_Atrium at each apartment centre. UV data is stored as (U,1-V)
# in Blender. Side panels use the same 3.74 m storey even on stepped roofs.
for a,b,c,d,n in panels('Atrium'):
 if c[0]<-133 or a[0]>133 or a[2]>=c[2]:continue
 du=b[1]-a[1];dv=c[2]-a[2]
 for row in range(ceil(a[2]-.5),ceil(c[2]-.5)):
  v=(row+.5-a[2])/dv
  left=a[3].lerp(c[3],v);right=b[3].lerp(d[3],v)
  if abs(left.z)>133:continue
  for col in range(ceil(a[1]-.5),ceil(b[1]-.5)):
   u=(col+.5-a[1])/du
   p=left.lerp(right,u)
   group=floor((col+.5)*.46)+row*71+floor(p.x*.018)*27+floor(p.y*.018)*13
   seed=hsh(np.float32(group)*np.float32(1.298),3431.)
   if seed<=.812:continue
   apart=hsh(np.float32(73.21)*np.float32(col)+np.float32(91.11)*np.float32(group),472.31)
   occupied=sm(.811,.963,seed)*(.27+.73*sm(.31,.71,apart))
   bank=sm(.21,.52,hsh(floor(row/4)*11.3+73.,172.67))
   power=occupied*(.38+.53*seed)*(.2+.8*bank)*.72
   if power<.047:continue
   resident=hsh(np.float32(group)*np.float32(5.64)+np.float32(17.2),234.78)
   accept('Atrium',p,n,.69*(right-left).length/du,.5*(c[0]-a[0])/dv,power,float(seed>=.982),resident if resident>=.75 else 0,(group,col,row))
# A small court can repeat a trim bay when two run starts coincide.
# Filter those identical emitters without changing the architecture.
rooms=list(dict.fromkeys(rooms))
print('ROOMS',Counter(r[0] for r in rooms),'CYCLING',sum(bool(r[-2]) for r in rooms))

# Each 18 m block contains a 6x6x6 page of 3 m cells. Only allocate occupied pages.
# The first 16k texels form the page directory. RGB encodes offsets, A is list length.
pages=defaultdict(lambda:defaultdict(list))
for k,x,y,z,angle,w,h,power,cool,cycle,address in rooms:
 nx=math.cos(angle);ny=math.sin(angle)
 depth=3.7 if k!='Atrium' else 2.9
 side=w*.5+1.65
 half=h*.5
 below=1.45 if k=='Atrium' else .9
 margin=ceil(hypot(side,depth)+.12)
 for i,j,l in product(range(floor((x-margin)/3),floor((x+margin)/3)+1),
                      range(floor((y-margin)/3),floor((y+margin)/3)+1),
                      range(floor((z-half-below)/3),floor((z+half+.53)/3)+1)):
  dx,dy,dz=x-3*i-1.5,y-3*j-1.5,z-3*l-1.5
  pad=1.5*(abs(nx)+abs(ny))+.12
  along=-dx*nx-dy*ny
  across=abs(dx*ny-dy*nx)
  if along<-.16-pad or along>depth+pad or across>side+pad:continue
  a,b,c=i//6+2,j//6+16,l//6+8
  assert 0<=a<32 and 0<=b<32 and 0<=c<16
  cell=i%6+6*(j%6)+36*(l%6)
  # World-aligned 6.25 cm lattice for continuous light at cell boundaries.
  pos=[128+round(delta*16) for delta in (dx,dy,dz)]
  shape=[round(127*n)+128 for n in (nx,ny)]+[round(w*40),round(h*40)]
  if address is None:colour=[round(power*255),round(cool*255),0,255]
  else:
   group,col,row=address
   assert -16384<=group<16384
   colour=[col+64,row+128,(group+16384)%256,(group+16384)//256]
  pages[a+32*b+1024*c][cell].append((pos+[round(depth*40)],shape,colour))

base=16384+216*len(pages)
end=base+3*sum(len(v) for p in pages.values() for v in p.values())
print('WINDOW CELLS',len(pages),base,end,Counter(len(v) for p in pages.values() for v in p.values()))
height=1<<max(0,((end-1)//1024).bit_length())
assert height<=2048
pixels=bytearray(1024*height*4)
def write(offset,r,g,b,a):
 pixels[offset*4:offset*4+4]=bytes((b,g,r,a))
def pointer(at,ptr,size):
 write(at,ptr&255,(ptr>>8)&255,ptr>>16,size)
for j,(idx,page) in enumerate(sorted(pages.items())):
 offset=16384+j*216
 pointer(idx,offset,1)
 for c,items in sorted(page.items()):
  pointer(offset+c,base,len(items))
  for row in items:
   for data in row:
    write(base,*data);base+=1
assert base==end
(out/'T_WindowGrid.tga').write_bytes(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,1024,height,32,40)+pixels)
