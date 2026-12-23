"""Shared art direction for dark skyline silhouettes and illuminated low smog."""
import json
from pathlib import Path
P=Path(__file__).resolve().parents[1]

def profile():
    path=P/'Tools/basin_mood_profile.json'
    return json.loads(path.read_text()) if path.exists() else {'enabled':False}

def building_haze():
    v=profile();x,y,_=v['terrace_offset_m']
    if polish().get('enabled'):
        return f'''float depth=length(P.xy-float2({x*100},{y*100}));
float lowSmog=exp(-max(0,P.z+100000)/29000);
float atmoBand=exp(-pow((P.z+65000+7500*sin(P.y*.000009))/18000,2));
float atmoPatch=.65+.35*sin(P.x*.000013+sin(P.y*.000018));
float upperTransmission=exp(-depth/1050000);
float groundTransmission=exp(-depth/460000)*.56;
float transmission=lerp(upperTransmission,groundTransmission,lowSmog)*exp(-atmoBand*atmoPatch*.22);
float atmoWarm=pow(saturate(.5+.5*sin(P.y*.000008-P.x*.000004)),6)*lowSmog;
float3 air=lerp(float3(.13,.235,.31),float3(.28,.43,.49),lowSmog)+float3(.07,.025,.005)*atmoWarm;
float face=.55+.45*saturate(dot(normalize(N),normalize(float3(-.7,-.4,.6))));
'''
    return f'''float depth=length(P.xy-float2({x*100},{y*100}));
float lowSmog=exp(-max(0,P.z+100000)/22000);
float upperTransmission=exp(-depth/1200000);
float groundTransmission=exp(-depth/650000)*.62;
float transmission=lerp(upperTransmission,groundTransmission,lowSmog);
float3 air=lerp(float3(.16,.27,.35),float3(.24,.36,.43),lowSmog);
float face=.55+.45*saturate(dot(normalize(N),normalize(float3(-.7,-.4,.6))));
'''

def ground_haze():
    v=profile();x,y,_=v['terrace_offset_m']
    if polish().get('enabled'):
        return f'''float depth=length(P.xy-float2({x*100},{y*100}));
float broad=.5+.25*sin(P.x*.000017+sin(P.y*.000011))+.25*sin(P.y*.000023+P.x*.000004);
float warm=pow(saturate(.5+.5*sin(P.x*.000021-P.y*.000013)),5);
float3 local=float3(.12,.20,.23)+float3(.10,.13,.14)*broad+float3(.055,.023,.003)*warm;
float3 ground=lerp(local,float3(.32,.47,.53),1-exp(-depth/550000));
'''
    return f'''float depth=length(P.xy-float2({x*100},{y*100}));
float broad=.5+.25*sin(P.x*.000017+sin(P.y*.000011))+.25*sin(P.y*.000023+P.x*.000004);
float warm=pow(saturate(.5+.5*sin(P.x*.000021-P.y*.000013)),5);
float3 local=float3(.10,.17,.20)+float3(.10,.12,.13)*broad+float3(.035,.018,.004)*warm;
float3 ground=lerp(local,float3(.32,.48,.56),1-exp(-depth/700000));
'''

def polish():
    path=P/'Tools/atmosphere_polish_profile.json'
    return json.loads(path.read_text()) if path.exists() else {'enabled':False}
