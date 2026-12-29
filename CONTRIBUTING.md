# Contributing to Font-Provided Cell Widths for Terminals

The active project targets single-row icons in stock Kitty. The terminal and web demos both use [Simple Icons Code 7](font/SimpleIconsCode7-Regular.ttf). Keep application layout and OSC 66 output in sync, with each icon occupying one to seven cells.

## Build and test the font

Install [uv](https://docs.astral.sh/uv/) and run these commands from the repository root.

```sh
make code-font
make code-test
make code-demo
```

The checked-in [source font](Resources/SimpleIcons-Code.ttf) comes from the [Simple Icons Code proposal](https://github.com/simple-icons/simple-icons-font/pull/250), built with Simple Icons 16.41.0. It is a build input only. Use **Simple Icons Code 7** for the [demo](README.md#try-it-in-kitty). No sibling checkout or system font installation is required.

The [builder](font/build_code.py) validates the source advances, limits them to seven half-em steps and centers the outlines between the scaled Menlo ascent and descent. It writes the grid and icon coverage to [`meta.SIFM`](docs/SIFM.md). See the [alignment comparison](docs/VERTICAL_ALIGNMENT.md) for the measurements. The tests verify a reproducible build, metadata, the full character map, bounds, aspect ratios and sample widths. FontTools may report two extra bytes in the source font’s post table.

The [pinned slug map](Resources/simple-icons-16.41.0.json) comes from the same build's `font/simple-icons.json`. Keep each row's `slug` as the key and format its hexadecimal `code` as uppercase `U+XXXX`. Glyph names alone lose shared artwork such as GitCode and AtomGit.

When updating the source, replace the font and slug map together, set `VERSION` in the builder, rebuild the font and review the mappings in the README, terminal launcher and tests. Preserve the [license](Resources/SimpleIcons-LICENSE.md) and [disclaimer](Resources/DISCLAIMER.md).

## Check the terminal demo

The [launcher](demo/code_window.py) loads the demo font privately in a Kitty process. Set `KITTY_BIN` to choose a specific executable. If you already have the font configured, run `uv run --locked python demo/osc66.py` to print the specimen directly.

For a cursor, rendering and selection check, run `/path/to/kitty/kitty/launcher/kitty +launch Tests/code_kitty.py` from this directory. This optional check uses the test helpers in an unmodified Kitty source build. On macOS it also checks the vertical bounds of all 16 rendered icons with Menlo at 17 pt and 144 dpi.

## WebAssembly Playground

Install [Node.js 24 or newer](https://nodejs.org/), [Rust with rustup](https://rustup.rs/) and uv. On Windows use `npm.cmd` in PowerShell.

```sh
rustup target add wasm32-unknown-unknown
npm --prefix web ci
npm --prefix web run dev
```

Open the URL printed by Vite. The [asset builder](web/build.py) subsets Code 7 to the eight icons used by the terminal demo and updates the count and bounds in `SIFM`. The browser reads the cell width and advances from the subset. After changing Rust, Python or font sources, rerun `npm --prefix web run assets`.

## Test and package

Run `make test` to check the font, build the web app and test its output. Run `make package` for those checks and three local artifacts. These commands do not publish anything.

| Artifact | Contents |
| --- | --- |
| `build/terminal-font-provided-cell-widths.html` | [Offline playground](docs/WEB.md) with all assets embedded |
| `build/terminal-font-provided-cell-widths-pages.zip` | Static website with relative asset URLs |
| `build/terminal-font-provided-cell-widths.zip` | Active source files, font input, Code 7 and licenses |

The [Tests workflow](.github/workflows/tests.yml) checks code changes and requests a [Pages build](.github/workflows/pages.yml). Pushes to main publish the tested site. Pull requests only run checks. The Pages workflow also supports manual runs.
