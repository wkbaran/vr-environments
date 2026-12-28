"""Bake a stereographic forward hemisphere for the observation port.
The public edition uses the synthetic star catalog from field.py.
See SOURCES.md for the adapted atlas. All gas, extinction and PSFs are original.
"""
import math,csv,struct,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
N=8192
rng=np.random.default_rng(68315)
grid=rng.standard_normal((1024,1024),dtype=np.float32)
def noise(u,v):
    x=np.floor(u).astype(np.int32);y=np.floor(v).astype(np.int32)
    a=u-x.astype('f');b=v-y.astype('f')
    a=a*a*(3-2*a);b=b*b*(3-2*b)
    x0=x&1023;x1=(x+1)&1023;y0=y&1023;y1=(y+1)&1023
    return (grid[y0,x0]*(1-a)+grid[y0,x1]*a)*(1-b)+(grid[y1,x0]*(1-a)+grid[y1,x1]*a)*b
def fb(u,v,steps=6,fall=.56):
    w=1;f=0
    for _ in range(steps):
        f=f+w*noise(u,v)
        u,v=1.76*u-1.07*v+51,1.07*u+1.76*v+33
        w*=fall
    return f
def exp(x):return np.exp(-np.minimum(x,70))
def gas(x,y):
    # The bright diagonal overhang is threaded by tangential folds. More opaque
    # clouds cut its receding edge and leave a dark fissure in front of the core.
    u=.873*x+.488*(y-.087)
    v=.873*(y-.087)-.488*x
    d=fb(8*u+74,9*v+47,7)
    s=fb(11*u-16,10*v-36,7)
    a=u+.028*s;b=v+.024*d+.018*np.sin(u*13)
    turbulence=fb(22*a+3,32*b,8,.64)
    curl=fb(11*a+67,22*b+80,7,.62)
    t=b+.009*curl+.004*turbulence
    wisps=fb(13*a-44,88*t,6,.59)
    edge=t+.024+.041*np.sin(8*a+.5)+.015*noise(a*16,b*19)
    density=exp((b/.149)**2+(a/.46)**4)*np.exp(.41*turbulence+.27*d)
    dust=.16+.84/(1+np.exp(np.clip(-edge*162,-50,50)))
    dust*=.27+.73/(1+np.exp(np.clip(4*(turbulence-.78*curl-1.72),-50,50)))
    ridge=exp((edge/.016)**2)+.61*exp(((edge-.053-.011*s)/.009)**2)+.18*exp(((edge+.097)/.018)**2)
    fract=exp((np.abs(edge)/.0026)**1.3)+.48*exp(((t-.009+.003*s)/.0028)**2)
    threads=(ridge*(.15+np.maximum(0,.48+.35*wisps)**2)+fract)*exp((a/.42)**4)*np.exp(.37*curl+.24*d)
    blue=density*(.022+.014*np.abs(wisps))*dust
    storm=exp(((a-.193)/.081)**2+((b-.037)/.067)**2)*np.exp(.47*curl+.41*turbulence)
    lace=exp((np.abs(fb(a*6+87,b*7+71,7,.52))/.048)**1.3)*density
    pink=np.clip(.46+.33*s-.16*d,0,1)
    # Fold caustics of thin shocked sheets. A luminous knot on the far side.
    hair=0.
    for i in range(6):
        z=v-.023*np.sin(a*15+i*.34)-.014*i+.016*d+.009*curl+.002*turbulence
        hair=hair+exp((z/(.0008+i*.00017))**2)*exp(((u-.07*i+.18)/.16)**2)
    heart=exp(((u-.175+.006*s)/.034)**2+((v-.059+.006*d)/.025)**2)
    wall=(.112*threads+.014*lace+.135*hair*np.exp(.44*wisps))
    n=blue+.16*storm*dust+.51*heart*np.exp(.61*turbulence)
    return np.stack([.56*n+wall*(.6+pink*.63),.89*n+wall*(.92-.18*pink),1.34*n+wall*(1.27-.65*pink)],axis=2)
def bake(ra_deg,dec_deg,filename,emission,resolution=8192):
    N=resolution
    stars=[]
    ra0=math.radians(ra_deg);de0=math.radians(dec_deg)
    with open(root/'Saved/Field.csv',encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            ra,de=math.radians(15*float(row['RA']))-ra0,math.radians(float(row['DEC']))
            h=math.cos(de)*math.cos(ra)
            X=h*math.cos(de0)+math.sin(de)*math.sin(de0)
            if X<-.22: continue
            Y=-math.cos(de)*math.sin(ra); Z=math.sin(de)*math.cos(de0)-h*math.sin(de0)
            x=N*(.5+.475*Y/(1+X))-.5;y=N*(.5-.475*Z/(1+X))-.5
            if not (0<x<N and 0<y<N):continue
            bv=max(-.35,min(1.85,float(row['ColorIndex'])))
            mag=float(row['Magnitude'])
            color=np.array([.81+.38*bv,.95-.055*bv,1.14-.45*bv],dtype='f')
            # Gradual display response, preserving magnitude rank in the resolved core.
            power=min(7.,.085*10**(.246*(7.45-mag)))
            sigma=(.92+.36*math.sqrt(power))*N/8192*2/(1+X)
            stars.append((x,y,sigma,power,color))
    print(len(stars),'stars on atlas',flush=True)
    out=root/'Art'/filename
    with out.open('wb') as f:
        f.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,N,N,24,32))
        for start in range(0,N,128):
            end=min(N,start+128)
            y,x=np.mgrid[start:end,0:N].astype('f')
            tile=emission(((x+.5)/N-.5)/.475,(.5-(y+.5)/N)/.475)
            for xx,yy,s,p,c in stars:
                r=math.ceil(s*(12 if p>1 else 3.6))
                if yy<start-r or yy>=end+r:continue
                j=slice(max(0,int(yy)-r-start),min(end-start,int(yy)+r+1-start))
                i=slice(max(0,int(xx)-r),min(N,int(xx)+r+1))
                d=((x[j,i]-xx)**2+(y[j,i]-yy)**2)/(2*s*s)
                tile[j,i]+=c*(p*(np.exp(-d)+(.012*np.exp(-d/19) if p>1 else 0)))[:,:,None]
            # Smooth bright shoulder. Sample sRGB as linear and invert in the material.
            encoded=np.clip(tile/(tile+.52),0,1)
            encoded=np.where(encoded<.0031308,12.92*encoded,1.055*encoded**(1/2.4)-.055)
            f.write(np.round(encoded[:,:,::-1]*255).astype(np.uint8).tobytes())
            if start%1024==0: print(start,flush=True)

# Aim at Cygnus.
if __name__=='__main__':
    resolution=int(sys.argv[1]) if len(sys.argv)>1 else N
    bake(308,39,'T_Deep.tga' if resolution==8192 else 'study.tga',gas,resolution)
