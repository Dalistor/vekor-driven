"""What a game needs for the chat: the .vekor folder, with contracts and specs, and how to open it."""
import json
import subprocess
import sys

from .defold import VekorError, lock

PRIVATE = ("chats", "agents", "runtime", "inbox", "checkpoints", "attachments", "tool-output", "tmp", "worktrees", "computer-permissions", "backups", "config.json")
SECTION = """
## Chat, contratos e time

- `vekor` abre o chat. O agente principal coordena; tarefas maiores vão para subagentes, com os papéis e a posse de arquivos da skill `vekor-team`.
- No chat, `$` lista as skills (`$vekor-start`, `$spec`, `$run`…) e `/` lista os comandos.
- Ajuste pequeno: faça direto. Mecânica, fase ou mudança que atravessa mais de um papel: `$spec` primeiro.
- `$spec` escreve o contrato (o que o jogo garante) e a spec (a entrega). Só o usuário aprova, em `/contracts`. Sem aprovação não se executa.
- `$run master/<spec>` executa a spec aprovada com o time.
- `vekor contracts` confere cada regra dos contratos pelo teste ou cenário que a comprova.
"""


def _add_lines(path, lines):
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    missing = [l for l in lines if l not in text.splitlines()]
    if missing:
        path.write_text(text + ("\n" if text and not text.endswith("\n") else "") + "\n".join(missing) + "\n", encoding="utf-8")


def prepare(root):
    """Safe to repeat: what already exists is kept."""
    base = root / ".vekor"
    for folder in ("contracts", "specs"):
        (base / folder).mkdir(parents=True, exist_ok=True)
    if not (base / "workspace.json").exists():
        scopes = {"master": {"code": ".", "specs": ".vekor/specs", "implements": ".vekor/implements"}}
        (base / "workspace.json").write_text(json.dumps({"version": 1, "lifecycle": 1, "scopes": scopes}, indent=2) + "\n", encoding="utf-8")
    _add_lines(root / ".defignore", ["/.vekor"])
    _add_lines(root / ".gitignore", [f"/.vekor/{p}" for p in PRIVATE])
    guide = root / "AGENTS.md"
    text = guide.read_text(encoding="utf-8") if guide.exists() else ""
    if "vekor-team" not in text:
        guide.write_text(text.rstrip("\n") + "\n" + SECTION, encoding="utf-8")


def isolated(root):
    """True when each subagent can work on its own copy: a Git repository with a commit."""
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "-q", "HEAD"], capture_output=True, timeout=10).returncode == 0
    except OSError:
        return False


def open_chat(root, options=()):
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise VekorError("O chat precisa de um terminal")
    try:
        from .chat.__main__ import main
    except ImportError as e:        # curses, fcntl: not on Windows
        raise VekorError(f"O chat funciona no Linux e no macOS; no Windows, use o WSL ({e})")
    with lock(root, "chat"):
        prepare(root)
    if not isolated(root):
        print("Dica: sem um repositório Git com um commit, os subagentes dividem a mesma pasta em vez de trabalhar em cópias próprias.")
    return not main([*options, str(root)])
