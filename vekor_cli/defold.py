"""Finds the installed Defold and runs what comes inside it: Bob (the builder), the engine, LuaJIT and the glTF validator."""
import hashlib
import os
import platform
import shutil
import subprocess
import tempfile
import zipfile
from functools import lru_cache
from pathlib import Path

PACKAGE = Path(__file__).parent
IGNORED = {"build", "bundle", ".internal", ".git", ".agents", ".claude", "scenarios", "tests", "design"}


class VekorError(Exception):
    """A problem the user can fix; shown without a traceback."""


def cache_dir():
    return Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "vekor"


@lru_cache
def install():
    """(folder, jar, java) of the newest Defold found."""
    places = [os.environ.get("DEFOLD_HOME"), Path.home() / ".local/opt/Defold", "/opt/Defold", Path.home() / "Defold",
              "/Applications/Defold.app/Contents/Resources", Path.home() / "Applications/Defold.app/Contents/Resources"]
    for place in places:
        jars = sorted(Path(place).glob("packages/defold-*.jar"), key=lambda p: p.stat().st_mtime) if place else []
        if jars:
            java = sorted(Path(place).glob("packages/jdk*/bin/java*")) or [p for p in [shutil.which("java")] if p]
            if not java:
                raise VekorError(f"Java não encontrado em {place}/packages")
            return Path(place), jars[-1], str(java[0])
    raise VekorError("Defold não encontrado. Instale em https://defold.com/download ou defina DEFOLD_HOME com a pasta dele.")


def version():
    for line in (install()[0] / "config").read_text().splitlines() if (install()[0] / "config").exists() else []:
        if line.startswith("version"):
            return line.split("=")[1].strip()
    return "desconhecida"


def host():
    machine = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "x86_64"
    return f"{machine}-{ {'Linux': 'linux', 'Darwin': 'macos', 'Windows': 'win32'}[platform.system()] }"


@lru_cache
def tool(name):
    """Extracts a program from the Defold package once and returns its path."""
    jar = install()[1]
    target = cache_dir() / jar.stem / host() / name
    if not target.exists():
        with zipfile.ZipFile(jar) as z:
            inside = f"libexec/{host()}/{name}" + (".exe" if host().endswith("win32") else "")
            if inside not in z.namelist():
                raise VekorError(f"O Defold {version()} não traz '{name}' para {host()}")
            _extract(z, inside, target)
        target.chmod(0o755)
    return str(target)


def _extract(archive, inside, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, part = tempfile.mkstemp(dir=target.parent)
    with os.fdopen(fd, "wb") as f:
        f.write(archive.read(inside))
    os.replace(part, target)       # two vekor commands at the same time never see half a file


@lru_cache
def luajit_modules():
    folder = cache_dir() / install()[1].stem / "lua"
    if not (folder / "jit/bc.lua").exists():
        with zipfile.ZipFile(install()[1]) as z:
            for name in sorted(n for n in z.namelist() if n.startswith("_unpack/shared/luajit/jit/") and n.endswith(".lua")):
                _extract(z, name, folder / "jit" / Path(name).name)
    return folder


def lua(script, args=(), root=None, stdin=None, timeout=120):
    """Runs one of the tools in vekor_cli/lua. Modules come from the game first, then from the harness."""
    try:
        program = tool("luajit-64")
    except VekorError:
        program = shutil.which("luajit")
        if not program:
            raise VekorError("Instale o LuaJIT: o Defold deste sistema não traz uma cópia dele") from None
    paths = [root, PACKAGE / "engine", luajit_modules()]
    env = {**os.environ, "LUA_PATH": ";".join(f"{p}/?.lua" for p in paths if p)}
    return subprocess.run([program, str(PACKAGE / "lua" / script), *map(str, args)], cwd=root, env=env, input=stdin, capture_output=True, text=True, timeout=timeout)


def project_root(start="."):
    here = Path(start).resolve()
    for folder in (here, *here.parents):
        if (folder / "game.project").exists():
            return folder
    raise VekorError("Nenhum game.project aqui. Entre na pasta do jogo ou crie um com 'vekor new'.")


def files(root, *suffixes):
    for folder, folders, names in os.walk(root):
        folders[:] = sorted(d for d in folders if not (Path(folder) == Path(root) and d in IGNORED) and d != "__pycache__")
        for n in sorted(names):
            if not suffixes or n.endswith(suffixes):
                yield Path(folder) / n


def _fingerprint(root, extra):
    h = hashlib.sha256(f"{extra}{install()[1]}".encode())
    for p in files(root):
        s = p.stat()
        h.update(f"{p}{s.st_mtime_ns}{s.st_size}".encode())
    return h.hexdigest()


def bob(root, *args):
    _, jar, java = install()
    for _ in range(4):
        r = subprocess.run([java, "-Xmx4g", "-cp", str(jar), "com.dynamo.bob.Bob", *args], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        # Bob sometimes fails with an internal thread race when a project has many meshes: only that error is worth a retry
        if r.returncode == 0 or "java.util.HashMap" not in r.stdout:
            break
    if r.returncode:
        lines = [l for l in r.stdout.splitlines() if "INFO" not in l and not l.strip().startswith(("at ", "...")) and "%" not in l[:5]]
        raise VekorError("A compilação falhou:\n" + "\n".join(lines[:40]))
    return r.stdout


def build(root, force=False):
    """Debug build. Skips the work when no file changed. Returns True when it compiled."""
    from . import forge
    forge.bake(root)
    stamp, mark = root / "build/vekor.stamp", _fingerprint(root, "debug")
    if not force and stamp.exists() and stamp.read_text() == mark and (root / "build/default/game.projectc").exists():
        return False
    steps = ["resolve"] if "dependencies" in (root / "game.project").read_text() else []
    bob(root, "--archive", "--variant", "debug", *steps, "build")
    stamp.write_text(mark)
    return True


def engine(root):
    """The engine to run: the one built for the project when it has native extensions, otherwise the standard one."""
    own = root / "build" / host() / ("dmengine.exe" if host().endswith("win32") else "dmengine")
    return str(own) if own.exists() else tool("dmengine")
