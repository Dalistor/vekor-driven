"""Finds problems without opening the game."""
import json
import re
import subprocess
import zipfile
from pathlib import Path

from . import defold, forge, licenses

SCRIPTS = (".lua", ".script", ".gui_script", ".render_script")
SCENES = (".collection", ".go", ".gui", ".material", ".mesh", ".model", ".render", ".font", ".atlas", ".tilesource", ".tilemap", ".particlefx", ".sound", ".factory", ".collectionfactory", ".collectionproxy", ".collisionobject", ".label", ".sprite", ".camera")
MAX_TEXTURE = 2048
NOT_PLAYED = (".mp3", ".m4a", ".aac", ".flac", ".wma", ".aiff")
LINT = {
    "syntax": "erro de sintaxe: {}",
    "global": "variável global criada sem querer: '{}' (falta 'local'?)",
    "unknown": "nome desconhecido: '{}' (erro de digitação ou falta um require?)",
    "layer": "código puro chamando o motor: '{}' (regras e receitas não usam a API do Defold)",
}


def lint(root, problems):
    paths = [str(p.relative_to(root)) for p in defold.files(root, *SCRIPTS)]
    paths += [str(p.relative_to(root)) for p in sorted((root / "tests").glob("*.lua"))]
    r = defold.lua("lint.lua", root=root, stdin="\n".join(paths) + "\n")
    if r.returncode:
        raise defold.VekorError("A análise do código falhou: " + r.stderr[-500:])
    for line in r.stdout.splitlines():
        kind, path, number, detail = line.split("\t", 3)
        problems.append((f"{path}:{number}", LINT[kind].format(detail)))


def references(root, problems):
    with zipfile.ZipFile(defold.install()[1]) as z:
        builtin = {"/" + n for n in z.namelist() if n.startswith("builtins/")}
    has_libraries = "dependencies" in (root / "game.project").read_text()

    def exists(path):
        return (root / path.lstrip("/")).is_file() or path in builtin

    for p in defold.files(root, *SCENES, ".project", *SCRIPTS):
        text, where = p.read_text(encoding="utf-8", errors="replace"), str(p.relative_to(root))
        for n, line in enumerate(text.splitlines(), 1):
            if p.suffix in SCRIPTS:
                line = re.sub(r"--.*", "", line)
                for name in re.findall(r"""require\s*\(?\s*["']([\w.]+)["']""", line):
                    if not exists("/" + name.replace(".", "/") + ".lua") and not has_libraries and name not in ("bit", "socket", "jit.bc"):
                        problems.append((f"{where}:{n}", f"require de um módulo que não existe: {name}"))
                found = re.findall(r"""resource\.\w+\(\s*["'](/[^"']+)["']""", line)
            elif p.suffix == ".project":
                found = [v.removesuffix("c") for v in re.findall(r"=\s*(/\S+\.\w+)$", line)]
            else:
                found = re.findall(r'\\*"(/[\w./ -]+\.\w+)\\*"', line)
            for path in found:
                if not exists(path) and not has_libraries:
                    problems.append((f"{where}:{n}", f"arquivo citado não existe: {path}"))


def locales(root, problems):
    tables = {}
    for p in sorted((root / "locale").glob("*.json")):
        try:
            tables[p.name] = json.loads(p.read_text(encoding="utf-8"))
        except ValueError as e:
            problems.append((f"locale/{p.name}", f"JSON inválido: {e}"))
    if not tables:
        return
    keys = set().union(*tables.values())
    for name, table in tables.items():
        for k in sorted(keys - table.keys()):
            problems.append((f"locale/{name}", f"falta a chave '{k}'"))
    for k in sorted(keys):
        marks = {frozenset(re.findall(r"{(\w+)}", t[k])) for t in tables.values() if k in t}
        if len(marks) > 1:
            problems.append(("locale", f"'{k}' tem marcadores diferentes entre os idiomas"))
    for p in defold.files(root, *SCRIPTS, ".gui", ".label"):
        rel = p.relative_to(root)
        if rel.parts[0] == "vekor":
            continue
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if p.suffix in SCRIPTS:
                line = re.sub(r"--.*", "", line)
                for key, more in re.findall(r"""\bt\(\s*["']([\w.]+)["']\s*(\.\.)?""", line):
                    if not more and key not in keys:
                        problems.append((f"{rel}:{n}", f"chave de texto que não existe: {key}"))
                literal = re.search(r"""set_text\([^,]+,\s*["']([^"']*[^\W\d_]{2}[^"']*)["']\s*\)""", line)
            else:
                literal = re.search(r'\btext: "([^"]*[^\W\d_]{2}[^"]*)"', line)
            if literal:
                problems.append((f"{rel}:{n}", f"texto fixo na tela: '{literal[1]}' (use locale/)"))


def data(root, problems):
    for p in [*(root / "data").glob("**/*.json"), *(root / "scenarios").glob("*.json")]:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except ValueError as e:
            problems.append((str(p.relative_to(root)), f"JSON inválido: {e}"))


def _image_size(head):
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    return 0, 0


def assets(root, problems):
    licenses.check(root, problems)
    for p in defold.files(root, ".png", ".glb", ".gltf", *NOT_PLAYED):
        rel = str(p.relative_to(root))
        if rel.startswith("forged"):
            continue
        if p.suffix == ".png":
            with p.open("rb") as f:
                w, h = _image_size(f.read(24))
            if max(w, h) > MAX_TEXTURE:
                problems.append((rel, f"imagem de {w}x{h}: reduza para até {MAX_TEXTURE}"))
        elif p.suffix.lower() in NOT_PLAYED:
            problems.append((rel, f"o Defold não toca {p.suffix}: baixe ou exporte o som em .wav ou .ogg na origem"))
        elif p.suffix in (".glb", ".gltf"):
            try:
                r = subprocess.run([defold.tool("gltf_validator"), "-o", str(p)], capture_output=True, text=True, timeout=60)
            except defold.VekorError:
                continue
            for m in json.loads(r.stdout or "{}").get("issues", {}).get("messages", []) if r.returncode else []:
                if m["severity"] == 0:
                    problems.append((rel, f"glTF inválido: {m['message']}"))


def budget(root, problems):
    """Keeps the game small: limits in the [vekor] section of game.project."""
    text = (root / "game.project").read_text()
    limit = lambda key, default: float(m[1]) if (m := re.search(rf"^{key}\s*=\s*([\d.]+)", text, re.M)) else default
    item, total, size = limit("max_item_mb", 4), limit("max_assets_mb", 200), 0
    for folder in ("assets", "forged"):
        for p in (root / folder).rglob("*"):
            if p.is_file() and p.name != "manifest.json":
                mb = p.stat().st_size / 1e6
                size += mb
                if mb > item:
                    problems.append((str(p.relative_to(root)), f"{mb:.1f} MB: o limite por arquivo é {item:g} MB (max_item_mb em game.project)"))
    if size > total:
        problems.append(("assets + forged", f"{size:.0f} MB somados: o limite é {total:g} MB (max_assets_mb em game.project)"))


def run(root):
    forge.bake(root)
    problems = []
    for part in (lint, references, locales, data, assets, budget):
        part(Path(root), problems)
    return problems
