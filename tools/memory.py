"""Scoped studio memory. One UTF-8 JSON document per lesson, no external dependencies."""
import argparse
import json
import os
import re
import stat
import sys
import uuid
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PEOPLE = tuple(f"{i:02}" for i in range(1, 49))
STATES = ("Гипотеза", "Проверено", "Стандарт студии", "Устарело", "Опровергнуто")
FIELDS = ("person", "title", "topic", "source", "observation", "method", "lesson", "limits", "review")
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def safe(path):
    """Reject absolute paths, traversal, redirects and Windows reparse points."""
    current = ROOT
    for part in Path(path).parts:
        if part == ".." or not re.fullmatch(r"[a-zA-Z0-9_.-]+", part):
            raise ValueError(f"Недопустимый путь {path}")
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise ValueError(f"Ссылка за пределы хранилища запрещена: {path}")
    return current


def project_dir(slug):
    if (not re.fullmatch(SLUG, slug) or len(slug) > 80
            or re.fullmatch("con|prn|aux|nul|com[0-9]|lpt[0-9]", slug)):
        raise ValueError("Нужен идентификатор проекта вида my-game")
    return f"projects/{slug}/reviews"


def person_dir(person):
    if person not in PEOPLE:
        raise ValueError("ID должен быть от 01 до 48")
    return f"knowledge/people/{person}"


def directories(args):
    yield "knowledge/shared"
    if args.command == "check":
        for person in PEOPLE:
            yield person_dir(person)
        for folder in safe("projects").iterdir():
            if folder.is_dir():
                yield project_dir(folder.name)
    else:
        if args.person:
            yield person_dir(args.person)
        if args.project is not None:
            yield project_dir(args.project)


def validate(path, data):
    if not isinstance(data, dict) or set(data) != set(FIELDS) | {"scope", "history"}:
        raise ValueError("Неверный набор полей")
    if not all(isinstance(data[k], str) and data[k].strip() for k in FIELDS):
        raise ValueError("Пустое поле")
    person = person_dir(data["person"])
    folder = path.parent.relative_to(ROOT).as_posix()
    if data["scope"] != folder:
        raise ValueError("Область записи отличается от расположения файла")
    if folder not in (person, "knowledge/shared"):
        if not re.fullmatch(f"projects/{SLUG}/reviews", folder):
            raise ValueError("Неизвестная область")
        project_dir(folder.split("/")[1])
    history = data["history"]
    if not isinstance(history, list) or not history:
        raise ValueError("Нужна история проверки")
    prev = None
    for event in history:
        keys = {"date", "status", "by", "reason"}
        if not isinstance(event, dict) or set(event) != keys or not all(
            isinstance(value, str) and value.strip() for value in event.values()
        ):
            raise ValueError("Неверная запись проверки")
        date.fromisoformat(event["date"])
        status = event["status"]
        if status not in STATES or (prev is None and status != STATES[0]):
            raise ValueError("Недопустимый статус")
        if status == STATES[2] and (prev != STATES[1] or event["by"] != "01" or folder != "knowledge/shared"):
            raise ValueError("Стандарт утверждает владелец 01 после проверки общего урока")
        prev = status


def load(path):
    if path.suffix != ".json" or path.stat().st_nlink != 1:
        raise ValueError("Нужен обычный файл JSON")
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        validate(path, data)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc
    return data


def event(status, by, reason):
    return dict(date=date.today().isoformat(), status=status, by=by, reason=reason)


def save(path, data, change=False):
    validate(path, data)
    path.parent.mkdir(parents=True, exist_ok=True)
    target = path.with_suffix("." + uuid.uuid4().hex + ".tmp") if change else path
    with target.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write("\n")
    if change:
        os.replace(target, path)
    print(path.relative_to(ROOT).as_posix())


def main():
    parser = argparse.ArgumentParser(description="Память Gartonot Games")
    subs = parser.add_subparsers(dest="command", required=True)
    for name in ("search", "index"):
        p = subs.add_parser(name)
        for field in ("person", "project", "topic"):
            p.add_argument("--" + field)
        p.add_argument("--all", action="store_true", help="включить остальные статусы в выбранной области")
        p.add_argument("--json", action="store_true")
    subs.add_parser("check")
    add = subs.add_parser("add")
    group = add.add_mutually_exclusive_group(required=True)
    group.add_argument("--project")
    group.add_argument("--personal", action="store_true")
    group.add_argument("--shared", action="store_true")
    for field in FIELDS:
        add.add_argument("--" + field, required=True)
    rev = subs.add_parser("review")
    rev.add_argument("path")
    rev.add_argument("--status", choices=STATES, required=True)
    rev.add_argument("--by", required=True)
    rev.add_argument("--reason", required=True)
    for command in (add, rev):
        command.add_argument("--local-only", action="store_true", help="Без коммита и отправки")
    subs.add_parser("sync", help="Повторить отправку ожидающих автокоммитов")
    args = parser.parse_args()
    if args.command in ("add", "review", "sync"):
        if getattr(args, "local_only", False):
            return record(args)
        import memory_sync
        with memory_sync.locked(ROOT):
            if args.command == "sync":
                return memory_sync.publish(ROOT)
            return record(args, memory_sync)
    return query(args)


def record(args, sync=None):
    if args.command == "add":
        folder = person_dir(args.person) if args.personal else "knowledge/shared"
        if args.project is not None:
            folder = project_dir(args.project)
        data = {field: getattr(args, field) for field in FIELDS}
        data.update(scope=folder, history=[event(STATES[0], args.person, "Создание записи")])
        for other in safe(folder).glob("*.json"):
            old = load(safe(other.relative_to(ROOT)))
            if all(old[k].strip().casefold() == data[k].strip().casefold() for k in FIELDS):
                raise ValueError(f"Дубликат записи {other.name}")
        path = safe(folder) / f"{date.today()}-{uuid.uuid4().hex[:12]}.json"
    if args.command == "review":
        path = safe(args.path)
        if not re.fullmatch(r"(?:knowledge/(?:shared|people/\d\d)|projects/[^/]+/reviews)/[^/]+\.json",
                            path.relative_to(ROOT).as_posix()):
            raise ValueError("Путь вне базы уроков")
        data = load(path)
        data["history"].append(event(args.status, args.by, args.reason))
    change = args.command == "review"
    if sync:
        sync.preflight(ROOT)
        sync.validate_target(ROOT, path, data, change)
    save(path, data, change=change)
    if sync:
        try:
            sync.publish(ROOT, path, data)
        except (ValueError, OSError) as exc:
            raise ValueError(f"Запись сохранена локально. Отправка не подтверждена: {exc}") from exc


def query(args):
    results = []
    for folder in directories(args):
        for file in sorted(safe(folder).glob("*.json")):
            path = file.relative_to(ROOT).as_posix()
            data = load(safe(path))
            state = data["history"][-1]["status"]
            if args.command == "check":
                results.append(path)
                continue
            if not args.all and state not in STATES[1:3]:
                continue
            if args.topic and args.topic.casefold() not in data["topic"].casefold():
                continue
            if args.command == "index":
                data = {key: data[key] for key in ("person", "title", "topic")}
            results.append(dict(path=path, status=state, **data))
    if args.command == "check":
        print(f"Проверено записей: {len(results)}")
    elif args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for record in results:
            print(f"{record['path']} · {record['status']} · {record['topic']} · {record['title']}")
            if args.command == "search":
                for field in ("lesson", "limits", "method", "source", "review"):
                    print(f"  {field}: {record[field]}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"Ошибка: {exc}")
