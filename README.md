# Font-Provided Cell Widths for Terminals

A single Go logo can occupy five columns in a terminal and still copy as one character. This project shows how an application can get that number from an icon font and request it with [OSC 66](https://sw.kovidgoyal.net/kitty/text-sizing-protocol/).

**[Try the playground](https://litomore.github.io/terminal-font-provided-cell-widths/#code)** · [Download the font](font/SimpleIconsCode7-Regular.ttf) · [Run the demo](#try-it-in-kitty)

![Eight icons in unmodified Kitty. The left column uses two cells per icon. The right column uses one through seven cells from the font.](docs/code.png)

The screenshot uses Menlo Regular at 17 pt on macOS. Code 7 matches Menlo’s vertical metrics. The left column also centers icons that shrink to fit two cells. [Compare the alignment before and after each change](docs/VERTICAL_ALIGNMENT.md).

## Motivation

I wanted the Go logo in my shell prompt to be as easy to read as the version number next to it. Squeezing the logo into two columns made it tiny. Giving it five columns also means the line editor needs to count five when it redraws the prompt.

[Simple Icons Code](https://github.com/simple-icons/simple-icons-font/pull/250) rounds glyph advances to half-em steps. **Simple Icons Code 7** is a local variant for single-row terminal output. It keeps each icon within one to seven steps so an application can use the existing OSC 66 width range. Wide wordmarks like AMG shrink proportionally to fit.

## Try it in Kitty

With [Kitty](https://sw.kovidgoyal.net/kitty/) and [uv](https://docs.astral.sh/uv/) installed, run this from the repository root on macOS or Linux.

```sh
./demo.command
```

The demo opens a separate Kitty window, registers the bundled font for that process and prints the comparison above. Drag across a logo to select it. Press **Enter** to close the window. The demo leaves your installed fonts and Kitty configuration unchanged. Set `KITTY_BIN` to select a specific Kitty executable.

To try individual icons in your own Kitty window, install [SimpleIconsCode7-Regular.ttf](font/SimpleIconsCode7-Regular.ttf) and add this line to `kitty.conf`. It maps only the eight sample code points, since other icon fonts may use the same private-use range.

```conf
symbol_map U+EA76,U+EA7A,U+EA81,U+EADB,U+EAFD,U+EB77,U+EE68,U+EE86 Simple Icons Code 7
```

Open a new Kitty instance and run these commands in Bash or Zsh.

```sh
printf 'A\033]66;w=5;\uEE86\aB\n'  # Go
printf 'A\033]66;w=7;\uEA76\aB\n'  # AMD
printf 'A\033]66;w=7;\uEA7A\aB\n'  # AMG
```

Counting from column 1, `B` lands in column 7 after Go and column 9 after AMD or AMG. Printing a bare private-use character leaves ordinary terminal width rules in place.

## How it works

The [font builder](font/build_code.py) reads the half-em advances in Simple Icons Code. It caps each recommendation at seven columns, scales the outline uniformly if needed and centers it in the available space. The resulting font preserves all 3,478 code points.

The [example application](demo/osc66.py) reads each advance from the font’s OpenType `hmtx` table. In this font, one em is 1,200 design units. Each 600-unit step suggests one column. This convention is specific to this font.

| Icon | Character | Advance | OSC 66 |
| --- | --- | ---: | --- |
| GitHub | U+EE68 | 1,200 | `w=2` |
| Go | U+EE86 | 3,000 | `w=5` |
| AMD | U+EA76 | 4,200 | `w=7` |
| AMG | U+EA7A | 4,200 | `w=7` |

The application chooses the final width and uses it for both layout and output. It can extract the values at build time, so a remote program can carry the widths it needs without a separate profile or a terminal query. The display still needs the matching font. Pin the font version because [icon assignments can change](https://github.com/simple-icons/simple-icons-font/issues/221).

A shell prompt also needs a line editor that accounts for the chosen span. This demo prints a specimen. It does not change the behavior of existing shells or multiplexers. Use a text fallback if the terminal or an intermediary lacks OSC 66 support.

## Background

In [Font-Aware Cell Widths](https://github.com/LitoMore/terminal-font-aware-cell-widths), I patched Kitty to measure each icon and decide how many columns it needed. [Kitty’s maintainer pointed out](https://github.com/kovidgoyal/kitty/issues/11160#issuecomment-7977884349) that a program running over SSH may never see the local font. How could it know where to draw the next character?

That question led to **Font-Provided Cell Widths**. The font suggests a width, the application chooses it, and Kitty receives the same number the application used for layout. The two repositories keep both approaches runnable.

[Read the design history and open questions](docs/BACKGROUND.md).

## Development

See [Contributing](CONTRIBUTING.md) to rebuild the font, run the tests or package the [WebAssembly Playground](docs/WEB.md).

## License

The code and documentation use the [MIT License](LICENSE). Simple Icons Code and the local Code 7 variant use [CC0 1.0](Resources/SimpleIcons-LICENSE.md). See the [brand and icon disclaimer](Resources/DISCLAIMER.md). The playground includes [ttf-parser](web/ttf-parser-LICENSE.txt) under the MIT License. Choose **Notices** for the full terms, including in the offline edition.
