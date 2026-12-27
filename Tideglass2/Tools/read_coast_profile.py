"""Summarize UE 5.9 ProfileGPU table captures produced by profile_coast.py."""
from pathlib import Path
import re,sys,statistics,csv
root=Path(__file__).resolve().parents[1]
def report(tag,log):
 assert tag.isalnum()
 data={}
 record=None
 for line in log.open(encoding='utf-8',errors='replace'):
  if 'GPU Profile for Frame' in line:
   record=None
   continue
  if ' ms ' not in line:continue
  parts=re.split(r'[\u2503|]',line.rstrip())
  if len(parts)<4:continue
  name=parts[-2].strip()
  metric=parts[-3]
  t=re.search(r'([0-9.]+) ms\s*$',metric)
  if not t:continue
  cost=float(t[1])
  if name.startswith('TG_'+tag+'_') and cost>.1:
   key=name[len(tag)+4:]
   counts=re.findall(r'\b\d+\b',metric)
   # Async queues can report the same event without any graphics work.
   if len(counts)<4 or not int(counts[0]) or not int(counts[2]):
    record=None
    continue
   record=dict(total=cost,tri=int(counts[2]),verts=int(counts[3]))
   data.setdefault(key,[]).append(record)
  elif record is not None:
   if name.startswith('PrePass '):record.setdefault('depth',cost)
   if name in ('BasePass','ShadowDepths','Translucency','PostProcessing'):record.setdefault(name,cost)
 if not data:raise ValueError('No TG events for '+tag+' in '+str(log))
 fields=['total','depth','BasePass','ShadowDepths','Translucency','PostProcessing','tri','verts']
 path=root/'Saved/Profiling'/('TG_'+tag+'.csv')
 with path.open('w',newline='') as fp:
  writer=csv.writer(fp)
  writer.writerow(['omit','sample']+fields)
  for k,rows in data.items():
   for i,row in enumerate(rows):writer.writerow([k,i]+[row.get(f,'') for f in fields])
 if 'All' in data and 'AllEnd' in data:
  data['Full']=data['All']+data['AllEnd']
 print('Omitted     n    total   depth    base  shadow  transp    post   triangles    vertices')
 for k,rows in data.items():
  values=[statistics.median(r.get(f,0) for r in rows) for f in fields]
  print(f'{k:10} {len(rows):2}',*['%7.3f'%x for x in values[:-2]],*['%11d'%x for x in values[-2:]])
if __name__=='__main__':
 report(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else root/'Saved/Logs/Tideglass2.log')
