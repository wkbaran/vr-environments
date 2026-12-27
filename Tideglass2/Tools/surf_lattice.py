"""Run with NumPy. Bake just the four-octave noise's lattice, never a wave frame."""
import numpy as np
from sky_lattice import save_g16

def frac(x):
 return x-np.floor(x)

if __name__=='__main__':
 side=2048
 v=np.arange(-side//2,side//2,dtype=np.float32)
 # Mirror CoastNoise.h in floating point, with signed indices.
 x,y,z=frac(v*.1031),frac(v[:,None]*.1030),frac(v*.0973)
 d=x*(y+33.33)+y*(z+33.33)+z*(x+33.33)
 h=frac(((x+d)+(y+d))*(z+d))
 assert h.dtype==np.float32
 rows=np.rint(h*65535.).astype('>u2')
 save_g16('T_SurfCorners.png',(row.tobytes() for row in rows))
