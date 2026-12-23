from pathlib import Path
import shaders,subprocess,sys,wave,json,math
from array import array
from scene import validate, LEVEL
root=Path(__file__).resolve().parents[1]
out=root/'Saved'/'ShaderChecks';out.mkdir(exist_ok=True,parents=True)
fxc=Path(r'C:\Program Files (x86)\Windows Kits\10\bin\10.0.26100.0\x64\fxc.exe')
for name in ['rock','garden','residence','glass','spray','mist','sky','ocean','lift','sway']:
 code=getattr(shaders,name)
 shader=out/(name+'.hlsl')
 vs=name in ['lift','sway']
 shader.write_text('float T; float3 main(float3 P:TEXCOORD0,float2 UV:TEXCOORD1,float3 V:TEXCOORD2):'+('TEXCOORD0' if vs else 'SV_Target0')+'{'+code+'}')
 subprocess.run([str(fxc),'/nologo','/T','vs_5_0' if vs else 'ps_5_0','/E','main','/Fo',str(out/(name+'.cso')),str(shader)],check=True)
 print(name,'OK')
for name in ['A_Breakers','A_Reef']:
 with wave.open(str(root/'Tools'/'Sources'/(name+'.wav'))) as w:
  assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(1,48000,2)
  samples=array('h',w.readframes(w.getnframes()))
  if sys.byteorder!='little':samples.byteswap()
  peak=max(max(samples),-min(samples))
  rms=math.sqrt(sum(x*x for x in samples)/len(samples))
  step=math.sqrt(sum((a-b)**2 for a,b in zip(samples,samples[1:]))/(len(samples)-1))
  jump=abs(samples[0]-samples[-1])
  assert 0<peak<32767 and 0<rms and jump<6*step,(name,peak,jump,step)
  print(f'{name}: {len(samples)/48000:g} s, peak {20*math.log10(peak/32768):.1f} dBFS, RMS {20*math.log10(rms/32768):.1f} dBFS, seam {jump/step:.2f} x RMS sample step')
report=root/'Review'/'scene.json'
if report.exists():
 actors=json.loads(report.read_text())
 validate(actors,detail='--detail' in sys.argv)
 print('Recorded scene checks passed for six rain layers, two surf beds, breeze, fire, three rain effects and no rain curtains.')
 if '--detail' in sys.argv:
  ready=json.loads((root/'Review'/'ready.json').read_text())
  assert ready.get('revision')==2 and ready['level']==LEVEL
  assert all((root/'Review'/(k+'.png')).stat().st_mtime_ns>=report.stat().st_mtime_ns for k in ['Sofa','Homes','Horizon','Surf','Rail'])
  print('Detailed coast and five current views verified.')
elif '--detail' in sys.argv:
 raise RuntimeError('Run views.py in the Tideglass editor before verifying the level')

