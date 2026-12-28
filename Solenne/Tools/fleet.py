"""Background Blender. Build distance-appropriate versions of the Rain City cab and two new vehicles."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
out=root/'Art/Airway';out.mkdir(exist_ok=True,parents=True)
source=(root.parent/'RainCity/Tools/make_skyline_cab.py').read_text(encoding='utf-8-sig')
# Keep the original body, fan profiles and trim. Lose sub-pixel fan struts.
source=source[:source.index("m=bpy.data.meshes")].replace('pi/28','pi/10').replace('range(56)','range(20)').replace('range(12):','range(0):').replace('range(24):','range(0):')
exec(source)
slots.extend(['Wine','Jade','Pearl','Port','Starboard','Copper'])
info={}
def export(name,paint):
 # A single draw per vehicle, with material index encoded in U. Keep UV gradients on all faces.
 m=bpy.data.meshes.new('SM_'+name);m.from_pydata(verts,[],faces);m.update()
 mat=bpy.data.materials.get('Airframe') or bpy.data.materials.new('Airframe');m.materials.append(mat)
 layer=m.uv_layers.new()
 for f,i in zip(m.polygons,indices):
  idx=slots.index(paint) if slots[i]=='Coach' else i
  n=f.normal;axis=n.orthogonal().normalized();up=n.cross(axis)
  for j in f.loop_indices:
   p=m.vertices[m.loops[j].vertex_index].co
   if slots[i]=='Cabin' and abs(n.y)>.8:u,v=p.x,p.z
   else:u,v=p.dot(axis),p.dot(up)
   layer.data[j].uv=(idx+.5+u*.069,1.-v)
 assert not m.validate()
 o=bpy.data.objects.new(m.name,m);bpy.context.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT')
 o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.fbx(filepath=str(out/(o.name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',apply_unit_scale=True,bake_anim=False,mesh_smooth_type='FACE')
 info[name]=[sum(len(p.vertices)-2 for p in m.polygons),max(v.co.length for v in m.vertices)]
 o.asset_mark();o.location.y=len(info)*7.
 print(name,info[name])
def lights(x,w,z):
 for s in (-1,1):
  box(x,w*s,z,.23,.123,.095,'Port' if s>0 else 'Starboard')
lights(-2.27,2.12,.117)
box(-2.97,0,-.37,.54,.99,.103,'Trim')
for s in (-1,1):
 box(-3.215,s*.55,-.012,.082,.68,.132,'Stop')
 box(3.19,s*.56,.011,.188,.48,.146,'Ice')
export('Cab','Coach')
export('Pearl','Pearl')
def reset():
 for a in (verts,faces,indices,uvs):a.clear()
def rotor(x,y,r,z):
 box(x,y*.72,z,1.22*r,abs(y)*.64,.39*r,'Hull')
 pod(x,y,[(k*r,z+h*r,m) for k,h,m in [(1,-.24,''),(1,.02,'Trim'),(.978,.19,'Metal'),(.923,.31,'Coach'),(.7,.31,'Coach'),(.62,.23,'Trim'),(.6,-.04,'Ice'),(.07,-.04,'Fan'),(.07,-.17,'Trim'),(.6,-.17,'Fan'),(.68,-.38,'Hull'),(.82,-.38,'Ice'),(1,-.24,'Hull')]])
 d=1 if x>0 else -1
 box(x+d*.96*r,y,z,.135,.56*r,.145,'Ice' if d>0 else 'Stop')
 for j in (-1,1):box(x+j*.13,y+math.copysign(r*.995,y),z,.1,.04,.1,'Amber')
def tail(s,x,w,h):
 for q in (0,.145):
  face([(x+dx,s*(w+q+.26*dz),dz) for dx,dz in [(-.31,.05),(.97,.05),(.16,h),(-.41,h)]][::-s],'Coach')
 rod((x-.37,s*(w+.26*h),h),(x+.14,s*(w+.26*h),h),.063,'Stop')
 rod((x+.96,s*w,.05),(x+.14,s*(w+.26*h),h),.092,'Metal')
reset()
# Six ducted fans, long pressurised salon, dark clerestory, twin stabilisers.
hull([(-5.13,1.04,-.46,.39,.75),(-4.65,1.39,-.74,.55,1.21),(-3,1.46,-.87,.58,1.32),(3.21,1.46,-.87,.57,1.31),(4.78,1.17,-.56,.36,.85),(5.36,.71,-.28,.06,.6)],'Wine')
hull([(-4.72,1.13,.31,.74,.87),(-4.04,1.37,.24,1.56,1.16),(2.81,1.37,.29,1.57,1.08),(3.6,1.33,.29,1.43,1.06),(4.96,1.03,.11,.29,.94)],'Glass')
hull([(-4.54,1.01,1.,1.13,.85),(-4.07,1.24,1.39,1.58,1.),(2.84,1.23,1.42,1.61,.96),(3.59,1.07,1.34,1.45,1.)],'Pearl')
for s in (-1,1):
 for i in range(8):
  x=-3.57+.895*i
  box(x,1.365*s,.946,.803,.04,.72,'Cabin' if i!=5 else 'Glass')
  box(x-.43,1.38*s,.947,.058,.054,.95,'Trim')
  box(x,1.42*s,.366,.884,.05,.081,'Copper')
 for x in (-3.91,0.,3.84):rotor(x,s*2.06,.927,-.21)
 tail(s,-4.65,.95,1.86)
 box(5.03,s*.71,-.015,.44,.47,.19,'Ice')
 box(-5.125,s*.68,.18,.13,.65,.154,'Stop')
 box(.12,s*.98,-.846,7.74,.19,.15,'Trim')
 for x in (-2.81,1.61):box(x,1.458*s,-.032,1.18,.042,.218,'Copper')
lights(-3.91,2.95,.02)
box(-2.18,0,1.629,2.61,1.25,.163,'Metal')
box(-3.25,0,1.77,.212,.24,.17,'Beacon')
export('Liner','Wine')
reset()
# Courier with weatherproof freight pod and a separate forward cockpit.
hull([(-2.28,.71,-.29,.22,.51),(-1.97,.92,-.45,.32,.82),(1.17,.91,-.53,.25,.76),(2.43,.52,-.26,.05,.36)],'Jade')
hull([(.03,.76,.16,1.,.59),(.77,.787,.16,.945,.56),(2.1,.63,.04,.18,.54)],'Glass')
box(-1.08,0,.638,1.916,1.51,1.08,'Pearl')
for s in (-1,1):
 for i in range(7):box(-1.94+.278*i,.76*s,.69,.064,.056,.934,'Metal')
 box(-1.04,s*.806,.583,1.88,.05,.176,'Jade')
 box(.64,.787*s,.57,.85,.052,.394,'Cabin')
 for x in (-1.62,1.4):rotor(x,s*1.37,.66,-.14)
 box(-2.29,.44*s,.043,.122,.39,.168,'Stop')
 box(2.32,.36*s,-.053,.28,.39,.12,'Ice')
 tail(s,-1.99,.702,1.24)
lights(-1.62,2.,.021)
box(-.11,0,1.176,.207,.179,.132,'Beacon')
export('Swift','Jade')
(out/'fleet.json').write_text(json.dumps(dict(meshes=info,slots=slots),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Airway.blend'),compress=True)
