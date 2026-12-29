"""Industrial picture light over Bay 17. Run in background Blender."""
from pathlib import Path
text=Path(__file__).with_name('galley.py').read_text(encoding='utf-8-sig')
exec(text[:text.index('def mug(')])
# Gasket and wall box with two curved support arms.
soft('Seal',.003,0,-.048,.024,.256,.096,.01)
soft('Steel',.019,0,-.044,.022,.248,.088,.009)
for s in (-1,1):
 for z in (-.026,.026):bolt(.029,s*.102,z)
 y=s*.074
 face('Metal',.029,y,0,.018,.012)
 sweep('Steel',[(.04,y,0),(.065,y,0),(.078,y,.005),(.101,y,.028),(.114,y,.034),(.141,y,.034)],.009)
 face('Seal',.12,y,.034,.013,.018)
# Enamel canopy and rolled brass edge. Nested diffuser, ferrules and wire guard.
soft('Petrol',.171,0,.007,.112,.379,.044,.02)
soft('Steel',.171,0,-.004,.128,.398,.028,.013)
soft('Metal',.171,0,-.009,.131,.401,.008,.012)
soft('Seal',.171,0,-.016,.122,.394,.01,.012)
pipe('Warm',(.171,-.165,-.018),(.171,.165,-.018),.022,32)
for s in (-1,1):
 pipe('Metal',(.171,s*.155,-.018),(.171,s*.164,-.018),.025,24)
 pipe('Steel',(.171,s*.164,-.018),(.171,s*.182,-.018),.027,24)
 bolt(.234,s*.173,.009)
for y in (-.126,-.042,.042,.126):
 sweep('Steel',[(.171+.030*cos(j*tau/24),y,-.014-.030*sin(j*tau/24)) for j in range(13)],.0018,8)
finish('TagLamp')
(out/'TagLamp.json').write_text(json.dumps(stats['TagLamp'],indent=2))
print(stats['TagLamp']['slots'])
