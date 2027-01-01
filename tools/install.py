"""Install the personal skill without modifying project files or Codex config."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path(".agents/skills/gartonot-games")
NAME = "gartonot-games-install.json"


def bundle(root, agents):
    from agents import render_agents
    files = {}
    for rel in ("SKILL.md", "agents/openai.yaml"):
        source = root / "integrations/codex/gartonot-games" / rel
        files[SKILL / rel] = source.read_text(encoding="utf-8").replace(
            "{{STUDIO_ROOT}}", root.as_posix()).encode()
    if agents:
        for name, text in render_agents(root).items():
            files[Path(".codex/agents") / name] = text.encode()
    return files


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def manage(home, root, action, agents=False):
    home = home.resolve()
    root = root.resolve()
    manifest = home / ".codex" / NAME
    if manifest.is_symlink() or not manifest.resolve().is_relative_to(home):
        raise ValueError("Недопустимый путь установки")
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    previous = old.get("files", {})
    allowed = {SKILL / "SKILL.md", SKILL / "agents/openai.yaml"}
    allowed.update(Path(f".codex/agents/gg-{i:02}.toml") for i in range(3, 49))
    if not set(map(Path, previous)).issubset(allowed):
        raise ValueError("Неизвестный файл в списке установки")
    removing = action == "remove"
    if not removing:
        for i in range(1, 49):
            for file in (f"studio/profiles/{i:02}.md", f"knowledge/people/{i:02}/README.md"):
                if not (root / file).is_file():
                    raise ValueError(f"Нет файла {file}")
    full = agents or old.get("agents", False)
    wanted = {} if removing else bundle(root, full)
    for rel in set(wanted) | set(map(Path, previous)):
        path = home / rel
        if path.is_symlink() or path.resolve() != path:
            raise ValueError(f"Путь перенаправлен: {path}")
        if path.exists() and fingerprint(path.read_bytes()) != previous.get(rel.as_posix()):
            raise ValueError(f"Чужой или изменённый файл сохранён: {path}")
    if removing:
        for name in previous:
            (home / name).unlink(missing_ok=True)
        manifest.unlink(missing_ok=True)
        return
    state = dict(root=str(root), agents=full,
                 files={p.as_posix(): fingerprint(data) for p, data in wanted.items()})
    if action == "check":
        if old != state or not all((home / rel).is_file() for rel in wanted):
            raise ValueError("Нужна установка или обновление")
        return
    for rel, data in wanted.items():
        path = home / rel
        if not path.exists() or path.read_bytes() != data:
            write(path, data)
    if state != old:
        write(manifest, json.dumps(state, ensure_ascii=False, indent=2).encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["install", "check", "remove"])
    parser.add_argument("--agents", action="store_true", help="Register 46 extra global roles")
    args = parser.parse_args()
    try:
        manage(Path.home(), ROOT, args.action, args.agents)
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
    print("Gartonot Games", args.action, "OK")
