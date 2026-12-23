"""Offline tests for aw.py. Standard library only; every fixture is drawn in code.

Run from the repository root: python tests/test_aw.py
The museum fixture test (pinned SHA-256, Cleveland CC0) runs only with AW_NET=1 and skips with a reason otherwise.
"""

import contextlib
import io
import json
import math
import os
import random
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "artwright" / "scripts"))
import aw  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="aw-test-"))
os.environ["ARTWRIGHT_HOME"] = str(TMP / "home")


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = aw.main([str(a) for a in argv])
    return code, json.loads(buf.getvalue())


def noise(w, h, colours, seed=1, alpha=False):
    rnd = random.Random(seed)
    img = aw.Img(w, h)
    for y in range(h):
        for x in range(w):
            c = rnd.choice(colours)
            img.put(x, y, c + (255,) if len(c) == 3 else c)
    return img


def up(img, s):
    return aw.resize_nearest(img, img.w * s, img.h * s)


def gradient(w, h, horizontal=True, rising=True):
    img = aw.Img(w, h)
    for y in range(h):
        for x in range(w):
            t = (x / (w - 1)) if horizontal else (y / (h - 1))
            v = int(255 * (t if rising else 1 - t))
            img.put(x, y, (v, v, v))
    return img


def blocks(w, h, n, seed):
    rnd = random.Random(seed)
    vals = [[rnd.randrange(256) for _ in range(n)] for _ in range(n)]
    img = aw.Img(w, h)
    for y in range(h):
        for x in range(w):
            v = vals[y * n // h][x * n // w]
            img.put(x, y, (v, 255 - v, (v * 3) % 256))
    return img


def waves(w, h):
    import math
    img = aw.Img(w, h)
    for y in range(h):
        for x in range(w):
            v = int(128 + 100 * math.sin(x / 7.0) * math.cos(y / 9.0))
            img.put(x, y, (v, (v + 60) % 256, 255 - v))
    return img


def save(img, name):
    return aw.save_png(img, TMP / name)


PAL4 = [(20, 12, 28), (68, 36, 52), (210, 170, 153), (109, 194, 202)]


class PngIO(unittest.TestCase):
    def test_roundtrip_rgba(self):
        img = noise(13, 7, [(1, 2, 3, 255), (200, 100, 50, 128), (0, 0, 0, 0)])
        back = aw.read_png((Path(save(img, "rt.png"))).read_bytes())
        self.assertEqual((back.w, back.h, bytes(back.d)), (img.w, img.h, bytes(img.d)))

    def test_palette_png(self):
        import struct
        import zlib
        w, h = 4, 2
        idx = bytes([0, 1, 2, 1, 2, 2, 0, 0])
        raw = b"".join(b"\x00" + idx[y * w:(y + 1) * w] for y in range(h))

        def chunk(t, b):
            return struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b) & 0xFFFFFFFF)
        data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0))
                + chunk(b"PLTE", bytes([255, 0, 0, 0, 255, 0, 0, 0, 255])) + chunk(b"tRNS", bytes([0]))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
        img = aw.read_png(data)
        self.assertEqual(img.px(0, 0), (255, 0, 0, 0))
        self.assertEqual(img.px(1, 0), (0, 255, 0, 255))
        self.assertEqual(img.px(2, 0), (0, 0, 255, 255))

    def test_stdlib_matches_pillow(self):
        Image, _ = aw._pillow()
        if Image is None:
            self.skipTest("Pillow not installed")
        p = save(blocks(40, 30, 5, 3), "pil.png")
        self.assertEqual(bytes(aw.load(p).d), bytes(aw.load(p, prefer="stdlib").d))


class Tokens(unittest.TestCase):
    def test_formula(self):
        self.assertEqual(aw.token_cost(1000, 1000)["standard"]["tokens"], 1296)
        self.assertEqual(aw.token_cost(1920, 1080)["high"]["tokens"], 2691)
        self.assertLessEqual(aw.token_cost(1920, 1080)["standard"]["tokens"], 1568)
        self.assertLessEqual(aw.token_cost(4000, 3000)["high"]["tokens"], 4784)


class ColourLock(unittest.TestCase):
    # harvestwright: viz-colour-lock https://github.com/Aaryan1524/Visualize tier - 2026-12-05
    @staticmethod
    def stripes(spec):
        cols = [c for c, n in spec for _ in range(n)]
        cols += [(246, 245, 240)] * (100 - len(cols))
        img = aw.Img(100, 20)
        for y in range(20):
            for x in range(100):
                img.put(x, y, cols[x])
        return img

    GREYS = [((241, 240, 234), 20), ((214, 212, 204), 20), ((155, 153, 145), 15), ((75, 78, 84), 10)]
    ORANGE, COBALT, TEAL = (224, 90, 30), (37, 99, 235), (13, 148, 136)

    def test_grey_structure_and_focus_pass(self):
        self.assertEqual(aw.colour_lock(self.stripes(self.GREYS))["families"], [])
        r = aw.colour_lock(self.stripes(self.GREYS + [(self.ORANGE, 8), (self.COBALT, 4)]))
        self.assertTrue(r["pass"])
        self.assertEqual(len(r["families"]), 2)

    def test_third_accent_and_coloured_structure_fail(self):
        r = aw.colour_lock(self.stripes(self.GREYS + [(self.ORANGE, 8), (self.COBALT, 4), (self.TEAL, 6)]))
        self.assertEqual([p["problem"] for p in r["problems"]], ["too_many_accents"])
        self.assertTrue(aw.colour_lock(self.stripes(self.GREYS + [(self.ORANGE, 8), (self.COBALT, 4), (self.TEAL, 6)]), accents=3)["pass"])
        r = aw.colour_lock(self.stripes([(self.ORANGE, 40)]))
        self.assertEqual([p["problem"] for p in r["problems"]], ["saturated_structure"])

    def test_cli_flag(self):
        code, r = run("palette", save(self.stripes(self.GREYS + [(self.ORANGE, 8), (self.COBALT, 4), (self.TEAL, 6)]), "lock.png"), "--lock")
        self.assertEqual(code, 0)
        self.assertFalse(r["lock"]["pass"])


class Palette(unittest.TestCase):
    def test_exact_colours_and_shares(self):
        img = aw.Img(10, 10)
        for y in range(10):
            for x in range(10):
                img.put(x, y, (255, 0, 0) if x < 5 else ((0, 0, 255) if y < 5 else (0, 255, 0)))
        code, r = run("palette", save(img, "pal.png"), "-k", "3")
        self.assertEqual(code, 0)
        got = {c["hex"]: c["share"] for c in r["colours"]}
        self.assertEqual(got, {"#ff0000": 0.5, "#0000ff": 0.25, "#00ff00": 0.25})

    def test_against_builtin(self):
        img = noise(8, 8, [(0, 0, 0), (255, 0, 77)])
        code, r = run("palette", save(img, "pal2.png"), "--against", "pico-8")
        self.assertEqual(r["against"]["weighted_delta_e"], 0.0)

    def test_de2000_reference_pair(self):
        # Sharma, Wu and Dalal (2005) test data, pair 1: 2.0425
        self.assertAlmostEqual(aw.de2000((50, 2.6772, -79.7751), (50, 0, -82.7485)), 2.0425, places=3)


class Pixel(unittest.TestCase):
    def test_grid_scale_1_to_8(self):
        native = noise(12, 12, PAL4, seed=7)
        for s in range(1, 9):
            g = aw.detect_grid(up(native, s))
            self.assertEqual(g["scale"], s, "scale %d" % s)
            self.assertEqual(g["lattice_alignment"], 100.0)

    def test_offset_found(self):
        native = up(noise(10, 10, PAL4, seed=2), 4)
        shifted = aw.Img(native.w + 2, native.h + 1, None)
        aw.paste(shifted, native, 2, 1)
        g = aw.detect_grid(shifted)
        self.assertEqual((g["scale"], g["offset"]), (4, [2, 1]))

    def test_clean_sprite_passes(self):
        native = noise(16, 16, PAL4 + [(0, 0, 0, 0)], seed=3)
        code, r = run("pixel", save(up(native, 4), "clean.png"), "--budget", "8")
        it = r["items"][0]
        self.assertEqual(it["grid"]["scale"], 4)
        self.assertEqual(it["uniform_blocks"], 100.0)
        self.assertEqual(it["unique_colours"], 4)
        self.assertTrue(it["clean_pixel_art"], it["problems"])

    def test_fake_sprite_fails(self):
        native = up(noise(16, 16, PAL4, seed=3), 4)
        fake = Path(TMP / "fake.png")
        run("degrade", save(native, "fake_src.png"), "-o", fake, "--kind", "blur")
        code, r = run("pixel", fake, "--budget", "8")
        it = r["items"][0]
        self.assertFalse(it["clean_pixel_art"])
        self.assertGreater(it["transitional_pixels"], 0)

    def test_native_ramp_passes_at_stated_scale_1(self):
        """A one-pixel shading ramp in native art is not a blend once the caller says the scale is 1."""
        img = aw.Img(12, 4)
        ramp = [PAL4[0], PAL4[1], PAL4[2]] * 4
        for y in range(4):
            for x in range(12):
                img.put(x, y, ramp[x])
        code, r = run("pixel", save(img, "ramp.png"), "--scale", "1", "--budget", "4")
        it = r["items"][0]
        self.assertGreater(it["transitional_pixels"], 0)
        self.assertTrue(it["clean_pixel_art"], it["problems"])
        code, r = run("pixel", save(img, "ramp.png"), "--budget", "4")
        self.assertFalse(r["items"][0]["clean_pixel_art"])

    def test_outline_on_transparent_black_is_not_a_blend(self):
        """Fully transparent pixels carry RGB 0,0,0; an outline between them and the fill is a hard edge."""
        img = aw.Img(12, 12)
        for y in range(1, 11):
            for x in range(1, 11):
                edge = x in (1, 10) or y in (1, 10)
                img.put(x, y, (40, 30, 60, 255) if edge else (200, 150, 90, 255))
        code, r = run("pixel", save(img, "outlined.png"), "--budget", "4")
        it = r["items"][0]
        self.assertEqual(it["transitional_pixels"], 0)
        self.assertTrue(it["clean_pixel_art"], it["problems"])

    def test_mixels_break_uniformity(self):
        native = up(noise(18, 18, PAL4, seed=4), 3)
        mixed = TMP / "mixed.png"
        run("degrade", save(native, "mix_src.png"), "-o", mixed, "--kind", "mixels", "--seed", "2")
        code, r = run("pixel", mixed, "--scale", "3")
        self.assertLess(r["items"][0]["uniform_blocks"], 100.0)

    def test_orphan_count(self):
        img = aw.Img(8, 8)
        for y in range(8):
            for x in range(8):
                img.put(x, y, (0, 0, 0))
        img.put(2, 2, (255, 0, 0))
        img.put(6, 5, (0, 255, 0))
        self.assertEqual(sorted(aw.orphans(img)), [[2, 2], [6, 5]])

    def test_palette_match(self):
        img = noise(8, 8, [(0, 0, 0), (255, 241, 232), (1, 2, 3)], seed=5)
        code, r = run("pixel", save(img, "pm.png"), "--palette", "pico-8", "--scale", "1")
        self.assertEqual(r["items"][0]["palette"]["off_palette_count"], 1)

    def test_tile_seam(self):
        code, r = run("pixel", save(gradient(16, 16), "tile.png"), "--tile", "--scale", "1")
        self.assertTrue(r["items"][0]["tile"]["seam_suspected"])


class Sheet(unittest.TestCase):
    def test_deterministic_size_and_map(self):
        files = [save(blocks(64, 48, 4, i), "s%d.png" % i) for i in range(5)]
        code, r = run("sheet", *files, "-o", TMP / "sheet.png", "--cell", "100")
        self.assertEqual(code, 0)
        self.assertEqual(r["size"], [6 + 3 * 106, 6 + 2 * 106])
        self.assertEqual(sorted(r["map"]), ["A", "B", "C", "D", "E"])
        self.assertEqual(r["map"]["C"]["file"], files[2])

    def test_cap(self):
        files = [save(blocks(32, 32, 2, i), "c%d.png" % i) for i in range(9)]
        code, r = run("sheet", *files, "-o", TMP / "big.png", "--cell", "900")
        self.assertLessEqual(max(r["size"]), aw.SHEET_MAX)

    def test_order_similar(self):
        # 16 swatches on a 4x4 colour ramp (red across, blue down), shuffled
        sw = [(r * 80, 40, b * 80) for r in range(4) for b in range(4)]
        random.Random(7).shuffle(sw)
        files = [save(noise(16, 16, [c]), "sw%02d.png" % i) for i, c in enumerate(sw)]
        code, r = run("sheet", *files, "-o", TMP / "sim.png", "--cell", "64", "--order", "similar")
        self.assertEqual(code, 0)
        nd = r["neighbour_distance"]
        self.assertLess(nd["after"], nd["before"] * 0.7)
        self.assertEqual(sorted(v["file"] for v in r["map"].values()), sorted(files))
        code2, r2 = run("sheet", *files, "-o", TMP / "sim2.png", "--cell", "64", "--order", "similar")
        self.assertEqual(r["map"], r2["map"])
        code3, r3 = run("sheet", *files, "-o", TMP / "inp.png", "--cell", "64")
        self.assertEqual(r3["order"], "input")
        self.assertEqual(r3["map"]["A"]["file"], files[0])

    def test_project_2d_pure_matches_spread(self):
        X = [[float(i), 2.0 * i, 0.5] for i in range(6)]
        p = aw.project_2d(X)
        xs = [q[0] for q in p]
        self.assertEqual(xs, sorted(xs))

    def test_letters(self):
        self.assertEqual([aw.letters(i) for i in (0, 25, 26, 27)], ["A", "Z", "AA", "AB"])


class Hashes(unittest.TestCase):
    def test_copies_and_strangers(self):
        a = waves(120, 90)
        pa, pb = save(a, "h1.png"), str(TMP / "h1j.png")
        run("degrade", pa, "-o", pb, "--kind", "jpeg")
        near = aw.ham(aw.dhash(aw.load(pa)), aw.dhash(aw.load(pb)))
        self.assertLessEqual(near, 4)
        far = aw.ham(aw.dhash(gradient(64, 64, rising=True)), aw.dhash(gradient(64, 64, rising=False)))
        self.assertGreaterEqual(far, 20)

    def test_dedupe_groups(self):
        a = save(blocks(64, 64, 4, 1), "d1.png")
        b = save(blocks(64, 64, 4, 1), "d2.png")
        c = save(gradient(64, 64), "d3.png")
        code, r = run("dedupe", a, b, c)
        self.assertEqual(len(r["groups"]), 1)
        self.assertEqual(r["threshold"]["algo"], "dhash")

    def test_diversity_copies_are_samey(self):
        a = save(waves(64, 48), "dv-a.png")
        copies = [a] + [save(waves(64, 48), "dv-a%d.png" % i) for i in range(3)]
        code, r = run("diversity", *copies, "--json")
        self.assertEqual(code, 0)
        self.assertEqual(r["verdict"], "samey")
        self.assertEqual(r["distance"]["max"], 0)
        self.assertEqual(len(r["near_identical"]), 6)
        self.assertTrue(r["line"].startswith("samey: 4 takes"))

    def test_diversity_distinct_are_varied(self):
        fs = [save(blocks(64, 48, 3, 70 + i), "dv-b%d.png" % i) for i in range(3)]
        fs.append(save(gradient(64, 48, horizontal=False), "dv-g.png"))
        code, r = run("diversity", *fs)
        self.assertEqual(r["verdict"], "varied")
        self.assertEqual(r["near_identical"], [])
        self.assertGreater(r["distance"]["min"], r["thresholds"]["flag"])
        self.assertGreater(r["distance"]["mean"], r["thresholds"]["samey_mean"])

    def test_diversity_flags_one_twin_in_a_varied_batch(self):
        fs = [save(blocks(64, 48, 3, 80 + i), "dv-c%d.png" % i) for i in range(4)]
        fs.append(save(blocks(64, 48, 3, 80), "dv-twin.png"))
        code, r = run("diversity", *fs, "--flag", "0.05")
        self.assertEqual(r["verdict"], "varied")
        self.assertEqual(len(r["near_identical"]), 1)
        self.assertEqual({r["near_identical"][0]["a"], r["near_identical"][0]["b"]}, {fs[0], fs[4]})
        self.assertEqual(r["nearest"][0]["distance"], 0)

    def test_diversity_needs_two(self):
        code, r = run("diversity", save(waves(16, 16), "dv-one.png"))
        self.assertEqual((code, r["ok"]), (1, False))


def look_view(shift, dark=0):
    def fn(x, y):
        return aw.lab_rgb(55 + ((x * 5 + y * 3) % 9) - 4 - dark + (20 if y < 32 else 0), -10 + shift, 12 - shift)
    return paint(64, 64, fn)


class Yardstick(unittest.TestCase):
    def folder(self, name, views):
        d = TMP / name
        d.mkdir(exist_ok=True)
        for k, img in views.items():
            aw.save_png(img, d / (k + ".png"))
        return d

    def test_rounds_keep_and_drop(self):
        tgt = self.folder("ys-target", {"sky": look_view(0), "wood": look_view(0, 8)})
        r1 = self.folder("ys-r1", {"sky": look_view(12), "wood": look_view(12, 8)})
        r2 = self.folder("ys-r2", {"sky": look_view(4), "wood": look_view(4, 8)})
        r3 = self.folder("ys-r3", {"sky": look_view(0), "wood": look_view(14, 8)})
        same = run("yardstick", tgt, tgt)[1]
        self.assertEqual(same["all"], 0)
        j1 = TMP / "ys-r1.json"
        code, a = run("yardstick", r1, tgt, "--out", j1)
        self.assertEqual(code, 0)
        self.assertGreater(a["all"], 5)
        self.assertEqual(set(a["views"]), {"sky", "wood"})
        b = run("yardstick", r2, tgt, "--against", j1)[1]
        self.assertLess(b["all"], a["all"])
        self.assertTrue(b["against"]["pass"])
        c = run("yardstick", r3, tgt, "--against", j1)[1]
        self.assertLess(c["all"], a["all"] + 0.2)
        self.assertFalse(c["against"]["pass"])
        self.assertEqual(c["against"]["views_over"], ["wood"])

    def test_unpaired_render_fails(self):
        tgt = self.folder("ys-t2", {"sky": look_view(0)})
        r = self.folder("ys-r4", {"sky": look_view(0), "lake": look_view(3)})
        code, res = run("yardstick", r, tgt)
        self.assertEqual((code, res["ok"]), (1, False))


class CompareRank(unittest.TestCase):
    def setUp(self):
        self.work = TMP / ("work-%s" % self._testMethodName) / "artwright"
        self.files = [save(blocks(40, 40, 3, 20 + i), "%s-%d.png" % (self._testMethodName, i)) for i in range(3)]

    def match(self, fa, fb, pick1, pick2):
        code, r = run("compare", "prepare", fa, fb, "--work", self.work, "--cell", "64")
        pid = r["pair"]
        run("compare", "record", pid, "1", pick1, "--work", self.work)
        code, r = run("compare", "record", pid, "2", pick2, "--work", self.work)
        return r["resolved"]

    def test_known_tournament(self):
        A, B, C = self.files
        self.assertEqual(self.match(A, B, "1", "2")["winner"], "a")
        self.match(B, C, "1", "2")
        self.match(A, C, "1", "2")
        code, r = run("rank", "--work", self.work)
        self.assertEqual([x["file"] for x in r["ranking"]], [A, B, C])

    def test_flip_is_tie(self):
        A, B, _ = self.files
        res = self.match(A, B, "1", "1")
        self.assertEqual(res["status"], "tie")
        self.assertTrue(res["flipped"])
        code, r = run("rank", "--work", self.work, "--next", "2", "--write")
        self.assertEqual(len(r["abstained"]), 1)
        v = json.loads((self.work / "verdict.json").read_text(encoding="utf-8"))
        self.assertEqual(len(v["ranking"]), 2)

    def test_cycle_is_close(self):
        # r1 beats everyone but r3, which r2 beats: 1.65x the runner-up and met directly, yet inside a cycle
        fs = self.files + [save(blocks(40, 40, 3, 40 + i), "cyc-%d.png" % i) for i in range(3)]
        r1, r2, r3, r4, r5, r6 = fs
        for w, l in ((r1, r2), (r2, r3), (r3, r1), (r1, r4), (r1, r5), (r1, r6)):
            self.match(w, l, "1", "2")
        code, r = run("rank", "--work", self.work)
        self.assertEqual(r["cycle_count"], 1)
        self.assertTrue(r["top_in_cycle"])
        self.assertEqual(sorted(r["cycles"][0]["files"]), sorted([r1, r2, r3]))
        self.assertEqual(r["ranking"][0]["file"], r1)
        self.assertTrue(r["ranking"][0]["close_to_next"])

    def test_no_cycle_in_order(self):
        A, B, C = self.files
        self.match(A, B, "1", "2")
        self.match(B, C, "1", "2")
        self.match(A, C, "1", "2")
        code, r = run("rank", "--work", self.work)
        self.assertEqual(r["cycle_count"], 0)
        self.assertFalse(r["top_in_cycle"])

    def test_label_order_share(self):
        A, B, C = self.files
        self.match(A, B, "1", "2")
        run("cache", "label", A, B, "a", "--shown-first", "a")
        run("cache", "label", A, C, "a", "--shown-first", "b")
        run("cache", "label", B, C, "tie", "--shown-first", "a")
        code, r = run("cache", "agreement", self.work)
        self.assertGreaterEqual(r["labels_with_order"], 2)
        self.assertIsNotNone(r["labels_first_shown_share"])

    def test_bt_strengths(self):
        p = aw.bradley_terry(["x", "y"], [("x", "y", 1.0)] * 3)
        self.assertGreater(p["x"], p["y"])

    def test_agreement(self):
        A, B, C = self.files
        self.match(A, B, "1", "2")
        self.match(A, C, "1", "1")
        run("cache", "label", A, B, "a")
        code, r = run("cache", "agreement", self.work)
        self.assertEqual(r["both_orders_agreement"], 0.5)
        self.assertEqual(r["accuracy_vs_labels"], 1.0)

    def test_tie_both_orders(self):
        _, B, C = self.files
        res = self.match(B, C, "tie", "tie")
        self.assertEqual(res["status"], "tie")
        self.assertFalse(res["flipped"])
        run("cache", "label", B, C, "tie")
        code, r = run("cache", "agreement", self.work)
        self.assertEqual(code, 0)
        self.assertEqual(r["accuracy_vs_labels"], 1.0)


class CrossModel(unittest.TestCase):
    def folder(self, name, winners):
        wd = Path(tempfile.mkdtemp()) / name
        wd.mkdir()
        with open(wd / "pairs.jsonl", "w") as f, open(wd / "matches.jsonl", "w") as g:
            for i, w in enumerate(winners):
                pid = "p%d" % i
                f.write(json.dumps({"pair": pid, "a": {"sha256": "a%d" % i}, "b": {"sha256": "b%d" % i}}) + "\n")
                for o in ("1", "2"):
                    g.write(json.dumps({"pair": pid, "order": o, "winner": w}) + "\n")
        return str(wd)

    def test_three_of_four(self):
        w = self.folder("m1", ["a", "b", "a", None])
        w2 = self.folder("m2", ["a", "b", "b", None])
        code, r = run("cache", "agreement", w, "--vs", w2)
        self.assertEqual(r["cross_model_pairs"], 4)
        self.assertEqual(r["cross_model_agreement"], 0.75)

    def test_no_shared_pairs(self):
        w = self.folder("m1", ["a"])
        w2 = Path(self.folder("m2", ["a"]))
        (w2 / "pairs.jsonl").write_text(json.dumps({"pair": "p0", "a": {"sha256": "x"}, "b": {"sha256": "y"}}) + "\n")
        code, r = run("cache", "agreement", w, "--vs", str(w2))
        self.assertIsNone(r["cross_model_agreement"])
        self.assertIsNone(r["rater_gap"])


class CacheVerdict(unittest.TestCase):
    def test_cache_roundtrip(self):
        f = save(blocks(20, 20, 2, 99), "cache.png")
        code, r = run("cache", "get", f, "--model", "m1")
        self.assertFalse(r["hit"])
        run("cache", "put", f, "--model", "m1", "--verdict", '{"winner": "A"}')
        code, r = run("cache", "get", f, "--model", "m1")
        self.assertTrue(r["hit"])
        code, r = run("cache", "get", f, "--model", "m2")
        self.assertFalse(r["hit"])

    def test_cache_sampling_key(self):
        f = save(blocks(20, 20, 2, 98), "cache-t.png")
        run("cache", "put", f, "--model", "m1", "--temperature", "0", "--verdict", '{"winner": "A"}')
        code, r = run("cache", "get", f, "--model", "m1", "--temperature", "1")
        self.assertFalse(r["hit"])
        code, r = run("cache", "get", f, "--model", "m1", "--temperature", "0")
        self.assertTrue(r["hit"])
        code, r = run("cache", "get", f, "--model", "m1", "--temperature", "0", "--seed", "7")
        self.assertFalse(r["hit"])

    def test_verdict_contract(self):
        asset = TMP / "asset"
        img = save(blocks(20, 20, 2, 5), "asset/renders/front.png")
        code, r = run("verdict", "init", asset, img, "--kind", "critique", "--brief", "a red fox")
        self.assertEqual(r["items"][0]["file"], "renders/front.png")
        code, r = run("verdict", "validate", asset)
        self.assertTrue(r["valid"], r)
        vp = asset / "artwright" / "verdict.json"
        v = json.loads(vp.read_text(encoding="utf-8"))
        v["fit"] = [{"id": "A", "verdict": "DOES NOT FIT"}]
        v["fixes"] = [{"id": "A", "channel": "magic"}]
        vp.write_text(json.dumps(v), encoding="utf-8")
        code, r = run("verdict", "validate", asset)
        self.assertEqual(code, 1)
        self.assertEqual(len(r["problems"]), 2)


class StatsInfoMisc(unittest.TestCase):
    def test_stats_grey_has_no_colour(self):
        code, r = run("stats", save(gradient(64, 48), "g.png"), "--notan", TMP / "notan")
        self.assertEqual(code, 0)
        self.assertEqual(r["colourfulness"]["M"], 0.0)
        self.assertEqual(r["colourfulness"]["level"], "not colourful")
        self.assertGreater(r["mirror_symmetry"]["top_bottom"], 0.99)
        self.assertTrue(Path(r["notan"]["three_value"]).is_file())

    def test_stats_colourful(self):
        code, r = run("stats", save(noise(64, 64, [(255, 0, 0), (0, 0, 255), (0, 255, 0)]), "c.png"))
        self.assertGreater(r["colourfulness"]["M"], 82)

    def test_info(self):
        code, r = run("info", save(noise(30, 20, [(1, 1, 1, 255), (2, 2, 2, 0)]), "i.png"))
        it = r["items"][0]
        self.assertEqual((it["size"], it["alpha"], it["format"]), ([30, 20], "binary", "png"))

    def test_fit_and_crop(self):
        p = save(blocks(300, 200, 5, 1), "fit.png")
        code, r = run("fit", p, "-o", TMP / "fit_o.png", "--long", "150")
        self.assertEqual(r["size"], [150, 100])
        code, r = run("fit", p, "-o", TMP / "cell.png", "--cell", "2x3:4", "--long", "1000")
        self.assertEqual(r["size"], [100, 100])
        code, r = run("fit", save(noise(16, 16, PAL4), "px.png"), "-o", TMP / "pxo.png", "--pixel", "--long", "64")
        self.assertEqual(r["size"], [64, 64])

    def test_degrade_kinds_deterministic(self):
        p = save(blocks(48, 48, 4, 8), "deg.png")
        for k in aw.DEGRADE_KINDS:
            o1, o2 = TMP / ("deg_%s_1.png" % k), TMP / ("deg_%s_2.png" % k)
            run("degrade", p, "-o", o1, "--kind", k, "--seed", "3")
            run("degrade", p, "-o", o2, "--kind", k, "--seed", "3")
            self.assertEqual(o1.read_bytes(), o2.read_bytes(), k)
            self.assertNotEqual(bytes(aw.load(o1).d), bytes(aw.load(p).d), k)

    def test_fail_soft(self):
        code, r = run("info", TMP / "missing.png")
        self.assertEqual(code, 1)
        code, r = run("palette", TMP / "missing.png")
        self.assertFalse(r["ok"])

    def test_label_font_complete(self):
        for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
            self.assertEqual(len(aw.FONT[ch]), 14, ch)

    def test_stats_value_structure(self):
        code, two = run("stats", save(paint(64, 64, lambda x, y: (20, 20, 20) if x < 32 else (235, 235, 235)), "two.png"))
        code, ramp = run("stats", save(gradient(64, 64), "ramp.png"))
        self.assertGreater(two["value"]["bimodality"], 0.9)
        self.assertLess(ramp["value"]["bimodality"], 0.5)
        self.assertGreater(ramp["value"]["middle_share"], 0.25)
        code, r = run("stats", save(paint(64, 64, lambda x, y: (0, 0, 0) if x < 16 else (255, 255, 255)), "clip.png"))
        self.assertAlmostEqual(r["value"]["clip_black"], 0.25, 2)
        self.assertGreater(r["value"]["clip_white"], 0.7)


def paint(w, h, fn):
    img = aw.Img(w, h)
    for y in range(h):
        for x in range(w):
            img.put(x, y, fn(x, y))
    return img


def lit_scene(x, y):
    """Warm sunlit left half, cool shadow right half, with a little texture so the families have spread."""
    t = ((x * 7 + y * 13) % 11) - 5
    return aw.lab_rgb(75 + t, 8, 30) if x < 48 else aw.lab_rgb(32 + t, -2, -14)


def landscape(x, y, h=96):
    """Far third pale and soft, near third dark and contrasty: atmospheric perspective."""
    t = ((x * 5 + y * 3) % 9) - 4
    if y < h // 3:
        return aw.lab_rgb(70 + t * 0.6, -2, -6)
    if y < 2 * h // 3:
        return aw.lab_rgb(55 + t * 2, -10, 12)
    return aw.lab_rgb(40 + t * 4, -22, 26)


def degrade(img, name, kind, seed=1):
    src, dst = save(img, name + ".png"), TMP / ("%s_%s.png" % (name, kind))
    run("degrade", src, "-o", dst, "--kind", kind, "--seed", str(seed))
    return src, dst


class Measures(unittest.TestCase):
    def test_lab_roundtrip(self):
        for c in ((255, 0, 0), (12, 200, 90), (128, 128, 128), (250, 240, 10)):
            self.assertEqual(aw.lab_rgb(*aw.lab(c)), c)

    def test_light_warm_light_cool_shadow(self):
        src, warm = degrade(paint(96, 64, lit_scene), "lit", "warm-shadows")
        code, r = run("light", src)
        self.assertEqual(code, 0)
        self.assertGreater(r["temp_shift_b"], 30)
        self.assertGreater(r["value_gap_steps"], 3)
        self.assertEqual(r["flags"], [])
        code, r = run("light", warm)
        self.assertLess(abs(r["temp_shift_b"]), 2)
        self.assertIn("warm_shadows", r["flags"])
        code, r = run("light", degrade(paint(96, 64, lit_scene), "lit2", "glow-shadows")[1])
        self.assertGreater(r["chroma_ratio"], 1.15)
        self.assertIn("glowing_shadows", r["flags"])
        code, r = run("light", src, "--box", "0.3,0,0.4,1")
        self.assertEqual(r["proxy"], "box")
        self.assertGreater(r["temp_shift_b"], 30)
        self.assertFalse(run("light", src, "--box", "1,2,3")[1]["ok"])

    def test_light_report_chalky_and_ratio(self):
        def ball(chalky):
            def fn(x, y):
                if x < 32:
                    return aw.lab_rgb(30, 12, 18)  # shadow side
                f = (x - 32) / 63  # lit side, darker to brighter
                c = 30 * (1 - f) + 2 * f if chalky else 24 + 8 * f
                return aw.lab_rgb(60 + 28 * f, c * 0.55, c * 0.83)
            return fn
        good = run("light", save(paint(96, 64, ball(False)), "ball_good.png"))[1]["report_only"]
        bad = run("light", save(paint(96, 64, ball(True)), "ball_chalky.png"))[1]["report_only"]
        self.assertFalse(good["chalky_lights"], good)
        self.assertTrue(bad["chalky_lights"], bad)
        self.assertGreater(good["shadow_ratio"], 0.4)
        self.assertLess(good["shadow_ratio"], 0.7)
        r = run("light", save(paint(96, 64, ball(False)), "ball_good.png"))[1]
        self.assertEqual(r["flags"], [])  # report only: never a flag

    def test_gamut_edges(self):
        vib = paint(48, 48, lambda x, y: aw.lab_rgb(55, 60, 40) if (x // 8 + y // 8) % 2 else aw.lab_rgb(55, -55, 40))
        code, r = run("gamut", save(vib, "vib.png"))
        self.assertIn("vibrating_edge", r["flags"])
        ok = paint(48, 48, lambda x, y: aw.lab_rgb(30, 60, 40) if (x // 8 + y // 8) % 2 else aw.lab_rgb(80, -55, 40))
        code, r = run("gamut", save(ok, "novib.png"))
        self.assertNotIn("vibrating_edge", r["flags"])
        self.assertEqual(r["edges"]["vanishing"], 0)
        van = paint(48, 48, lambda x, y: aw.lab_rgb(60, 50, 30) if (x // 8 + y // 8) % 2 else aw.lab_rgb(60, 35, 50))
        code, r = run("gamut", save(van, "van.png"))
        self.assertTrue(any("dissolve" in t for t in r["readings"]))

    def test_gamut_shapes(self):
        code, r = run("gamut", save(paint(48, 48, lambda x, y: aw.lab_rgb(30 + x, 20, 40)), "mono.png"),
                      "--overlay", TMP / "hull.png")
        self.assertEqual(r["shape"], "mono")
        self.assertTrue(Path(r["overlay"]).is_file())
        code, r = run("gamut", save(paint(48, 48, lambda x, y: aw.lab_rgb(60, 30, 60) if x < 24
                                         else aw.lab_rgb(45, 10, -50)), "comp.png"))
        self.assertEqual(r["shape"], "complementary")
        code, r = run("gamut", save(noise(48, 48, [(255, 0, 0), (0, 200, 0), (0, 0, 255), (255, 220, 0), (255, 0, 255),
                                                   (0, 220, 220), (255, 128, 0), (128, 0, 255), (0, 128, 255),
                                                   (255, 100, 150)]), "salad.png"))
        self.assertEqual(r["shape"], "full")
        self.assertIn("fruit_salad", r["flags"])
        code, r = run("gamut", save(gradient(32, 32), "grey.png"))
        self.assertEqual(r["shape"], "neutral")

    def test_uniform_sat_flattens_chroma(self):
        src, flat = degrade(paint(64, 64, lambda x, y: aw.lab_rgb(55, x - 10, 20 + y // 2)), "sat", "uniform-sat")
        self.assertLess(run("stats", flat)[1]["chroma_cells"]["spread"],
                        run("stats", src)[1]["chroma_cells"]["spread"] / 3)

    def test_accents(self):
        def scene(ax, ay):
            def f(x, y):
                if abs(x - ax) < 3 and abs(y - ay) < 3:
                    return aw.lab_rgb(50, 70, 50)
                return aw.lab_rgb(50 + ((x // 8 + y // 8) % 2) * 30 * (abs(x - 20) < 9 and abs(y - 20) < 9), -30, 25)
            return f
        code, near = run("accents", save(paint(64, 64, scene(22, 22)), "acc_near.png"))
        code, far = run("accents", save(paint(64, 64, scene(58, 58)), "acc_far.png"))
        self.assertEqual(near["dominant_hue"], "green")
        self.assertEqual(near["accents"][0]["hue"], "red")
        self.assertNotIn("competing_accent", near["flags"])
        self.assertIn("competing_accent", far["flags"])
        code, r = run("accents", save(paint(32, 32, lambda x, y: aw.lab_rgb(40 + x, -30, 25)), "acc_none.png"))
        self.assertEqual(r["accents"], [])

    # harvestwright: kevintngo-procedural-rpg https://github.com/kevintngo/procedural-rpg tier - 2026-11-28
    def test_hatch_angles(self):
        def lines(angles, gap=6):
            def f(x, y):
                for t in angles:  # y up: a stroke at t degrees rises to the right
                    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
                    if (-x * s - y * c) % gap < 2:
                        return (60, 60, 60)
                return (235, 235, 235)
            return f
        for t in (10, 30, 45, 62, 75, 120, 152):
            code, r = run("hatch", save(paint(160, 160, lines([t])), "hatch_%d.png" % t))
            self.assertLess(abs((r["dominant_angle"] - t + 90) % 180 - 90), 4, (t, r["dominant_angle"]))
            self.assertGreater(r["share_pm10"], 0.9)
            self.assertEqual(r["flags"], [])
        code, r = run("hatch", save(paint(160, 160, lines([60])), "hatch_60.png"))
        self.assertEqual(r["peak_bin"], 60)
        left, right = lines([30]), lines([120])
        code, r = run("hatch", save(paint(160, 160, lambda x, y: left(x, y) if x < 80 else right(x, y)), "hatch_lr.png"))
        got = sorted([r["dominant_angle"], r["second"]["angle"]])
        self.assertLess(abs(got[0] - 30), 6)
        self.assertLess(abs(got[1] - 120), 6)
        code, r = run("hatch", save(paint(160, 160, lines([30, 120], gap=9)), "hatch_x.png"))
        self.assertLess(r["coherent_share"], 0.2)  # strokes crossing inside a block cancel: no direction
        code, r = run("hatch", save(noise(160, 160, [(0, 0, 0), (255, 255, 255)], seed=4), "hatch_noise.png"))
        self.assertLess(r["share_pm10"], 0.25)

    def test_depth_recession(self):
        src, flat = degrade(paint(96, 96, landscape), "land", "haze-off")
        code, r = run("depth", src)
        self.assertEqual(r["flags"], [])
        self.assertLess(r["far"]["contrast"], r["near"]["contrast"])
        code, r = run("depth", flat)
        self.assertIn("no_recession", r["flags"])
        dm = save(paint(96, 96, lambda x, y: (y * 2, y * 2, y * 2)), "depthmap.png")
        code, r = run("depth", src, "--depth", dm)
        self.assertEqual((r["proxy"].startswith("depth map"), r["flags"]), (True, []))
        code, r = run("depth", src, "--depth", dm, "--far-bright")
        self.assertIn("no_recession", r["flags"])

    def test_comp_masses(self):
        bands = paint(96, 96, lambda x, y: (30, 30, 30) if y < 32 else ((130, 130, 130) if y < 64 else (230, 230, 230)))
        src, grey = degrade(bands, "bands", "midgrey")
        code, r = run("comp", src, "--out", TMP / "masses")
        self.assertEqual(code, 0)
        self.assertEqual((r["masses"]["3"]["masses_over_1pct"], r["flags"].count("fragmented")), (3, 0))
        self.assertTrue(Path(r["masses"]["4"]["map"]).is_file())
        self.assertIn("horizon", r)
        code, r = run("comp", save(blocks(96, 96, 12, 4), "busy.png"))
        self.assertIn("fragmented", r["flags"])
        code, r = run("comp", grey)
        self.assertNotIn("mid_dominant", run("comp", src)[1]["flags"])
        flat = paint(96, 96, lambda x, y: (120 + (x + y) % 3, 120, 120) if 14 < y < 82 else ((40, 40, 40) if y < 50 else (220, 220, 220)))
        self.assertIn("mid_dominant", run("comp", save(flat, "mid.png"))[1]["flags"])

    def test_comp_focal(self):
        def discs(*cs):
            return lambda x, y: (240, 230, 200) if any((x - cx) ** 2 + (y - cy) ** 2 < 36 for cx, cy in cs) else (40, 50, 60)
        code, one = run("comp", save(paint(128, 96, discs((40, 40))), "disc1.png"))
        code, two = run("comp", save(paint(128, 96, discs((32, 24), (96, 72))), "disc2.png"))
        self.assertNotIn("competing_focal", one["flags"])
        self.assertIn("competing_focal", two["flags"])
        code, r = run("comp", save(paint(128, 96, discs((40, 40))), "disc1.png"), "--subject", "0.6,0.5,0.3,0.4")
        self.assertIn("focal_off_subject", r["flags"])
        self.assertIn("weak_figure_ground", r["flags"])
        code, r = run("comp", TMP / "disc1.png", "--subject", "0.2,0.3,0.2,0.3")
        self.assertNotIn("focal_off_subject", r["flags"])

    def test_comp_border(self):
        def calm(x, y):
            return (90 + y // 2, 100 + y // 3, 120) if (x - 64) ** 2 + (y - 48) ** 2 > 200 else (230, 200, 150)
        src, tan = degrade(paint(128, 96, calm), "calm", "tangent", 2)
        _, hot = degrade(paint(128, 96, calm), "calm2", "hotspot", 3)
        code, r = run("comp", src)
        for f in ("frame_tangent", "hot_spot_near_border", "edge_pull", "blocked_entrance"):
            self.assertNotIn(f, r["flags"])
        self.assertIn("frame_tangent", run("comp", tan)[1]["flags"])
        self.assertIn("hot_spot_near_border", run("comp", hot)[1]["flags"])
        striped = paint(128, 96, lambda x, y: ((255, 255, 255) if (y // 2) % 2 else (0, 0, 0)) if x < 8 else calm(x, y))
        self.assertIn("edge_pull", run("comp", save(striped, "pull.png"))[1]["flags"])
        barred = paint(128, 96, lambda x, y: (10, 10, 10) if y > 86 else calm(x, y))
        self.assertIn("blocked_entrance", run("comp", save(barred, "bar.png"))[1]["flags"])

    def test_comp_horizon_and_sharpness(self):
        def sea(at):
            return lambda x, y: (150, 180, 220) if y < at else (30 + (x * 7 + y * 3) % 40, 60, 90)
        code, r = run("comp", save(paint(128, 96, sea(48)), "sea_mid.png"))
        self.assertEqual(r["horizon"]["band"], "middle")
        self.assertIn("horizon_split", r["flags"])
        code, r = run("comp", save(paint(128, 96, sea(68)), "sea_low.png"))
        self.assertEqual((r["horizon"]["band"], "horizon_split" in r["flags"]), ("lower third", False))
        self.assertIn("uniform_sharpness", run("comp", save(noise(96, 96, PAL4), "sharp.png"))[1]["flags"])
        self.assertNotIn("uniform_sharpness", run("comp", TMP / "disc1.png")[1]["flags"])

    def test_comp_trims_a_mat(self):
        def matted(x, y):
            return (235, 232, 225) if min(x, y, 127 - x, 95 - y) < 8 else (x * 2, y * 2, 90)
        code, r = run("comp", save(paint(128, 96, matted), "mat.png"))
        self.assertIsNotNone(r["margin_trimmed"])
        self.assertNotIn("frame_tangent", r["flags"])
        code, r = run("comp", save(paint(128, 96, lambda x, y: (5, 5, 5) if min(x, y, 127 - x, 95 - y) < 8
                                         else (x * 2, y * 2, 90)), "black_mat.png"))
        self.assertIsNone(r["margin_trimmed"])


# Museum fixtures (ruling R5): fetched by accession number, checked against a pinned hash, cached git-ignored.
FIXTURES = {
    "2026.37": "6068ee295ad619357929200f1a586a45089d1f3c2097d190d09222fb08ebaa01",
    "2006.139": "54b03bc03c745fcc3edd523b315dd9fda942c30c633988170c1cbeb24b780c5c",
    "1958.21": "b8508d3dafd5c7e5abbf7acd8223654326918d5b6941f560d575d9c762d0fda0",
    "1967.215": "79f82c7e28afc064bd19199dd6883d90d3bb42af26cd61517b6cd28e27dbe58e",
    "1971.38": "af8d1984c6c5526f12d055f58abb3754b6a445886d47e2e6da45008a5122270b",
    "1930.189": "b0f546cc1972fb8e7ef84d21eb7d30805de189297a22a248b1ecaf11c5b5468d",
    "1940.1002": "cf8c01bdc069c8d8dd79028fc55e74c58032eb09e7982fd95d38b7d3fd8ddbe9",
}


def museum_fixture(acc):
    cache = ROOT / "tests" / ".fixtures-cache" / ("cma-%s.jpg" % acc)
    if not cache.is_file():
        url = "https://openaccess-cdn.clevelandart.org/%s/%s_web.jpg" % (acc, acc)
        req = urllib.request.Request(url, headers={"User-Agent": aw.UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
        cache.parent.mkdir(exist_ok=True)
        cache.write_bytes(data)
    if aw.sha256(cache) != FIXTURES[acc]:
        raise AssertionError("fixture %s changed upstream (sha256 differs); re-pin after checking it" % acc)
    return cache


# ---------------------------------------------------------------- render-then-paint and painted sprites

ID_COLOURS = {"wheel": [1, 0, 0], "roof": [0, 0, 1], "building": [0.5, 0.5, 0.5], "water": [1, 0, 1]}
WHEEL = (60.0, 108.0, 42.0, 38.0)  # centre x, y, semi-axes x, y of the outer rim (render px)


def srgb8(v):
    return round((v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) * 255)


def mill_scene(squash=1.0, blob=False, noise=0, seed=1, rim=0.94):
    """A 192 px render: a building with a roof, water, and an eight-armed wheel; returns beauty and ID images.
    squash shrinks the wheel's vertical axis (a painting that lost the shape); blob paints a disc on the roof."""
    import math
    rnd = random.Random(seed)
    cx, cy, ax, ay = WHEEL
    ay *= squash
    beauty, ids = aw.Img(192, 192), aw.Img(192, 192)
    idc = {k: tuple(srgb8(v) for v in c) for k, c in ID_COLOURS.items()}
    for y in range(192):
        for x in range(192):
            col, reg = None, None
            if 85 <= x < 186 and 20 <= y < 50:
                col, reg = (170 - (y - 20) * 2, 70, 50), "roof"
            elif 90 <= x < 180 and 50 <= y < 170:
                col, reg = (150 + (x - 90) // 3, 140 + (x - 90) // 4, 120), "building"
            elif x < 130 and y >= 148:
                col, reg = (60, 90 + (y - 148), 150), "water"
            u, v = (x - cx) / ax, (y - cy) / ay
            r = math.hypot(u, v)
            if r <= 1.0:
                th = math.degrees(math.atan2(v, u)) % 45
                if r >= rim or r < 0.15 or min(th, 45 - th) < 4.5:
                    col, reg = (90, 60, 40) if r >= rim else (115, 80, 55), "wheel"
            if blob and (x - 135) ** 2 + (y - 35) ** 2 <= 49:
                col = (25, 25, 30)
            if col:
                if noise:
                    col = tuple(max(0, min(255, c + rnd.randint(-noise, noise))) for c in col)
                beauty.put(x, y, col + (255,))
            if reg:
                ids.put(x, y, idc[reg] + (255,))
    return beauty, ids


def mill_render(name="mill"):
    import math
    d = TMP / name
    d.mkdir(exist_ok=True)
    beauty, ids = mill_scene()
    aw.save_png(beauty, d / "beauty.png")
    aw.save_png(ids, d / "id.png")
    cx, cy, ax, ay = WHEEL
    rim = [[round(cx + ax * math.cos(2 * math.pi * k / 72), 2), round(cy + ay * math.sin(2 * math.pi * k / 72), 2)]
           for k in range(72)]
    (d / "sprite.json").write_text(json.dumps({"id_colours": ID_COLOURS, "render_px": [192, 192],
                                               "rings": {"wheel": {"rim_px": rim, "centre_px": [cx, cy], "arms": 8}},
                                               "contacts": [["wheel", "water"]]}))
    return d


class GeomGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.render = mill_render()

    def gate(self, img, name, *extra):
        code, r = run("geomgate", self.render, save(img, name), "--no-edges", *extra)
        self.assertEqual(code, 0, r)
        return r

    def test_render_passes_itself(self):
        r = self.gate(aw.load(self.render / "beauty.png"), "self.png")
        self.assertTrue(r["pass"], r["failing_gates"])
        self.assertLess(r["gates"]["ellipse"]["rim_rms"], 0.005)
        self.assertEqual(r["part"], "wheel")
        self.assertEqual(r["gates"]["contact"]["pairs"], {"wheel:water": True})

    def test_textured_paint_passes(self):
        r = self.gate(mill_scene(noise=12, seed=3)[0], "brushy.png")
        self.assertTrue(r["pass"], r)

    def test_squashed_wheel_fails(self):
        r = self.gate(mill_scene(squash=0.8, noise=6)[0], "squashed.png")
        self.assertFalse(r["gates"]["ellipse"]["pass"], r["gates"]["ellipse"])
        self.assertFalse(r["gates"]["spokes"]["pass"], r["gates"]["spokes"])

    def test_new_object_fails_its_region(self):
        r = self.gate(mill_scene(blob=True, noise=6)[0], "blob.png")
        self.assertFalse(r["pass"])
        self.assertEqual(r["gates"]["regions"]["failing"], ["roof"])
        self.assertTrue(r["gates"]["ellipse"]["pass"])

    def test_contact_option_and_errors(self):
        r = self.gate(aw.load(self.render / "beauty.png"), "self2.png", "--contact", "roof:water")
        self.assertEqual(r["gates"]["contact"]["pairs"], {"roof:water": False})
        self.assertFalse(r["pass"])
        code, r = run("geomgate", self.render, self.render / "beauty.png", "--part", "gear")
        self.assertEqual(code, 1)
        self.assertIn("no ring", r["error"])
        code, r = run("geomgate", TMP, self.render / "beauty.png")
        self.assertEqual(code, 1)

    def test_edges_are_information(self):
        code, r = run("geomgate", self.render, save(mill_scene(noise=12, seed=4)[0], "edges.png"))
        self.assertIn("scores", r["edges_info"])
        self.assertNotIn("edges", r["gates"])

    def test_ellipse_fit(self):
        import math
        import aw_geom
        xs = [50 + 30 * math.cos(t / 10) * math.cos(0.3) - 12 * math.sin(t / 10) * math.sin(0.3) for t in range(63)]
        ys = [40 + 30 * math.cos(t / 10) * math.sin(0.3) + 12 * math.sin(t / 10) * math.cos(0.3) for t in range(63)]
        c, axes, tilt = aw_geom.fit_ellipse(xs, ys)
        self.assertAlmostEqual(c[0], 50, 4)
        self.assertAlmostEqual(c[1], 40, 4)
        self.assertAlmostEqual(axes[0], 30, 4)
        self.assertAlmostEqual(axes[1], 12, 4)
        self.assertAlmostEqual(tilt, math.degrees(0.3), 3)


def house_sprite(seed, flat=False, size=48):
    """A painted-looking building on a transparent canvas: value ramp, brush noise, a darker rim, soft edge pixels."""
    rnd = random.Random(seed)
    img = aw.Img(size, size)
    base = 120 + seed * 4
    for y in range(size):
        for x in range(size):
            wall = 8 <= x < 40 and 20 <= y < 44
            roof = 4 <= x < 44 and 8 <= y < 20 and abs(x - 24) <= (y - 4) * 1.4
            if not (wall or roof):
                continue
            edge = (x in (8, 39) and wall) or y == 43
            t = 0 if flat else rnd.randint(-14, 14)
            v = (base - (y - 8) * 2 + t) if wall else (150 + t)
            c = (v, int(v * 0.8), int(v * 0.6)) if wall else (v, 60 + t // 2, 45)
            if edge:
                c = tuple(int(k * 0.45) for k in c)
            c = tuple(max(0, min(255, k)) for k in c)
            img.put(x, y, c + (140 if edge and not flat and rnd.random() < 0.3 else 255,))
    return img


class Sprite(unittest.TestCase):
    def test_style_fit(self):
        refs = TMP / "sprite_refs"
        refs.mkdir(exist_ok=True)
        for s in range(1, 6):
            aw.save_png(house_sprite(s), refs / ("ref%d.png" % s))
        good = save(house_sprite(3), "cand_good.png")
        flat = save(house_sprite(3, flat=True), "cand_flat.png")
        code, r = run("sprite", good, flat, "--refs", refs)
        self.assertEqual(code, 0, r)
        self.assertEqual(r["references"], 5)
        g, f = r["candidates"]
        self.assertTrue(g["pass"], g)
        self.assertFalse(f["pass"])
        self.assertIn("texture", f["outside"])
        self.assertIn("colours", f["outside"])
        self.assertEqual(g["size"], [48, 48])
        self.assertLess(g["measures"]["coverage"], 0.8)

    def test_too_small_sprite_fails_coverage(self):
        refs = TMP / "sprite_refs_cov"
        refs.mkdir(exist_ok=True)
        for s in range(1, 6):
            aw.save_png(house_sprite(s), refs / ("ref%d.png" % s))
        big = house_sprite(3)
        small = aw.Img(48, 48)  # the same house at half size: style unchanged, a quarter of the area
        for y in range(0, 48, 2):
            for x in range(0, 48, 2):
                c = big.px(x, y)
                if c[3]:
                    small.put(12 + x // 2, 12 + y // 2, c)
        cand = save(small, "cand_small.png")
        code, r = run("sprite", cand, "--refs", refs)
        self.assertEqual(code, 0, r)
        self.assertIn("coverage", r["candidates"][0]["outside"])
        code, r = run("sprite", cand, "--refs", refs, "--min-coverage", "0")
        self.assertNotIn("coverage", r["candidates"][0]["outside"])

    def test_candidate_is_never_its_own_reference(self):
        d = TMP / "sprite_two"
        d.mkdir(exist_ok=True)
        a = aw.save_png(house_sprite(1), d / "a.png")
        aw.save_png(house_sprite(2), d / "b.png")
        code, r = run("sprite", a, "--refs", d)
        self.assertEqual(code, 1)
        self.assertIn("two reference", r["error"])


def series_scene(seed, smooth=False, shift=0, w=160, h=90):
    """A painted landscape of a series: sky, hills, ground, with brush texture in 4 px dabs and per-pixel grain.
    Members differ a little in value and texture; smooth drops the texture (img2img over a flat render), shift
    moves every L* (a darker painting with the same brushwork)."""
    rnd = random.Random(seed)
    off, amp = (seed - 3) * 2 + shift, 13 + (seed - 3)
    dab = {(x, y): rnd.uniform(-amp, amp) for x in range(w // 4 + 1) for y in range(h // 4 + 1)}

    def px(x, y):
        t = 0.0 if smooth else dab[(x // 4, y // 4)] + rnd.uniform(-amp / 2, amp / 2)
        if y < h // 3:
            L, A, B = 78, -4, -18
        elif y < 2 * h // 3:
            L, A, B = 58, -18, 20
        else:
            L, A, B = 45, 6, 28
        return aw.lab_rgb(max(2, min(98, L + off + t)), A, B)
    return paint(w, h, px)


class SetFit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs = [save(series_scene(s), "series%d.png" % s) for s in (1, 2, 4, 5)]
        cls.refarg = ",".join(str(r) for r in cls.refs)

    def fit(self, cand, *extra):
        code, r = run("setfit", cand, "--refs", self.refarg, "--width", "160", *extra)
        self.assertEqual(code, 0, r)
        return r["candidates"][0]

    def test_member_passes(self):
        c = self.fit(save(series_scene(3), "series3.png"))
        self.assertTrue(c["pass"], c)
        self.assertEqual(set(c["measures"]), set(aw.sys.modules["aw_geom"].SETFIT_KEYS))

    def test_smooth_candidate_fails_texture(self):
        c = self.fit(save(series_scene(3, smooth=True), "series3_smooth.png"))
        self.assertFalse(c["pass"])
        self.assertIn("edge_density", c["failing"])
        self.assertIn("fine_grain", c["failing"])
        self.assertLess(c["measures"]["edge_density"]["value"], c["measures"]["edge_density"]["set_min"])
        self.assertTrue(c["measures"]["value_mean"]["pass"])

    def test_dark_candidate_fails_value(self):
        c = self.fit(save(series_scene(3, shift=-18), "series3_dark.png"))
        self.assertIn("value_mean", c["failing"])
        self.assertLess(c["measures"]["value_mean"]["position"], 0)
        self.assertNotIn("edge_density", c["failing"])

    def test_treat_command_runs(self):
        script = TMP / "treat_darken.py"
        script.write_text(
            "import sys\nsys.path.insert(0, %r)\nimport aw\n"
            "img = aw.load(sys.argv[1])\n"
            "img.d[0::4] = bytes(v // 2 for v in img.d[0::4])\n"
            "img.d[1::4] = bytes(v // 2 for v in img.d[1::4])\n"
            "img.d[2::4] = bytes(v // 2 for v in img.d[2::4])\n"
            "aw.save_png(img, sys.argv[2])\n" % str(ROOT / "skills" / "artwright" / "scripts"), encoding="utf-8")
        cmd = '"%s" "%s" {in} {out}' % (sys.executable, script)
        kept = TMP / "treated"
        c = self.fit(save(series_scene(3), "series3t.png"), "--treat", cmd, "--treated-out", kept)
        self.assertIn("treated_mean", c["measures"])
        self.assertTrue(c["measures"]["treated_mean"]["pass"], c)
        self.assertLess(c["measures"]["treated_mean"]["value"], c["measures"]["value_mean"]["value"])
        self.assertTrue(Path(c["treated"]).is_file())
        code, r = run("setfit", self.refs[0], "--refs", self.refarg, "--treat", "python x.py {in}")
        self.assertEqual(code, 1)
        self.assertIn("{out}", r["error"])

    def test_needs_two_references(self):
        code, r = run("setfit", self.refs[0], "--refs", "%s,%s" % (self.refs[0], self.refs[1]))
        self.assertEqual(code, 1)
        self.assertIn("two reference", r["error"])


class TextBand(unittest.TestCase):
    def test_busy_band_flags_calm_band_does_not(self):
        rnd = random.Random(4)

        def px(x, y):
            if y < 14:
                return (150, 180, 220)  # a flat sky where the title sits
            if y >= 82:
                v = rnd.choice((20, 235))  # dense high-contrast detail where the tip sits
                return (v, v, v)
            return aw.lab_rgb(50 + 10 * ((x // 8 + y // 8) % 2), 0, 10)
        path = save(paint(160, 96, px), "textband.png")
        code, r = run("comp", path, "--text-band", "0,0,1,0.14", "--text-band", "0,0.86,1,0.14")
        self.assertEqual(code, 0, r)
        top, bottom = r["text_bands"]
        self.assertFalse(top["busy"], top)
        self.assertTrue(bottom["busy"], bottom)
        self.assertLess(top["edge_pull"], 0.5)
        self.assertGreater(bottom["contrast_pull"], 1.0)
        self.assertIn("busy_text_band", r["flags"])
        code, r = run("comp", path, "--text-band", "0,0,1,0.14")
        self.assertNotIn("busy_text_band", r["flags"])
        code, r = run("comp", path)
        self.assertNotIn("text_bands", r)


class Alpha(unittest.TestCase):
    def test_stats_skips_transparent_pixels(self):
        img = paint(64, 64, lambda x, y: (128, 128, 128, 255) if 16 <= x < 48 and 16 <= y < 48 else (0, 0, 0, 0))
        code, r = run("stats", save(img, "grey_sprite.png"))
        self.assertEqual(code, 0, r)
        self.assertEqual(r["value"]["clip_white"], 0)
        self.assertAlmostEqual(r["alpha"]["transparent_share"], 0.75, 3)
        self.assertTrue(r["alpha"]["excluded"])
        self.assertAlmostEqual(r["value"]["mean"], 0.536, 2)  # L* of grey 128
        self.assertEqual(r["rms_contrast"], 0)
        code, o = run("stats", save(gradient(32, 32), "opaque.png"))
        self.assertEqual(o["alpha"], {"transparent_share": 0.0, "excluded": False})

    def test_measures_skip_transparent_pixels(self):
        img = paint(64, 64, lambda x, y: (200, 40, 40, 255) if x < 32 else (0, 0, 0, 0))
        code, g = run("gamut", save(img, "red_half.png"))
        self.assertEqual(code, 0, g)
        self.assertEqual(g["chromatic_share"], 1.0)
        self.assertTrue(g["alpha"]["excluded"])


def stripes(w, period=3):
    """Fine diagonal stripes: the case a nearest-sampled reduction turns into false texture."""
    import math
    img = aw.Img(w, w)
    for y in range(w):
        row = bytearray()
        for x in range(w):
            v = 180 if math.sin(2 * math.pi * (x + 0.6 * y) / period) > 0 else 100
            row += bytes((v, v, v, 255))
        img.d[y * w * 4:(y + 1) * w * 4] = row
    return img


def flat_shapes(w=256):
    """Hard-edged flat shapes on a flat ground: one sharp place, no texture."""
    return paint(w, w, lambda x, y: (40, 40, 40) if 30 <= y < 80 and 40 <= x < 90 or 170 <= y < 230 and 160 <= x < 220
                 else ((120, 120, 120) if 100 <= y < 150 else (200, 200, 200)))


class Books12(unittest.TestCase):
    """Round 2 track 12: anti-aliased measuring copy, lightness value, notan cuts, separation, grain, JPEG lattice."""

    def test_small_does_not_alias_fine_stripes(self):
        img = stripes(1200)
        for stdlib in (False, True):
            keep = aw._pillow
            if stdlib:
                aw._pillow = lambda: (None, None)
            try:
                s = aw.small(img)
            finally:
                aw._pillow = keep
            sd = aw.mean_sd(aw.luma_list(s))[1] * 255
            self.assertLess(sd, 5, "stdlib" if stdlib else "pillow")  # the nearest pre-step gave about 30

    def test_value_is_lightness_not_luma(self):
        code, r = run("stats", save(paint(32, 32, lambda x, y: (0, 0, 255)), "blue.png"))
        self.assertAlmostEqual(r["value"]["mean"], 0.323, 2)  # luma read 0.07
        self.assertAlmostEqual(r["value"]["luma_mean"], 0.072, 2)

    def test_notan_cuts_where_values_divide(self):
        img = paint(100, 100, lambda x, y: (40, 40, 40) if x < 20 else (220, 220, 220))
        code, r = run("stats", save(img, "highkey.png"), "--notan", TMP / "notan_hk")
        self.assertAlmostEqual(r["notan"]["light_share"], 0.8, 2)  # a median cut gives 0.5
        self.assertEqual(sum(r["notan"]["shares_three"]) > 0.99, True)

    def test_light_separation(self):
        two = save(paint(64, 64, lambda x, y: (230, 210, 180) if x < 32 else (40, 50, 80)), "two_family.png")
        code, r = run("light", two)
        self.assertGreater(r["separation"], 0.9)
        code, g = run("light", save(gradient(64, 64), "one_family.png"))
        self.assertLess(g["separation"], r["separation"])

    def test_grain_is_not_detail(self):
        p = save(flat_shapes(), "flat_shapes.png")
        noisy = TMP / "flat_noise.png"
        run("degrade", p, "-o", noisy, "--kind", "noise", "--amount", "16")
        code, r = run("comp", noisy)
        self.assertNotIn("uniform_sharpness", r["flags"], r["sharpness"])  # fired before the noise floor
        self.assertGreater(r["sharpness"]["noise_sigma"], 3)
        code, s = run("stats", noisy)
        self.assertNotEqual(s["noise"]["reading"], "clean")
        code, c = run("stats", p)
        self.assertEqual(c["noise"]["reading"], "clean")
        import math
        tex = paint(256, 256, lambda x, y: (188, 188, 188) if math.sin(x * 1.3) * math.sin(y * 1.1) > 0 else (68, 68, 68))
        code, t = run("comp", save(tex, "even_texture.png"))
        self.assertIn("uniform_sharpness", t["flags"])

    @unittest.skipUnless(aw._pillow()[0], "writing a JPEG needs Pillow")
    def test_jpeg_block_lattice_is_not_a_pixel_grid(self):
        Image = aw._pillow()[0]
        from PIL import ImageFilter
        rnd = random.Random(1)
        im = Image.new("RGB", (96, 96))
        im.putdata([tuple(rnd.randrange(256) for _ in range(3)) for _ in range(96 * 96)])
        im = im.resize((768, 768), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
        p = TMP / "smooth_q55.jpg"
        im.save(p, quality=55)
        args = aw.build().parse_args(["pixel", str(p)])
        self.assertEqual(aw.detect_grid(aw.load(p))["scale"], 2)
        g = aw.pixel_one(str(p), args)[0]["grid"]
        self.assertEqual(g["scale"], 1, g)
        self.assertIn("JPEG", g["note"])

    @unittest.skipUnless(aw._pillow()[0], "writing a JPEG needs Pillow")
    @unittest.skipUnless(aw.shutil.which("ffmpeg") and aw.shutil.which("ffprobe"), "JPEG fallback needs ffmpeg and ffprobe")
    def test_ffmpeg_jpeg_blocks_are_not_a_small_grid(self):
        Image = aw._pillow()[0]
        from PIL import ImageFilter
        rnd = random.Random(1)
        im = Image.new("RGB", (96, 96))
        im.putdata([tuple(rnd.randrange(256) for _ in range(3)) for _ in range(96 * 96)])
        p = TMP / "smooth_ffmpeg_q55.jpg"
        im.resize((768, 768), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)).save(p, quality=55)
        with patch.object(aw, "_pillow", return_value=(None, None)):
            img = aw.load(p)
            self.assertEqual(aw.detect_grid(img)["scale"], 2)
            lx, ly = aw._profiles(img, 24)
            self.assertLess(min(aw._align(lx, 8)[0], aw._align(ly, 8)[0]), 0.8)
            self.assertGreaterEqual(aw.jpeg_blocks(img, 24), 0.8)
            args = aw.build().parse_args(["pixel", str(p)])
            g = aw.pixel_one(str(p), args)[0]["grid"]
            self.assertEqual(g["scale"], 1, g)
            self.assertIn("JPEG", g["note"])
            args.scale = 2
            self.assertEqual(aw.pixel_one(str(p), args)[0]["grid"]["scale"], 2)

    @unittest.skipUnless(aw._pillow()[0], "writing a JPEG needs Pillow")
    def test_jpeg_ringing_does_not_hide_a_small_grid(self):
        Image = aw._pillow()[0]
        rnd = random.Random(0)
        pal = [(20, 20, 30), (200, 60, 50), (240, 200, 80), (60, 140, 70), (50, 90, 200), (230, 230, 230)]
        im = Image.new("RGB", (64, 64))
        im.putdata([pal[rnd.randrange(6)] if rnd.random() < 0.3 else pal[(x // 5 + y // 4) % 6]
                    for y in range(64) for x in range(64)])
        low = [(100, 100, 100), (112, 108, 104), (124, 118, 110), (90, 96, 104)]
        rnd = random.Random(5)
        lo = Image.new("RGB", (64, 64))
        lo.putdata([low[rnd.randrange(4)] if rnd.random() < 0.2 else low[(x // 4 + y // 3) % 4]
                    for y in range(64) for x in range(64)])
        for name, src, s, before in (("pal_s2", im, 2, 1), ("pal_s3", im, 3, 1), ("low_s2", lo, 2, 8)):
            p = TMP / ("%s_q90.jpg" % name)
            src.resize((64 * s, 64 * s), Image.NEAREST).save(p, quality=90)
            self.assertEqual(aw.detect_grid(aw.load(p))["scale"], before, name)  # ringing steps scatter off the lattice
            g = aw.pixel_one(str(p), aw.build().parse_args(["pixel", str(p)]))[0]
            self.assertEqual(g["grid"]["scale"], s, (name, g["grid"]))
            self.assertEqual(g["native_size"], [64, 64])
            if s == 2 and aw.shutil.which("ffmpeg") and aw.shutil.which("ffprobe"):
                with patch.object(aw, "_pillow", return_value=(None, None)):
                    g = aw.pixel_one(str(p), aw.build().parse_args(["pixel", str(p)]))[0]
                self.assertEqual(g["grid"]["scale"], s, (name, "ffmpeg", g["grid"]))
                self.assertEqual(g["native_size"], [64, 64])
        from PIL import ImageFilter
        rnd = random.Random(1)
        sm = Image.new("RGB", (96, 96))
        sm.putdata([tuple(rnd.randrange(256) for _ in range(3)) for _ in range(96 * 96)])
        p = TMP / "smooth_q90.jpg"
        sm.resize((480, 480), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)).save(p, quality=90)
        self.assertEqual(aw.detect_grid(aw.load(p), peaks=True)["scale"], 4)  # block edges, once the ringing is gone
        self.assertEqual(aw.pixel_one(str(p), aw.build().parse_args(["pixel", str(p)]))[0]["grid"]["scale"], 1)

    def test_sheet_background(self):
        a = save(gradient(40, 40), "sa.png")
        code, r = run("sheet", a, a, "-o", TMP / "grey_sheet.png", "--no-labels")
        self.assertEqual(aw.load(r["out"]).px(1, 1), (119, 119, 119, 255))
        code, r = run("sheet", a, a, "-o", TMP / "white_sheet.png", "--no-labels", "--bg", "255,255,255")
        self.assertEqual(aw.load(r["out"]).px(1, 1), (255, 255, 255, 255))

    def test_band_degrade_makes_false_contours(self):
        p = save(gradient(128, 32), "smooth_ramp.png")
        o = TMP / "banded.png"
        run("degrade", p, "-o", o, "--kind", "band")
        levels = {round(aw.lab(c)[0]) for c in aw.load(o).pixels()}
        self.assertLessEqual(len(levels), 17)
        self.assertGreater(len({round(aw.lab(c)[0]) for c in aw.load(p).pixels()}), 60)


RAMP5 = [(40, 30, 60), (90, 60, 90), (150, 100, 110), (210, 160, 140), (245, 225, 190)]


def shaded_disc(kind, n=32):
    """A 1 px outlined disc, shaded from the top left ("light") or by distance from the rim ("pillow")."""
    import math
    c, r = (n - 1) / 2, n / 2 - 1

    def px(x, y):
        d = math.hypot(x - c, y - c)
        if d > r:
            return (0, 0, 0, 0)
        if d > r - 1:
            return (20, 15, 30, 255)
        if kind == "pillow":
            k = int((r - d) / (r / 5))
        else:
            k = int((((x - c) * -0.7 + (y - c) * -0.7) / r + 1) / 2 * 5)
        return RAMP5[max(0, min(4, k))] + (255,)
    return paint(n, n, px)


def dots(n, pts, colour=(0, 0, 0)):
    s = set(pts)
    return paint(n, n, lambda x, y: colour + (255,) if (x, y) in s else (0, 0, 0, 0))


def split_square(steps):
    """A 26 px outlined square split into two colours along a staircase whose run lengths are `steps`."""
    edge, y = [], 1
    x = 4
    for k in steps:
        edge += [x] * k
        x += 1
    edge += [x] * (24 - len(edge))

    def px(xx, yy):
        if not (1 <= xx <= 24 and 1 <= yy <= 24):
            return (0, 0, 0, 0)
        if xx in (1, 24) or yy in (1, 24):
            return (20, 20, 20, 255)
        return (200, 90, 60, 255) if xx < edge[yy - 1] else (60, 120, 200, 255)
    return paint(26, 26, px)


class Books13(unittest.TestCase):
    """Round 2 track 13: pixel-art measures (banding, pillow, corner doubles, interior jaggies, backgrounds, tiles)."""

    def pix(self, img, name, *extra):
        code, r = run("pixel", save(img, name), "--scale", "1", *extra)
        return r["items"][0]

    def test_pillow_shading(self):
        self.assertFalse(self.pix(shaded_disc("light"), "disc_light.png")["pillow"]["pillow"])
        r = self.pix(shaded_disc("pillow"), "disc_pillow.png")["pillow"]
        self.assertTrue(r["pillow"], r)
        o = TMP / "disc_light_pillowed.png"
        run("degrade", TMP / "disc_light.png", "-o", o, "--kind", "pillow")
        code, d = run("pixel", o, "--scale", "1")
        self.assertTrue(d["items"][0]["pillow"]["pillow"])

    def test_banding_rises_with_a_hugging_ring(self):
        clean = self.pix(shaded_disc("light"), "disc_light.png")["banding"]["count"]
        o = TMP / "disc_banded.png"
        run("degrade", TMP / "disc_light.png", "-o", o, "--kind", "banding")
        code, d = run("pixel", o, "--scale", "1")
        self.assertGreater(d["items"][0]["banding"]["count"], clean + 8)

    def test_corner_doubles(self):
        two_one = [(i, i // 2) for i in range(14)]
        stairs = [p for i in range(7) for p in ((i, i), (i + 1, i))]
        square = [(x, y) for x in range(2, 12) for y in (2, 11)] + [(x, y) for x in (2, 11) for y in range(2, 12)]
        self.assertEqual(self.pix(dots(16, two_one), "line21.png")["corner_doubles"]["count"], 0)
        self.assertEqual(self.pix(dots(16, square), "square_line.png")["corner_doubles"]["count"], 0)
        self.assertGreater(self.pix(dots(16, stairs), "stairs.png")["corner_doubles"]["count"], 6)

    def test_interior_jaggies(self):
        clean = self.pix(split_square([3, 3, 3, 3, 3]), "split_clean.png")["jaggies_interior"]
        bad = self.pix(split_square([3, 3, 1, 3, 3]), "split_bad.png")["jaggies_interior"]
        self.assertGreater(bad, clean)

    def test_edge_lost_on_dark_background(self):
        r = self.pix(shaded_disc("light"), "disc_light.png", "--bg", "16,16,16", "--bg", "192,192,192")
        dark, light = r["edge_lost_on_bg"]
        self.assertTrue(dark["lost"], dark)
        self.assertFalse(light["lost"], light)

    def test_tile_repetition(self):
        ramp = paint(16, 16, lambda x, y: ((40, 60, 40), (70, 100, 60), (100, 140, 80), (140, 180, 110))[x // 4] + (255,))
        rnd = random.Random(4)
        speck = [[rnd.random() < 0.3 for _ in range(16)] for _ in range(16)]
        even = paint(16, 16, lambda x, y: (90, 140, 70, 255) if speck[y][x] else (70, 110, 60, 255))
        rock = paint(16, 16, lambda x, y: (120, 120, 120, 255) if 6 <= x < 10 and 6 <= y < 10 else (70, 110, 60, 255))
        t = {k: self.pix(v, "tile_%s.png" % k, "--tile")["tile"] for k, v in
             (("ramp", ramp), ("even", even), ("rock", rock))}
        self.assertTrue(t["ramp"]["repetition_suspected"], t["ramp"])
        self.assertTrue(t["rock"]["repetition_suspected"], t["rock"])
        self.assertFalse(t["even"]["repetition_suspected"], t["even"])
        self.assertGreater(abs(t["ramp"]["gradient_lr"]), 10)
        self.assertGreater(t["rock"]["detail_spread"], t["even"]["detail_spread"])


class Museum(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("AW_NET") == "1", "network fixtures: set AW_NET=1")
    def test_pinned_fixtures(self):
        for acc in FIXTURES:
            p = museum_fixture(acc)
            if aw._pillow()[0] or aw.shutil.which("ffmpeg"):
                img = aw.load(p)
                self.assertGreater(img.w, 500)


from test_help import HelpTest  # noqa: E402,F401  the checks run this file only


from test_child_stdin import ChildStdin  # noqa: E402,F401  the checks run this file only


if __name__ == "__main__":
    unittest.main(verbosity=1)
