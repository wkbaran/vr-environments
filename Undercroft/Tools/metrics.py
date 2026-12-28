from pathlib import Path
import csv,statistics,runpy,sys
p=Path(__file__).resolve().parents[1]
a=runpy.run_path(str(p/'Tools/layout.py'))
valid=a['valid']
# A 5cm sampling of reachable floor from the home exit, plus exact checks on all seats
cell={(x,y) for x in range(-820,1,5) for y in range(-420,391,5) if valid(x,y)}
s=a['seats']
near=lambda xy:min(cell,key=lambda p:(xy[0]-p[0])**2+(xy[1]-p[1])**2)
start=near(s[0][-2:]);visited={start};queue=[start]
for x,y in queue:
 for n in [(x+5,y),(x-5,y),(x,y+5),(x,y-5)]:
  if n in cell and n not in visited:visited.add(n);queue.append(n)
print('Reachable floor grid',len(visited),'/',len(cell),'exit connections',[near(v[-2:]) in visited for v in s])
assert all(valid(*v[-2:]) and near(v[-2:]) in visited for v in s)
for f in sorted((p/'Saved/Profiling/CSV').glob('*.csv'))[-4:]:
 with f.open(encoding='utf-8-sig') as fp:
  r=csv.DictReader(fp); rows=[d for d in r if (d.get('FrameTime') or '').replace('.','',1).isdigit()]
 if not rows:continue
 print(f.name,len(rows),'rows. Median, p95 after first 50 frames')
 for k in ['FrameTime','GPUTime','GameThreadTime','RenderThreadTime','RHI/DrawCalls','RHI/PrimitivesDrawn','GPUMem/LocalUsedMB']:
  v=sorted(float(row[k] or '0') for row in rows[50:])
  if v:print(k,round(statistics.median(v),3),round(v[int(len(v)*.95)],3))

 if len(rows)>=735:
  for name,a,b in [('Original camera sequence',50,540),('Railing',569,684),('Display boards',694,735)]:
   framegroup=rows[a:b]
   def results(field):
    v=sorted(float(r[field]) for r in framegroup)
    return (round(statistics.median(v),3),round(v[int(.95*len(v))],3))
   print(name, 'samples',len(framegroup),'GPU',results('GPUTime'),'draws',results('RHI/DrawCalls'),'frame',results('FrameTime'))
