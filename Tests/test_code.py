"""The packaged font, demo and source Code character map must agree."""

import json
import tempfile
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

from demo.osc66 import FONT, lookup, read_sifm, samples, sized, two_cells
from font.build_code import CATALOG, FAMILY, SOURCE, build, write_sifm


class TestCode(unittest.TestCase):
    def test_sifm(self):
        with TTFont(FONT) as font:
            record = json.loads(font["meta"].data["SIFM"])
            icons = record.pop("icons")
            self.assertEqual(icons, json.loads(CATALOG.read_text(encoding="utf-8")))
            self.assertEqual(
                record,
                {
                    "schemaVersion": 1,
                    "version": "16.41.0",
                    "variant": "code",
                    "iconCount": 3478,
                    "unicodeStart": "U+EA01",
                    "unicodeEnd": "U+F796",
                    "unitsPerEm": 1200,
                    "cellWidth": 600,
                    "maxCells": 7,
                },
            )
            points = font.getBestCmap()
            self.assertEqual(record["iconCount"], len(points))
            self.assertEqual(record["unicodeStart"], f"U+{min(points):04X}")
            self.assertEqual(record["unicodeEnd"], f"U+{max(points):04X}")
            self.assertEqual(len(icons), len(points))
            self.assertEqual(set(icons.values()), {f"U+{cp:04X}" for cp in points})

    def test_lookup_by_slug(self):
        with TTFont(FONT) as font:
            record = read_sifm(font)
            self.assertEqual(lookup(font, record, "github"), ("\uee68", 2))
            self.assertEqual(lookup(font, record, "atomgit"), ("\ueafa", 2))
            self.assertEqual(lookup(font, record, "gitcode"), ("\uee64", 2))
            cmap = font.getBestCmap()
            self.assertEqual(cmap[0xEAFA], cmap[0xEE64])
            for slug, code in record["icons"].items():
                char, width = lookup(font, record, slug)
                self.assertEqual(f"U+{ord(char):04X}", code)
                self.assertIn(width, range(1, 8))
            for invalid in (None, "U+0041", "U+EE68x", 61032):
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    lookup(font, {**record, "icons": {"github": invalid}}, "github")
            with self.assertRaises(ValueError):
                lookup(font, record, "missing-slug")

    def test_missing_or_duplicate_catalog_entry(self):
        with TTFont(FONT) as font:
            record = read_sifm(font)
            del record["icons"]["go"]
            with self.assertRaises(ValueError):
                write_sifm(font, record)
            record["icons"]["go"] = record["icons"]["github"]
            with self.assertRaises(ValueError):
                write_sifm(font, record)

    def test_custom_cell_and_legacy_grid(self):
        with tempfile.TemporaryDirectory() as directory, TTFont(FONT) as font:
            path = Path(directory) / FONT.name
            record = json.loads(font["meta"].data.pop("SIFM"))
            font["meta"].data["TEST"] = b"unrelated"
            legacy = read_sifm(font)
            self.assertEqual(legacy, {"cellWidth": 600, "maxCells": 7})
            self.assertEqual(lookup(font, legacy, "github"), ("\uee68", 2))
            with self.assertRaises(ValueError):
                lookup(font, legacy, "atomgit")
            write_sifm(font, {**record, "cellWidth": 500})
            self.assertEqual(font["meta"].data["TEST"], b"unrelated")
            for name, (advance, bearing) in font["hmtx"].metrics.items():
                font["hmtx"][name] = (advance // 600 * 500, bearing)
            font.save(path)
            self.assertEqual(list(samples(path)), list(samples()))
            del font["meta"]
            self.assertEqual(read_sifm(font), legacy)

    def test_invalid_sifm_never_falls_back(self):
        with TTFont(FONT) as font:
            record = json.loads(font["meta"].data["SIFM"])
            for changes in (
                {"cellWidth": 0},
                {"cellWidth": True},
                {"cellWidth": 1.5},
                {"schemaVersion": 2},
                {"unitsPerEm": 2048},
                {"maxCells": 8},
                {"variant": "fit"},
            ):
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    write_sifm(font, {**record, **changes})
                    read_sifm(font)
            font["meta"].data["SIFM"] = b"{"
            with self.assertRaises(ValueError):
                read_sifm(font)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / FONT.name
            build(output)
            self.assertEqual(output.read_bytes(), FONT.read_bytes())

    def test_menlo_metrics(self):
        with TTFont(FONT) as font:
            hhea, os2 = font["hhea"], font["OS/2"]
            self.assertEqual((hhea.ascent, hhea.descent, hhea.lineGap), (1114, -283, 0))
            self.assertEqual((os2.usWinAscent, os2.usWinDescent), (1114, 283))
            self.assertEqual(
                (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap),
                (912, -288, 240),
            )
            self.assertEqual((os2.sxHeight, os2.sCapHeight), (656, 875))
            self.assertFalse(os2.fsSelection & (1 << 7))

    def test_all_glyphs(self):
        with TTFont(SOURCE) as source, TTFont(FONT) as font:
            self.assertEqual(font.getBestCmap(), source.getBestCmap())
            self.assertEqual(font["name"].getDebugName(1), FAMILY)
            em = font["head"].unitsPerEm
            self.assertEqual(em, 1200)
            hhea = font["hhea"]
            for name in set(font.getBestCmap().values()):
                with self.subTest(name=name):
                    advance, bearing = font["hmtx"][name]
                    self.assertEqual(advance, min(4200, source["hmtx"][name][0]))
                    self.assertIn(advance, range(600, 4201, 600))
                    glyph = font["glyf"][name]
                    self.assertEqual(bearing, glyph.xMin)
                    self.assertTrue(0 <= glyph.xMin < glyph.xMax <= advance)
                    self.assertTrue(
                        hhea.descent <= glyph.yMin < glyph.yMax <= hhea.ascent
                    )
                    self.assertLessEqual(abs(glyph.xMin + glyph.xMax - advance), 1)
                    self.assertLessEqual(
                        abs(glyph.yMin + glyph.yMax - (hhea.ascent + hhea.descent)), 1
                    )
                    original = source["glyf"][name]
                    original.recalcBounds(source["glyf"])
                    scale = min(
                        1,
                        advance / (original.xMax - original.xMin),
                        em / (original.yMax - original.yMin),
                    )
                    for axis in ("x", "y"):
                        lo, hi = axis + "Min", axis + "Max"
                        self.assertAlmostEqual(
                            getattr(glyph, hi) - getattr(glyph, lo),
                            (getattr(original, hi) - getattr(original, lo)) * scale,
                            delta=1,
                        )

    def test_explicit_widths(self):
        icons = {name: (ch, width) for name, ch, width in samples()}
        self.assertEqual({width for _, width in icons.values()}, set(range(1, 8)))
        self.assertEqual(icons["Go"], ("\uee86", 5))
        self.assertEqual(icons["AMD"], ("\uea76", 7))
        self.assertEqual(icons["AMG"], ("\uea7a", 7))
        self.assertEqual(sized(*icons["Go"]), "\x1b]66;w=5;\uee86\x07")
        self.assertEqual(
            two_cells(*icons["Go"]), "\x1b]66;w=2:n=2:d=5:v=2:h=2;\uee86\x07"
        )
        self.assertEqual(two_cells(*icons["GitHub"]), sized(*icons["GitHub"]))
        for width in (0, 8):
            with self.assertRaises(ValueError):
                sized("A", width)
