"""Pack airborne FLIP point densities into three depth slices of a linear 8x8 atlas."""
import numpy as np,struct,zlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
base=root/'Saved/FluidLab/Impact'
atlas=np.zeros((2048,2048,3),dtype=np.uint8)
for i in range(64):
 xyz=np.fromfile(base/f'f{i:03d}_0.bin','<f4').reshape(-1,3)
 x,y,z=xyz.T
 # Discard the feed jet, residual pool and particles outside the impact volume.
 valid=(z>136)&(z<557)&(x>-139)&(x<426)&(abs(y)<240)
 x,y,z=x[valid],y[valid],z[valid]
 u=((.68*x+.73*y+250)*.41).astype(int)
 v=((559-z)*.595).astype(int)
 layers=np.clip(((.73*x-.68*y+85)/76).astype(int),0,2)
 density=np.zeros((256,256,3))
 np.add.at(density,(v.clip(0,255),u.clip(0,255),layers),np.clip((z-136)/51,0,1))
 def blur(a):
  for k in [0,1]:a=(2*a+np.roll(a,1,k)+np.roll(a,-1,k))*.25
  return a
 dense=blur(blur(density));soft=dense
 for j in range(19):soft=blur(soft)
 edge=np.minimum(np.arange(256),np.arange(255,-1,-1)).clip(0,10)/10
 value=(1-np.exp(-1.86*dense-.85*soft))*edge[:,None,None]*edge[None,:,None]
 value*=np.clip((i-8)/7,0,1)*np.clip((62-i)/17,0,1)
 atlas[(i//8)*256:(i//8+1)*256,(i%8)*256:(i%8+1)*256]=(255*value).astype('u1')
 if i%6==0:print(i,len(x),round(value.sum()))
def chunk(kind,data):
 return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
assert all(atlas.sum(axis=(0,1))>100000)
data=b''.join(bytes([0])+line.tobytes() for line in atlas)
(root/'Tools/SourcesV3/T_FLIPBreak.png').write_bytes(bytes.fromhex('89504e470d0a1a0a')+chunk(b'IHDR',struct.pack('>IIBBBBB',2048,2048,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(data))+chunk(b'IEND',b''))
