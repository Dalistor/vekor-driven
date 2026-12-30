"""Tests of the harness itself: python3 -m unittest discover tests (about 20 s, needs Defold)."""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

from vekor_cli import check, contracts, defold, forge, glb, licenses, luatest, project, versions, workspace

SHAPES = {
    "box": "m:box({ size = { 1, 2, 3 } })",
    "bevel": "m:box({ size = { 1, 2, 3 }, bevel = 0.1 })",
    "cylinder": "m:cylinder({ r = 1, h = 2 })",
    "cone": "m:cylinder({ r = 1, r2 = 0, h = 2 })",
    "sphere": "m:sphere({ r = 1 })",
    "capsule": "m:capsule({ r = 0.4, h = 2 })",
    "torus": "m:torus({ r = 1, tube = 0.2 })",
    "lathe": "m:lathe({ profile = { { 0, -1 }, { 1, 0 }, { 0, 1 } } })",
    "extrude": "m:extrude({ outline = require('vekor.forge.mesh').star(5, 1, 0.5), depth = 0.3 })",
    "mirrored": "m:both_sides(function() m:box({ size = { 1, 1, 1 }, at = { 2, 0, 0 } }) end)",
}


def recipe(root, kind, name, body):
    (root / f"recipes/{kind}s/{name}.lua").write_text(f'return {{ kind = "{kind}", rate = 22050, length = 0.5, params = {{}}, build = function({"m" if kind == "model" else "s"}) {body} end }}\n')


def volume(triangles):
    return sum((a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6 for (a, b, c), _ in triangles)


class Game(unittest.TestCase):
    """Each class works on a new game made from the 3D template."""

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.root = project.new("Game", "3d", cls.folder.name)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()


class Models(Game):
    def test_shapes_are_closed_and_face_outside(self):
        for name, body in SHAPES.items():
            with self.subTest(name):
                recipe(self.root, "model", "shape", body)
                target = self.root / "shape.glb"
                forge.export(self.root, "shape", target, 1, [])
                triangles, _ = glb.read(target)
                self.assertGreater(volume(triangles), 0.05)
                edges = {}
                for (a, b, c), _ in triangles:
                    p = [tuple(round(v, 3) for v in q) for q in (a, b, c)]
                    for i in range(3):
                        edges[p[i], p[(i + 1) % 3]] = edges.get((p[i], p[(i + 1) % 3]), 0) + 1
                self.assertEqual([e for e in edges if edges[e] != edges.get((e[1], e[0]), 0)], [], "open edges")

    def test_exported_file_is_valid(self):
        for name in ("tree", "player"):
            target = self.root / f"{name}.glb"
            forge.export(self.root, name, target, 1, [])
            r = subprocess.run([defold.tool("gltf_validator"), str(target)], capture_output=True, text=True)
            self.assertIn("Errors: 0, Warnings: 0", r.stdout + r.stderr)

    def test_import_keeps_the_shape(self):
        first = self.root / "player.glb"
        forge.export(self.root, "player", first, 1, [])
        _, r = forge.import_file(self.root, first, "copy")
        second = self.root / "copy.glb"
        forge.export(self.root, "copy", second, 1, [])
        a, b = volume(glb.read(first)[0]), volume(glb.read(second)[0])
        self.assertAlmostEqual(a, b, delta=abs(a) * 0.01)
        self.assertGreater(r["triangles"][1], r["triangles"][0] * 0.98)

    def test_import_respects_the_triangle_limit(self):
        source = self.root / "big.glb"
        forge.export(self.root, "player", source, 1, [])
        _, r = forge.import_file(self.root, source, "small", most=300)
        self.assertLessEqual(r["triangles"][1], 300)
        self.assertGreater(r["triangles"][1], 100)

    def test_less_detail_means_fewer_triangles(self):
        count = lambda d: int(forge.info(self.root, "player", d)["triangles"])
        self.assertLess(count(0.5), count(1) * 0.6)


class Ready(Game):
    """The files that `vekor build` leaves in /forged."""

    def test_picture_has_the_same_shape(self):
        recipe(self.root, "model", "far", "m:sphere({ r = 3, at = { 40, -7, 2 } })")
        forge.bake(self.root)
        raw = (self.root / "forged/far.png").read_bytes()
        width = struct.unpack(">I", raw[16:20])[0]
        size = struct.unpack(">I", raw[33:37])[0]
        packed, rows = zlib.decompress(raw[41:41 + size]), []
        for y in range(4):
            line = bytearray(packed[y * (width * 4 + 1):(y + 1) * (width * 4 + 1)])
            if line[0] == 1:
                for i in range(5, len(line)):
                    line[i] = line[i] + line[i - 4] & 255
            rows.append(line[1:])
        high, low = rows[:2]
        step = (1 + low[3] / 256) * 2.0 ** (high[3] - 64)
        points = [tuple((high[i * 4 + k] * 256 + low[i * 4 + k] - 32768) * step for k in range(3)) for i in range(width)]
        target = self.root / "far.glb"
        forge.export(self.root, "far", target, 1, [])
        original = [p for t, _ in glb.read(target)[0] for p in t]
        self.assertEqual(len(points), len(original))
        self.assertLess(max(abs(a - b) for p, q in zip(points, original) for a, b in zip(p, q)), 0.001)

    def test_variants_are_ready_and_old_files_leave(self):
        forge.bake(self.root)
        self.assertTrue((self.root / "forged/tree-4.png").exists())
        self.assertIn("seed=4", (self.root / "recipes/index.lua").read_text())
        recipe(self.root, "model", "extra", "m:box({ size = { 1, 1, 1 } })")
        forge.bake(self.root)
        self.assertTrue((self.root / "forged/extra.png").exists())
        (self.root / "recipes/models/extra.lua").unlink()
        forge.bake(self.root)
        self.assertFalse((self.root / "forged/extra.png").exists())

    def test_size_limit(self):
        file = self.root / "game.project"
        before = file.read_text()
        file.write_text(before.replace("max_item_mb = 4", "max_item_mb = 0.01"))
        self.assertIn("max_item_mb", str(check.run(self.root)))
        file.write_text(before)
        self.assertEqual(check.run(self.root), [])


class Sounds(Game):
    def test_wav_header(self):
        wav = self.root / "coin.wav"
        forge.export(self.root, "coin", wav, 1, [])
        raw = wav.read_bytes()
        self.assertEqual((raw[:4], raw[8:12], struct.unpack("<I", raw[24:28])[0]), (b"RIFF", b"WAVE", 22050))
        self.assertEqual(struct.unpack("<I", raw[40:44])[0], len(raw) - 44)

    def test_ready_sounds_are_never_converted(self):
        song = self.root / "song.ogg"
        song.write_bytes(b"OggS")
        with self.assertRaisesRegex(defold.VekorError, "formato original"):
            forge.import_file(self.root, song)
        song.unlink()

    def test_format_that_the_engine_does_not_play(self):
        song = self.root / "assets/song.mp3"
        song.write_bytes(b"ID3")
        licenses.add(self.root, "assets/song.mp3", "own", "me")
        try:
            self.assertIn("não toca .mp3", str(check.run(self.root)))
        finally:
            song.unlink()
            (self.root / "assets/manifest.json").unlink()


class Checks(Game):
    def problems(self, path, change):
        file = self.root / path
        before = file.read_text()
        file.write_text(change(before))
        try:
            return " | ".join(f"{a}: {b}" for a, b in check.run(self.root))
        finally:
            file.write_text(before)

    def test_new_game_is_clean(self):
        self.assertEqual(check.run(self.root), [])
        self.assertTrue(luatest.run(self.root)[1])

    def test_finds_mistakes(self):
        world, tuning, english = "game/sim/world.lua", "data/tuning.json", "locale/en.json"
        self.assertIn("counter", self.problems(world, lambda s: s.replace("return M", "function M.x() counter = 1 end\nreturn M")))
        self.assertIn("vmath", self.problems(world, lambda s: s.replace("return M", "function M.x() return vmath.vector3() end\nreturn M")))
        self.assertIn(world, self.problems(world, lambda s: s + "\nif then"))
        self.assertIn(tuning, self.problems(tuning, lambda s: s[:-4]))
        missing = lambda s: json.dumps({k: v for i, (k, v) in enumerate(json.loads(s).items()) if i})
        self.assertIn("locale", self.problems(english, missing))

    def test_asset_without_licence_is_reported(self):
        file = self.root / "assets/song.ogg"
        file.parent.mkdir(exist_ok=True)
        file.write_bytes(b"OggS")
        try:
            self.assertIn("song.ogg", str(check.run(self.root)))
            licenses.add(self.root, "assets/song.ogg", "CC-BY-4.0", "https://example.com/song", "Someone")
            self.assertEqual(check.run(self.root), [])
            self.assertIn("Someone", licenses.credits(self.root))
        finally:
            file.unlink()
            (self.root / "assets/manifest.json").unlink(missing_ok=True)


class Upgrade(Game):
    def test_does_not_lose_changes(self):
        file = self.root / "vekor/num.lua"
        file.write_text(file.read_text() + "-- mine\n")
        with self.assertRaises(defold.VekorError):
            project.upgrade(self.root)
        project.upgrade(self.root, force=True)
        self.assertEqual(project.changed_engine_files(self.root), [])


class Versions(Game):
    """Without Bob, so it stays fast: a save is what follows a build that worked."""

    def release(self):
        now = versions.Version(self.root)
        now.save()
        return now.number

    def test_each_change_gets_one_number(self):
        script, project_file = self.root / "game/state.lua", self.root / "game.project"
        original, settings = script.read_text(), project_file.read_text()
        self.assertEqual(self.release(), "0.1.1")
        self.assertEqual(self.release(), "0.1.1")
        os.utime(script)
        (self.root / "AGENTS.md").write_text("notes")
        (self.root / "tests/extra.lua").write_text("return {}")
        self.assertEqual(self.release(), "0.1.1", "a new date, notes and tests are not a new version")
        script.write_text(original + "-- new\n")
        failed = versions.Version(self.root)
        self.assertEqual((failed.number, failed.new), ("0.1.2", True))
        self.assertEqual(len(versions.history(self.root)), 1, "a build that failed leaves no version")
        self.assertEqual(self.release(), "0.1.2")
        self.assertEqual(versions.history(self.root)[-1]["changed"], ["~ game/state.lua"])
        script.write_text(original)
        self.assertEqual(self.release(), "0.1.1", "the same content keeps its number")
        script.write_text(original + "-- other\n")
        self.assertEqual(self.release(), "0.1.3")
        project_file.write_text(settings.replace("version = 0.1", "version = 0.2"))
        self.assertEqual(self.release(), "0.2.1")

    def test_same_content_elsewhere_is_the_same_version(self):
        with tempfile.TemporaryDirectory() as other:
            copy = shutil.copytree(self.root, Path(other) / "copy", ignore=shutil.ignore_patterns("build"))
            self.assertEqual(versions.Version(copy).id, versions.Version(self.root).id)


class Chat(Game):
    def contract(self, version, status, rules):
        folder = self.root / ".vekor/contracts/match"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"v{version:03d}.json").write_text(json.dumps({"id": "match", "version": version, "title": "Match", "status": status, "rules": rules}))

    def test_a_new_game_is_ready_for_the_chat(self):
        self.assertIn("vekor-team", (self.root / "AGENTS.md").read_text())
        self.assertIn("/.vekor", (self.root / ".defignore").read_text().splitlines())
        self.assertTrue((self.root / ".vekor/workspace.json").exists())
        self.assertFalse((self.root / ".claude/skills/spec").exists(), "outside the chat, `spec` belongs to the user")

    def test_preparing_again_changes_nothing(self):
        names = ("AGENTS.md", ".gitignore", ".defignore", ".vekor/workspace.json")
        before = [(self.root / n).read_text() for n in names]
        workspace.prepare(self.root)
        self.assertEqual(before, [(self.root / n).read_text() for n in names])

    def test_rules_are_proved_by_tests(self):
        (self.root / "tests/broken.lua").write_text("local T = {}\nfunction T.never_works(t) t.ok(false) end\nreturn T\n")
        rule = lambda name, *proof: {"id": name, "description": name, "proof": list(proof)}
        self.contract(1, "approved", [rule("A", "test:same_seed_same_match"), rule("B", "test:never_works"), rule("C", "test:not_written"), rule("D"),
                                      rule("E", "test:same_seed_same_match", "person: looks good")])
        self.contract(2, "draft", [rule("Z", "test:same_seed_same_match")])
        (_, rows), = contracts.report(self.root)
        self.assertEqual({r[0]: r[2] for r in rows}, {"A": "proved", "B": "failed", "C": "missing", "D": "missing", "E": "person"}, "the approved version counts, not the draft")

    def test_the_copy_of_a_subagent_numbers_no_version(self):
        with tempfile.TemporaryDirectory() as other:
            copy = Path(shutil.copytree(self.root, Path(other) / "copy", ignore=shutil.ignore_patterns("build")))
            (copy / ".git").write_text("gitdir: elsewhere")
            versions.Version(copy).save()
            self.assertEqual(versions.history(copy), versions.history(self.root))

    def test_owners_do_not_share_files(self):
        text = (project.PACKAGE / "skills/vekor-team/SKILL.md").read_text(encoding="utf-8")
        rows = re.findall(r"^\| \[(\w+)\]\((references/\w+\.md)\) \|[^|]*\| (.*) \|$", text, re.M)
        self.assertEqual(len(rows), 6)
        owned = [g for _, _, cell in rows for g in re.findall(r"`([^`]+)`", cell)]
        self.assertEqual(len(owned), len(set(owned)))
        for name, sheet, _ in rows:
            self.assertTrue((project.PACKAGE / "skills/vekor-team" / sheet).exists(), name)


class Separate(unittest.TestCase):
    def test_vekor_stands_alone(self):
        """The chat is part of vekor: no other harness is needed, named or looked for."""
        for path in project.PACKAGE.rglob("*"):
            if path.is_file() and path.suffix in (".py", ".md", ".json", ".lua", ".script"):
                self.assertNotIn("centaur", path.read_text(encoding="utf-8").lower(), path)

    def test_skills_of_the_chat_point_to_files_that_exist(self):
        for path in (project.PACKAGE / "skills").rglob("*.md"):
            for target in re.findall(r"\]\(([^)#:<>\s]+\.md)\)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / target).exists(), f"{path}: {target}")


class Skills(unittest.TestCase):
    def test_header_and_commands(self):
        from vekor_cli import cli
        commands = set(next(a for a in cli.parser()._actions if a.dest == "command").choices)
        skills = sorted((project.PACKAGE / "skills").glob("vekor-*/SKILL.md"))
        self.assertTrue(skills)
        for file in skills:
            with self.subTest(file.parent.name):
                text = file.read_text(encoding="utf-8")
                self.assertRegex(text, rf"^---\nname: {file.parent.name}\ndescription: .{{40,}}\n---\n")
                self.assertLess(len(text.splitlines()), 90)
                self.assertLessEqual(set(re.findall(r"`vekor (\w+)", text)), commands)


if __name__ == "__main__":
    unittest.main()
