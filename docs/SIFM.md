# Simple Icons Font Metadata (SIFM)

How many columns should an application reserve for a glyph with an advance of 3,000 font units? It depends on the grid. In [Simple Icons Code 7](../font/SimpleIconsCode7-Regular.ttf), one cell is 600 units wide. Go therefore occupies five cells, even when the program laying out the line runs on another machine.

The [first demo](https://github.com/LitoMore/terminal-font-provided-cell-widths/blob/8b9e0c12550c07be34f6cd78400a09fd59e7e5fc/demo/osc66.py) assumed half an em per cell. The [design history](BACKGROUND.md#where-did-the-600-come-from) explains why a configurable grid made that assumption fragile.

**Status** — This is an experiment in this repository. OpenType defines the [`meta` table and private tags](https://learn.microsoft.com/en-us/typography/opentype/spec/meta). This project defines the meaning of `SIFM`. The application reads it. The terminal only sees [OSC 66](https://sw.kovidgoyal.net/kitty/text-sizing-protocol/).

## Look up a slug

Read `icons` from the font's `SIFM` record and use the exact Simple Icons slug as the key. For this release, `record["icons"]["github"]` returns `"U+EE68"`. Parse the digits after `U+` in base 16 to get the character. A missing slug means the icon is unavailable in this file. Never substitute the same position from a different release.

Two slugs can lead to different code points and still share the same artwork. [AtomGit and GitCode](BACKGROUND.md#why-keep-the-slugs) are one example. Keep the code point for output even when the two characters use the same entry in `hmtx`.

## Read a width

1. Look up the character in [`cmap`](https://learn.microsoft.com/en-us/typography/opentype/spec/cmap). Read the glyph's `advanceWidth` from [`hmtx`](https://learn.microsoft.com/en-us/typography/opentype/spec/hmtx). Use the advance, including the space around the artwork.
2. Divide the advance by `cellWidth` from `SIFM`. For this Code 7 demo the result must be a whole number between 1 and `maxCells`, within the single-row OSC 66 limit of seven. Reject a fractional result instead of rounding it.
3. Count the chosen span in the application's layout and send that same span with the icon. With `A`, Go and `B`, the request `w=5` places `B` in column 7. If the application deliberately chooses two cells, it must count two and send `w=2`.

Only the cell width is needed to interpret the advances. A single value works for the whole grid, so adding a second list of per-glyph widths would duplicate information already in the font.

## Record format

The `meta` table contains one private data map tagged `SIFM`. Its payload is a UTF-8 JSON object. Here is the complete record from the eight-icon playground subset, formatted for readability. The full font has 3,478 entries from `U+EA01` through `U+F796`.

```json
{
  "schemaVersion": 1,
  "version": "16.41.0",
  "variant": "code",
  "unitsPerEm": 1200,
  "cellWidth": 600,
  "maxCells": 7,
  "iconCount": 8,
  "unicodeStart": "U+EA76",
  "unicodeEnd": "U+EE86",
  "icons": {
    "amd": "U+EA76",
    "amg": "U+EA7A",
    "android": "U+EA81",
    "arduino": "U+EADB",
    "audi": "U+EAFD",
    "bluetooth": "U+EB77",
    "github": "U+EE68",
    "go": "U+EE86"
  }
}
```

| Field | Meaning in this specimen |
| --- | --- |
| `schemaVersion` | Integer version of the record format. These readers understand version 1. |
| `version` | Simple Icons catalog release used to assign the code points. |
| `variant` | The `code` variant rounds advances to whole cells. |
| `unitsPerEm` | Design units per em. Readers compare this with the font's `head.unitsPerEm`. |
| `cellWidth` | Positive integer design units per suggested column. Physical cell size in pixels depends on terminal settings. |
| `maxCells` | Width cap used by the builder. The demo accepts an integer from 1 to 7. |
| `iconCount` | Number of mapped Simple Icons characters in this file. Each icon has one code point. |
| `unicodeStart`, `unicodeEnd` | Lowest and highest included icon code points, inclusive, in uppercase `U+` notation with at least four hexadecimal digits. |
| `icons` | Object mapping each included slug to its code point in the same `U+` notation. Each value must appear in `cmap`. The number of keys equals `iconCount`. |

### What happens when the font changes?

The [playground builder](../web/build.py) keeps the eight selected mappings, preserves their code points and recalculates the count and bounds. The interval contains gaps. For example, `gitcode` falls inside those bounds but only appears in the full font.

### Exports from Simple Icons

The experimental [Simple Icons font generator](https://simpleicons.org/font?style=code&maxCells=7&slug=go) uses the same record for Regular, Fit and Code. All three support lookup by slug. Only Code guarantees whole-cell advances. Its `maxCells` records the chosen cap, which may exceed seven. An uncapped Code export and the other two variants use `null`. For the single-row demo here, choose Code with a cap of 1 to 7.

Choosing a custom Unicode start changes the values in `icons`. When merging with a text font, keeping an existing character removes the conflicting icon from the map. The remaining icons keep their assigned code points. If no icons remain, `icons` is empty, `iconCount` is zero and both bounds are `null`. The grid uses the merged font's design units.

A reader can use the same slug across [changes in assignments](https://github.com/simple-icons/simple-icons-font/issues/221), provided the slug still exists and the application and terminal use matching font data.

### Compatibility

The `icons` field extends schema version 1. For older records without it, the demo can still resolve its eight examples by unique glyph names. The playground uses a numeric manifest for those old builds. A present map takes precedence, including when the requested slug is missing.

The [Python demo](../demo/osc66.py) and [browser reader](../web/site/sifm.js) fall back to half an em only for the bundled legacy Code 7 specimen when `SIFM` is absent. Other fonts need their own convention. If the record is present but the JSON or grid is invalid, or the schema version is unknown, the demo reports an error. The grid does not establish whether the terminal supports OSC 66. Use a text fallback when the terminal or multiplexer cannot honor the request.

## Inspect the font

Run this from the repository root with [uv](https://docs.astral.sh/uv/). The example reads the same file the terminal demo uses.

```sh
uv run --locked python - <<'PY'
import json
from fontTools.ttLib import TTFont
from demo.osc66 import FONT

with TTFont(FONT) as font:
    record = json.loads(font["meta"].data["SIFM"])
    code = record["icons"]["github"]
    character = chr(int(code[2:], 16))
    glyph = font.getBestCmap()[ord(character)]
    advance, _ = font["hmtx"][glyph]
    cells, remainder = divmod(advance, record["cellWidth"])
    if remainder or not 1 <= cells <= record["maxCells"]:
        raise ValueError("Invalid Code 7 width")
    print(f"github {code} w={cells}")
PY
```

The output should read `github U+EE68 w=2`.
