"""Blender export acceptance checks. Distances in metres."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'Saved/Exchange/vine_dimensions.json').read_text())
assert {v[0] for v in data}=={'rib','ledge','pier'}
assert len(data)==157
for kind,reference,radius,drop,vertical,height,old in data:
 assert .25<=old/reference<=1/3
 assert abs(radius/old-(2.+min(1.,max(0.,(height+94.)/202.))))<1.e-6
 assert 4*3.74<=drop<=8*3.74 and abs(vertical-drop)<.0001
print('VINE CHECK',len(data),min(v[3] for v in data),max(v[3] for v in data))
