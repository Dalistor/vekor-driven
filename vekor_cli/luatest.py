"""Runs the pure Lua tests in tests/*.lua, without the engine."""
import json
import tempfile

from . import defold, forge


def literal(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "nil"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return '"' + "".join(c if c.isprintable() and c not in '"\\' else "".join(f"\\{b:03d}" for b in c.encode()) for c in v) + '"'
    if isinstance(v, list):
        return "{" + ",".join(map(literal, v)) + "}"
    return "{" + ",".join(f"[{literal(k)}]={literal(x)}" for k, x in v.items()) + "}"


def run(root):
    """(list of (status, name, detail), all passed)"""
    tests = sorted(p.relative_to(root) for p in (root / "tests").glob("*.lua"))
    if not tests:
        return [], True
    forge.bake(root)
    data = {p.relative_to(root / "data").with_suffix("").as_posix(): json.loads(p.read_text(encoding="utf-8")) for p in (root / "data").glob("**/*.json")}
    with tempfile.NamedTemporaryFile("w", suffix=".lua", encoding="utf-8") as f:
        f.write("return " + literal(data))
        f.flush()
        r = defold.lua("testrun.lua", [f.name, *tests], root=root)
    lines = [tuple((l + "\t\t").split("\t")[:3]) for l in r.stdout.splitlines()]
    results = [l for l in lines if l[0] in ("pass", "fail", "note")]
    if not any(l[0] == "total" for l in lines):
        results.append(("fail", "tests", (r.stderr or "o teste parou sem terminar").strip()[-600:]))
    return results, r.returncode == 0
