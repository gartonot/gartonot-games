"""Generate GitHub navigation in the studio docs. Use --check to detect drift."""
from html import escape
from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
TABS = {
    # Page: (image stem, visible caption, width in pixels)
    "README.md": ("home", "Главная", 86),
    "studio/team.md": ("team", "Команда", 90),
    "projects/README.md": ("projects", "Проекты", 92),
    "knowledge/README.md": ("knowledge", "База знаний", 116),
    "studio/workflow.md": ("workflow", "Регламент", 104),
    "studio/roadmap.md": ("roadmap", "План развития", 134),
}
SUBPAGES = {"studio/storage.md": "knowledge/README.md"}
START, END = "<!-- tabs:start -->", "<!-- tabs:end -->"


def badge(caption, width, active):
    background, ink, border = (
        ("#FF642F", "#16181B", "#FF642F") if active
        else ("#22262D", "#F8EBD1", "#494F58")
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="34" viewBox="0 0 {width} 34">
  <title>{escape(caption)}</title>
  <rect x=".5" y=".5" width="{width - 1}" height="33" rx="8" fill="{background}" stroke="{border}"/>
  <text x="50%" y="22" text-anchor="middle" fill="{ink}" font-family="Arial, Helvetica, sans-serif" font-size="13" font-weight="700">{escape(caption)}</text>
</svg>
"""


def navigation(page):
    def link(target):
        return Path(os.path.relpath(ROOT / target, (ROOT / page).parent)).as_posix()

    lines = [START, '<p align="center">']
    for target, (stem, caption, width) in TABS.items():
        active = target == SUBPAGES.get(page, page)
        suffix = "-active" if active else ""
        src = link(f"assets/tabs/{stem}{suffix}.svg")
        alt = escape(caption + (" (текущий раздел)" if active else ""))
        tag = f'<img src="{src}" width="{width}" height="34" alt="{alt}">'
        if target != page:
            tag = f'<a href="{link(target)}">{tag}</a>'
        lines.append("  " + tag)
    return "\n".join([*lines, "</p>", END])


def update(path, content):
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    if "--check" in sys.argv:
        sys.exit(f"Out of date: {path.name}. Run python tools/tabs.py")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode("utf-8"))


def main():
    for stem, caption, width in TABS.values():
        for suffix in ("", "-active"):
            asset = ROOT / f"assets/tabs/{stem}{suffix}.svg"
            update(asset, badge(caption, width, bool(suffix)))
    for page in [*TABS, *SUBPAGES]:
        path = ROOT / page
        content = path.read_text(encoding="utf-8")
        if content.count(START) != 1 or content.count(END) != 1:
            sys.exit(f"Check navigation markers in {page}")
        before, body = content.split(START)
        _, after = body.split(END)
        update(path, before + navigation(page) + after)


if __name__ == "__main__":
    main()
