"""Bake diffuse transfer from warm millwork and cold window patches into G/B of the contact atlas.
Run after bake_signal.py on the same aggregate. All visibility queries use the actual room meshes.
"""
from pathlib import Path
p=Path(__file__).resolve().parent
src=(p/'bake_signal.py').read_text(encoding='utf-8-sig')
exec(src[:src.index('atlas=np.ones')])
imagepath=root/'Art/Maps/T_Signal_A.png'
im=bpy.data.images.load(str(imagepath),check_existing=False)
im.colorspace_settings.name='Non-Color'
data=np.empty(1024*1024*4,dtype=np.float32)
im.pixels.foreach_get(data);atlas=data.reshape((1024,1024,4))[::-1]
atlas[:,:,1:3]=0
# Patch centres are just inside each reflective surface. Last value is relative incident flux.
warm=[(-1.55,1.67,1.04,.85),(-2.36,1.76,1.53,.45),(-3.12,1.76,2.10,.64),(-4.,-1.85,1.11,.75),
 (-3.94,-.49,1.45,.66),(-3.99,.21,2.17,.56),(-1.83,-2.72,1.46,.66),(-3.34,1.11,2.15,.77)]
warm+=[(-2.50,v,1.09,.44) for v in (-1.41,-.98,-.54,-.12,.27)]
cool=[(-.04,y,z,.54 if z>1.5 else .31) for y in (-2.38,-1.44,-.38,.61,1.61) for z in (.81,1.91)]
cool+=[(-.62,1.92,1.24,.46),(-.32,1.89,2.1,.37)]
sources=[[(Vector(v[:3]),v[3]) for v in group] for group in (warm,cool)]
def bake(ch,axis,sign,height,a,b,w,h,u,v,n,m,*rest):
 i='xyz'.index(axis);j,k=[x for x in range(3) if x!=i]
 pos=Vector((0,0,0));pos[i]=height*.01+sign*.005
 ny,nx=max(4,m//5),max(4,n//5)
 arr=np.zeros((ny,nx,2),np.float32)
 for iy in range(ny):
  pos[k]=(b+(iy+.5)*h/ny)*.01
  for ix in range(nx):
   pos[j]=(a+(ix+.5)*w/nx)*.01
   for channel,group in enumerate(sources):
    energy=0.
    for patch,power in group:
     ray=patch-pos;d=ray.length
     if ray[i]*sign<=0 or d<.009:continue
     ray.normalize()
     if tree.ray_cast(pos,ray,d-.008)[0] is None:
      energy+=power*ray[i]*sign/(.29+d*d)
    arr[iy,ix,channel]=1.-math.exp(-energy*.75)
 for _ in range(2):
  B=np.pad(arr,((1,1),(1,1),(0,0)),'edge')
  arr=(B[:-2,1:-1]+B[2:,1:-1]+B[1:-1,:-2]+B[1:-1,2:]+arr*4.)*.125
 for channel in range(2):
  rows=np.array([np.interp((np.arange(n)+.5)*nx/n-.5,np.arange(nx),row) for row in arr[:,:,channel]])
  values=np.array([np.interp((np.arange(m)+.5)*ny/m-.5,np.arange(ny),col) for col in rows.T]).T
  atlas[v-2:v+m+2,u-2:u+n+2,channel+1]=np.pad(values,2,'edge')
 print(ch,axis,height,arr.mean((0,1)),flush=True)
exec(src[src.index("bake('Stone','z'"):src.index('img=bpy.data.images.new')])
assert atlas[:,:,0].min()<.5 and atlas[:,:,1].max()>.5 and atlas[:,:,2].max()>.5
im.pixels.foreach_set(data);im.file_format='PNG';im.save()
print('DUSK BAKE OK',flush=True)
