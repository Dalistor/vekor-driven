"""Creates games and keeps the vekor files inside them up to date."""
import hashlib
import json
import os
import re
import shutil
from pathlib import Path

from . import workspace
from .defold import PACKAGE, VekorError

TEXT = {".project", ".json", ".md"}


def _digest(folder):
    return {p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob("*")) if p.is_file() and p.name != "FILES.json"}


def _install_engine(root):
    shutil.rmtree(root / "vekor", ignore_errors=True)
    shutil.copytree(PACKAGE / "engine/vekor", root / "vekor")
    (root / "vekor/FILES.json").write_text(json.dumps(_digest(root / "vekor"), indent="\t") + "\n")


def _install_skills(root):
    """One copy in .agents/skills (Codex, Cursor, Gemini...) and a link for Claude Code."""
    home = root / ".agents/skills"
    home.mkdir(parents=True, exist_ok=True)
    for old in home.glob("vekor-*"):
        shutil.rmtree(old)
    for skill in sorted((PACKAGE / "skills").glob("vekor-*")):
        shutil.copytree(skill, home / skill.name)
    claude = root / ".claude/skills"
    claude.mkdir(parents=True, exist_ok=True)
    for old in claude.glob("vekor-*"):
        old.unlink() if old.is_symlink() else shutil.rmtree(old)
    for skill in sorted(home.glob("vekor-*")):
        try:
            os.symlink(f"../../.agents/skills/{skill.name}", claude / skill.name, target_is_directory=True)
        except OSError:                                       # Windows without developer mode
            shutil.copytree(skill, claude / skill.name)


def new(title, template, parent):
    slug = re.sub(r"[^\w-]+", "-", title.strip()).strip("-")
    if not slug or re.search(r'["\\{}\n]', title):
        raise VekorError("Use um nome simples, sem aspas, barras ou chaves")
    root = Path(parent).resolve() / slug
    if root.exists():
        raise VekorError(f"A pasta já existe: {root}")
    for source in (PACKAGE / "templates/common", PACKAGE / "templates" / template):
        shutil.copytree(source, root, dirs_exist_ok=True)
    (root / "assets").mkdir(exist_ok=True)
    for p in root.rglob("*"):
        if p.suffix in TEXT and "{{TITLE}}" in (text := p.read_text(encoding="utf-8")):
            p.write_text(text.replace("{{TITLE}}", title), encoding="utf-8")
    _install_engine(root)
    _install_skills(root)
    workspace.prepare(root)
    return root


def changed_engine_files(root):
    record = root / "vekor/FILES.json"
    if not record.exists():
        return ["vekor/FILES.json (ausente)"]
    before, now = json.loads(record.read_text()), _digest(root / "vekor")
    return sorted(k for k in before.keys() | now.keys() if before.get(k) != now.get(k))


def upgrade(root, force=False):
    changed = changed_engine_files(root)
    if changed and not force:
        raise VekorError("Arquivos de vekor/ foram alterados neste jogo e seriam perdidos:\n  " + "\n  ".join(changed) + "\nLeve as mudanças para game/ ou use --force.")
    _install_engine(root)
    _install_skills(root)
    workspace.prepare(root)
