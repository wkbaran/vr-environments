"""Generate original PCM assets for Sidereal. Run with NumPy 2 (Blender's Python works)."""
from pathlib import Path
import numpy as np, wave, json, hashlib
root=Path(__file__).resolve().parents[1]
out=root/'Art'/'Sound'
out.mkdir(exist_ok=True,parents=True)
sr=24000
rng=np.random.default_rng(11703)
pi=np.pi
report={}
tracks={}
def unit(x):
    return x/np.sqrt(np.mean(x*x))
def field(duration,lo,hi,slope=1,peaks=()):
    # Periodic random phase spectrum. Rolloff removes DC and subsonic headroom loss.
    n=int(duration*sr)
    f=np.maximum(.01,np.fft.rfftfreq(n,1/sr))
    profile=(lo/f)**slope/np.sqrt((1+(lo/f)**8)*(1+(f/hi)**6))
    for center,width,amount in peaks:
        profile*=1+amount*np.exp(-.5*((f-center)/width)**2)
    spec=(rng.standard_normal(len(f))+1j*rng.standard_normal(len(f)))*profile
    spec[0]=0
    return unit(np.fft.irfft(spec,n)).astype('f')
def write(folder,name,x):
    path=folder/(name+'.wav')
    with wave.open(str(path),'wb') as w:
        w.setparams((1 if x.ndim==1 else x.shape[1],2,sr,len(x),'NONE',''))
        w.writeframes(np.round(x*32767).astype('<i2').tobytes())
    return path
def emit(name,x,gain,loop=True):
    x=x-np.mean(x)
    x=unit(x)*gain if loop else x*gain/np.max(abs(x))
    peak=np.max(abs(x))
    assert peak<.88 and np.isfinite(peak)
    step=abs(x[0]-x[-1])
    assert step<np.max(abs(np.diff(x)))
    file=write(out,'A_'+name,x)
    tracks[name]=x
    report[name]=dict(seconds=len(x)/sr,loop=loop,rms_db=round(float(10*np.log10(np.mean(x*x))),2),
        peak_db=round(float(20*np.log10(peak)),2),seam_step=float(step),sha256=hashlib.sha256(file.read_bytes()).hexdigest())
def phase(d):
    return 2*pi*np.arange(sr*d)/(sr*d)
d=113
p=phase(d)
emit('Brown',field(d,31,1650,1)*(.97+.038*np.sin(3*p)+.021*np.sin(7*p+2)),.098)
d=137
p=phase(d)
pulse=2*pi*0+104*p+.6*np.sin(5*p)+.36*np.sin(2*p+.5)
env=1+.19*np.sin(pulse)+.04*np.sin(2*pulse-.9)+.055*np.sin(3*p)
bed=field(d,35,390,.95,[(52,5,1.9),(103,7,2.3),(154,11,1.45),(259,13,.68)])
# Slight shaft-speed wander, with narrow noise skirts above the fundamental.
shaft=6987*p+1.7*np.sin(4*p)+.55*np.sin(13*p)
rotor=.33*np.sin(shaft)+.21*np.sin(shaft*2+.4)+.10*np.sin(shaft*3+1.1)
emit('Thrum',(bed+rotor)*env,.086)
for name,d in [('Supply',149),('Return',163)]:
    p=phase(d)
    slow=.88+.12*np.sin(3*p)+.10*np.sin(7*p+.7)+.055*np.sin(13*p)
    swell=sum(np.exp((np.cos(p-angle)-1)*strength) for angle,strength in [(1.3,21),(3.85,39),(5.55,13)])
    air=field(d,145,2800,.77,[(390,125,.52),(860,265,.22)])
    hiss=field(d,630,3900,.83)
    emit(name,slow*air+(.32*air+.34*hiss)*swell,.054 if name=='Supply' else .045)
for i in range(6):
    t=np.arange(sr*7)/sr
    x=np.zeros_like(t)
    scale=rng.uniform(.76,1.18)
    for j in range(2+i%3):
        a=.58+.44*j+rng.uniform(-.14,.18)
        z=np.maximum(t-a,0)
        tau=rng.uniform(.18,.52)
        rub=field(7,78,1210,.6,[(163*scale,18,2.4),(352*scale,19,3.2)])
        x+=rub*(1-np.exp(-z/.095))*np.exp(-z/tau)*(.4+.12*np.sin(42*z))
        for f,g in [(74,1),(136,.58),(229,.32),(386,.16),(621,.063)]:
            x+=g*(1-np.exp(-z/.025))*np.exp(-z/(tau*1.24))*np.sin(2*pi*f*scale*z+.6*np.sin(13*z))
    x*=np.minimum(1,7-t)
    emit('Flex'+str(i+1),x,.24,False)
(out/'manifest.json').write_text(json.dumps(report,indent=2))
# Preview only. Accelerated creak sequence, with the four controls near defaults.
mix=np.zeros((42*sr,2))
for k,lr in [('Brown',(.51,.51)),('Thrum',(.41,.39)),('Supply',(.26,.12)),('Return',(.1,.24))]:
    mix+=tracks[k][:len(mix),None]*lr
for k,time,g in [('Flex2',9,(.19,.08)),('Flex5',27,(.09,.17))]:
    mix[time*sr:(time+7)*sr]+=tracks[k][:,None]*g
mix*=np.clip(np.minimum(np.arange(len(mix)),np.arange(len(mix))[::-1])/sr,0,1)[:,None]
assert abs(mix).max()<.9
write(root/'Review','Cabin',mix)
for k,v in report.items(): print(k,v['seconds'],v['peak_db'],v['rms_db'])
