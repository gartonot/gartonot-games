"""Exercise the actual CLI against throwaway Git repositories with no network."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parents[1] / "tools"


class SyncTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="studio sync ")
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.repo = base / "studio"
        self.origin = base / "remote.git"
        self.repo.mkdir()
        (self.repo / "tools").mkdir()
        (self.repo / "projects").mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
        shutil.copyfile(TOOLS / "memory.py", self.repo / "tools/memory.py")
        source = (TOOLS / "memory_sync.py").read_text(encoding="utf-8")
        url = "https://github.com/gartonot/gartonot-games.git"
        self.assertIn(url, source)
        (self.repo / "tools/memory_sync.py").write_text(
            source.replace(url, self.origin.as_posix()), encoding="utf-8")
        self.git("init", "-b", "develop")
        self.git("init", "--bare", "-b", "develop", self.origin.as_posix())
        self.git("config", "user.name", "Integration test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("remote", "add", "origin", self.origin.as_posix())
        self.git("add", "tools")
        self.git("commit", "-m", "baseline")
        self.git("push", "-u", "origin", "develop")
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *args, at=None):
        return subprocess.check_output(["git", *args], cwd=at or self.repo, env=self.env,
                                       stderr=subprocess.STDOUT, encoding="utf-8").strip()

    def cli(self, *args, bad=False):
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", "tools/memory.py", *args],
                                cwd=self.repo, env=self.env, capture_output=True,
                                encoding="utf-8", timeout=40)
        self.assertEqual(result.returncode == 0, not bad, result.stdout + result.stderr)

    def add(self, *options, bad=False):
        self.cli("add", "--project", "test-game", "--person", "06", "--topic", "Баланс",
                 "--title", "Тест", "--source", "Стенд", "--observation", "Факт",
                 "--method", "Прогон", "--lesson", "Вывод", "--limits", "Прототип",
                 "--review", "Следующая сборка", *options, bad=bad)

    def record(self):
        path, = self.repo.glob("projects/test-game/reviews/*.json")
        return path.relative_to(self.repo).as_posix()

    def remote_head(self):
        return self.git("rev-parse", "develop", at=self.origin)

    def test_add_and_review_preserve_staged(self):
        (self.repo / "other.md").write_text("unrelated", encoding="utf-8")
        self.git("add", "other.md")
        self.add()
        path = self.record()
        first = self.remote_head()
        self.assertEqual(first, self.git("rev-parse", "HEAD"))
        self.assertNotEqual(first, self.base)
        self.cli("review", path, "--status", "Проверено", "--by", "02", "--reason", "Тест")
        self.assertNotEqual(first, self.remote_head())
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "other.md")
        self.assertEqual(self.git("diff", "--name-only", self.base, "develop", at=self.origin), path)
        data = json.loads(self.git("show", "develop:" + path, at=self.origin))
        self.assertEqual(data["history"][-1]["status"], "Проверено")

    def test_local_only(self):
        self.add("--local-only")
        self.cli("review", self.record(), "--status", "Проверено", "--by", "02",
                 "--reason", "Тест", "--local-only")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.remote_head(), self.base)

    def test_unrelated_commit_not_published(self):
        (self.repo / "unrelated").write_text("private", encoding="utf-8")
        self.git("add", "unrelated")
        self.git("commit", "-m", "unrelated")
        self.add(bad=True)
        self.assertEqual(self.remote_head(), self.base)

    def test_different_origin_rejected(self):
        other = self.origin.with_name("wrong.git")
        self.git("clone", "--bare", self.origin.as_posix(), other.as_posix())
        self.git("remote", "set-url", "origin", other.as_posix())
        self.add(bad=True)
        self.assertEqual(self.remote_head(), self.base)
        self.assertEqual(self.git("rev-parse", "develop", at=other), self.base)

    def test_retry_after_rejected_push(self):
        lock = self.origin / "refs/heads/develop.lock"
        lock.touch()
        try:
            self.add(bad=True)
            self.assertEqual(self.remote_head(), self.base)
            pending = self.git("rev-parse", "HEAD")
            self.assertNotEqual(pending, self.base)
        finally:
            lock.unlink()
        self.cli("sync")
        self.assertEqual(self.remote_head(), pending)
        self.assertEqual(self.git("diff", "--name-only", self.base, pending, at=self.origin),
                         self.record())

    def test_local_record_cannot_leak_through_review(self):
        self.add("--local-only")
        self.cli("review", self.record(), "--status", "Проверено", "--by", "02",
                 "--reason", "Тест", bad=True)
        self.cli("sync")
        self.assertEqual(self.remote_head(), self.base)

    def test_duplicate_and_sensitive_content(self):
        self.add("--source", r"C:\Users\example\demo", bad=True)
        self.add("--source", "test@example.invalid", bad=True)
        self.assertEqual(self.remote_head(), self.base)
        self.add()
        first = self.remote_head()
        self.add(bad=True)
        self.assertEqual(self.remote_head(), first)
        self.assertTrue(self.record())
