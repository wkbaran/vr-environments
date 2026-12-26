def B(m,x,y,z,w,d,h,r=.006,e=.002):
 box(m,x,y,z,w,d,h,r,0,e,2)
def oval(m,x,y,z,a,b,c,power=1,fold=0):
 batch=batches[m]
 def f(q):return math.copysign(abs(q)**power,q)
 last=None
 for j in range(19):
  t=(j/18-.5)*3.06
  ring=[]
  for k in range(40):
   q=k*tau/40
   dx=a*f(cos(q)*cos(t));dy=b*f(sin(q)*cos(t))
   dz=c*f(sin(t))+fold*sin(7*q+2*t)*cos(t)**2
   if m=='Pillow':
    tuck=.0045*(.5+.5*cos(19*q+4*sin(7*q)+3*t))**4*math.exp(-2.9*abs(t))
    dx-=cos(q)*tuck;dy-=sin(q)*tuck
    dz-=.014*math.exp(-5*(dx*dx/a**2+dy*dy/b**2))*max(0.,sin(t))
   ring.append(batch.point((x+dx,y+dy,z+dz)))
  if last:batch.connect(last,ring)
  else:batch.face(*ring[::-1])
  last=ring
 batch.face(*last)
def export(o,key):
 bpy.context.view_layer.update()
 o.select_set(True)
 bpy.context.view_layer.objects.active=o
 assert list(bpy.context.selected_objects)==[o]
 assert bpy.ops.export_scene.fbx(filepath=str(out/('SM_'+key+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')=={'FINISHED'}
 o.select_set(False)
 o.data.calc_loop_triangles()
 stats[key]=dict(triangles=len(o.data.loop_triangles),size_m=list(o.dimensions))
def mark():return {k:len(b.v) for k,b in batches.items()}
def transform(first,f):
 for key,b in batches.items():
  for i in range(first[key],len(b.v)):
   x,y,z=b.v[i];X,Y,Z=f(x,-y,z)
   b.v[i]=X,-Y,Z
