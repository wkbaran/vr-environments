"""Fingerprint staged V3 source geometry, layout and material/build definitions."""
from hashlib import sha256
from pathlib import Path

def fingerprint(project):
    project=Path(project);tools=project/'Tools';source=tools/'SourcesV3'
    files=sorted(source.glob('*.fbx'))+[source/'perch_layout.json',source/'A_Breakers.wav',source/'T_FLIPBreak.png',tools/'shorebreak.py']+[tools/n for n in ('tideglass_v3.py','perch_materials.py','shaders.py','storm.py','scene.py')]
    files+=sorted(source.glob('T_Bracken*'))+[tools/'winter_materials.py',tools/'cliff_galleries.py']
    assert len(files)>=24,'Missing revision 3 input files'
    digest=sha256()
    for file in files:
        digest.update(str(file.relative_to(project)).replace('\\','/').encode())
        digest.update(sha256(file.read_bytes()).digest())
    return digest.hexdigest()
