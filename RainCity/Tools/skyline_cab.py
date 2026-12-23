"""Night livery for the short-range terrace shuttles."""
from nocturne import *
from nocturne_util import mesh

def materials():
 from nocturne_11 import finish
 # Soft reflected skyline bands follow the view, with warmer light near the signage.
 coat="""
float3 n=normalize(N);
float3 r=reflect(-V,n);
float f=1-saturate(abs(dot(n,V)));
float strip=r.y*6+r.x*3+.00028*P.y;
float edge=pow(f,3);
float horizon=exp2(-12*abs(r.z-.13));
float3 cyan=float3(.12,.51,.83);
float3 gold=float3(1.06,.42,.15);
float3 neon=lerp(cyan,gold,smoothstep(.37,.94,sin(strip)));
float glint=pow(saturate(.51+.49*cos(4*strip+.00057*P.x)),7);
float3 sky=neon*horizon*(.19+.7*glint)+cyan*(.37*edge+.22*pow(saturate(r.z),4));
float3 key=float3(.31,.58,.94)*pow(saturate(dot(r,normalize(float3(-.92,.16,.48)))),14);
float shade=.25+.4*saturate(n.z+.38)+.37*abs(n.x)+.10*sin(.00026*P.y);
"""
 m={}
 for k,(color,kgloss) in {'Hull':('.079,.115,.164',.53),'Trim':('.019,.024,.041',.22),'Metal':('.23,.36,.48',.84),'Gold':('1.52,.508,.048',.73),'Pearl':('.83,1.17,1.31',.79),'Glass':('.011,.052,.1',1.13)}.items():
  m[k]=finish('Aero'+k,coat+f'return float3({color})*shade+(sky+key)*{kgloss};')
 # Warm interior with dark seatbacks silhouetted against the opposite windows.
 m['Cabin']=finish('AeroCabin',coat+"""
float2 p=UV;
float h=saturate((p.y-.45)*1.9);
float x=p.x+.085*V.y;
float seats=min(abs(x+1.29),min(abs(x+.31),abs(x-.44)));
float back=(1-smoothstep(.12,.17,seats+.054*h))*(1-smoothstep(.56,.67,h));
float head=(1-smoothstep(.074,.119,seats))*(1-smoothstep(.74,.84,h));
float dim=1-.86*max(back,head);
float gradient=.17+.57*h+.22*smoothstep(.83,.94,h);
float3 tint=lerp(float3(1.91,.88,.26),float3(.17,.66,.94),smoothstep(.22,.64,p.x));
float3 inside=tint*gradient*dim*1.63;
float flash=pow(saturate(.52+.48*sin(11*p.x+strip*.4+.00075*P.y)),8);
return inside+sky*.75+cyan*(.13+.69*flash)*(.3+.7*h)+gold*.9*smoothstep(.945,.97,p.y);
""")
 m['Fan']=finish('AeroFan',"""
float a=atan2(UV.y,UV.x);
float r=length(UV);
float rotor=.48+.32*sin(9*a+18*r-15*T)+.16*sin(18*a-29*T);
return float3(.086,.42,.81)*(.53+rotor)+float3(.29,1.02,1.6)*smoothstep(.27,.49,r);""")
 m['Sign']=finish('AeroSign',"""
float2 p=float2((UV.x+.72)*.99,(UV.y-1.206)*9.9);
// Four dark stencil letters on the illuminated roof marshal light.
float2 q=float2((p.x-.23)*7.4,p.y);
float x=frac(q.x);
float y=q.y;
float a=step(.11,x)*step(x,.86)*step(.08,y)*step(y,.84);
float Tbar=max(step(.67,y),step(abs(x-.49),.105));
float Abar=max(step(abs(y-.41),.067),max(step(.67,y),step(.19,abs(x-.49))));
float Xbar=step(abs(abs(x-.49)-abs(y-.46)*.83),.122);
float Ibar=max(step(abs(x-.49),.102),step(.248,abs(y-.46)));
float glyph=(q.x<1?Tbar:q.x<2?Abar:q.x<3?Xbar:Ibar)*a*step(0,q.x)*step(q.x,4);
return float3(5.4,2.23,.36)*(1-.97*glyph);""")
 for k,v in {'Amber':'float3(3.87,1.57,.26)','Ice':'float3(1.8,5.15,8.4)*(.89+.095*sin(2.42*T+.001*P.x))','Stop':'float3(9.5,.14,.034)','Beacon':'float3(1.3,.24,.09)+float3(12,1.27,.08)*pow(saturate(cos(3.1*T+.0001*P.x)),35)'}.items():
  m[k]=finish('Aero'+k,'return '+v+';')
 return m

def outfit(c,i,model,paints):
 c.modify();c.set_static_mesh(model)
 for j,slot in enumerate(model.static_materials):
  k=str(slot.material_slot_name)
  if k=='Coach':k='Pearl' if i else 'Gold'
  c.set_material(j,paints[k])
def upgrade():
 model=mesh('SM_SkylineCabV3')
 paints=materials()
 names=[]
 for i,tag in enumerate(['AirTaxiWest','AirTaxiEast']):
  a,=[a for a in actors() if a.actor_has_tag(tag)]
  outfit(a.static_mesh_component,i,model,paints)
  names.append(lab(a))
 return dict(actors=names,extent=model.get_bounds().box_extent.to_tuple(),slots=[str(v.material_slot_name) for v in model.static_materials])
