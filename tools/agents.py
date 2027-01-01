"""Render optional Codex roles. The installer owns all filesystem writes."""

import json
from pathlib import Path
import re


def _roster(text: str) -> dict[int, str]:
    roles = {}
    for line in text.splitlines():
        match = re.match(r"^\| (\d+)<br>[^|]+\| ([^|]+)\|", line)
        if not match:
            continue
        number = int(match[1])
        parts = match[2].strip().split(" · ")
        if number in roles or len(parts) < 2 or not all(p.strip() for p in parts[:2]):
            raise ValueError(f"Проверь позицию {number} в studio/team.md")
        roles[number] = " · ".join(parts[:2])
    if set(roles) != set(range(1, 49)):
        raise ValueError("В studio/team.md нужны уникальные номера 1–48")
    return roles


def render_agents(root: Path) -> dict[str, str]:
    """Return filename -> TOML without registering agents or changing settings."""
    root = root.resolve()
    roles = _roster((root / "studio/team.md").read_text(encoding="utf-8"))
    agents = {}
    # 01 is the human owner and 02 is the current coordinating session.
    for number in range(3, 49):
        key = f"{number:02}"
        name = f"gg-{key}"
        profile = root / "studio" / "profiles" / f"{key}.md"
        instructions = [
            "Работай только по поручению координатора подключённой студии Gartonot Games. "
            "При отсутствии такого поручения сообщи об этом и остановись.",
            f"Прочитай профиль {profile.as_posix()} и следуй его специализации. "
            "Если профиль недоступен, сообщи координатору.",
            "Соблюдай ограничения текущего проекта и границы поручения. "
            "Не переноси стиль, сюжет и механики из прошлых игр. "
            "Опыт используй только по теме задания, сохраняя границы применимости. "
            "Изменения базы знаний, публикацию и делегирование оставь координатору.",
        ]
        if number >= 37:
            instructions.append(
                "Ты виртуальный игрок. Только чтение. Не создавай, не изменяй и не удаляй "
                "файлы. Если нужны прогоны с записью данных, запроси у координатора "
                "изолированные результаты. Укажи метод и ограничения. Не выдавай "
                "симуляцию за отзыв человека."
            )
        else:
            instructions.append(
                "Вноси изменения только при прямом поручении и только в выделенные файлы. "
                "Тесты игры запускай без звука с изолированным профилем. "
                "Передай результат, проверку и замечания координатору."
            )
        fields = {
            "name": name,
            "description": f"Только при активной Gartonot Games. {roles[number]}",
            "developer_instructions": "\n".join(instructions),
        }
        # TOML basic strings accept these JSON string escapes, including quotes.
        agents[f"{name}.toml"] = "".join(
            f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in fields.items()
        )
    return agents
