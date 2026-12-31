"""Editor preparation. Sample the actual placed fronds before exporting tip drops."""
from pathlib import Path
import math, json, unreal as u
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
A=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not ed.get_game_world() and ed.get_editor_world().get_name()=='L_Verdant'
cache={}
placements=[]
beds=[[],[]]
for a in sorted(A.get_all_level_actors(),key=lambda a:a.get_actor_label()):
 label=a.get_actor_label()
 if not label.startswith('Verdant | Frond ') or int(label[-3:])>=31:continue
 c=a.get_component_by_class(u.StaticMeshComponent)
 mesh=c.get_editor_property('static_mesh')
 placements.append((label,mesh.get_name(),a.get_actor_location().to_tuple(),a.get_actor_rotation().yaw,a.get_actor_scale3d().x))
 if mesh not in cache:
  xyz,triangles,normals,uv,_=u.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,0)
  cache[mesh]=list(xyz)
 side=int(a.get_actor_location().y>0)
 tr=c.get_world_transform()
 for p in cache[mesh]:
  q=u.MathLibrary.transform_location(tr,p)
  if q.z> (30 if side else 35) and (q.y>216 if side else q.x>14):
   beds[side].append((q.x,q.y,q.z))
# Candidates at the ends of prominent clusters. Require foliage below each
# tip, leaving room for the bead to detach and a clear path to the next leaf.
tips=[]
for side,points in enumerate(beds):
 cells={}
 for x,y,z in points:
  cells.setdefault((int(x//2),int(y//2)),[]).append((x,y,z))
 candidates=[]
 for (i,j),group in sorted(cells.items()):
  x,y,z=min(group,key=lambda p:p[1] if side else p[0])
  if z<46 or (y>278 if side else x>63):continue
  others=[p for a in range(i-1,i+2) for b in range(j-1,j+2) for p in cells.get((a,b),[]) if (x-p[0])**2+(y-p[1])**2<2.25]
  if not others or max(p[2] for p in others)>z+3:continue
  lower=[p[2] for p in others if p[2]<z-2.]
  if not lower:continue
  height=z-max(lower)
  if 5<height<39:candidates.append((height,x,y,z))
 for h,x,y,z in sorted(candidates,reverse=True):
  if all(math.dist((x,y,z),p[:3])>6 for p in tips):
   tips.append([round(v,4) for v in (x,y,z,h)])
assert len(tips)>=8,len(tips)
(root/'Saved/Exchange/LeafTips.json').write_text(json.dumps(tips))

(root/'Saved/Exchange/Fronds.json').write_text(json.dumps(placements))
