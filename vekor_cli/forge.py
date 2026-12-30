"""Objects and sounds as code: numbers, pictures, export, and conversion of ready models into recipes."""
import hashlib
import re
import struct
import subprocess
import shutil
import tempfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import defold, glb
from .defold import lock, VekorError

ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def _tool(root, *args):
    r = defold.lua("forge_tool.lua", args, root=root)
    if r.returncode:
        raise VekorError("A receita falhou: " + r.stderr.strip().split("\nstack traceback")[0].removeprefix("luajit-64: "))
    return r.stdout


def recipes(root):
    return {p.stem: f"recipes.{kind}.{p.stem}" for kind in ("models", "sounds") for p in sorted((root / "recipes" / kind).glob("*.lua"))}


def module(root, name):
    found = recipes(root)
    if name not in found:
        raise VekorError(f"Receita '{name}' não encontrada. Existem: {', '.join(found) or 'nenhuma'}")
    return found[name]


def info(root, name, detail=1, params=()):
    kind, *fields = _tool(root, "info", module(root, name), detail, *params).strip().split("\t")
    return {"kind": kind, **dict(f.split("=", 1) for f in fields)}


def bake(root):
    """Leaves /forged and recipes/index.lua ready for the game. Does nothing when no recipe changed."""
    if (root / "recipes").exists():
        with lock(root, "forge"):
            _bake(root, root / "recipes")


def _bake(root, folder):
    names = recipes(root)
    models, sounds = ({p.stem for p in (folder / k).glob("*.lua")} for k in ("models", "sounds"))
    if models & sounds:
        raise VekorError(f"Duas receitas com o nome '{min(models & sounds)}': use nomes diferentes para modelo e som")
    sources = [p for d in (folder, root / "vekor/forge") for p in sorted(d.rglob("*.lua")) if p != folder / "index.lua"]
    h = hashlib.sha256(Path(__file__).read_bytes())
    for p in (*sources, root / "vekor/rng.lua"):
        h.update(p.relative_to(root).as_posix().encode() + b"\0" + p.read_bytes())
    out, index, mark = root / "forged", folder / "index.lua", root / "build/forged.stamp"
    if index.exists() and out.exists() and mark.exists() and mark.read_text() == h.hexdigest():
        return
    with tempfile.TemporaryDirectory() as tmp:
        # recipes do not depend on each other: a few processes at the same time
        groups = [g for i in range(4) if (g := sorted(names.values())[i::4])]
        with ThreadPoolExecutor(4) as pool:
            texts = list(pool.map(lambda g: _tool(root, "bake", tmp, *g).splitlines(), groups))
            out.mkdir(exist_ok=True)
            made = set(pool.map(lambda p: _ready(p, out), sorted(Path(tmp).iterdir())))
    for old in out.iterdir():
        if old.name not in made and old.suffix in (".png", ".wav"):
            old.unlink()
    lines = sorted(l for t in texts for l in t if l.startswith("\t"))
    index.write_text("\n".join(["-- Written by `vekor build` from the files in this folder. Do not edit.", "return {", *lines, "}", ""]))
    mark.parent.mkdir(exist_ok=True)
    mark.write_text(h.hexdigest())


def _ready(source, out):
    if source.suffix == ".wav":
        target = out / source.name
        shutil.copyfile(source, target)
    else:
        name, width, _ = source.name.split(".")
        target, raw, row = out / f"{name}.png", source.read_bytes(), int(width) * 4
        lines = [raw[y * row:(y + 1) * row] for y in range(4)]
        near = [line[:4] + bytes((b - a) & 255 for a, b in zip(line, line[4:])) for line in lines]      # difference to the previous vertex
        target.write_bytes(min((_png(int(width), 4, 6, b"".join(bytes([kind]) + line for line in made)) for kind, made in ((0, lines), (1, near))), key=len))
    return target.name


def _png(w, h, color_type, rows):
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, color_type, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")


def write_png(ppm, path):
    head, raw = ppm.split(b"255\n", 1)
    w, h = map(int, head.split()[1:3])
    rows = b"".join(b"\0" + raw[y * w * 3:(y + 1) * w * 3] for y in range(h))
    path.write_bytes(_png(w, h, 2, rows))


def preview(root, name, detail=1, params=()):
    out = root / "build/forge" / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        views = _tool(root, "preview", module(root, name), detail, f"{tmp}/p.ppm", *params).strip().split("\t")[1]
        write_png(Path(tmp, "p.ppm").read_bytes(), out)
    return out, views


def export(root, name, target, detail=1, params=()):
    target = Path(target).resolve()
    kind = module(root, name).split(".")[1]
    if target.suffix != {"models": ".glb", "sounds": ".wav"}[kind]:
        raise VekorError("Modelos saem em .glb e sons em .wav")
    if kind == "sounds":
        _tool(root, "export", module(root, name), detail, target, *params)
        return target
    with tempfile.TemporaryDirectory() as tmp:
        _tool(root, "export", module(root, name), detail, f"{tmp}/m.txt", *params)
        glb.write(target, [tuple(map(float, l.split())) for l in Path(tmp, "m.txt").read_text().splitlines()])
    return target


# ---- conversion of models
class Writer:
    def __init__(self):
        self.out = []

    def fixed(self, v, chars):
        self.out += [ABC[v >> 6 * i & 63] for i in range(chars - 1, -1, -1)]

    def var(self, v):
        while True:
            c, v = v & 31, v >> 5
            self.out.append(ABC[c + (32 if v else 0)])
            if not v:
                return

    def text(self):
        return "".join(self.out)


def _weld(triangles, low, high, steps):
    """Snaps the points to a grid; triangles that lost their area disappear."""
    span = [max(h - l, 1e-9) for l, h in zip(low, high)]
    out, seen = [], set()
    for points, color in triangles:
        t = tuple(tuple(round((p[i] - low[i]) / span[i] * steps[i]) for i in range(3)) for p in points)
        if len(set(t)) == 3 and frozenset(t) not in seen:
            seen.add(frozenset(t))
            out.append((t, color))
    return out


def simplify(triangles, low, high, most):
    """Merges close points until the model fits in `most` triangles."""
    if len(triangles) <= most:
        return triangles
    span = [h - l for l, h in zip(low, high)]
    small, large, best = 1, 1024, None
    while small <= large:
        cells = (small + large) // 2
        steps = [max(1, round(cells * s / max(span))) for s in span]
        snapped = _weld(triangles, low, high, steps)
        if len(snapped) <= most:
            best, small = (snapped, steps), cells + 1
        else:
            large = cells - 1
    if not best or not best[0]:
        raise VekorError(f"Não dá para reduzir a {most} triângulos")
    # each merged point goes to the average of the originals, which keeps the silhouette better than the grid
    snapped, steps = best
    total = {}
    for points, _ in triangles:
        for p in points:
            k = tuple(round((p[i] - low[i]) / max(span[i], 1e-9) * steps[i]) for i in range(3))
            s = total.setdefault(k, [0, 0, 0, 0])
            for i in range(3):
                s[i] += p[i]
            s[3] += 1
    place = {k: (s[0] / s[3], s[1] / s[3], s[2] / s[3]) for k, s in total.items()}
    return [(tuple(place[k] for k in t), c) for t, c in snapped]


def pack_model(triangles, crease=40):
    points = [p for t, _ in triangles for p in t]
    low, high = [min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]
    welded = _weld(triangles, low, high, [4095] * 3)
    levels = 64
    while True:
        colors = ["#%02x%02x%02x" % tuple(round(round(c * (levels - 1)) / (levels - 1) * 255) for c in color) for _, color in welded]
        palette = sorted(set(colors))
        if len(palette) <= 1024 or levels == 8:
            break
        levels //= 2
    groups = {}
    for (t, _), c in zip(welded, colors):
        groups.setdefault(palette.index(c), []).append(t)
    vertices, faces, number = Writer(), Writer(), {}
    for color, list_ in sorted(groups.items()):
        faces.var(color)
        faces.var(len(list_))
        for t in list_:
            for p in t:
                if p in number:
                    faces.var(len(number) - number[p])
                else:
                    number[p] = len(number)
                    faces.var(0)
                    for v in p:
                        vertices.fixed(v, 2)
    return {"low": low, "high": high, "palette": palette, "vertices": vertices.text(), "faces": faces.text(), "crease": crease, "triangles": len(welded), "points": len(number)}


def _numbers(list_):
    return "{ " + ", ".join(f"{v:.5g}" for v in list_) + " }"


def import_model(root, source, name, most=None):
    triangles, notes = glb.read(source)
    before = len(triangles)
    points = [p for t, _ in triangles for p in t]
    if most:
        triangles = simplify(triangles, [min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)], most)
    d = pack_model(triangles)
    text = f"""-- Converted from {source.name} by `vekor forge import` ({d['triangles']} triangles). Color and shape changes can be added after pack.model.
local pack = require "vekor.forge.pack"
return {{ kind = "model", params = {{}}, build = function(m)
	pack.model(m, {{
		low = {_numbers(d['low'])}, high = {_numbers(d['high'])}, crease = {d['crease']},
		palette = {{ {', '.join(f'"{c}"' for c in d['palette'])} }},
		vertices = "{d['vertices']}",
		faces = "{d['faces']}",
	}})
end }}
"""
    target = root / "recipes/models" / f"{name}.lua"
    target.write_text(text)
    return target, {"triangles": (before, d["triangles"]), "notes": notes}


def import_file(root, source, name=None, most=None, replace=False):
    source = Path(source).resolve()
    if not source.is_file():
        raise VekorError(f"Arquivo não encontrado: {source}")
    if source.suffix.lower() != ".glb":
        raise VekorError("Só modelos .glb viram receita. Sons ficam no formato original: copie o .wav ou .ogg para assets/ e registre com 'vekor assets add'.")
    name = name or re.sub(r"\W+", "_", source.stem.lower()).strip("_")
    if not re.fullmatch(r"[a-z]\w*", name):
        raise VekorError("O nome da receita usa letras minúsculas, números e _")
    if name in recipes(root) and not replace:
        raise VekorError(f"Já existe a receita '{name}'. Use --name para outro nome ou --replace para trocar.")
    (root / "recipes/models").mkdir(parents=True, exist_ok=True)
    target, result = import_model(root, source, name, most)
    bake(root)
    code = target.read_bytes()
    return target, {**result, "bytes": (source.stat().st_size, len(code)), "compressed": (len(zlib.compress(source.read_bytes(), 9)), len(zlib.compress(code, 9)))}
