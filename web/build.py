"""Build the Code 7 font subset and WebAssembly module for Vite."""

import json
import subprocess
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
BUILD = ROOT / "build"
OUT = WEB / "site" / "generated"
FONT = BUILD / "web-fonts"
sys.path.insert(0, str(ROOT))
from demo.osc66 import FONT as CODE_FONT
from demo.osc66 import ICONS, read_sifm, samples
from font.build_code import write_sifm


def prepare_icons():
    points = {label: ord(icon) for label, icon, _ in samples()}
    font = TTFont(CODE_FONT, recalcTimestamp=False)
    record = read_sifm(font)
    options = subset.Options()
    options.no_subset_tables.append("meta")
    sub = subset.Subsetter(options)
    sub.populate(unicodes=points.values())
    sub.subset(font)
    if set(font.getBestCmap()) != set(points.values()):
        raise ValueError("Incomplete Code 7 subset")
    if "icons" in record:
        write_sifm(font, record)
    font.save(FONT / "code.ttf")
    # Legacy subsets lose their glyph names and need the old numeric manifest.
    return {"code": ICONS if "icons" in record else points}


def main():
    FONT.mkdir(parents=True, exist_ok=True)
    data = prepare_icons()
    subprocess.run(
        [
            "cargo",
            "build",
            "--release",
            "--locked",
            "--target",
            "wasm32-unknown-unknown",
        ],
        cwd=WEB,
        check=True,
    )
    wasm = (
        WEB
        / "target/wasm32-unknown-unknown/release/terminal_font_provided_cell_widths.wasm"
    ).read_bytes()
    OUT.mkdir(exist_ok=True)
    (OUT / "terminal-font-provided-cell-widths.wasm").write_bytes(wasm)
    (OUT / "demo.json").write_text(json.dumps(data, separators=(",", ":")))
    notices = [
        ("WebAssembly Playground", ROOT / "LICENSE"),
        ("ttf-parser (MIT)", WEB / "ttf-parser-LICENSE.txt"),
        ("Simple Icons Code 7", ROOT / "Resources/SimpleIcons-LICENSE.md"),
        ("Simple Icons disclaimer", ROOT / "Resources/DISCLAIMER.md"),
    ]
    (OUT / "notices.txt").write_text(
        "\n\n".join(
            f"{title}\n\n{path.read_text(encoding='utf-8').strip()}"
            for title, path in notices
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"{len(wasm):,} bytes of WebAssembly in {OUT}")


if __name__ == "__main__":
    main()
