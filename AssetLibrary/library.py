"""Manage verified source files for independent Unreal projects. Python 3.10+."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import sys
import tempfile
from urllib.parse import urlsplit, quote
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
BLOCK = 1024 * 1024


def checked(root, relative):
    parts = relative.split("/")
    for part in parts:
        if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.@ -]*", part)
                or part.endswith((".", " ")) or PureWindowsPath(part).is_reserved()):
            raise ValueError(f"Unsafe path component in {relative!r}")
    target = root.joinpath(*parts)
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path outside {root}: {relative}")
    return target


def catalog(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["schema"] != 1:
        raise ValueError("Unsupported catalog version")
    assets = data["assets"]
    for key, asset in assets.items():
        if not re.fullmatch(r"[a-z0-9-]+@[1-9][0-9]*", key):
            raise ValueError(f"Expected a versioned ID: {key}")
        for field in ("title", "source", "creator", "license", "evidence", "recipe",
                      "scale", "origin", "folder", "files"):
            if not asset[field]:
                raise ValueError(f"Missing {field} in {key}")
        if asset["distribution"] != "public":
            raise ValueError(f"Keep restricted content outside the public catalog: {key}")
        names = set()
        for item in asset["files"]:
            name = item["name"]
            if "/" in name or name.casefold() in names:
                raise ValueError(f"Invalid or duplicate filename: {name}")
            checked(HERE, asset["folder"] + "/" + name)
            names.add(name.casefold())
            if (not re.fullmatch("[0-9a-f]{64}", item["sha256"])
                    or item["bytes"] <= 0 or not item["role"]):
                raise ValueError(f"Invalid file record: {name}")
    for world, spec in data["worlds"].items():
        targets = set()
        for key in spec["assets"]:
            asset = assets[key]
            for item in asset["files"]:
                target = (asset["folder"] + "/" + item["name"]).casefold()
                if target in targets:
                    raise ValueError(f"Duplicate {world} destination: {target}")
                targets.add(target)
    return data


def digest(stream, output=None, limit=None):
    sha = hashlib.sha256()
    size = 0
    while chunk := stream.read(BLOCK):
        size += len(chunk)
        if limit is not None and size > limit:
            raise ValueError("Source exceeds declared size")
        sha.update(chunk)
        if output is not None:
            output.write(chunk)
    return size, sha.hexdigest()


def verify(path, item):
    if not path.is_file():
        raise ValueError(f"Missing file: {path}")
    with path.open("rb") as stream:
        if digest(stream) != (item["bytes"], item["sha256"]):
            raise ValueError(f"Checksum mismatch, existing file preserved: {path}")


def install(stream, target, item):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
        pending = Path(tmp.name)
    try:
        with pending.open("wb") as out:
            actual = digest(stream, out, item["bytes"])
        if actual != (item["bytes"], item["sha256"]):
            raise ValueError(f"Unexpected source bytes for {item['name']}")
        # Publish only complete files. Both operations fail if another writer won.
        if os.name == "nt":
            pending.rename(target)
        else:
            os.link(pending, target)
    finally:
        pending.unlink(missing_ok=True)


def source(args, item, relative, cached):
    if args.action == "restore":
        return cached.open("rb")
    if args.action == "fetch":
        base = args.mirror.rstrip("/")
        url = urlsplit(base)
        if url.scheme != "https" or not url.hostname or url.query or url.fragment or url.username:
            raise ValueError("Supply an HTTPS mirror root without credentials or query strings")
        remote = base + "/" + quote(cached.parent.name + "/" + item["name"], safe="/@")
        return urlopen(remote, timeout=60)
    if args.lfs:
        h = item["sha256"]
        return checked(args.lfs, f"{h[:2]}/{h[2:4]}/{h}").open("rb")
    return checked(args.project, relative).open("rb")


def run(args, data):
    assets = data["assets"]
    worlds = data["worlds"]
    if args.selection in worlds:
        keys = worlds[args.selection]["assets"]
    elif args.selection in assets:
        keys = [args.selection]
    elif args.selection is None:
        keys = list(assets)
    else:
        raise ValueError(f"Unknown world or asset: {args.selection}")
    jobs = []
    size = count = 0
    for key in keys:
        asset = assets[key]
        if args.action == "list":
            users = ", ".join(w for w in worlds if key in worlds[w]["assets"])
            print(f"{key:44} {asset['title']}  [{users}]")
        for item in asset["files"]:
            count += 1
            size += item["bytes"]
            if args.action == "list":
                continue
            cached = checked(args.cache, key + "/" + item["name"])
            relative = asset["folder"] + "/" + item["name"]
            target = checked(args.to, relative) if args.action == "restore" else cached
            if args.action == "verify" or target.exists():
                verify(target, item)
                continue
            if args.action == "restore":
                verify(cached, item)
            jobs.append((item, relative, cached, target))
    for item, relative, cached, target in jobs:
        with source(args, item, relative, cached) as stream:
            install(stream, target, item)
    print(f"{len(keys)} sets, {count} files, {size/1048576:.1f} MiB. "
          f"{len(jobs)} written.")
    if args.action != "list":
        print("Cache:", args.cache.resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(os.getenv("VR_ASSET_CACHE", HERE / "Cache")))
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("list", "verify", "seed", "restore", "fetch"):
        cmd = sub.add_parser(action)
        cmd.add_argument("selection", metavar="WORLD_OR_ID",
                         **({"nargs": "?"} if action in ("list", "verify") else {}))
        if action == "seed":
            src = cmd.add_mutually_exclusive_group(required=True)
            src.add_argument("--project", type=Path, help="Source project root")
            src.add_argument("--lfs", type=Path, help="Local .git/lfs/objects directory")
        if action == "restore":
            cmd.add_argument("--to", required=True, type=Path, help="Destination project or staging root")
        if action == "fetch":
            cmd.add_argument("--mirror", required=True, help="Trusted HTTPS copy of the cache tree")
    describe = sub.add_parser("describe")
    describe.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    if args.action == "describe":
        records = []
        for path in args.files:
            with path.open("rb") as stream:
                size, sha = digest(stream)
            records.append(dict(name=path.name, role="", bytes=size, sha256=sha))
        print(json.dumps(records, indent=2))
        return
    run(args, catalog(HERE / "catalog.json"))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as err:
        sys.exit(f"Asset library: {err}")
