from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from install import manage, SKILL


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.entry = self.home / SKILL / "SKILL.md"

    def test_roundtrip(self):
        for action in ("install", "install", "check"):
            manage(self.home, ROOT, action)
        self.assertIn(ROOT.as_posix(), self.entry.read_text(encoding="utf-8"))
        self.assertFalse((self.home / ".codex/agents").exists())
        manage(self.home, ROOT, "install", agents=True)
        self.assertEqual(len(list((self.home / ".codex/agents").glob("gg-*.toml"))), 46)
        manage(self.home, ROOT, "check")
        manage(self.home, ROOT, "remove")
        self.assertFalse(any(f.is_file() for f in self.home.rglob("*")))

    def test_conflict(self):
        self.entry.parent.mkdir(parents=True)
        self.entry.write_text("custom")
        with self.assertRaises(ValueError):
            manage(self.home, ROOT, "install")
        self.assertEqual(self.entry.read_text(), "custom")

    def test_local_edit(self):
        manage(self.home, ROOT, "install")
        self.entry.write_text("custom")
        for action in ("install", "check", "remove"):
            with self.assertRaises(ValueError):
                manage(self.home, ROOT, action)
        self.assertEqual(self.entry.read_text(), "custom")
