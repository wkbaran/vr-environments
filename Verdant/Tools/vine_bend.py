"""Bend data for the shared vegetation batches. Coordinates in metres, amplitudes in cm."""
def vine_scale(z):
 # Saturate at the lowest gardens and the exposed upper decks.
 return 2.+min(1.,max(0.,(z+94.)/202.))

def wind_phase(p):
 return (.173*p.x+.397*p.y+.213*p.z)%1.

def tag_bend(m,start,weight,phase):
 # Assign one value to the entire ring, leaf or fan. Unmarked geometry stays fixed.
 if not hasattr(m,'bend'):m.bend={}
 for i in range(start,len(m.v)):m.bend[i]=(weight,phase)

def weighted_fan(weight,phase,*args):
 m=batches['Crown'];start=len(m.v)
 branch_fan(*args)
 tag_bend(m,start,weight,phase)

def write_bend(m,mesh):
 import numpy as np
 data=np.zeros((len(m.v),2),dtype='f')
 data[:,1]=1.
 for i,(weight,phase) in m.bend.items():
  assert 0<=weight<=55 and (0<=phase<=1 or 2<=phase<=3)
  data[i]=(weight,1.-phase)
 attr=mesh.uv_layers.new(name='VineBend',do_init=False)
 idx=np.empty(len(mesh.loops),dtype='i')
 mesh.loops.foreach_get('vertex_index',idx)
 attr.data.foreach_set('uv',data[idx].ravel())
 mesh.uv_layers.active_index=0
 print('VINE WIND',m.name,len(m.bend),len(data),float(data[:,0].max()))

class TreeWind:
 # UV1.y in [2,3] identifies wood and leaves on a tree. Vines use [0,1].
 # Every fork evaluates its shared node with the same position and tree seed.
 def __init__(self,base,height,radius):
  self.base=base
  self.height=height
  self.radius=radius
  self.phase=2.+wind_phase(base)
  self.limit=min(44.,2.54*height+.86*radius)
  assert self.flex(base)==0
 def flex(self,p):
  d=p-self.base
  top=max(0.,min(1.,(d.z/self.height-.145)/.855))
  outer=min(1.,math.hypot(d.x,d.y)/self.radius)
  return self.limit*top**1.68*(.57+.43*outer**1.4)
 def wood(self,nodes,*args):
  limb(nodes,*args,bend=([self.flex(p) for p in nodes],self.phase))
 def spray(self,tip,*args):
  weighted_fan(self.flex(tip),self.phase,*args)
