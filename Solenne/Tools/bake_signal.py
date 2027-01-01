"""Run in Blender on MeridianSignal.blend to bake a linear contact atlas for the static furnishings."""
import bpy,math,random,json,runpy,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path(__file__).resolve().parents[1]
layout=runpy.run_path(str(root/'Tools/layout.py'));low=False
verts=[];faces=[]
fitted=root.parent/'AssetLibrary/PrivateLinen/Lustre.blend'
if fitted.is_file():
 with bpy.data.libraries.load(str(fitted),link=False) as (_,objects):
  objects.objects=['SM_Lustre']
 print('Using fitted linen',len(objects.objects[0].data.vertices))
with bpy.data.libraries.load(str(root/'Art/Glacier/Glacier.blend'),link=False) as (_,pieces):
 pieces.objects=['SM_Octavo','SM_Dial','SM_Coffer','SM_Glacier']
book_count=0
def add(key,x=0,y=0,z=0,yaw=0,s=1,over=None):
 if key in ('Kilim1','Kilim2','Pane','CrossRain','Squall','Backdrop'):return
 if key=='Fig' and x>-3:return
 if key=='Down' and fitted.is_file():key='Lustre'
 global book_count
 if key=='Monographs':
  book_count+=1
  key={2:'Octavo',3:'Dial'}.get(book_count,key)
 if key=='Aloe' and abs(y+1.996)<.01:key='Coffer'
 m=bpy.data.objects['SM_'+key].data
 t=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Diagonal(Vector((*((s if type(s)==tuple else (s,s,s))),1)))@Matrix.Diagonal(Vector((1,-1,1,1)))
 off=len(verts)
 verts.extend(t@v.co for v in m.vertices)
 faces.extend(tuple(off+i for i in tri.vertices) for tri in m.loop_triangles)
s=(root/'Tools/scene.py').read_text(encoding='utf-8-sig')
exec(s[s.index('rng=random'):s.index('# At 67')])
add('Glacier')
tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
print('Cast against',len(faces),'triangles',flush=True)
atlas=np.ones((1024,1024),np.float32);code={}
def bake(ch,axis,sign,height,a,b,w,h,u,v,n,m,reach=.51,bias=.003,eps=.72,samples=24):
 i='xyz'.index(axis);j,k=[x for x in range(3) if x!=i]
 pos=Vector((0,0,0));pos[i]=height*.01+sign*bias
 center=(height*.01)
 rays=[]
 for r in range(samples):
  rad=math.sqrt((r+.5)/samples)
  d=Vector((0,0,0));d[i]=math.sqrt(1-rad**2)*sign;d[j]=rad*math.cos(r*2.39996);d[k]=rad*math.sin(r*2.39996)
  rays.append(d)
 A=np.empty((m,n),np.float32)
 cast=tree.ray_cast
 for y1 in range(m):
  pos[k]=(b+(y1+.5)/m*h)*.01
  for x1 in range(n):
   pos[j]=(a+(x1+.5)/n*w)*.01;occ=0.
   for d in rays:
    dist=cast(pos,d,reach)[3]
    if dist is not None:occ+=(1-dist/reach)**2
   A[y1,x1]=max(.105,1.-1.48*occ/samples)
 B=np.pad(A,1,'edge')
 A=(B[:-2,1:-1]+B[2:,1:-1]+B[1:-1,:-2]+B[1:-1,2:]+A*4.)*.125
 atlas[v-2:v+m+2,u-2:u+n+2]=np.pad(A,2,'edge')
 coords='xyz'[j]+'xyz'[k]
 for key in ch.split():
  code.setdefault(key,[]).append(f"""if(abs(P.{axis}-({height}))<{eps} && all(P.{coords}>=float2({a},{b})) && all(P.{coords}<=float2({a+w},{b+h}))) uv=(float2({u},{v})+(P.{coords}-float2({a},{b}))*float2({n/w},{m/h}))/1024.;""")
 print(ch,height,round(float(A.min()),3),round(float(A.mean()),3),flush=True)
bake('Stone','z',1,44.45,-162,-69.48,56,108,6,600,182,351,.14,.0008,.37,36)
bake('Metal','z',1,45.35,-154,-60.48,40,40,198,600,224,224,.078,.00041,.24,36)
bake('Rug Timber','z',1,1.3,-445,-285,445,490,6,6,306,336,.87,.003,1.51,28)
bake('Timber','x',1,-441.7,-286,0,490,302,320,6,320,196,.56,.004,1.28)
bake('Timber','y',1,-282,-445,0,445,302,320,211,320,196,.65,.007,2.96)
bake('Stone','y',-1,203.3,-445,0,332,302,655,6,314,291,.56,.004,1.87)
for i in range(4):
 bake('Timber','z',1,78.5+54*i,-444,-280,51,341,6+56*i,355,44,230,.23,.0018,.47)
 bake('Timber','z',1,81.1+52.1*i,-432,167,321,39,322,420+43*i,292,35,.23,.0018,.44)
bake('Timber','z',1,33.9,-146,178,142,28,661,318,295,58,.26,.0015,.5)
for idx,(x,y,w,d) in enumerate([(-222,-58,60.96,193.04),(-41,-166,68,181),(-390,111,84,125)]):
 bake('Linen','z',1,49.53,x-w/2,y-d/2,w,d,470+idx*162,610,145,281,.27,.002,.78)
# Extra receivers for the upper book cover and the fitted back of the daybed.
bake('Petrol','z',1,52.85,-150,-7,24,28,235,833,184,183,.024,.00021,.08,32)
bake('Petrol','x',1,-263.1,-160,20,204,88,440,905,300,110,.23,.0018,.28,28)
img=bpy.data.images.new('Contacts',width=1024,height=1024,alpha=False,float_buffer=False)
img.colorspace_settings.name='Non-Color'
rgba=np.ones((1024,1024,4),np.float32);rgba[:,:,:3]=atlas[::-1,:,None]
img.pixels.foreach_set(rgba.ravel());img.file_format='PNG'
img.filepath_raw=str(root/'Art/Maps/T_Signal_A.png');img.save()
(root/'Art/signal.json').write_text(json.dumps(code,indent=2))
print('BAKED',flush=True)
