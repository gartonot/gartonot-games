"""Run with python -m unittest discover -s tests -p test_memory.py."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class MemoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "projects").mkdir()
        (self.root / "tools").mkdir()
        self.script = self.root / "tools/memory.py"
        shutil.copyfile(Path(__file__).resolve().parents[1] / "tools/memory.py", self.script)

    def cli(self, *args, bad=False):
        if args[0] in ("add", "review"):
            args = (*args, "--local-only")
        result = subprocess.run([sys.executable, "-X", "utf8", self.script, *args],
                                capture_output=True, encoding="utf-8", cwd=self.root)
        self.assertEqual(result.returncode == 0, not bad, result.stderr)
        return result.stdout.strip()

    def add(self, *scope, bad=False):
        return self.cli("add", *scope, "--person", "06", "--topic", "Баланс", "--title", "Тест",
                        "--source", "S", "--observation", "O", "--method", "M", "--lesson", "L",
                        "--limits", "X", "--review", "R", bad=bad)

    def review(self, path, status="Проверено", by="02", bad=False):
        return self.cli("review", path, "--status", status, "--by", by, "--reason", "тест", bad=bad)

    def search(self, *args):
        return json.loads(self.cli("search", *args, "--json"))

    def test_scopes(self):
        shared = self.add("--shared")
        private = self.add("--personal")
        game = self.add("--project", "test-game")
        self.assertEqual(self.search(), [])
        self.assertEqual(len(self.search("--all")), 1)
        for file in (shared, private, game):
            self.review(file)
        self.assertEqual(len(self.search("--project", "other", "--person", "05")), 1)
        self.assertEqual(len(self.search("--person", "06", "--topic", "бал")), 2)
        self.assertEqual(len(self.search("--project", "test-game", "--person", "06")), 3)
        self.assertEqual(self.search("--topic", "арт"), [])
        self.cli("check")
        (self.root / game).write_text("{}", encoding="utf-8")
        self.cli("check", bad=True)
        self.assertEqual(len(self.search("--project", "other")), 1)

    def test_history(self):
        file = self.add("--shared")
        self.review(file, "Стандарт студии", "01", bad=True)
        self.review(file)
        self.review(file, "Стандарт студии", bad=True)
        self.review(file, "Стандарт студии", "01")
        self.review(file, "Устарело")
        self.assertEqual(self.search(), [])
        self.assertEqual(len(self.search("--all")[0]["history"]), 4)

    def test_invalid_paths(self):
        for slug in ("../outside", "NUL", "a/b", "C:\\bad", ""):
            self.add("--project", slug, bad=True)
        self.cli("search", "--person", "49", bad=True)
        self.review("../other.json", bad=True)
        file = self.add("--project", "one")
        target = self.root / "knowledge/shared/copied.json"
        target.parent.mkdir(parents=True)
        shutil.copyfile(self.root / file, target)
        self.cli("check", bad=True)
