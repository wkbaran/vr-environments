"""Print frame and GPU costs from one local Unreal CSV profile, including startup."""
import csv, math, statistics, sys
from pathlib import Path
def summarize(path):
 with path.open(encoding='utf-8-sig',errors='replace',newline='') as f:
  rows=list(csv.reader(f))
 if len(rows)<2 or not rows[-1]:
  print(path.name,'empty or incomplete. Check Saved/Profiling/VRStartup_*.csv for the last returned tick.')
  return
 if rows[0][0]=='tick':
  print(path.name,'returned tick intervals in ms, including waits')
  for stage in dict.fromkeys(row[2] for row in rows[1:] if len(row)==5):
   ticks=[row for row in rows[1:] if len(row)==5 and row[2]==stage]
   values=[float(row[3]) for row in ticks if row[3]]
   if values:print(stage,len(values),'median',round(statistics.median(values),2),'max',max(values),'last',ticks[-1][4])
  return
 # UE writes an expanded header at the end when counters appear after frame 1.
 header=rows[-2] if rows[-1][0]=='[HasHeaderRowAtEnd]' else rows[0]
 frames=[r for r in rows[1:] if r and r[0]!='[HasHeaderRowAtEnd]' and r!=header]
 print(path.name,len(frames),'frames, includes startup if captured')
 print('Counter (ms or MB)             median      p95      max')
 for name in ('FrameTime','GameThreadTime','RenderThreadTime','RHIThreadTime','GPUTime',
              'GPU/Prepass','GPU/Basepass','GPU/ShadowDepths','GPU/Translucency','GPU/Postprocessing',
              'GPUMem/LocalUsedMB','GPUMem/LocalBudgetMB'):
  if name not in header:continue
  idx=header.index(name)
  values=sorted(float(r[idx]) for r in frames if len(r)>idx and r[idx])
  if values:print(f'{name:<28} {statistics.median(values):8.2f} {values[math.ceil(len(values)*.95)-1]:8.2f} {values[-1]:8.2f}')
if __name__=='__main__':
 folder=Path(__file__).resolve().parents[1]/'Saved/Profiling/CSV'
 if len(sys.argv)>1:summarize(Path(sys.argv[1]))
 else:
  for files in (folder.parent.glob('VRStartup_*.csv'),folder.glob('*.csv')):
   newest=max(files,key=lambda p:p.stat().st_mtime_ns,default=None)
   if newest:summarize(newest)
