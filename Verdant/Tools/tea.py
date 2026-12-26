before=mark()
service_src=(root/'Tools/tea_service.py').read_text(encoding='utf8')
exec(service_src[:service_src.index('for i in range(14):')])
# Use one continuous skinned tube through the service's original beak path.
b=batches['Pot']
last=None
for j in range(49):
 f=j/48
 radius=.025-.012*f
 center=Vector((x,y-.056-.105*f,.494+.089*f**1.58))
 slope=Vector((0,-.105,.089*1.58*f**.58)).normalized()
 U=Vector((1,0,0));V=slope.cross(U)
 ring=[b.point(center+radius*(U*cos(i*tau/40)+V*sin(i*tau/40))) for i in range(40)]
 if last:b.connect(last,ring)
 last=ring
for r,d in [(.0124,.0006),(.010,.0006),(.0096,-.0001),(.0096,-.012)]:
 ring=[b.point(center+d*slope+r*(U*cos(i*tau/40)+V*sin(i*tau/40))) for i in range(40)]
 b.connect(last,ring)
 last=ring
tube('Seal',center-.012*slope,center-.0118*slope,.00965,n=40)
exec(service_src[service_src.index('for x,y in [(-.257'):])
transform(before,lambda x,y,z:(x+.162+X,y-.055+Y-.244,z-.44+top))
