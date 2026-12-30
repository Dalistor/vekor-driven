"""Automatic versions: each new content of the game gets the next number, once. `versions.jsonl` keeps the history.

The start of the number ("0.1") is the one written in game.project; the end counts the changes made since. Content seen before keeps its number.
"""
import configparser
import hashlib
import json
from datetime import datetime

from . import defold

HISTORY = "versions.jsonl"
MADE = ("forged/", "recipes/index.lua")      # written by `vekor build` from files that already count
LISTED = 20                                  # changed files named in each line of the history


def _contents(root):
    """{path: hash} of what goes into the game. A file is only read again when its size or date changes."""
    ignored = [l.strip().strip("/") for l in (root / ".defignore").read_text().splitlines()] if (root / ".defignore").exists() else []
    ignored = tuple(i for i in ignored if i)
    cache = root / "build/vekor.files.json"
    try:
        known = json.loads(cache.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        known = {}
    found = {}
    for p in defold.files(root):
        name = p.relative_to(root).as_posix()
        if name.startswith(".") or name == HISTORY or ("/" not in name and name.endswith((".md", ".log", ".sh"))) or any(name == i or name.startswith(i + "/") for i in ignored):
            continue
        s = p.stat()
        old = known.get(name)
        found[name] = old if old and old[:2] == [s.st_mtime_ns, s.st_size] else [s.st_mtime_ns, s.st_size, hashlib.sha256(p.read_bytes()).hexdigest()]
    if found != known:
        cache.parent.mkdir(exist_ok=True)
        cache.write_text(json.dumps(found), encoding="utf-8")
    return {name: f[2] for name, f in found.items()}


def _digest(contents):
    return hashlib.sha256("".join(f"{n}\0{h}\n" for n, h in sorted(contents.items())).encode()).hexdigest()


def _base(root):
    settings = configparser.ConfigParser(interpolation=None, strict=False)
    settings.read(root / "game.project", encoding="utf-8")
    return settings.get("project", "version", fallback="0.1").strip()


def history(root):
    path = root / HISTORY
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.exists() else []


class Version:
    """The version of the files as they are now. `save` puts it in the history, after a build that worked."""

    def __init__(self, root):
        self.root = root
        everything = _contents(root)
        self.files = {n: h for n, h in everything.items() if not n.startswith(MADE)}
        self.build = _digest(everything)      # also covers the generated files
        self.id = _digest(self.files)[:16]
        past, base = history(root), _base(root)
        same = next((v for v in past if v["id"] == self.id), None)
        self.new = not same
        last = max((int(v["version"][len(base) + 1:]) for v in past if v["version"].startswith(base + ".") and v["version"][len(base) + 1:].isdigit()), default=0)
        self.number = same["version"] if same else f"{base}.{last + 1}"

    def settings(self):
        """Bob arguments that put the number in the game, where sys.get_config_string("project.version") reads it."""
        path = self.root / "build/version.project"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"[project]\nversion = {self.number}\n")
        return ["--settings", str(path)]

    def save(self):
        previous = self.root / "build/vekor.version.json"
        # the copy where a subagent works (a Git worktree) numbers nothing: the version is born when its work is put together
        if self.new and not (self.root / ".git").is_file():
            line = {"version": self.number, "date": datetime.now().astimezone().isoformat(timespec="seconds"), "id": self.id}
            if previous.exists():
                old = json.loads(previous.read_text(encoding="utf-8"))
                changed = [("+ " if n not in old else "- " if n not in self.files else "~ ") + n for n in sorted(old.keys() | self.files.keys()) if old.get(n) != self.files.get(n)]
                line["changed"] = changed[:LISTED]
                if len(changed) > LISTED:
                    line["more"] = len(changed) - LISTED
            with open(self.root / HISTORY, "a", encoding="utf-8") as f:
                f.write(json.dumps(line, ensure_ascii=False) + "\n")
            self.new = False
        previous.write_text(json.dumps(self.files), encoding="utf-8")
