"""Entry point invoked by Headless.ps1, never by editor initialization."""
from pathlib import Path
import json
import os
import runpy
import sys
import traceback
import unreal as u

tools = Path(__file__).resolve().parent
root = tools.parent
assert root.name == 'Tideglass'
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve() == root
run = Path(os.environ['TIDEGLASS_HEADLESS_RUN']).resolve()
run_id = os.environ['TIDEGLASS_HEADLESS_ID']
mode = os.environ['TIDEGLASS_HEADLESS_MODE']
revision = int(os.environ['TIDEGLASS_HEADLESS_REVISION'])
assert revision in (2,3)
assert run.parent == (root/'Saved'/'Headless').resolve() and run.name == run_id
assert mode in ('Probe', 'Build', 'Verify') and run.is_dir()
assert u.SystemLibrary.is_unattended(), 'Only use this entry point in unattended mode'
sys.path.insert(0, str(tools))
from scene import LEVEL, LEVEL_V3, COAST_MESHES, PERCH_MESHES, survey, validate, validate_v3, write_survey


def write_result(**fields):
    result = dict(id=run_id, mode=mode, project='Tideglass', revision=revision, **fields)
    tmp = run/'result.tmp'
    tmp.write_text(json.dumps(result, indent=2), encoding='utf-8')
    tmp.replace(run/'result.json')


try:
    if mode == 'Probe':
        write_result(status='ok', engine=u.SystemLibrary.get_engine_version(), unattended=True)
    else:
        # Python commandlets do not load the project's startup level automatically.
        loader = u.get_editor_subsystem(u.LevelEditorSubsystem)
        assert loader, 'LevelEditorSubsystem unavailable in this invocation; try -FullEditor'
        assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Unexpected dirty map'
        target=LEVEL_V3 if revision==3 else LEVEL
        if revision==2 or mode=='Verify':assert loader.load_level(target),'Could not load '+target
        if mode == 'Build':
            # Do not alter the template or any other map. The existing builder
            # imports the assets, replaces only coast actors, then saves the level.
            runpy.run_path(str(tools/('tideglass_v3.py' if revision==3 else 'tideglass.py')))
            assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Map was not saved'
            assert loader.load_level(target), 'Could not reload the built level'
        review=root/'Review'/('V3' if revision==3 else '')
        ready = json.loads((review/'ready.json').read_text())
        assert ready['level'] == target and ready.get('revision') == revision, 'Requested revision not built'
        if revision==3:
            from perch_fingerprint import fingerprint
            assert ready.get('source_fingerprint')==fingerprint(root),'V3 source assets changed since build'
        names=([k+'HQ' for k in COAST_MESHES]+['Perch'+k for k in PERCH_MESHES]) if revision==3 else COAST_MESHES
        for name in names:
            for prefix in ('SM_', 'M_'):
                assert (root/'Content'/('TideglassV3' if revision==3 else 'Tideglass')/(prefix+name+'.uasset')).is_file(), 'Missing saved asset '+prefix+name
        records = survey(target)
        write_survey(run/'scene.json', records)
        counts = validate_v3(records) if revision==3 else validate(records,detail=True)
        # This is separate from Review/scene.json: no captures were generated.
        write_result(status='ok', level=target, rendered=False, **counts)
    u.log('TIDEGLASS HEADLESS '+mode+' OK '+run_id)
except Exception:
    write_result(status='error', error=traceback.format_exc())
    raise
