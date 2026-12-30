"""Searches the official Defold API reference, kept on disk after the first use."""
import re
import urllib.request

from . import defold

URL = "https://defold.com/llms-apis.txt"


def text():
    path = defold.cache_dir() / f"apis-{defold.version()}.txt"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "vekor"}), timeout=60) as r:
                path.write_bytes(r.read())
        except OSError as e:
            raise defold.VekorError(f"Não foi possível baixar a documentação de {URL}: {e}") from None
    return path.read_text(encoding="utf-8")


def search(query, limit=3):
    """(full sections, names of other matches). The exact name comes first."""
    sections = re.split(r"\n(?=#{1,3} )", text())
    q = query.lower()
    scored = []
    for s in sections:
        title = s.split("\n", 1)[0].lstrip("# ").strip()
        if not s.startswith("### ") or q not in title.lower() and not all(w in s.lower() for w in q.split()):
            continue
        rank = 0 if title.lower() == q else 1 if title.lower().startswith(q) else 2 if q in title.lower() else 3
        scored.append((rank, len(title), title, s.strip()))
    scored.sort(key=lambda x: x[:3])
    exact = [s for s in scored if s[0] == 0] or scored[:limit]
    others = [s[2] for s in scored if s not in exact]
    return [s[3] for s in exact], list(dict.fromkeys(others))[:30]
