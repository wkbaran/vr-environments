"""Apply after the rain film pass. UV1 carries amplitude in cm and phase in turns."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
api=runpy.run_path(str(root/'Tools/storm_materials.py'))
M,E,expr,custom,storm,setp=[api[k] for k in ('M','E','expr','custom','storm','setp')]
pin=u.MaterialProperty.MP_WORLD_POSITION_OFFSET
label='Verdant suspended vines'
# Shared slow gusts, a delayed response towards free ends and a weaker crosswind.
# The rest position is the same for both eyes. No camera-space or rain density term.
body="""[branch] if(Bend.x<.001)return Prior;
 float reach=Bend.x;
 float delay=reach*.014;
 float phase=Bend.y*6.2831853;
 float t=Clock-delay;
 """+storm('t-.00091*Pos.y+.00022*Pos.x')+"""
 float side=.38+.74*sin(3.*frontAngle-.8)+.16*cos(5.*frontAngle);
 float pulseTime=t-.00091*Pos.y+.00022*Pos.x;
 float burst=smoothstep(-.48,.84,sin(1.43*pulseTime+.63*sin(.71*pulseTime))+.28*sin(2.7*pulseTime+.63));
 gust=saturate(.79*gust+.43*burst*(.48+.52*gust));
 [branch] if(Bend.y>1.5){
  // One phase per tree. The outer sprays lag the woody leader and catch gusts.
  float rootPhase=phase-12.5663706;
  float sway=sin(t*.837+rootPhase)+.34*sin(t*1.37+rootPhase*1.54);
  float secondary=sin(1.77*t+rootPhase+.0021*Pos.x+.0017*Pos.y);
  float bow=clamp(.65*side*gust*gust+(.084+.31*gust)*sway
                 +.14*gust*saturate((reach-10.)*.047)*secondary,-1.,1.);
  float crosswind=(.028+.075*gust)*cos(.763*t+rootPhase);
  return Prior+reach*float3(-.24*bow+crosswind,bow,-.045*bow*bow);
 }
 float wave=sin(t*1.21+phase)+.38*sin(t*2.07+phase*2.+.67);
 float drift=(.14+.29*gust)*wave+.52*gust*gust*side;
 float crosswind=(.048+.092*gust)*sin(.83*t+phase*2.41);
 float bend=clamp(drift,-1.,1.);
 return Prior+reach*float3(-.23*bend+crosswind,bend,.046*bend*bend);"""
def attach(m):
 existing=M.get_material_property_input_node(m,pin)
 if existing and str(existing.get_editor_property('desc'))==label:
  existing.modify()
  setp(existing,code=body)
  return
 if not existing:
  assert m.get_name()=='M_Banyan'
  existing=expr(m,'Constant3Vector',-800,1320)
 uv=expr(m,'TextureCoordinate',-800,1480,coordinate_index=1)
 pos=expr(m,'WorldPosition',-800,1650,world_position_shader_offset=u.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
 time=expr(m,'Time',-800,1820)
 node=custom(m,body,dict(Prior=existing,Bend=uv,Pos=pos,Clock=time))
 setp(node,desc=label)
 assert M.connect_material_property(node,'',pin)
def edit(k):
 assert k in ('Liana','Banyan','Crown')
 m=u.load_asset('/Game/Verdant/Materials/M_'+k)
 m.modify()
 attach(m)
 M.recompile_material(m)
 assert E.save_loaded_asset(m,False)
 return k
if __name__=='__main__':
 for k in ('Liana','Banyan','Crown'):edit(k)
