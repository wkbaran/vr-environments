"""The part of the apartment visible at arm's length. Dimensions in metres."""
detail=random.Random(73221)
def notebook():
 # Bound book with separate page block, headbands and brass foil botanical imprint.
 X=-1.32;Y=.313
 for z in [.445,.469]:B('Hide',X,Y,z,.205,.308,.003,.005,.001)
 B('Pages',X+.0005,Y,.448,.197,.299,.021,.004,.0008)
 B('Hide',X,Y+.149,.446,.205,.009,.024,.004,.002)
 for i in range(6):
  B('Pages',X-.0987,Y,.450+.0031*i,.001,.292,.00047,.0002,.0001)
 B('Twill',X-.079,Y,.472,.011,.307,.0012,.0005,.0001)
 B('Twill',X-.079,Y-.153,.446,.011,.002,.027,.0006,.0004)
 for a in range(40):
  for y in (Y+.135,Y-.147):
   B('Thread',X-.096+a*.00491,y,.472,.00284,.00048,.00027,.00015,.00008)
 for side in [-1,1]:
  for a in range(54):B('Thread',X+.096*side,Y-.138+.00492*a,.472,.00047,.00287,.0003,.0002,.00008)
 # Embossed fern.
 base=Vector((X-.043,Y-.015,.4723))
 tube('Brass',base,base+Vector((.081,.021,0)),.00058,.00022,5)
 for k in range(11):
  for sign in [-1,1]:
   pt=base+Vector((.0064*k,.00165*k,0))
   end=pt+Vector((.016,.005+sign*.024*sin(.46+.22*k),0))
   tube('Brass',pt,end,.00116,.00018,5)
 pen=Vector((-1.402,.216,.478));axis=Vector((.963,.268,0))
 for a,b,ra,rb,mat in [(0,.013,.00056,.0048,'Brass'),(.013,.032,.0048,.005,'Metal'),(.032,.101,.005,.0055,'Seal'),(.101,.106,.006,.006,'Brass'),(.106,.144,.006,.0059,'Seal'),(.144,.148,.0059,.003,'Brass')]:
  tube(mat,pen+axis*a,pen+axis*b,ra,rb,20)
 tube('Brass',pen+axis*.143+Vector((0,0,.005)),pen+axis*.111+Vector((0,0,.007)),.0012,n=9)
notebook()
def fabric(name,n,m,func,texW,texH,hems):
 b=batches[name];previous=None;rim=[[],[],[],[]]
 for j in range(m+1):
  row=[]
  for i in range(n+1):
   pt=func(i/n,j/m)
   row.append(b.point(pt,(texW*i/n,texH*j/m)))
   for edge,test in enumerate((i==0,i==n,j==0,j==m)):
    if test:rim[edge].append(pt)
  if previous:
   for i in range(n):b.face(previous[i],previous[i+1],row[i+1],row[i],smooth=True)
  previous=row
 for r in rim:path_tube(hems,r,.0038,5)
 return rim
def draped(u,v):
 # A folded throw follows the top radius of the backrest. The seating plane stays clear.
 y=-.55+u*.81+.038*sin(5*v+u*2.)+.012*cos(11*u-5*v)
 phi=tau*(u*6+.32*sin(6*u+4*v)+.09*cos(15*u-4*v))
 fold=(.017+.012*sin(18*u+v))*sin(phi)+.005*sin(2.*phi)
 # Roll the weave tightly across both 32 mm shoulders and let the ends ripple.
 ripple=.004+.63*(.035+fold)+.016*(.5+.5*cos(21*u-5*v))**3
 if v<.4:
  x=-2.737-ripple;z=.858-(.4-v)*(1.07+.04*cos(6*u)+.02*sin(10*u))
 elif v<.6:
  a=(v-.4)*5
  r=.036+ripple
  if a<.22:
   t=pi*.5*a/.22
   x=-2.701-r*cos(t);z=.858+r*sin(t)
  elif a>.78:
   t=pi*.5*(a-.78)/.22
   x=-2.557+r*sin(t);z=.858+r*cos(t)
  else:
   x=-2.701+.144*(a-.22)/.56;z=.858+r+.002*sin(pi*(a-.22)/.56)
 else:
  x=-2.521+ripple*(1+.72*(v-.6));z=.858-(v-.6)*(.636+.118*cos(6*u)+.054*sin(11*u))
 return (x,y,z)
rim=fabric('Throw',92,60,draped,1.13,1.91,'Thread')
for edge in (2,3):
 for j,point in enumerate(rim[edge]):
  pt=Vector(point);v=pt+Vector((detail.uniform(-.006,.006),detail.uniform(-.004,.004),detail.uniform(-.051,-.031)))
  tube('Thread',pt,v,.0024,.0014,5)
def benchthrow(u,v):
 # The second fold falls over the window bench lip into the walking side.
 h=sin(26*u+3.2*sin(4*v+u))*.012+.004*sin(70*u+v*3)+.043*sin(pi*v)**2*(.5+.5*cos(17*u-13*v+2*sin(9*u)))**3
 y=-2.394+.413*u+.012*cos(v*8+u)
 if v<.63:return (-.158-v*.88,y,.519+h+.006*sin(12*v))
 if v<.76:
  a=(v-.63)/.13*pi/2
  return (-.7124-(.071+h)*sin(a),y,.45+(.071+h)*cos(a))
 return (-.7834-h-.012*sin(v*2*pi),y,.45-1.19*(v-.76)+.026*sin(6*u)*((v-.76)/.24))
fabric('Throw',51,51,benchthrow,.811,1.8,'Thread')
# Bronze inset door and finger pull with a recessed, unlit header gasket.
B('Seal',-2.935,-2.842,.002,1.27,.016,2.654)
B('Timber',-2.94,-2.824,.016,1.222,.025,2.608)
for x in [-3.574,-2.296]:B('Metal',x,-2.81,.004,.021,.082,2.656)
B('Metal',-2.935,-2.811,2.634,1.296,.081,.024)
B('Seal',-2.935,-2.803,2.614,1.228,.017,.009)
for z in [1.097,1.367]:tube('Metal',(-2.497,-2.812,z),(-2.497,-2.742,z),.016)
tube('Brass',(-2.497,-2.742,1.049),(-2.497,-2.742,1.42),.012,n=20)
# Flush drawer reveals and recessed brass pulls.
for x in [-3.756,-2.72,-1.671]:
 for z in [.099,.374]:
  B('Timber',x,1.68,z,1.012,.025,.263,.009,.002)
  B('Seal',x,1.665,z+.208,.245,.012,.021,.004,.003)
  B('Brass',x,1.654,z+.221,.253,.019,.008,.003,.001)
# Glazing seals, slot drains and a slender strip of bronze on the interior shoe.
B('Seal',-.033,-.4,.096,.043,4.836,.007)
B('Seal',-.112,-.40,.074,.01,4.836,.014)
for j in range(21):B('Seal',-.082,-2.695+j*.228,.096,.009,.147,.001,.003,.0003)
for j,(xx,yy,zz,rad) in enumerate([(-1.30,1.82,2.595,.101),(-1.31,1.83,2.127,.091),(-1.33,1.82,1.659,.092),(-1.96,1.83,.723,.124),(-1.53,1.84,2.595,.103),(-2.51,1.86,2.595,.099),(-3.54,1.87,2.595,.106),(-1.47,1.83,1.191,.089),(-2.51,1.84,1.659,.091)]):
 round_column('Stone',xx,yy,zz,rad*.76,.094,rad,38)
 round_column('Brass',xx,yy,zz+.091,rad,.006,n=38)
 round_column('Seal',xx,yy,zz+.097,rad*.94,.002,n=38)
# A train of heart-shaped climbing leaves supported by the upper planter.
for k in range(11):
 m=batches['Creeper'];L=detail.uniform(.28,1.43);q=detail.uniform(0,tau)
 old=Vector((-1.30+.067*cos(q),1.82,2.698))
 count=int(23*L)
 for i in range(1,count+1):
  s=i/count
  a=q+s*4.9
  pt=Vector((-1.183+.117*cos(a)+.027*sin(4*a),1.642+.038*sin(a),2.698-L*s))
  tube('Creeper',old,pt,.0026,.0019,5)
  sign=(-1)**i;w=detail.uniform(.022,.045)*(1.05-.42*s)
  mid=pt+Vector((sign*w,-.75*w,-.69*w))
  tip=mid+Vector((.66*sign*w,-.44*w,-1.44*w))
  e=Vector((w*.64,w*detail.uniform(-.46,.46),w*.38*sign))
  for side in [-1,1]:
   c=mid+side*e+Vector((0,.008,0))
   ids=[m.point(x) for x in (pt,c.lerp(pt,.51)+Vector((0,0,w*.39)),c,tip,mid)]
   m.face(*ids,smooth=True)
  tube('Creeper',pt,tip,.00074,.00029,5)
  old=pt
