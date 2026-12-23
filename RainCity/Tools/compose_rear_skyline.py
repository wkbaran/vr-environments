"""Compose a few monumental rear complexes from the preserved terrace/depth layout."""
import json,copy,math,sys,shutil
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'Tools'))
import basin_layout as bl,city_massing as mass,export_basin_map

def main():
 backup=P/'Layout/neon_basin_before_rear_skyline.json'
 if not backup.exists():shutil.copy2(P/'Layout/neon_basin.json',backup)
 L=json.loads(backup.read_text());old=copy.deepcopy(L);base=L['buildings'];rear=[b for b in base if mass.rear(b,L)]
 hero=next(p for p in L['landmarks'] if p['id']=='core');hero.update(width_m=900,depth_m=650,height_m=4600,base_raise_m=240)
 footprint=dict(x=hero['x'],y=hero['y'],width=163,depth=78,rotation=0)
 removed={b['id'] for b in rear if mass.overlaps(footprint,b)}
 selected=[];families={}
 targets=[(155,165),(245,115),(355,135),(445,115),(705,160),(800,135),(890,135),(985,125),(1080,170)]
 for n,(tx,ty) in enumerate(targets):
  candidates=sorted((b for b in rear if b['id'] not in removed and b['district'] in ['core','west','north','crim']),key=lambda b:math.hypot(b['x']-tx,b['y']-ty))
  chosen=None
  desired=[58,72,64,52,76,68,56,74,62][n]
  for width in [desired,desired*.86,desired*.72]:
   for b in candidates:
    if math.hypot(b['x']-tx,b['y']-ty)>115:continue
    c=dict(b,width=width,depth=width*.75)
    if not mass.clearance(c,L) or mass.overlaps(c,footprint):continue
    if any(mass.overlaps(c,a) for a in selected):continue
    hits=[o for o in base if o['id']!=b['id'] and mass.overlaps(c,o)]
    if any(not mass.rear(o,L) or o['id'] in {a['id'] for a in selected} for o in hits):continue
    c['height_m']=round(max(b['height_m'],2400+450*(1-b['y']/300)+(n%3)*110),1)
    c['base_raise_m']=round(150+250*max(0,min(1,(300-b['y'])/220)))
    selected.append(c);removed.update(o['id'] for o in hits);chosen=c
    family={'core':'Terraced','north':'GardenStack','west':'Setback','crim':None}[b['district']]
    if family:families[b['id']]=family
    L.setdefault('building_overrides',{}).setdefault(b['id'],{}).update({k:c[k] for k in ['width','depth','height_m','base_raise_m']})
    break
   if chosen:break
 assert len(selected)>=7,len(selected)
 assert not ({b['id'] for b in selected}&removed)
 L['building_removals']=sorted(set(L.get('building_removals',[]))|removed)
 L['rear_skyline_pass']={'name':'Stepped rear megastructures','complex_ids':[b['id'] for b in selected],'family_overrides':families,'removed_for_clearance':sorted(removed),'hero_footprint_units':footprint}
 bl.save(L);L=bl.load()
 assert all(b in L['buildings'] for b in base if not mass.rear(b,old))
 assert L['roads']==old['roads'] and L['viewpoint']==old['viewpoint']
 assert bl.compile_layout(copy.deepcopy(L))==L
 export_basin_map.export()
 result={'ok':True,'revision':L['revision'],'rear_before':len(rear),'rear_after':len([b for b in L['buildings'] if mass.rear(b,L)]),'complexes':selected,'removed':len(removed),'total_buildings':len(L['buildings']),'hero':hero}
 (P/'Validation/rear_skyline_layout.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
