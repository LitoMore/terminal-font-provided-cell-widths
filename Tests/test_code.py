"""The packaged font, demo and source Code character map must agree."""

import tempfile
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

from demo.osc66 import FONT, samples, sized, two_cells
from font.build_code import FAMILY, SOURCE, build


class TestCode(unittest.TestCase):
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
