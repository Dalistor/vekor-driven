"""Tells when there is a newer vekor and updates the copy in use.

The newest version is the `__version__` on the main branch at GitHub: raising that number and pushing is what
announces it. Only a plain GET is sent, with nothing about the user or the game.
"""
from dataclasses import dataclass
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.request import Request, urlopen

from . import __version__

REPO = 'Dalistor/vekor-driven'
BRANCH = 'main'
VERSION_FILE = 'vekor_cli/__init__.py'
VERSION_URL = f'https://raw.githubusercontent.com/{REPO}/{BRANCH}/{VERSION_FILE}'
CHECK_SECONDS = 6 * 3600
VERSION = re.compile(r'\d+(?:\.\d+){1,3}')
DECLARED = re.compile(r'^__version__ = "(' + VERSION.pattern + r')"$', re.M)
TOOLS = {'uv': ('uv', 'tool', 'upgrade', 'vekor-driven'), 'pipx': ('pipx', 'upgrade', 'vekor-driven')}


def enabled():
    return os.environ.get('VEKOR_UPDATE_CHECK', '').strip().lower() not in ('0', 'off', 'false', 'no')


def newer(candidate, current=__version__):
    if not all(isinstance(value, str) and VERSION.fullmatch(value) for value in (candidate, current)):
        return False
    def key(value):
        parts = [int(part) for part in value.split('.')]
        return parts + [0] * (4 - len(parts))
    return key(candidate) > key(current)


def latest_version():
    try:
        with urlopen(Request(VERSION_URL, headers={'User-Agent': 'vekor'}), timeout=10) as response:
            found = DECLARED.search(response.read(65536).decode('utf-8', 'replace'))
    except (OSError, ValueError) as error:
        raise RuntimeError('não foi possível consultar o GitHub') from error
    if not found:
        raise RuntimeError('o GitHub não informou a versão do vekor')
    return found[1]


@dataclass(frozen=True)
class Installation:
    kind: str = ''      # 'git' (the cloned folder), 'uv' or 'pipx'; empty when it is unknown.
    folder: str = ''


def installation(package=None, prefix=None):
    root = Path(package or Path(__file__).resolve().parents[2])
    if (root / 'pyproject.toml').is_file():
        return Installation('git' if (root / '.git').exists() else '', str(root))
    prefix = Path(prefix or sys.prefix)
    kind = 'uv' if (prefix / 'uv-receipt.toml').is_file() else 'pipx' if (prefix / 'pipx_metadata.json').is_file() else ''
    return Installation(kind, str(root))


def git(folder, *arguments):
    try:
        done = subprocess.run(['git', '-C', folder, *arguments], capture_output=True, text=True, errors='replace',
                              timeout=20, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def obstacle(current):
    """Why it cannot update by itself; empty when it can. The user's own changes are never touched."""
    if current.kind in TOOLS:
        return ''
    if current.kind != 'git':
        return 'atualize do mesmo jeito que instalou'
    changed = git(current.folder, 'status', '--porcelain', '--untracked-files=no')
    if changed is None:
        return f'o Git não respondeu em {current.folder}'
    if changed:
        return f'antes guarde no Git as mudanças não salvas em {current.folder}'
    if git(current.folder, 'branch', '--show-current') != BRANCH:
        return f'o Git não está no ramo {BRANCH} em {current.folder}'
    return ''


def installed_version(current):
    try:
        if current.kind == 'git':
            text = (Path(current.folder) / VERSION_FILE).read_text(encoding='utf-8')
            found = DECLARED.search(text)
            return found[1] if found else ''
        # This process still has the old code loaded: ask a new one.
        return subprocess.run([sys.executable, '-c', 'import vekor_cli; print(vekor_cli.__version__)'],
                              capture_output=True, text=True, timeout=60, cwd=sys.prefix).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ''


def install(version, current):
    """Updates in place, with the output on the terminal. RuntimeError explains a failure."""
    reason = obstacle(current)
    if reason:
        raise RuntimeError(reason)
    command = TOOLS.get(current.kind) or ('git', '-C', current.folder, 'pull', '--ff-only', 'origin', BRANCH)
    try:
        code = subprocess.run(command, env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'}).returncode
    except OSError as error:
        raise RuntimeError(f'não foi possível executar {command[0]}') from error
    if code:
        raise RuntimeError(f'{command[0]} falhou; veja a saída acima')
    if newer(version, installed_version(current) or '0.0'):
        raise RuntimeError('terminou sem erro, mas o vekor continua em uma versão anterior')
