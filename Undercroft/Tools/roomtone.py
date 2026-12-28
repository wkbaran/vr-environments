"""Nonmusical, original mono loops. Low filtered city wash, compressor cycles, water in drain."""
import subprocess
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'Art'
for name,length,source in [
 ('Underpass',83,'anoisesrc=color=pink:seed=798:amplitude=0.7:r=24000,highpass=f=55,lowpass=f=540,lowpass=f=700,volume=0.48+0.2*sin(t*0.3785)+0.12*sin(t*1.8925):eval=frame'),
 ('Chiller',67,"aevalsrc='(0.036*sin(2*PI*113*t+0.11*sin(13*t))+0.018*sin(2*PI*57*t)+0.012*sin(2*PI*227*t+sin(17*t)))*clip((t-13)*3,0,1)*clip((42-t)*1.5,0,1)':s=24000"),
 ('Downpipe',41,'anoisesrc=color=white:seed=208:amplitude=0.48:r=24000,bandpass=f=820:w=341:t=h,lowpass=f=1320,volume=0.37+0.18*sin(t*0.613)+0.1*cos(t*2.61):eval=frame'),
 ('Extractor',29,'anoisesrc=color=brown:seed=81:amplitude=0.73:r=24000,highpass=f=104,lowpass=f=710,tremolo=f=12:d=0.22')]:
 subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i',source,'-af',f'afade=t=in:d=0.25,afade=t=out:st={length-.25}:d=0.25','-t',str(length),'-ac','1','-ar','24000',str(p/f'A_{name}.wav')],check=True)
