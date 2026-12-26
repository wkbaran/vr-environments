"""Original branch atlas and folded foliage clusters for the ravine. Coordinates in metres."""
import numpy as np,struct
def atlas():
 # RGBA upper/lower tones, stem forks and asymmetric leaflets. TGA origin at lower left.
 gen=random.Random(55471)
 size=1024
 a=np.zeros((size*2,size*2,4),dtype=np.uint8)
 a[:,:,:3]=(28,53,33)
 def dab(x,y,w,h,angle,rgb,leaf=False):
  radius=int(max(w,h)*1.1)+2
  x0=max(0,int(x)-radius);y0=max(0,int(y)-radius)
  x1=min(size,int(x)+radius);y1=min(size,int(y)+radius)
  if min(x1-x0,y1-y0)<=0:return
  Y,X=np.ogrid[y0:y1,x0:x1];u=((X-x)*cos(angle)+(Y-y)*sin(angle))/w
  v=((Y-y)*cos(angle)-(X-x)*sin(angle))/h
  test=(abs(u)**(1.38 if leaf else 4)+v*v)<1
  color=(1.-.22*abs(v)+.19*u+.12*(abs(v)<.067)) if leaf else np.ones_like(u)
  window=img[y0:y1,x0:x1]
  window[test,:3]=np.clip(color[test,None]*np.array(rgb[::-1]),0,255)
  window[test,3]=255
 def stem(x,y,q,L,r):
  dab(x+.5*L*cos(q),y+.5*L*sin(q),L*.54,r,q,[51,55,31])
 for species in range(4):
  i=species%2;j=species//2
  img=a[j*size:(j+1)*size,i*size:(i+1)*size]
  f=gen.uniform
  vine=species==3
  for k in range(14 if not vine else 6):
   angle=pi/2+f(-1.15,1.15)*(1 if not vine else .46)
   x=f(447,573);y=f(4,64)
   L=f(300,784)*(1.-.47*abs(cos(angle)) if not vine else 1.04)
   if k==0:L=851;angle=pi/2
   stem(x,y,angle,L,6)
   for t in range(2,15):
    d=L*t/15
    b=angle+(-1)**t*f(.42,1.4)
    ox=x+d*cos(angle);oy=y+d*sin(angle)
    l=f(85,242)*(1.15-.46*t/15)*(.64 if vine else 1)
    stem(ox,oy,b,l,2.4)
    tint=f(.75,1.25)*(.63+.51*oy/900)
    for n in range(12):
     z=l*n/12;q=b+(-1)**n*f(.28,1.18)
     w=f(12,36)*(1.33 if species==1 else 1.0)
     px=ox+cos(b)*z+cos(q)*w*.80;py=oy+sin(b)*z+sin(q)*w*.80
     if not (w<px<size-w and 0<py<size-w):continue
     factor=tint*f(.62,1.44)
     rgb=np.array([(61,78,46,62)[species],(96,104,76,93)[species],(49,51,45,43)[species]])*factor
     dab(px,py,w,f(.29,.59)*w,q,rgb,True)
 path=out/'T_CloudForest.tga'
 path.write_bytes(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,2048,2048,32,8)+a.tobytes())
atlas()
plants=random.Random(1776)
plant_range=plants.uniform
def branch_fan(x,y,z,rad,height,q,style,tilt=0,bow=0):
 # Vertices at two folds maintain depth at oblique views. UV origin is top left.
 m=batches['Crown']
 row=None
 for t in [0,.48,1]:
  s=t*tilt+bow*sin(t*pi)
  X=x-s*sin(q);Y=y+s*cos(q)
  pts=[m.point((X+h*rad*cos(q),Y+h*rad*sin(q),z+height*t),
     ((style%2+.5+h*.492)*.5,1.-(style//2+.008+.984*t)*.5)) for h in (-1,1)]
  if row:m.face(*row,*pts[::-1])
  row=pts
def crown(x,y,z,r,h):
 q=plant_range(0,pi)
 for k in range(4 if x*x+y*y<90**2 else 3):
  q+=2.40
  branch_fan(x+r*.14*cos(q),y+r*.14*sin(q),z-h*plant_range(.39,.56),r*plant_range(.97,1.32),h*plant_range(.97,1.45),q,plants.randrange(3),r*plant_range(-.63,.63),r*.21)
def spill_seed(x,y,z,L,w,fringe=False):
 angle=plant_range(0,pi)
 for k in range(2):
  for j in range(max(1,math.ceil(L/3.1))):
   n=math.ceil(L/3.1);h=L/n
   q=angle+k*1.53+j*.23
   width=w*plant_range(.94,1.84)*(1-.55*j/n)
   if fringe:
    if j:continue
    h=.56+.115*L
   branch_fan(x+.13*sin(j),y+.12*cos(j),z-j*h,width,-h*1.12,q,3,.18,.16)


def spill(x,y,z,L,w,fringe=False):
 suppress(('Crown',),spill_seed,x,y,z,L,w,fringe)
 drape(x,y,z,L,w,fringe)
