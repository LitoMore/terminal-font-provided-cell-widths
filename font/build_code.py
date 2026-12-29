"""Build the seven-cell Simple Icons Code variant from the original Code face."""

import json
from pathlib import Path

from fontTools.misc.roundTools import otRound
from fontTools.ttLib import TTFont, newTable

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Resources/SimpleIcons-Code.ttf"
OUTPUT = ROOT / "font/SimpleIconsCode7-Regular.ttf"
FAMILY = "Simple Icons Code 7"
VERSION = "16.41.0"
CATALOG = ROOT / f"Resources/simple-icons-{VERSION}.json"
MAX_CELLS = 7


def write_sifm(font, record):
    """Describe the icons actually present, including after subsetting."""
    points = font.getBestCmap()
    codes = {f"U+{cp:04X}" for cp in points}
    icons = {slug: code for slug, code in record["icons"].items() if code in codes}
    if len(icons) != len(points) or set(icons.values()) != codes:
        raise ValueError("SIFM needs exactly one slug per mapped code point")
    record = {
        **record,
        "icons": icons,
        "iconCount": len(points),
        "unicodeStart": f"U+{min(points):04X}",
        "unicodeEnd": f"U+{max(points):04X}",
    }
    if "meta" not in font:
        font["meta"] = newTable("meta")
    font["meta"].data["SIFM"] = json.dumps(record, separators=(",", ":")).encode()


def apply_menlo_metrics(font):
    """Match Menlo Regular's vertical proportions without a system font dependency."""
    em = font["head"].unitsPerEm

    def units(value):
        return otRound(value * em / 2048)

    hhea = font["hhea"]
    hhea.ascent, hhea.descent, hhea.lineGap = units(1901), units(-483), 0
    os2 = font["OS/2"]
    os2.usWinAscent, os2.usWinDescent = hhea.ascent, -hhea.descent
    os2.sTypoAscender, os2.sTypoDescender = units(1556), units(-492)
    os2.sTypoLineGap = units(410)
    os2.sxHeight, os2.sCapHeight = units(1120), units(1493)
    os2.fsSelection &= ~(1 << 7)  # Menlo leaves USE_TYPO_METRICS unset.


def build(output=OUTPUT):
    font = TTFont(SOURCE, recalcTimestamp=False)
    apply_menlo_metrics(font)
    row_center = (font["hhea"].ascent + font["hhea"].descent) / 2
    em = font["head"].unitsPerEm
    step = em // 2
    metrics = font["hmtx"]
    for name in set(font.getBestCmap().values()):
        glyph = font["glyf"][name]
        # The source already encodes one recommended column per half em.
        columns, remainder = divmod(metrics[name][0], step)
        if remainder or columns < 1:
            raise ValueError(f"Expected a positive half-em advance for {name}")
        advance = min(MAX_CELLS, columns) * step
        # Some source bounding boxes include extra rounding margins.
        glyph.recalcBounds(font["glyf"])
        width = glyph.xMax - glyph.xMin
        height = glyph.yMax - glyph.yMin
        scale = min(1, advance / width, em / height)
        dx = (advance - scale * (glyph.xMin + glyph.xMax)) / 2
        dy = row_center - scale * (glyph.yMin + glyph.yMax) / 2
        coords = glyph.coordinates
        coords.scale((scale, scale))
        coords.translate((dx, dy))
        coords.toInt(round=otRound)
        glyph.recalcBounds(font["glyf"])
        metrics[name] = advance, glyph.xMin

    font["OS/2"].recalcAvgCharWidth(font)
    font["OS/2"].recalcUnicodeRanges(font)
    # Keep the source copyright and URL, but don't shadow either upstream face.
    names = {
        1: FAMILY,
        2: "Regular",
        3: f"{FAMILY} Regular {VERSION}",
        4: FAMILY,
        6: "SimpleIconsCode7-Regular",
        10: f"Local Simple Icons Code variant based on Simple Icons Code {VERSION}. "
        "One to seven half-em steps per icon for OSC 66.",
    }
    for record in font["name"].names:
        if record.nameID in names:
            record.string = names[record.nameID].encode(record.getEncoding())
    # A shared glyph can have several code points but only one glyph name.
    icons = json.loads(CATALOG.read_text(encoding="utf-8"))
    if len(icons) != len(font.getBestCmap()):
        raise ValueError("Catalog does not match the source font")
    write_sifm(
        font,
        {
            "schemaVersion": 1,
            "version": VERSION,
            "variant": "code",
            "unitsPerEm": em,
            "cellWidth": step,
            "maxCells": MAX_CELLS,
            "icons": icons,
        },
    )
    font.save(output)


if __name__ == "__main__":
    build()
    print(OUTPUT)
