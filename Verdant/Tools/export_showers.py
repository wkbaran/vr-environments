"""Export the original, unmodified rain assets for rebuilding the 113-second mix."""
from pathlib import Path
import unreal as u
root=Path(__file__).resolve().parents[1]
assert root==Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
out=root/'Saved/SquallSources'
out.mkdir(exist_ok=True)
success=[]
for n in ['CanopyRain','BasinRain','RainExterior','EaveWest','EaveEast','RunoffWest']:
 obj=u.load_asset('/Game/Verdant/Audio/A_'+n)
 file=out/(obj.get_name()+'.wav')
 task=u.AssetExportTask()
 for k,v in dict(object=obj,filename=str(file),automated=True,prompt=False,replace_identical=False).items():task.set_editor_property(k,v)
 success.append((n,file.exists() or u.Exporter.run_asset_export_task(task)))
assert all(ok for _,ok in success),success
