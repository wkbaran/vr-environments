"""Standalone shader, geometry-manifest and navigation checks, no Unreal UI."""
from pathlib import Path
import json, math, random, subprocess, sys
from collections import deque
import perch_materials as pbr
import shaders as s, storm, shorebreak

root=Path(__file__).resolve().parent.parent
out=root/'Saved'/'ShaderChecksV3';out.mkdir(exist_ok=True)
fxc=Path(r'C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\x64\fxc.exe')
codes={name:(item[0],False) for name,item in pbr.DEFS.items()}
codes.update({'RockHQ':(pbr.rock_hq,False),'GardenHQ':(pbr.garden_hq,False),'OceanHQ':(pbr.ocean_hq,False),'ResidenceHQ':(storm.habitat,False),
              'GlazingHQ':(s.glass,False),'SprayHQ':(shorebreak.spray,False),'SprayMotion':(shorebreak.travel,True),'MistHQ':(s.mist,False),'SkyV3':(storm.sky,False),
              'OceanLiftHQ':(pbr.lift_hq,True),'CoastSwayHQ':(pbr.botanical_sway,True),'FernSway':(pbr.fern_sway,True)})
codes['StaticContact']=('float3 WorldPoint=P;'+pbr.contact+'return float3(ao,ao,ao);',False)
for name,(code,vertex) in codes.items():
 shader=out/(name+'.hlsl')
 shader.write_text('Texture2D FlipTex; SamplerState FlipTexSampler; float T; float RainAmount; float SwellSpacingMetres; float SwellHeight; float SwellSpeed; float ShoreFoam; float3 main(float3 P:TEXCOORD0,float2 UV:TEXCOORD1,float3 V:TEXCOORD2,float2 Exposure:TEXCOORD3,float3 SlopeNormal:TEXCOORD4):'+('TEXCOORD0' if vertex else 'SV_Target0')+'{'+code+'}')
 subprocess.run([str(fxc),'/nologo','/T','vs_5_0' if vertex else 'ps_5_0','/E','main','/Fo',str(out/(name+'.cso')),str(shader)],check=True)
 print(name,'OK')
layout=json.loads((root/'Tools/SourcesV3/perch_layout.json').read_text())
zones=layout['zones'];limits=layout['limits'];R=15.5
def free(x,y):
 return limits['xmin']+R<=x<=limits['xmax']-R and abs(y)<=limits['ymax']-R and not any(a-R<=x<=b+R and c-R<=y<=d+R for a,b,c,d,_ in zones)
def slide(p,dx,dy):
 n=max(1,math.ceil(math.hypot(dx,dy)/.8));dx/=n;dy/=n;x,y=p
 for i in range(n):
  if free(x+dx,y+dy):x+=dx;y+=dy
  else:
   if free(x+dx,y):x+=dx
   if free(x,y+dy):y+=dy
 return x,y
random.seed(3119)
for view in layout['views']:
 p=tuple(view[3:]);assert free(*p),view
 for _ in range(1000):
  p=slide(p,random.uniform(-70,70),random.uniform(-70,70));assert free(*p),p
print('4000 collision sweeps: PASS')
# Every seat exit reaches the other exits at 5 cm grid spacing; this prevents
# furniture AABB approximations from trapping the user in disconnected zones.
def near_grid(x,y):
 options=[(X,Y) for X in range(round(x/5)*5-10,round(x/5)*5+11,5) for Y in range(round(y/5)*5-10,round(y/5)*5+11,5) if free(X,Y)]
 return min(options,key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
starts=[near_grid(*v[3:]) for v in layout['views']];visited={starts[0]};todo=deque(visited)
while todo:
 x,y=todo.popleft()
 for p in [(x-5,y),(x+5,y),(x,y-5),(x,y+5)]:
  if p not in visited and free(*p):visited.add(p);todo.append(p)
assert all(p in visited for p in starts),starts
print('All seat exits are connected to the rail:',starts)
for name,(paths,tint,amount,strength) in pbr.SURFACES.items():
 for asset in paths[:3]:
  path=root/'Content'/Path(asset.removeprefix('/Game/')+'.uasset')
  assert path.is_file() and path.stat().st_size>1024,(name,path)
assert {f['name'] for f in layout['fixtures']}=={'Sideboard lamp','Tea lamp','Coast lantern','Lounge lamp'}
assert all(45<=f['lumens']<=1500 and 60<=f['location'][2]<=165 for f in layout['fixtures'])
print('All 21 scanned PBR map assignments and four fixture placements: PASS')
assert not free(79,189) and not free(-218,-213) and not free(-12,15) and not free(260,0)
assert layout['views'][0][2]==18
report=root/'Saved'/'GeometryChecksV3'/'geometry.json'
if report.exists():
 meshes=json.loads(report.read_text());hq=sum(v['triangles'] for k,v in meshes.items() if k.endswith('HQ'));before=sum(v.get('baseline_triangles',0) for v in meshes.values());perch=sum(v['triangles'] for k,v in meshes.items() if k.startswith('SM_Perch'))
 assert hq>before and perch>100000 and all(v['zero_area_triangles']==0 for v in meshes.values())
 print(f'Coast: {before:,} -> {hq:,} triangles; original perch: {perch:,}; total: {hq+perch:,}')
else:
 print('FBX reimport geometry report not generated yet')
