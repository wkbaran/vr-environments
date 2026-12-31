class Batch:
 def __init__(self,name):self.name=name;self.v=[];self.faces=[];self.uv=[];self.smooth=[];self.authored_uv=[]
 def point(self,p,uv=None):
  self.v.append((p[0],-p[1],p[2]));self.uv.append((uv[0],1-uv[1]) if uv is not None else (p[0],p[1]));self.authored_uv.append(uv is not None);return len(self.v)-1
 def face(self,*ids,smooth=False):self.faces.append(ids[::-1]);self.smooth.append(smooth)
 def connect(self,a,b,smooth=True):
  for i in range(len(a)):
   j=(i+1)%len(a);self.face(a[i],a[j],b[j],b[i],smooth=smooth)
 def object(self):
  name='SM_'+self.name
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.faces);mesh.update()
  layer=mesh.uv_layers.new(name='UVMap')
  # Face-projected, metre-scaled UVs. Unlike the previous horizontal-only
  # projection, timber walls, cushion sides and hearth stone receive texture detail.
  tex_scale={'Stone':.95,'Timber':.72,'Linen':.30,'Sage':.43,'Rug':.65,'Twill':.34,'Pillow':.29,'Throw':.45,'Seam':.30,'Charcoal':.36,'Ceramic':.28}.get(self.name,1.)
  for poly in mesh.polygons:
   axis=max(range(3),key=lambda i:abs(poly.normal[i]))
   for li in poly.loop_indices:
    idx=mesh.loops[li].vertex_index;X,Y,Z=self.v[idx]
    # Caps share the sidewall vertices. Project the structural caps independently.
    if self.authored_uv[idx] and self.name not in ("Rib","Slab"):uv=self.uv[idx]
    elif self.name=='Timber':uv=((Y if axis==0 else X)/tex_scale,(-Z if axis!=2 else Y)/tex_scale)
    else:uv=((Y if axis==0 else X)/tex_scale,(-Z if axis!=2 else Y)/tex_scale)
    layer.data[li].uv=uv
  for index,uvs in getattr(self,'face_uv',{}).items():
   for loop,uv in zip(mesh.polygons[index].loop_indices,uvs,strict=True):
    layer.data[loop].uv=uv
  if hasattr(self,'paths'):
   paths=mesh.uv_layers.new(name='RainPath')
   for loop in mesh.loops:
    phase,seed=self.paths[loop.vertex_index]
    paths.data[loop.index].uv=(phase,1-seed)
   mesh.uv_layers.active_index=0
   mesh.uv_layers[0].active_render=True
  if hasattr(self,'bend'):write_bend(self,mesh)
  for p,sm in zip(mesh.polygons,self.smooth):p.use_smooth=sm
  # Flat caps, smoothly shaded radiused edges and cylinder surfaces.
  mesh.calc_loop_triangles();areas=[t.area for t in mesh.loop_triangles]
  assert all(a>1e-12 for a in areas),(name,min(areas),sum(a<=1e-12 for a in areas))

  obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
  mat=bpy.data.materials.new('Preview_'+self.name);mat.diffuse_color=(*materials[self.name],1)
  mat.use_nodes=True
  bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*materials[self.name],1)
  bs.inputs['Roughness'].default_value=.85 if self.name in ('Linen','Sage','Seam','Stone') else .32
  if self.name=='Metal':bs.inputs['Metallic'].default_value=.76
  if self.name in ('Flame','Glow','Ember'):
   bs.inputs['Emission Color'].default_value=(*materials[self.name],1);bs.inputs['Emission Strength'].default_value=2.7 if self.name!='Ember' else .6
  if self.name=='Glass':
   bs.inputs['Transmission Weight'].default_value=1.;bs.inputs['Alpha'].default_value=.19;bs.inputs['Roughness'].default_value=.08
  obj.data.materials.append(mat)
  return obj,dict(vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),min_triangle_area=min(areas),bounds=[list(obj.dimensions)])

batches={name:Batch(name) for name in materials}
def rotate(x,y,yaw):
 t=math.radians(yaw);return (x*cos(t)-y*sin(t),x*sin(t)+y*cos(t))
def rect(dx,dy,r,n=10):
 hx=dx/2;hy=dy/2;r=min(r,hx*.94,hy*.94)
 pts=[]
 for x,y,a in [(hx-r,hy-r,0),(-hx+r,hy-r,90),(-hx+r,-hy+r,180),(hx-r,-hy+r,270)]:
  for j in range(n+1):
   t=math.radians(a+90*j/n);pts.append((x+r*cos(t),y+r*sin(t)))
 return pts

def box(name,x,y,z,dx,dy,h,r=.04,yaw=0,bevel=.006,n=3):
 """Bevelled upholstered or architectural solid; z is bottom."""
 batch=batches[name];bevel=min(bevel,dx*.12,dy*.12,h*.44)
 levels=[(0,bevel),(bevel*.076,bevel*.617),(bevel*.293,bevel*.293),(bevel*.617,bevel*.076),(bevel,0),
         (h-bevel,0),(h-bevel*.617,bevel*.076),(h-bevel*.293,bevel*.293),(h-bevel*.076,bevel*.617),(h,bevel)]
 prior=None
 for dz,shrink in levels:
  ring=[]
  for X,Y in rect(dx-2*shrink,dy-2*shrink,max(.005,r-shrink),n):
   a,b=rotate(X,Y,yaw);ring.append(batch.point((x+a,y+b,z+dz)))
  if prior is None:batch.face(*ring[::-1])
  else:batch.connect(prior,ring)
  prior=ring
 batch.face(*prior)

def tube(name,a,b,r,r2=None,n=12):
 A=Vector(a);B=Vector(b);axis=(B-A).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
 batch=batches[name];r2=r if r2 is None else r2
 rings=[]
 for P,R in ((A,r),(B,r2)):
  rings.append([batch.point(P+R*(cos(i*tau/n)*u+sin(i*tau/n)*v)) for i in range(n)])
 batch.connect(*rings);batch.face(*rings[0][::-1]);batch.face(*rings[1])

def round_column(name,x,y,z,r,h,r2=None,n=64):tube(name,(x,y,z),(x,y,z+h),r,r2,n)
def path_tube(name,points,r,n=8,closed=False):
 for i in range(len(points) if closed else len(points)-1):tube(name,points[i],points[(i+1)%len(points)],r,n=n)
