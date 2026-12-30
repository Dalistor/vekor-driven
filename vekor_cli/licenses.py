"""Where each asset came from and what its license allows: assets/manifest.json."""
import json
from datetime import date

from .defold import VekorError

# license -> needs credit
ALLOWED = {"own": False, "generated": False, "CC0-1.0": False, "Unlicense": False, "MIT": True, "OFL-1.1": True, "Apache-2.0": True, "CC-BY-3.0": True, "CC-BY-4.0": True, "purchased": False}
MEDIA = (".png", ".jpg", ".jpeg", ".wav", ".ogg", ".opus", ".mp3", ".m4a", ".aac", ".flac", ".wma", ".aiff", ".glb", ".gltf", ".ttf", ".otf", ".hdr")


def load(root):
    path = root / "assets/manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def add(root, file, license, source, author=""):
    path = (root / file).resolve()
    if not path.is_file() or root.resolve() not in path.parents:
        raise VekorError(f"O arquivo precisa existir dentro do jogo: {file}")
    if license not in ALLOWED:
        raise VekorError(f"Licença '{license}' fora da lista aceita: {', '.join(ALLOWED)}. Licenças NC, ND e SA não servem para um jogo comercial fechado.")
    if ALLOWED[license] and not author:
        raise VekorError(f"{license} exige crédito: informe --author")
    table = load(root)
    table[path.relative_to(root.resolve()).as_posix()] = {"license": license, "source": source, "author": author, "added": date.today().isoformat()}
    (root / "assets").mkdir(exist_ok=True)
    (root / "assets/manifest.json").write_text(json.dumps(dict(sorted(table.items())), ensure_ascii=False, indent="\t") + "\n", encoding="utf-8")


def check(root, problems):
    table = load(root)
    for p in sorted((root / "assets").rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.suffix.lower() in MEDIA and rel not in table:
            problems.append((rel, "sem origem e licença: registre com 'vekor assets add'"))
    for rel, entry in table.items():
        if not (root / rel).exists():
            problems.append(("assets/manifest.json", f"arquivo registrado não existe mais: {rel}"))
        elif entry.get("license") not in ALLOWED:
            problems.append((rel, f"licença não aceita: {entry.get('license')}"))


def credits(root):
    lines = [f"- {rel}: {e['author']}, {e['license']}, {e['source']}" for rel, e in load(root).items() if ALLOWED.get(e["license"])]
    return "\n".join(lines) or "Nenhum recurso exige crédito."
