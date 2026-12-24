"""Build R to switch weather and separate roof, forest and drip mix controls."""
from pathlib import Path
import runpy,unreal as u
root=Path(__file__).resolve().parents[1]
s=runpy.run_path(str(root/'Tools/storm_place.py'),run_name='storm_helpers')
layers,a,E,get,prop,base=[s[k] for k in ('layers','a','E','get','prop','base')]
B=u.BlueprintToolset
folder=base+'Controls'
name='BP_Rain'
refs={n:a[n] for n in ['Drizzle','PaneRain','Cascade']}
refs.update({n:a['Rain '+n] for n in layers})
def build():
 bp=B.create(folder,name,u.Actor)
 g=B.get_graph(bp,'EventGraph')
 for n in refs:B.add_object_variable(bp,'Ref_'+n,u.AmbientSound if n in layers else u.StaticMeshActor)
 B.compile_blueprint(bp)
 for n in refs:u.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp,'Ref_'+n,True)
 B.compile_blueprint(bp)
 def node(n,x,y):
  return B.create_node(g,n,u.IntPoint(x,y))
 links=[]
 values=[]
 def wire(a,b,i=0,j=0):links.append((a,b,i,j))
 def val(a,i,v):values.append((a,i,str(v)))
 for row,(key,group) in enumerate([('R','Weather'),('Five','Roof'),('Six','Forest'),('Seven','Drips')]):
  y=row*1560
  event=B.add_event(bp,'entry Key|'+key,u.IntPoint(0,y))
  flip=node('/Engine/EditorBlueprintResources/StandardMacros.FlipFlop',228,y)
  wire(event,flip)
  for branch in [0,1]:
   prev=flip
   output=branch
   yy=y+branch*720
   x=518
   for n in refs:
    if group!='Weather' and (n not in layers or layers[n][-1]!=group):continue
    ref=node('self.Ref_'+n,x,yy+281)
    if n in layers:
     target=node('AmbientSound.AudioComponent',x,yy+357)
     if group=='Weather':
      op=node('AudioComponent.AdjustVolume',x,yy)
      val(op,2,.95 if branch else layers[n][-2])
      val(op,3,1 if branch else .00001)
     else:
      op=node('AudioComponent.SetVolumeMultiplier',x,yy)
      val(op,2,layers[n][2]*(1 if branch else .25))
    else:
     target=node('StaticMeshActor.StaticMeshComponent',x,yy+362)
     op=node('MeshComponent.SetScalarParameterValueOnMaterials',x,yy)
     val(op,2,'StopAt')
     if branch:val(op,3,-1)
     else:wire(node('KismetSystemLibrary.GetGameTimeInSeconds',x,yy+476),op,0,3)
    wire(ref,target)
    wire(target,op,0,1)
    wire(prev,op,output,0)
    prev=op
    output=0
    x+=506
 nodes=list(dict.fromkeys([n for l in links for n in l[:2]]))
 info=dict(zip(nodes,B.get_node_infos(nodes)))
 for n,i,v in values:B.set_pin_value(info[n].input_pins[i].pin_id,v)
 for src,dst,i,j in links:B.connect_pins(info[src].output_pins[i].pin_id,info[dst].input_pins[j].pin_id)
 errors=B.compile_blueprint(bp)
 assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE,list(errors)
 assert E.save_loaded_asset(bp,False)
 return bp
bp=u.load_asset(folder+'/'+name) if E.does_asset_exist(folder+'/'+name) else build()
assert bp.get_editor_property('status')==u.BlueprintStatus.BS_UP_TO_DATE
control=get('Rain controls',bp.generated_class(),(-430,0,15))
prop(control,auto_receive_input=u.AutoReceiveInput.PLAYER0)
for n,obj in refs.items():
 control.set_editor_property('Ref_'+n,obj)
 assert control.get_editor_property('Ref_'+n)==obj
