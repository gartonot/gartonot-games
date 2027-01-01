from pathlib import Path
import sys
import unittest
from unittest.mock import patch

try:
    import tomllib
except ImportError:  # Python 3.9/3.10
    tomllib = None

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.agents import render_agents


class AgentTests(unittest.TestCase):
    def test_exact_roster(self):
        files = render_agents(ROOT)
        self.assertEqual(set(files), {f"gg-{n:02}.toml" for n in range(3, 49)})
        self.assertEqual(files, render_agents(ROOT))
        self.assertIn("Александр · Game Director", files["gg-03.toml"])
        self.assertIn("Борис · Скептик", files["gg-48.toml"])

    @unittest.skipIf(tomllib is None, "TOML parsing requires Python 3.11+")
    def test_profiles_and_permissions(self):
        for filename, text in render_agents(ROOT).items():
            with self.subTest(filename=filename):
                data = tomllib.loads(text)
                self.assertEqual(set(data), {"name", "description", "developer_instructions"})
                self.assertEqual(data["name"] + ".toml", filename)
                self.assertIn("Только при активной Gartonot Games", data["description"])
                key = data["name"][-2:]
                instructions = data["developer_instructions"]
                profile = ROOT / "studio" / "profiles" / f"{key}.md"
                self.assertIn(profile.as_posix(), instructions)
                self.assertEqual("Только чтение" in instructions, int(key) >= 37)

    def test_bad_roster_is_rejected(self):
        source = (ROOT / "studio/team.md").read_text(encoding="utf-8")
        for malformed in ("", source.replace("| 48<br>", "| 3<br>")):
            with patch.object(Path, "read_text", return_value=malformed):
                with self.assertRaises(ValueError):
                    render_agents(ROOT)

    @unittest.skipIf(tomllib is None, "TOML parsing requires Python 3.11+")
    def test_quoted_text_and_spaces(self):
        source = (ROOT / "studio/team.md").read_text(encoding="utf-8")
        source = source.replace("Game Director", 'Lead "Director"')
        root = ROOT / "Каталог студии"
        with patch.object(Path, "read_text", return_value=source):
            data = tomllib.loads(render_agents(root)["gg-03.toml"])
        self.assertIn('Lead "Director"', data["description"])
        self.assertIn(root.as_posix(), data["developer_instructions"])


if __name__ == "__main__":
    unittest.main()
