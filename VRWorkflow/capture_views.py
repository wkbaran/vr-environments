"""Run capture(project_dir, level, views) from Unreal Editor Python. See unreal.md."""
from pathlib import Path
import re
import tempfile
import time


def capture(project_dir, level, views, size=(1440, 810)):
    import unreal as ue
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    def ready():
        return (root == Path(project_dir).resolve() and not editor.get_game_world()
                and editor.get_editor_world().get_path_name().split(".")[0] == level)
    if not ready() or getattr(ue, "_vr_capture_busy", False):
        raise RuntimeError("Check project, map, Play state and pending captures")
    views = list(views)
    names = [v[0].lower() for v in views]
    if not views or len(names)!=len(set(names)) or any(
            len(v)!=6 or not re.fullmatch(r"[A-Za-z0-9_-]+", v[0]) for v in views):
        raise ValueError("Use unique simple names and six fields per view")
    camera = editor.get_level_viewport_camera_info()
    if not camera:
        raise RuntimeError("No active level viewport")
    review = root/"Review"
    review.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="Views-", dir=review))
    state = dict(index=0, phase="move", next=0)

    def finish(ok):
        ue.unregister_slate_post_tick_callback(state["token"])
        ue._vr_capture_busy = False
        if ready():
            editor.set_level_viewport_camera_info(*camera)
        if ok:
            (folder/"complete.txt").write_text("\n".join(names), encoding="utf8")
            ue.log("VR captures complete " + str(folder))

    def tick(_dt):
        now = time.monotonic()
        if now < state["next"]:
            return
        try:
            if not ready():
                raise RuntimeError("World or Play state changed")
            if state["index"] == len(views):
                return finish(True)
            name,x,y,z,pitch,yaw = views[state["index"]]
            path = folder/(name+".png")
            if state["phase"] == "move":
                editor.set_level_viewport_camera_info(ue.Vector(x,y,z), ue.Rotator(pitch=pitch,yaw=yaw,roll=0))
                state.update(phase="shoot", next=now+1.5)
            elif state["phase"] == "shoot":
                task = ue.AutomationLibrary.take_high_res_screenshot(*size, path.as_posix())
                state.update(phase="wait", task=task, next=now+.5, deadline=now+600)
            elif path.exists() and path.stat().st_size > 10000:
                with path.open("rb") as f:
                    f.seek(-12, 2)
                    if f.read(12)[4:8] == b"IEND":
                        state.update(index=state["index"]+1, phase="move", next=now+.5)
                        return
            if state["phase"] == "wait" and now > state["deadline"]:
                raise TimeoutError(str(path))
        except Exception:
            if getattr(ue, "_vr_capture_busy", False):
                finish(False)
            raise
    state["token"] = ue.register_slate_post_tick_callback(tick)
    ue._vr_capture_busy = True
    return folder
