"""Reads and writes binary glTF files (static meshes) with the standard library only."""
import json
import shutil
import struct
import subprocess

from .defold import VekorError

TYPES = {5120: ("b", 1, 127), 5121: ("B", 1, 255), 5122: ("h", 2, 32767), 5123: ("H", 2, 65535), 5125: ("I", 4, 1), 5126: ("f", 4, 1)}
COUNTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _multiply(a, b):
    return [sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4)]


def _matrix(node):
    if "matrix" in node:
        return node["matrix"]
    (x, y, z, w), s, t = node.get("rotation", (0, 0, 0, 1)), node.get("scale", (1, 1, 1)), node.get("translation", (0, 0, 0))
    r = [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]
    return [r[0] * s[0], r[1] * s[0], r[2] * s[0], 0, r[3] * s[1], r[4] * s[1], r[5] * s[1], 0, r[6] * s[2], r[7] * s[2], r[8] * s[2], 0, *t, 1]


def to_srgb(v):
    v = max(0.0, min(1.0, v))
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def to_linear(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def read(path):
    """(triangles, notes): each triangle is ((p, p, p), (r, g, b)) with display colors."""
    raw = path.read_bytes()
    if raw[:4] != b"glTF":
        raise VekorError("Só arquivos .glb são aceitos. No Blender: File > Export > glTF 2.0, formato glTF Binary.")
    size = struct.unpack_from("<I", raw, 12)[0]
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    if "KHR_draco_mesh_compression" in doc.get("extensionsRequired", []) or "EXT_meshopt_compression" in doc.get("extensionsRequired", []):
        raise VekorError("O arquivo usa compressão de geometria. Exporte de novo sem compressão.")
    notes = []
    if doc.get("skins") or doc.get("animations"):
        notes.append("esqueleto e animações não são convertidos: o objeto fica na pose original")

    def values(index):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        code, width, top = TYPES[a["componentType"]]
        n = COUNTS[a["type"]]
        step, start = view.get("byteStride", width * n), view.get("byteOffset", 0) + a.get("byteOffset", 0)
        rows = [struct.unpack_from(f"<{n}{code}", blob, start + i * step) for i in range(a["count"])]
        return [tuple(max(v / top, -1) for v in r) for r in rows] if a.get("normalized") else rows

    images = {}

    def texture(index):
        """256 x 256 copy of a texture as raw bytes; None without ffmpeg."""
        source = doc["textures"][index].get("source")
        if source is None or "bufferView" not in doc["images"][source]:
            return None
        if source not in images:
            v = doc["bufferViews"][doc["images"][source]["bufferView"]]
            data = blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
            r = shutil.which("ffmpeg") and subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-vf", "scale=256:256", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], input=data, capture_output=True)
            images[source] = r.stdout if r and len(r.stdout) == 256 * 256 * 3 else None
        return images[source]

    triangles = []

    def visit(index, parent):
        node = doc["nodes"][index]
        m = _multiply(parent, _matrix(node))
        flipped = m[0] * (m[5] * m[10] - m[9] * m[6]) - m[4] * (m[1] * m[10] - m[9] * m[2]) + m[8] * (m[1] * m[6] - m[5] * m[2]) < 0
        for prim in doc["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []:
            if prim.get("mode", 4) != 4:
                continue
            at = prim["attributes"]
            points = [tuple(m[r] * x + m[4 + r] * y + m[8 + r] * z + m[12 + r] for r in range(3)) for x, y, z in values(at["POSITION"])]
            order = [i[0] for i in values(prim["indices"])] if "indices" in prim else range(len(points))
            pbr = doc["materials"][prim["material"]].get("pbrMetallicRoughness", {}) if "material" in prim else {}
            factor = pbr.get("baseColorFactor", [1, 1, 1, 1])
            colors = values(at["COLOR_0"]) if "COLOR_0" in at else None
            picture = texture(pbr["baseColorTexture"]["index"]) if "baseColorTexture" in pbr and "TEXCOORD_0" in at else None
            uv = values(at["TEXCOORD_0"]) if picture else None
            if picture:
                notes.append("textura vira uma cor por triângulo")
            for k in range(0, len(order) - 2, 3):
                t = order[k], order[k + 1], order[k + 2]
                c = list(factor[:3])
                if colors:
                    c = [c[i] * sum(colors[j][i] for j in t) / 3 for i in range(3)]
                if picture:
                    u, v = (int(sum(uv[j][i] for j in t) / 3 % 1 * 256) % 256 for i in range(2))
                    c = [c[i] * to_linear(picture[(v * 256 + u) * 3 + i] / 255) for i in range(3)]
                if flipped:
                    t = t[0], t[2], t[1]
                triangles.append((tuple(points[j] for j in t), tuple(map(to_srgb, c))))
        for child in node.get("children", []):
            visit(child, m)

    identity = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        visit(root, identity)
    if not triangles:
        raise VekorError("O arquivo não tem triângulos")
    return triangles, sorted(set(notes))


def write(path, rows):
    """rows: one (x, y, z, nx, ny, nz, r, g, b) per corner, display colors. Equal corners are shared."""
    seen, order, unique = {}, [], []
    for r in rows:
        if r not in seen:
            seen[r] = len(unique)
            unique.append(r)
        order.append(seen[r])
    pos = b"".join(struct.pack("<3f", *r[:3]) for r in unique)
    nor = b"".join(struct.pack("<3f", *r[3:6]) for r in unique)
    col = b"".join(struct.pack("<4B", *(round(to_linear(c) * 255) for c in r[6:9]), 255) for r in unique)
    idx = struct.pack(f"<{len(order)}I", *order)
    parts, views, offset = [pos, nor, col, idx], [], 0
    for i, p in enumerate(parts):
        views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(p), "target": 34963 if i == 3 else 34962})
        offset += len(p)
    n = len(unique)
    doc = {"asset": {"version": "2.0", "generator": "vekor-driven"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "buffers": [{"byteLength": offset}], "bufferViews": views,
           "materials": [{"pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 0.8}}],
           "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2}, "indices": 3, "material": 0}]}],
           "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": [min(r[i] for r in unique) for i in range(3)], "max": [max(r[i] for r in unique) for i in range(3)]},
                         {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"}, {"bufferView": 2, "componentType": 5121, "normalized": True, "count": n, "type": "VEC4"},
                         {"bufferView": 3, "componentType": 5125, "count": len(order), "type": "SCALAR"}]}
    # the shortest decimal of a float32 may differ from the stored bytes: read the limits back
    for key in ("min", "max"):
        doc["accessors"][0][key] = [struct.unpack("<f", struct.pack("<f", v))[0] for v in doc["accessors"][0][key]]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + offset) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", offset, b"BIN\0") + b"".join(parts))
