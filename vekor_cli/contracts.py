"""Contracts of the game: every rule names the test or the scenario that proves it, and `vekor contracts` runs them."""
import json
import re

from . import luatest, play

PROOF = re.compile(r"^(test|scenario|person):\s*(\S.*)$")


def current(root):
    """[(path, contract)] with the approved version of each contract, or the last draft when there is none."""
    found = []
    for folder in sorted(p for p in (root / ".vekor/contracts").glob("*") if p.is_dir()):
        versions = []
        for path in sorted((p for p in folder.glob("v*.json") if p.stem[1:].isdigit()), key=lambda p: int(p.stem[1:])):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except ValueError as e:
                data = {"id": folder.name, "status": f"ilegível ({e})", "rules": []}
            versions.append((path, data))
        approved = [v for v in versions if v[1].get("status") == "approved"]
        if versions:
            found.append((approved or versions)[-1])
    return found


def report(root):
    """[(contract, [(rule, description, state, detail)])]; state: proved, failed, missing or person."""
    contracts = [c for _, c in current(root)]
    wanted = [m.groups() for c in contracts for r in c.get("rules", []) for p in r.get("proof", []) if (m := PROOF.match(p))]
    results, _ = luatest.run(root) if any(k == "test" for k, _ in wanted) else ([], True)
    tests = {}
    for status, name, _ in results:
        if status != "note":
            name = name.split(":")[-1]                  # "tests/world.lua:one_hit" is written "test:one_hit"
            tests[name] = tests.get(name, True) and status == "pass"
    names = sorted({n for k, n in wanted if k == "scenario" and (root / f"scenarios/{n}.json").exists()})
    scenes = {r["scenario"]: r["ok"] for r in play.run(root, names)} if names else {}
    out = []
    for c in contracts:
        rows = []
        for r in c.get("rules", []):
            states, notes = [], []
            for text in r.get("proof", []):
                m = PROOF.match(text)
                kind, name = m.groups() if m else ("", text)
                if kind == "person":
                    states.append("person")
                    notes.append(name)
                    continue
                known = {"test": tests, "scenario": scenes}.get(kind, {})
                states.append("missing" if name not in known else "proved" if known[name] else "failed")
                if states[-1] != "proved":
                    notes.append(f"{text} ({'não existe' if states[-1] == 'missing' else 'falhou'})")
            state = next((s for s in ("failed", "missing", "person") if s in states), "proved" if states else "missing")
            rows.append((r.get("id", "?"), r.get("description", ""), state, "; ".join(notes) or ("" if states else "sem prova indicada")))
        out.append((c, rows))
    return out
