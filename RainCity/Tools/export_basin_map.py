"""Retain the original map's interaction design, render the shared compiled layout."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1]

def export():
    layout=json.loads((ROOT/'Layout/neon_basin.json').read_text(encoding='utf-8'))
    s=(ROOT/'Layout/Neon Basin Original.html').read_text(encoding='utf-8')
    s=re.sub(r'<link rel="stylesheet" href="https://fonts.googleapis.com[^>]+>','',s)
    s=s.replace('A plan view of the city below the hillside terrace, redrawn from the rainy night scene.','The shared layout for Rain City V2. Select a landmark to inspect its position, distance and height.')
    s=s.replace('Estimated extent 3.0 × 2.25 km. North is the direction the terrace faces.','<span id="layout-status">Loading shared layout…</span>')
    s=re.sub(r'<p class="note">.*?</p>', '<p class="note">An artistic plan inspired by the reference scene. Distances and heights are design choices. Building footprints, districts, roads and landmark anchors match the Unreal build; landmark icons are simplified. The terrace symbol is enlarged for readability—the actual lounge remains 5.45 × 4.9 m. The blue cone marks the shelter opening, not headset field of view.</p>',s,flags=re.S)
    s=s.replace('<script>','<script id="layout-snapshot" type="application/json">'+json.dumps(layout,separators=(',',':')).replace('<','\\u003c')+'</script>\n<script>',1)
    s=s.replace('(function(){\n\'use strict\';', '''(async function(){
'use strict';
var LAYOUT;
if(location.protocol==='file:')LAYOUT=JSON.parse(document.getElementById('layout-snapshot').textContent);
else {var response=await fetch('neon_basin.json',{cache:'no-store'});if(!response.ok)throw new Error('Shared layout could not be loaded');LAYOUT=await response.json();}
document.getElementById('layout-status').textContent=(LAYOUT.map.width*LAYOUT.map.metres_per_unit*LAYOUT.world.city_scale/1000)+' × '+(LAYOUT.map.height*LAYOUT.map.metres_per_unit*LAYOUT.world.city_scale/1000)+' km · city scale '+LAYOUT.world.city_scale+'× · basin '+(LAYOUT.world.terrace_elevation_m-LAYOUT.world.ground_elevation_m)+' m below terrace. North faces outward. Revision '+LAYOUT.revision+(location.protocol==='file:'?' · saved snapshot':' · shared layout');''')
    s=s.replace('M_PER_UNIT=2.5','M_PER_UNIT=LAYOUT.map.metres_per_unit*LAYOUT.world.city_scale')
    s=re.sub(r'var RIVER=.*?;\n','var RIVER=LAYOUT.river.d;\n',s,count=1)
    for var,key in [('ROADS','roads'),('DIST','districts'),('POIS','landmarks')]:
        s=re.sub(r'var '+var+r'=\[.*?\n\];','var '+var+'=LAYOUT.'+key+';',s,count=1,flags=re.S)
    start=s.index('  var mx=0,my=0,minx=1e9');end=s.index('G.districts.innerHTML=dfill;',start)
    s=s[:start]+''' });
LAYOUT.buildings.forEach(function(b){
  var d=DIST.find(function(d){return d.id===b.district}),h=b.height_m/1200;
  shadows+=rect(b.x+3,b.y+3,b.width,b.depth,b.rotation,'fill="#000" fill-opacity=".55"');
  blocks+=rect(b.x,b.y,b.width,b.depth,b.rotation,'data-building-id="'+b.id+'" fill="'+d.col+'" fill-opacity="'+(.16+.58*h).toFixed(2)+'" stroke="'+d.col+'" stroke-opacity=".4" stroke-width=".4"');
});
'''+s[end:]
    start=s.index('F+=pyramid(480,450');end=s.index('G.features.innerHTML=F;',start)
    s=s[:start]+'''LAYOUT.landmarks.forEach(function(p){
  var x=p.x,y=p.y,w=p.width_m/M_PER_UNIT;
  if(p.id==='obsidian'||p.id==='lesser')F+=pyramid(x,y,w/2,p.id==='obsidian'?8:14);
  else if(p.id==='fountain'||p.id==='halo'||p.id==='grid'){
    var color=p.id==='halo'?'#ffb347':'#33e6e8';
    [1,.7,.35].forEach(function(k){F+='<circle cx="'+x+'" cy="'+y+'" r="'+Math.max(5,w*.5*k)+'" fill="none" stroke="'+color+'" stroke-width="1.3" filter="url(#glow)"/>'});
  } else if(p.id==='terrace'){
    F+=rect(x,y,22,14,0,'fill="#77301b" stroke="#ffb347" stroke-width="1.5"');
    F+=rect(x-7,y,4,9,0,'fill="#e25d3c"')+rect(x+7,y,4,9,0,'fill="#e25d3c"');
  } else if(p.height_m>0 && p.id!=='skybridge') {
    F+=tower(x,y,w,w*1.1,0,'#102436',p.id==='jelly'?'#a278ff':p.id==='window'?'#ffb347':'#33e6e8',1.4);
    if(p.id==='core')[-.6,.6].forEach(function(k){F+=tower(x+w*k,y,w*.62,w,0,'#123c3d','#2de2c0',1)});
  }
});
'''+s[end:]
    start=s.index('G.cone.innerHTML=');end=s.index('\n',start)
    s=s[:start]+'''var coneX=LAYOUT.viewpoint.x,coneY=LAYOUT.viewpoint.y,half=Math.tan(LAYOUT.world.opening_degrees*Math.PI/360)*coneY;
G.cone.innerHTML='<polygon points="'+coneX+','+coneY+' '+(coneX-half)+',0 '+(coneX+half)+',0" fill="url(#gCone)"/><path d="M'+(coneX-half)+',0 L'+coneX+','+coneY+' L'+(coneX+half)+',0" fill="none" stroke="#33e6e8" stroke-opacity=".4" stroke-dasharray="6 6"/>';
'''+s[end:]
    needle="  if(fly){var w=Math.min(view.w,460);"
    s=s.replace(needle,'''  var info=document.createElement('dl');
  info.innerHTML='<div><dt>Distance from the seat</dt><dd>'+(p.distance_m/1000).toFixed(2)+' km · '+Math.abs(p.bearing_degrees).toFixed(1)+'° '+(p.bearing_degrees<0?'left':p.bearing_degrees>0?'right':'ahead')+'</dd></div><div><dt>Height above basin</dt><dd>'+p.height_m.toLocaleString()+' m'+(p.height_m?' · top '+(LAYOUT.world.ground_elevation_m+(p.base_raise_m||0)+p.height_m-LAYOUT.world.terrace_elevation_m).toLocaleString()+' m relative to terrace':'')+'</dd></div>';
  if(p.id==='terrace')info.innerHTML='<div><dt>Seated viewpoint</dt><dd>Basin '+(LAYOUT.world.terrace_elevation_m-LAYOUT.world.ground_elevation_m)+' m below · shelter opening '+LAYOUT.world.opening_degrees.toFixed(1)+'°.</dd></div>';
  DETAIL.appendChild(info);
'''+needle)
    s=s.replace("LAYERS[k].forEach(function(g){g.hidden=!cb.checked})","LAYERS[k].forEach(function(g){g.style.display=cb.checked?'':'none'})")
    s=s.replace('})();\n</script>', '''})().catch(function(error){document.getElementById('layout-status').textContent=error.message;document.getElementById('detail').textContent='Unable to load the shared city layout. Please reopen the map from its project folder.';console.error(error)});
</script>''')
    target=ROOT/'Layout/Neon Basin Map.html';target.write_text(s,encoding='utf-8')
    return target
if __name__=='__main__':print(export())
