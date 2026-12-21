import importlib.util
import io
from pathlib import Path
import tarfile
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("unpack", Path(__file__).parents[1] / "scripts/unpack-release.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.archive = self.root / "archive.tar.gz"
        self.output = self.root / "site"

    def write(self, extra=None, omit=None):
        with tarfile.open(self.archive, "w:gz") as tar:
            for name in sorted(module.REQUIRED - {omit}):
                payload = b"a" * 64 + b"\n" if name.endswith(".commit") else b"fixture"
                info = tarfile.TarInfo(name)
                info.size = len(payload)
                tar.addfile(info, io.BytesIO(payload))
            if extra is not None:
                tar.addfile(extra)

    def test_extract(self):
        self.write()
        module.unpack(self.archive, self.output)
        self.assertEqual((self.output / "repo/summary").read_bytes(), b"fixture")

    def test_reject_traversal(self):
        self.write(tarfile.TarInfo("../outside"))
        with self.assertRaises(ValueError):
            module.unpack(self.archive, self.output)
        self.assertFalse(self.output.exists())

    def test_reject_symlink(self):
        info = tarfile.TarInfo("repo/link")
        info.type = tarfile.SYMTYPE
        info.linkname = "/etc/passwd"
        self.write(info)
        with self.assertRaises(ValueError):
            module.unpack(self.archive, self.output)

    def test_reject_duplicate(self):
        self.write(tarfile.TarInfo("repo/summary"))
        with self.assertRaises(ValueError):
            module.unpack(self.archive, self.output)

    def test_reject_missing_signature(self):
        self.write(omit="repo/summary.sig")
        with self.assertRaises(ValueError):
            module.unpack(self.archive, self.output)

    def test_reject_budget(self):
        self.write()
        with self.assertRaises(ValueError):
            module.unpack(self.archive, self.output, budget=1)

if __name__ == "__main__":
    unittest.main()
