"""Render the Simple Icons Code 7 samples with explicit, single-row OSC 66."""

import argparse
import json
import re
from pathlib import Path

FONT = Path(__file__).resolve().parents[1] / "font/SimpleIconsCode7-Regular.ttf"
ICONS = {
    "Bluetooth": "bluetooth",
    "GitHub": "github",
    "Android": "android",
    "Arduino": "arduino",
    "Go": "go",
    "Audi": "audi",
    "AMD": "amd",
    "AMG": "amg",
}


def read_sifm(font):
    """Read the Code 7 grid. Only older builds of this specimen assume half an em."""
    em = font["head"].unitsPerEm
    if "meta" not in font or "SIFM" not in font["meta"].data:
        if em % 2:
            raise ValueError("Expected a whole half-em step in legacy Code 7")
        return {"cellWidth": em // 2, "maxCells": 7}

    record = json.loads(font["meta"].data["SIFM"].decode("utf-8"))
    if not isinstance(record, dict) or record.get("variant") != "code":
        raise ValueError("Expected a Code font in SIFM")
    step, limit = record.get("cellWidth"), record.get("maxCells")
    if (
        type(record.get("schemaVersion")) is not int
        or record["schemaVersion"] != 1
        or record.get("unitsPerEm") != em
        or type(step) is not int
        or step <= 0
        or type(limit) is not int
        or not 1 <= limit <= 7
    ):
        raise ValueError("Invalid or unsupported SIFM grid for Code 7")
    if "icons" in record and not isinstance(record["icons"], dict):
        raise ValueError("Invalid SIFM icon map")
    return record


def lookup(font, record, slug):
    """Resolve the exact catalog slug before looking up the shared glyph."""
    cmap = font.getBestCmap()
    if "icons" in record:
        code = record["icons"].get(slug)
        if code is None:
            raise ValueError(f"Unknown icon slug: {slug}")
        if not isinstance(code, str) or not re.fullmatch(r"U\+[0-9A-F]{4,6}", code):
            raise ValueError(f"Invalid SIFM code for {slug}")
        cp = int(code.removeprefix("U+"), 16)
        if cp not in cmap:
            raise ValueError(f"Missing character {code} for {slug}")
    else:
        # Before SIFM.icons, the eight sample glyphs were named after their slugs.
        matches = [cp for cp, name in cmap.items() if name == slug]
        if len(matches) != 1:
            raise ValueError(f"Cannot identify legacy icon: {slug}")
        cp = matches[0]

    advance, _ = font["hmtx"][cmap[cp]]
    width, remainder = divmod(advance, record["cellWidth"])
    if remainder or not 1 <= width <= record["maxCells"]:
        raise ValueError(f"Invalid Code 7 advance for {slug}")
    return chr(cp), width


def samples(path=FONT):
    from fontTools.ttLib import TTFont

    with TTFont(path) as font:
        record = read_sifm(font)
        for label, slug in ICONS.items():
            yield label, *lookup(font, record, slug)


def sized(icon, width):
    if not 1 <= width <= 7:
        raise ValueError("OSC 66 needs an explicit width between 1 and 7")
    return f"\033]66;w={width};{icon}\a"


def two_cells(icon, width):
    if width <= 2:
        return sized(icon, 2)
    # Center the scaled area in the row instead of shrinking toward the baseline.
    return f"\033]66;w=2:n=2:d={width}:v=2:h=2;{icon}\a"


def render():
    print("\n  \033[1;96mSimple Icons Code 7\033[0m     OSC 66  /  one row\n")
    print("  Icon         Unicode    Two cells    Font width    OSC 66")
    print("  " + "─" * 57)
    for label, icon, width in samples():
        fixed = two_cells(icon, width)
        mark = sized(icon, width)
        print(
            f"  {label:12} U+{ord(icon):04X}     \033[90m│\033[0m{fixed}\033[90m│\033[0m"
            f"         \033[96m│{mark}│\033[0m{' ' * (12 - width)}w={width}"
        )
    print("  " + "─" * 57)
    print("  Each icon is one character. Try selecting a wordmark.\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--lookup", metavar="SLUG", help="Print the code point and cell count"
    )
    parser.add_argument(
        "--wait", action="store_true", help="Wait before closing the demo"
    )
    args = parser.parse_args()
    if args.lookup is not None:
        from fontTools.ttLib import TTFont

        with TTFont(FONT) as font:
            try:
                icon, width = lookup(font, read_sifm(font), args.lookup)
            except ValueError as error:
                parser.error(str(error))
        print(f"{args.lookup} U+{ord(icon):04X} w={width}")
    else:
        render()
        if args.wait:
            input("  Press Enter to close. ")
