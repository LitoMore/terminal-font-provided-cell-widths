"""Render the Simple Icons Code 7 samples with explicit, single-row OSC 66."""

import sys
from pathlib import Path

FONT = Path(__file__).resolve().parents[1] / "font/SimpleIconsCode7-Regular.ttf"
ICONS = ("Bluetooth", "GitHub", "Android", "Arduino", "Go", "Audi", "AMD", "AMG")


def samples():
    from fontTools.ttLib import TTFont

    with TTFont(FONT) as font:
        points = {name: cp for cp, name in font.getBestCmap().items()}
        step = font["head"].unitsPerEm // 2
        for label in ICONS:
            name = label.lower()
            width, remainder = divmod(font["hmtx"][name][0], step)
            if remainder or not 1 <= width <= 7:
                raise ValueError(f"Invalid Code 7 advance for {name}")
            yield label, chr(points[name]), width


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
    render()
    if "--wait" in sys.argv:
        input("  Press Enter to close. ")
