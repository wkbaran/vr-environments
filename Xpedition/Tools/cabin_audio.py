import unreal as u, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==root
E=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def prop(o,**kw):
    for k,v in kw.items():o.set_editor_property(k,v)
    return o
import hashlib, runpy
layout=runpy.run_path(str(root/'Tools/place.py'))
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
base='/Game/Xpedition/'
d=root/'Art/Sound'
for name,rec in json.loads((d/'manifest.json').read_text()).items():
    assert hashlib.sha256((d/('A_'+name+'.wav')).read_bytes()).hexdigest()==rec['sha256']
    path=base+'Audio/A_'+name
    if not E.does_asset_exist(path):
        task=prop(u.AssetImportTask(),filename=str(d/('A_'+name+'.wav')),destination_path=base+'Audio',automated=True,replace_existing=False,save=True)
        tools.import_asset_tasks([task])
    snd=u.load_asset(path)
    assert snd,name
    prop(snd,looping=rec['loop'],compression_quality=100)
    if rec['loop']: prop(snd,virtualization_mode=u.VirtualizationMode.PLAY_WHEN_SILENT)
    assert E.save_loaded_asset(snd,False)
    print(name,snd.get_editor_property('duration'),snd.get_editor_property('looping'))
    assert abs(snd.get_editor_property('duration')-rec['seconds'])<.01
layout['sounds']()
actors=layout['actor'].get_all_level_actors()
sources=[a.get_component_by_class(u.AudioComponent).get_editor_property('sound').get_name() for a in actors if isinstance(a,u.AmbientSound)]
print('CABIN sources',sources)
assert sorted(sources)==sorted(['A_Water','A_Music']+['A_'+k for k in json.loads((d/'manifest.json').read_text())])
assert levels.save_current_level()
print('CABIN ship audio complete')
