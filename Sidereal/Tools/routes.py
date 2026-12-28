"""Fictional survey objects with independent catalog projections. Run with
Blender's bundled Python and a route ID 1 through 3. Angles in degrees."""
from atlas import np,fb,exp,noise,bake,root,struct,sys
routes={1:('Emberfall',85,-5),2:('Lacuna',247,-25),3:('Vesper',12,59)}
route=int(sys.argv[1]);name,ra,dec=routes[route]
def rgb(a,c,b,d):
    return np.stack([a*i+b*j for i,j in zip(c,d)],axis=2)
def field(x,y,veil=False):
    # Center relative to the authored seat, leaving room to look sideways.
    x=x-.038;y=y-.093
    j=route*47
    p=fb(6*x+j,9*y-18,7)
    q=fb(10*x-23,7*y+j,7)
    a=x+.012*q;b=y+.014*p
    edge=fb(28*a+j,24*b,7,.63)
    g=fb(9*a,14*b-j,6,.58)
    w=.0022*edge
    density=np.exp(.45*edge+.23*g)
    ridge=0.
    if route==1:
        # Wind-sculpted ochre columns in a basin of hydrogen emission.
        u=.916*a-.401*b;v=.401*a+.916*b
        gas=exp(((u+.037)/.293)**2+((v-.03)/.192)**2)
        cavity=exp(((u+.09)/.117)**2+((v-.092)/.093)**2)
        for dx,dy,r in [(-.177,-.016,.045),(-.045,.068,.034),(.041,.012,.017),(.126,.127,.043),(.195,-.04,.028)]:
            dv=v-dy
            d=np.sqrt((u-dx+.072*dv+.018*np.sin(21*v+9*dx)+w)**2+np.maximum(dv,0)**2*.63)-r+.115*np.minimum(0,dv)
            ridge+=exp((d/.0054)**2)+.27*exp(((d-.013)/.012)**2)
            gas*=.058+.942/(1+np.exp(np.clip(-d*368,-55,55)))
        hot=exp(((u+.078)/.031)**2+((v-.138)/.029)**2)
        band=exp((u/.34)**4+(v/.237)**4)
        warm=(.162*gas+.172*ridge*band)*density
        glow=(.175*cavity+.74*hot)*(.32+.68*density)
        near=v+.151-.095*np.sin(7*u+.7)+w
        far=u-.173+.29*v+.018*q
        if not veil:return rgb(warm,(1.33,.38,.155),glow,(.53,.83,1.22))
    elif route==2:
        # An inclined, ruptured double-shell nebula with a dim central cavity.
        u=.84*x+.542*y+.056;v=.84*y-.542*x-.013
        radius=np.sqrt((u*.83)**2+(v*1.18)**2)
        d=radius-.144+.011*p+.006*q+w
        f=fb(19*a+81,37*b+51,7,.59)
        strands=0.
        for i in range(6):
            z=d-.009*i+.007*np.sin(47*u+i*.74)+.0032*i*g
            strands+=exp((z/.0025)**2)
        rim=(.068*exp((d/.038)**2)+.109*strands+.031*exp(((d+.052)/.024)**2))*density
        jet=exp(((u+.032*q)/.044)**2+(v/.294)**2)*np.exp(.42*f)
        center=exp((radius/.016)**2)
        near=d+.019+.009*edge
        far=.54*v+u+.079+.031*p
        if not veil:return rgb(rim,(.165,1.09,1.05),.034*jet+.55*center+.058*exp(((d-.052)/.019)**2)*density,(.89,.48,.98))
    else:
        # Two fronts of diffuse reflected light crossing at the saddle.
        u=.91*a-.414*b;v=.414*a+.91*b
        d=v-.091*np.sin(9*u-.17)+w+.011*g
        f=fb(19*u-34,71*d,7,.62)
        cirrus=exp((d/.084)**2+(u/.44)**4)
        for i in range(6):
            ridge+=exp(((d+.012*i-.006*f+.023*np.sin(i*.42+u*16))/.0037)**2)
        knot=exp(((u+.172)/.088)**2+((v+.047)/.048)**2)
        wing=exp(((u-.163)/.16)**2+((v-.121)/.094)**2)
        purple=(.073*cirrus+.119*ridge*cirrus+.37*knot)*density
        peach=(.19*wing+.048*cirrus*np.maximum(0.,f))*np.exp(.48*f)
        near=d-.051+.014*g
        far=v+.104-.36*u+.012*p
        if not veil:return rgb(purple,(.67,.48,1.38),peach,(1.4,.71,.44))
    band=exp((x/.44)**4+(y/.34)**4)
    clump=np.clip(.65+.26*edge+.19*g,0,1)
    absorption=band*exp((far/.058)**2)*clump
    scattering=band*exp(((far-.045)/.014)**2)*density*.43
    pillar=band*exp(((near+.009*g)/.024)**2)*clump
    return np.clip(np.stack([absorption,scattering,pillar],axis=2),0,1)
bake(ra,dec,'T_'+name+'.tga',field)
N=2048
with (root/'Art'/('T_'+name+'Dust.tga')).open('wb') as out:
    out.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,N,N,24,32))
    for start in range(0,N,128):
        y,x=np.mgrid[start:start+128,0:N].astype('f')
        image=field(((x+.5)/N-.5)/.475,(.5-(y+.5)/N)/.475,True)
        out.write(np.round(image[:,:,::-1]*255).astype(np.uint8).tobytes())
print(name,'ready')
