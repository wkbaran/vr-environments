"""Verify and optionally stage pinned source assets. No network, editor or GPU."""
import argparse
import os
from pathlib import Path
import sys
import zipfile

WORLD = Path(__file__).resolve().parents[1]
LIB = WORLD.parent / "AssetLibrary"
sys.path.insert(0, str(LIB))
import library


def unpack(archive, record, folder):
    """Accept only the regular files listed in this snapshot of the archive."""
    with zipfile.ZipFile(archive) as z:
        actual = [dict(path=i.filename, bytes=i.file_size, crc32=f"{i.CRC:08x}")
                  for i in z.infolist()]
        if actual != record["members"]:
            raise ValueError(f"Unexpected archive contents in {archive}")
        for entry in actual:
            target = library.checked(folder, entry["path"])
            with z.open(entry["path"]) as raw:
                size, sha = library.digest(raw, limit=entry["bytes"])
            if size != entry["bytes"]:
                raise ValueError(f"Incomplete archive member {target.name}")
            signature = dict(bytes=size, sha256=sha)
            if target.exists():
                library.verify(target, signature)
            else:
                with z.open(entry["path"]) as raw:
                    library.install(raw, target, signature)
                library.verify(target, signature)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(os.getenv("VR_ASSET_CACHE", LIB/"Cache")))
    parser.add_argument("--inbox", type=Path, help="Seed missing entries from exact matching filenames")
    parser.add_argument("--stage", action="store_true", help="Prepare files in Saved/SourceReview")
    args = parser.parse_args()
    data = library.catalog(LIB / "catalog.json")
    spec = data["worlds"]["Amayadori"]
    dest = WORLD / "Saved/SourceReview"
    jobs = []
    missing = []
    for key in spec["assets"]:
        asset = data["assets"][key]
        for f in asset["files"]:
            target = library.checked(args.cache, key + "/" + f["name"])
            if not target.exists() and args.inbox:
                src = library.checked(args.inbox, f["name"])
                if src.is_file():
                    with src.open("rb") as inp:
                        library.install(inp, target, f)
            if not target.exists():
                missing.append(f"{key}  {f['name']}  {asset['source']}")
                continue
            library.verify(target, f)
            jobs.append((key, target, f))
    if missing:
        raise ValueError("Missing sources\n" + "\n".join(missing))
    if args.stage:
        for key, path, record in jobs:
            folder = library.checked(dest, key)
            if "members" in record:
                unpack(path, record, folder)
            else:
                target = library.checked(folder, record["name"])
                if not target.exists():
                    with path.open("rb") as inp:
                        library.install(inp, target, record)
                library.verify(target, record)
        print("Staged", dest)
    print("Verified", len(spec["assets"]), "sets and", len(jobs), "source files.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        sys.exit(str(error))
