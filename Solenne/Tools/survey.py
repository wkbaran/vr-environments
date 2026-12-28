from pathlib import Path
import runpy,random,math
root=Path(__file__).resolve().parents[1]
layout=runpy.run_path(str(root/'Tools/layout.py'));low=False
src=(root/'Tools/scene.py').read_text(encoding='utf-8-sig')
cnt={};target={}
def add(key,x=0,y=0,z=0,yaw=0,s=1,over=None):
 cnt[key]=cnt.get(key,0)+1
 label=key+' %03d'%cnt[key]
 target[label]=((x*100,y*100,z*100),s if isinstance(s,tuple) else (s,s,s),yaw)
exec(src[src.index('rng=random'):src.index('def lamp(')])
for k in ('Fab West copper bays','Fab Terrace lanterns','Fab Terrace benches'):target[k]=(outlook['fabMount'](k[4:],rise,layout['terrace_rise_cm']),None,None)
def lamp(label,pos,*args,**kwargs):
 if label in outlook['lampZone']:target[label]=(outlook['mount'](label,pos,rise,layout['terrace_rise_cm']),None,None)
exec(src[src.index("lamp('Neon west'"):src.index('# Local pack')])
exec(src[src.index("  lamp('Atrium pool'"):src.index(" else:u.log_warning('Missing optional")].replace("  lamp(","lamp("))
exec(src[src.index("lamp('Sora spill'"):src.index('fog=spawn')])
if __name__=='__main__':
 for k,(loc,sc,yaw) in target.items():
  if k.startswith(('Triptych','Spire','Twins','Crown','TerraceTower','Mira','Sora','Rotunda','Oriel','Rialto','Exchange ')) and 20<loc[0]*.01<440 and abs(loc[1])<28000:print(k,*[round(a*.01) for a in loc])
