"""Open the Code 7 specimen in an isolated kitty process via kitty +launch."""

import sys
from pathlib import Path

from kitty.fast_data_types import add_font_file
from kitty.main import main

root = Path(__file__).resolve().parents[1]
add_font_file(str(root / "font/SimpleIconsCode7-Regular.ttf"))
sys.kitty_run_data.pop("cli_flags", None)
sys.argv = [
    "kitty",
    "--config",
    "NONE",
    "--title",
    "Font-Provided Cell Widths for Terminals",
    "-o",
    "symbol_map U+EA01-U+F796 Simple Icons Code 7",
    "-o",
    "font_size 17",
    *(["-o", "font_family Menlo"] if sys.platform == "darwin" else []),
    "-o",
    "background #0d1621",
    "-o",
    "foreground #e5eef7",
    "-o",
    "color8 #849bb1",
    "-o",
    "color14 #65efdb",
    "-o",
    "remember_window_size no",
    "-o",
    "initial_window_width 64c",
    "-o",
    "initial_window_height 18c",
    "-o",
    "window_padding_width 12",
    "-o",
    "macos_quit_when_last_window_closed yes",
    *sys.argv[1:],
    "uv",
    "run",
    "--locked",
    "python",
    str(root / "demo/osc66.py"),
    "--wait",
]
main()
