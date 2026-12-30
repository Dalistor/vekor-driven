"""Plays scenarios on a virtual screen, takes the pictures they ask for and writes a report."""
import json
import os
import re
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import defold

NOISE = re.compile(r"ERROR:(SOUND|DLIB|ENGINE: (Unable to open|Failed to.*sound))|Remotery|libEGL|MESA", re.I)
PROBLEM = re.compile(r"^(ERROR|FATAL):|stack traceback|INTERNAL ERROR|Segmentation")


def _screen(folder, size):
    """Starts a private X server and returns (process, display name)."""
    read, write = os.pipe()
    p = subprocess.Popen(["Xvfb", "-displayfd", str(write), "-screen", "0", f"{size[0]}x{size[1]}x24", "+extension", "GLX", "-nolisten", "tcp"],
                         pass_fds=[write], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.close(write)
    with os.fdopen(read) as f:
        number = f.readline().strip()
    if not number:
        p.kill()
        raise defold.VekorError("A tela virtual (Xvfb) não abriu")
    return p, f":{number}"


def _picture(display, size, path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "x11grab", "-draw_mouse", "0", "-video_size", f"{size[0]}x{size[1]}", "-i", display, "-frames:v", "1", str(path)],
                       capture_output=True, text=True, timeout=30)
    return r.returncode == 0


def play(root, path, config=(), version=None):
    """Runs one scenario and returns its report as a dictionary."""
    scenario = json.loads(path.read_text(encoding="utf-8"))
    out = root / "build/play" / path.stem
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    size = scenario.get("size", [1280, 720])
    report = {"scenario": path.stem, "version": version, "ok": False, "failures": [], "errors": [], "shots": []}
    started, limit = time.time(), scenario.get("limit", 120)
    # the engine keeps the first value of a repeated option: the ones from the command line come first
    options = [*config, f"vekor.scenario={path.resolve()}", f"vekor.out={out}", f"display.width={size[0]}", f"display.height={size[1]}",
               "display.high_dpi=0", "display.vsync=0", "display.samples=4", "sound.gain=0", *(f"{k}={v}" for k, v in scenario.get("config", {}).items())]
    screen, display = _screen(out, size)
    game = subprocess.Popen([defold.engine(root), *(f"--config={o}" for o in options), str(root / "build/default/game.projectc")], cwd=out, text=True, errors="replace",
                            env={**os.environ, "DISPLAY": display, "LP_NUM_THREADS": "2", "SDL_AUDIODRIVER": "dummy"}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    watchdog = threading.Timer(limit, game.kill)
    watchdog.start()
    ended = False
    try:
        with open(out / "log.txt", "w", encoding="utf-8") as log:
            for line in game.stdout:
                log.write(line)
                if "VEKOR {" in line:
                    event = json.loads(line[line.index("VEKOR {") + 6:])
                    if event["event"] == "shot":
                        target = out / f"{event['name']}.png"
                        if _picture(display, size, target):
                            report["shots"].append(str(target.relative_to(root)))
                        else:
                            report["failures"].append(f"a captura '{event['name']}' falhou")
                        Path(event["ack"]).touch()
                    else:
                        ended = True
                        report["failures"] += event["failures"] or []
                        report.update(state=event["state"], rules=event["rules"], lua_kb=round(event["lua_kb"]), lua_kb_start=round(event["lua_kb_start"]), forge=event["forge"] or [])
                elif PROBLEM.search(line) and not NOISE.search(line):
                    report["errors"].append(line.strip())
        game.wait()
    finally:
        watchdog.cancel()
        for p in (game, screen):
            if p.poll() is None:
                p.kill()
            p.wait()
    if not ended:
        report["failures"].append(f"o jogo parou antes do fim do cenário (limite de {limit} s, código {game.returncode}); veja {(out / 'log.txt').relative_to(root)}")
    report["seconds"] = round(time.time() - started, 1)
    report["ok"] = not report["failures"] and not report["errors"]
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent="\t"), encoding="utf-8")
    return report


def run(root, names=(), config=()):
    for program in ("Xvfb", "ffmpeg"):
        if not shutil.which(program):
            raise defold.VekorError(f"'vekor play' precisa do {program} (no Ubuntu: sudo apt install xvfb ffmpeg). Por enquanto só funciona no Linux.")
    folder = root / "scenarios"
    paths = [folder / f"{n}.json" for n in names] or sorted(folder.glob("*.json"))
    for p in paths:
        if not p.exists():
            raise defold.VekorError(f"Cenário não encontrado: {p.relative_to(root)}")
    version, _ = defold.build(root)
    with ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 2) // 3))) as pool:
        return list(pool.map(lambda p: play(root, p, config, version), paths))
