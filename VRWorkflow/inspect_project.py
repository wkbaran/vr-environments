"""Read-only UE project inventory. Standard Python 3.9+, no imports from the project."""
import json
import sys
from pathlib import Path

def inspect(project):
    root = project.parent
    desc = json.loads(project.read_text(encoding="utf-8-sig"))
    ini = root / "Config/DefaultEngine.ini"
    values = {}
    keys = {"EditorStartupMap", "GameDefaultMap", "DefaultGraphicsRHI",
            "r.ForwardShading", "vr.InstancedStereo", "r.AntiAliasingMethod",
            "r.MSAACount", "D3D11TargetedShaderFormats", "D3D12TargetedShaderFormats"}
    if ini.is_file():
        for line in ini.read_text(encoding="utf-8-sig").splitlines():
            k, sep, v = line.strip().partition("=")
            k = k.strip().lstrip("+")
            if sep and k in keys:
                values.setdefault(k, []).append(v.strip())
    warnings = []
    maps = {}
    for k in ("EditorStartupMap", "GameDefaultMap"):
        name = values.get(k, [""])[-1].split(".")[0]
        maps[k] = name
        if not name:
            warnings.append(k + " unspecified in DefaultEngine.ini")
        elif name.startswith("/Game/") and not (root / "Content" / (name[6:] + ".umap")).is_file():
            warnings.append("Missing map file " + name)
    if maps["EditorStartupMap"] != maps["GameDefaultMap"]:
        warnings.append("Editor and game defaults differ. Check the explicit launch map.")
    def paths(pattern):
        return sorted(p.relative_to(root).as_posix() for p in root.glob(pattern) if p.is_file())
    log = max((root/"Saved/Logs").glob("*.log"), key=lambda p:p.stat().st_mtime_ns, default=None)
    return dict(project=str(project), engine=desc.get("EngineAssociation"),
                enabled_in_descriptor=[p["Name"] for p in desc.get("Plugins",[]) if p.get("Enabled")],
                config=values, warnings=warnings, editor_scripts=paths("Content/Python/*.py"),
                checks=paths("Tools/verify*.py")+paths("Tools/check*.py"),
                guides=paths("Tools/*.md"), markers=paths("Review/**/ready.json"),
                latest_log=str(log) if log else None)

if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
    files = ([target] if target.is_file() and target.suffix==".uproject" else
             sorted(target.glob("*.uproject")) or sorted(target.glob("*/*.uproject")))
    if not files:
        sys.exit("No .uproject here or one folder down. Check the project path.")
    print(json.dumps([inspect(p) for p in files], indent=2))
