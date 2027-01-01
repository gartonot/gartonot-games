"""Rebuild the department cards from studio/team.md with Python 3.9+."""
from html import escape
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
readme = root / "README.md"
start, end = "<!-- team:start -->", "<!-- team:end -->"
team = (root / "studio/team.md").read_text(encoding="utf-8")
groups = []
ids = []
for line in team.splitlines():
    title = re.fullmatch(r"## \d+\. (.*)", line)
    if title:
        groups.append((title[1], []))
    if not re.match(r"^\| \d+<br>", line):
        continue
    number, identity, approach, scope = map(str.strip, line.strip("|").split("|"))
    number, thumbnail = number.split("<br>", 1)
    portrait = f"assets/portraits/{int(number):02}.png"
    if not (root / portrait).is_file() or f'src="../{portrait}"' not in thumbnail:
        sys.exit(f"Проверь портрет {number} в studio/team.md")
    name, role, *tags = identity.split(" · ")
    ids.append(int(number))
    groups[-1][1].append((number, portrait, name, role, approach, scope, bool(tags)))

if len(groups) != 9 or ids != list(range(1, 49)):
    raise ValueError("Проверь отделы и номера участников в studio/team.md")

blocks = []
for i, (title, cards) in enumerate(groups, 1):
    columns = 1 if title == "Разработка" else 2
    label = "Цель проверки" if i == 9 else "Полномочия"
    lines = ["<details>", f"<summary><strong>{i:02}　{escape(title)}</strong> · {len(cards)}</summary>", "", "<table>"]
    for j, (number, portrait, name, role, approach, scope, new) in enumerate(cards):
        if j % columns == 0:
            lines.append("<tr>")
        last = j == len(cards) - 1
        image = f'<img src="{portrait}" width="96" height="96" alt="{escape(name)}">'
        size = 'colspan="2"' if last and j % 2 == 0 else 'width="50%"'
        badge = " · <em>новое направление</em>" if new else ""
        if columns == 1:
            lines.extend([f'<td width="112" align="center">{image}</td>', '<td valign="top">'])
        else:
            lines.extend([f'<td {size} valign="top">', image + "<br>"])
        lines.extend([
            f'<strong>{escape(name)}</strong>　<code>#{int(number):02}</code><br>',
            f'<em>{escape(role)}</em>{badge}',
            f'<p>{escape(approach)}.</p>',
            f'<strong>{label}</strong><br>{escape(scope)}.',
            '</td>',
        ])
        if (j + 1) % columns == 0 or last:
            lines.append("</tr>")
    lines.extend(["</table>", "", "</details>"])
    blocks.append("\n".join(lines))

old = readme.read_text(encoding="utf-8")
before, after = old.split(start)
_, after = after.split(end)
updated = before + start + "\n\n" + "\n\n".join(blocks) + "\n\n" + end + after
if "--check" in sys.argv:
    if old != updated:
        sys.exit("Обнови карточки командой python tools/team.py")
elif old != updated:
    readme.write_bytes(updated.encode("utf-8"))
print(f"{len(groups)} отделов, {len(ids)} карточек")
