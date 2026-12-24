"""Exercise the library without touching the real cache or using the network."""
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import library


class AssetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.key = "sample@1"
        self.payload = b"test material"
        self.project = self.root / "source"
        self.local = self.project / "Art/test.png"
        self.local.parent.mkdir(parents=True)
        self.local.write_bytes(self.payload)
        self.cache = self.root / "cache"
        self.cached = self.cache / self.key / "test.png"
        self.target = self.root / "target"
        self.result = self.target / "Art/test.png"
        self.data = library.catalog(library.HERE / "catalog.json")
        sample = next(iter(self.data["assets"].values()))
        sample.update(folder="Art", files=[dict(name="test.png", role="Color",
            sha256=hashlib.sha256(self.payload).hexdigest(), bytes=len(self.payload))])
        self.data["assets"] = {self.key: sample}
        self.data["worlds"] = {k: {"assets": [self.key]} for k in ("One", "Two")}
        (self.root / "catalog.json").write_text(json.dumps(self.data), encoding="utf8")

    def cli(self, *args):
        with patch.object(library, "HERE", self.root), patch("sys.stdout", new=io.StringIO()), \
                patch("sys.argv", ["library.py", "--cache", str(self.cache), *map(str, args)]):
            library.main()

    def test_reuse_restore_and_preserve(self):
        self.cli("seed", "One", "--project", self.project)
        self.local.unlink()
        self.cli("seed", "Two", "--project", self.project)
        self.cli("verify")
        self.cli("restore", self.key, "--to", self.target)
        self.assertEqual(self.result.read_bytes(), self.payload)
        self.result.write_bytes(b"local edit")
        with self.assertRaises(ValueError):
            self.cli("restore", "Two", "--to", self.target)
        self.assertEqual(self.result.read_bytes(), b"local edit")

    def test_bad_source_and_corrupt_cache(self):
        self.local.write_bytes(b"x" * len(self.payload))
        with self.assertRaises(ValueError):
            self.cli("seed", "One", "--project", self.project)
        self.assertFalse(self.cached.exists())
        self.cached.write_bytes(b"truncated")
        with self.assertRaises(ValueError):
            self.cli("restore", self.key, "--to", self.target)
        self.assertFalse(self.result.exists())

    def test_mirror_and_rejection(self):
        with patch.object(library, "urlopen", return_value=io.BytesIO(self.payload)) as opener:
            with self.assertRaises(ValueError):
                self.cli("fetch", "One", "--mirror", "http://example.org")
            self.cli("fetch", "One", "--mirror", "https://example.org/vr")
            opener.assert_called_once_with("https://example.org/vr/sample@1/test.png", timeout=60)
        self.assertEqual(self.cached.read_bytes(), self.payload)

    def test_untrusted_paths_and_unknown_world(self):
        for path in ("../outside", "C:/Temp", "/bad", "x/.git/config", "x\\y"):
            with self.assertRaises(ValueError):
                library.checked(self.root, path)
        with self.assertRaises(ValueError):
            self.cli("verify", "Imaginary")

    def test_original_catalog(self):
        data = library.catalog(library.HERE / "catalog.json")
        self.assertEqual(data["worlds"]["RainCity"]["assets"][:4],
                         data["worlds"]["Tideglass"]["assets"][:4])
        self.assertIn("polyhaven-rough-linen-4k@1", data["assets"])
