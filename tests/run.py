#!/usr/bin/env python3
"""Runs every test file at the same time: python3 tests/run.py"""
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
WAITING = ("test_native_watchdog", "test_terminal_pty")     # mostly wait for time to pass: one process per test


def parts(path):
    if path.stem not in WAITING:
        return [(path, [path.stem])]
    text = path.read_text(encoding="utf-8")
    names, owner = [], None
    for line in text.splitlines():
        if found := re.match(r"class (\w+)\(.*TestCase", line):
            owner = found[1]
        elif owner and (found := re.match(r"    def (test_\w+)\(", line)):
            names.append((path, [f"{path.stem}.{owner}.{found[1]}"]))
    return names


def run(part):
    path, names = part
    env = {**os.environ, "PYTHONPATH": str(HERE.parent), "VEKOR_UPDATE_CHECK": "off"}
    done = subprocess.run([sys.executable, "-m", "unittest", *names], cwd=path.parent, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return path, done.returncode, done.stderr


def main():
    files = sorted(HERE.glob("test_*.py")) + sorted((HERE / "chat").glob("test_*.py"))
    jobs = sorted((part for path in files for part in parts(path)), key=lambda part: part[0].stem not in WAITING)
    total = failed = 0
    with ThreadPoolExecutor(max(2, min(12, (os.cpu_count() or 2) - 1))) as pool:
        for path, code, output in pool.map(run, jobs):
            total += sum(int(l.split()[1]) for l in output.splitlines() if l.startswith("Ran "))
            if code:
                failed += 1
                print(f"===== {path.relative_to(HERE)}\n{output}")
    print(f"{total} testes em {len(files)} arquivos; partes com falha: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
