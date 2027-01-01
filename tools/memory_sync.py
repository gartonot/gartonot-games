"""Publish only memory commits created by this installation, without force pushes."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ORIGIN = "https://github.com/gartonot/gartonot-games.git"
BRANCH = "refs/heads/develop"
TRACKING = "refs/remotes/origin/develop"
PRIVATE = re.compile(
    r"(?i)(?:[a-z]:[\\/](?:users|documents and settings)[\\/]|/(?:home|users)/[^/]+/|"
    r"[\w.+-]+@[\w.-]+\.[a-z]{2,}|github_pat_|gh[pousr]_[\w-]{12,}|sk-[\w-]{16,}|"
    r"-----BEGIN [\w ]*PRIVATE KEY|https?://[^/\s]+@|"
    r"(?:password|пароль|secret|token|api[_-]?key)\s*[:=]\s*\S+)"
)


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_COMMON_DIR")}
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        p = subprocess.run(["git", *args], cwd=root, env=env, capture_output=True,
                           encoding="utf-8", errors="replace", timeout=60)
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"Git {args[0]}: превышено время ожидания") from exc
    if p.returncode:
        raise ValueError(f"Git {args[0]}: {p.stderr.strip() or 'ошибка проверки'}")
    return p.stdout.strip()


@contextmanager
def locked(root):
    # The OS releases this lock even when a Codex session is interrupted.
    folder = root / ".git"
    if not folder.is_dir():
        raise ValueError("Нужна основная копия студии")
    with (folder / "gg-memory.lock").open("a+b") as f:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            for attempt in range(120):
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if attempt == 119:
                        raise ValueError("Другая запись опыта ещё выполняется")
                    time.sleep(0.5)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        yield


def preflight(root):
    if git(root, "symbolic-ref", "HEAD") != BRANCH:
        raise ValueError("Для отправки опыта нужна ветка develop студии")
    if any((root / ".git" / flag).exists() for flag in
           ("MERGE_HEAD", "CHERRY_PICK_HEAD", "rebase-apply", "rebase-merge", "REVERT_HEAD")):
        raise ValueError("Сначала завершите текущую операцию Git")
    for mode in [[], ["--push"]]:
        if git(root, "remote", "get-url", *mode, "--all", "origin") != ORIGIN:
            raise ValueError("Неожиданный адрес origin студии")
    head = git(root, "rev-parse", "HEAD")
    queue = root / ".git/gg-memory-pending.json"
    pending = json.loads(queue.read_text(encoding="utf-8")) if queue.exists() else []
    base = git(root, "rev-parse", TRACKING)
    if base != head:
        git(root, "merge-base", "--is-ancestor", base, head)
        ahead = git(root, "rev-list", "--reverse", base + ".." + head).splitlines()
        if ahead != pending[-len(ahead):]:
            raise ValueError("Есть посторонние неопубликованные коммиты. Проверьте историю студии")
        pending = ahead
    else:
        pending = []
    return head, queue, pending


def check_record(data):
    fields = [v for k, v in data.items() if k != "history"]
    fields.extend(v for row in data["history"] for v in row.values())
    if any(PRIVATE.search(field) for field in fields):
        raise ValueError("Обнаружены признаки частных данных. Удалите их перед публикацией")


def validate_target(root, path, data, change):
    check_record(data)
    if change:
        rel = path.relative_to(root).as_posix()
        if git(root, "status", "--porcelain", "--untracked-files=all", "--", rel):
            raise ValueError("Запись локальная или изменена вручную. Автопубликация отменена")
        git(root, "ls-files", "--error-unmatch", "--", rel)


def publish(root, path=None, data=None):
    head, queue, pending = preflight(root)
    if path:
        rel = path.relative_to(root).as_posix()
        if json.loads(path.read_text(encoding="utf-8")) != data:
            raise ValueError("Запись изменилась во время сохранения")
        git(root, "add", "--", rel)
        git(root, "diff", "--cached", "--check", "--", rel)
        git(root, "-c", "user.email=gartonot@users.noreply.github.com",
            "commit", "--only", "-m", "Опыт студии · " + rel, "--", rel)
        commit = git(root, "rev-parse", "HEAD")
        if (git(root, "rev-parse", commit+"^") != head or
                git(root, "diff", "--name-only", head, commit) != rel or
                json.loads(git(root, "show", commit+":"+rel)) != data):
            raise ValueError("Состав коммита изменился. Отправка остановлена")
        pending.append(commit)
        temp = queue.with_suffix(".tmp")
        temp.write_text(json.dumps(pending), encoding="utf-8")
        os.replace(temp, queue)
        head = commit
    if pending:
        git(root, "push", "--no-follow-tags", "origin", head+":"+BRANCH)
    remote = git(root, "ls-remote", "--exit-code", "origin", BRANCH)
    if remote.split() != [head, BRANCH]:
        raise ValueError("Не удалось подтвердить SHA на сервере")
    queue.unlink(missing_ok=True)
    print(f"GitHub · gartonot-games/develop · {head}", file=sys.stderr)
