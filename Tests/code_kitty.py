"""Check the OSC 66 specimen with kitty +launch from a Kitty source build."""

import re
import subprocess
import sys
from array import array
from pathlib import Path
from unittest import TestCase

from kitty.config import load_config
from kitty.fast_data_types import (
    Screen,
    add_font_file,
    create_test_font_group,
    set_options,
    sprite_idx_to_pos,
    test_render_line,
)
from kitty.fonts.render import set_font_family, setup_for_testing
from kitty_tests.base import parse_bytes

root = Path(__file__).resolve().parents[1]
test = TestCase()  # kitty +launch disables bare assertions
add_font_file(str(root / "font/SimpleIconsCode7-Regular.ttf"))
raw = subprocess.check_output(
    ["uv", "run", "--locked", "python", "demo/osc66.py"], cwd=root
).decode()
family = "Menlo" if sys.platform == "darwin" else "DejaVu Sans Mono"
with setup_for_testing(family, 17, 144) as (sprites, _, _):
    opts = load_config(
        overrides=[
            f"font_family {family}",
            "symbol_map U+EA01-U+F796 Simple Icons Code 7",
        ]
    )
    set_options(opts)
    set_font_family(opts)
    cw, ch, _ = create_test_font_group(17, 144, 144)
    pairs = re.findall(r"(\x1b\]66;w=([1-7])(?::[a-z]=[0-9]+)*;(.)\x07)", raw)
    test.assertEqual(len(pairs), 16)
    for sequence, width, icon in pairs:
        screen = Screen(None, 4, 30)
        parse_bytes(screen, f"A{sequence}B".encode())
        test.assertEqual(screen.cursor.x, int(width) + 2)
        test.assertEqual(str(screen.line(0)), "A" + icon + "B")
        test_render_line(screen.line(0))
        if family == "Menlo":
            rows = []
            for x in range(1, int(width) + 1):
                pos = sprite_idx_to_pos(
                    screen.line(0).sprite_at(x),
                    setup_for_testing.xnum,
                    setup_for_testing.ynum,
                )
                pixels = array("I", sprites[pos])[: cw * ch]
                rows.extend(i // cw for i, pixel in enumerate(pixels) if pixel & 255)
            test.assertTrue(rows, repr(sequence))
            test.assertGreater(min(rows), 0, repr(sequence))
            test.assertLess(max(rows), ch - 1, repr(sequence))
            # Allow one pixel of rounding on either side of the row midpoint.
            test.assertLessEqual(abs(min(rows) + max(rows) + 1 - ch), 2, repr(sequence))
        screen.start_selection(1, 0)
        screen.update_selection(int(width), 0)
        test.assertEqual("".join(screen.text_for_selection(False, False)), icon)
    print("All 16 OSC 66 cursor, rendering and selection checks passed.")
