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
sys.path.insert(0, str(ROOT / "demo"))
from osc66 import FONT as CODE_FONT, samples


def prepare_icons():
    code = {label: ord(icon) for label, icon, _ in samples()}
    font = TTFont(CODE_FONT, recalcTimestamp=False)
    options = subset.Options()
    sub = subset.Subsetter(options)
    sub.populate(unicodes=code.values())
    sub.subset(font)
    if set(font.getBestCmap()) != set(code.values()):
        raise ValueError("Incomplete Code 7 subset")
    font.save(FONT / "code.ttf")
    return {"code": code}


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
