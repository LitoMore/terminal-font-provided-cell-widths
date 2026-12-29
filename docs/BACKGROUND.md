# From Font-Aware to Font-Provided Cell Widths

The original goal was to put a legible Go logo next to a version number in a shell prompt. The logo fits in two columns if it shrinks enough, but then it looks tiny. Giving it five columns raises a second question. When the shell redraws the line, where should the version number start?

## The first experiment

[Font-Aware Cell Widths](https://github.com/LitoMore/terminal-font-aware-cell-widths) explored that question with Simple Icons Fit and a patched Kitty. For configured character ranges, Kitty measured the visible glyph and reserved enough cells to fit it. A width query let applications ask how many columns Kitty would use.

That repository keeps the patches, screenshots and [original proposal](https://github.com/LitoMore/terminal-font-aware-cell-widths/blob/3556fa4cfc46a68d1f0e8f8bd02d850c5067d4de/docs/PROPOSAL.md) together so the examples in [kitty#11160](https://github.com/kovidgoyal/kitty/issues/11160) remain reproducible.

## Why the decision moved to the application

[Kitty’s maintainer raised a layout problem](https://github.com/kovidgoyal/kitty/issues/11160#issuecomment-7977884349). A remote shell or a program inside a multiplexer may have no access to the font used for display. If the program counts one column and the terminal advances five, they disagree about every position that follows. A query only helps programs that use it, and its answer can become stale after a font change or when output is replayed elsewhere.

The maintainer suggested shipping recommended widths with the font and letting applications request them explicitly using [OSC 66](https://sw.kovidgoyal.net/kitty/text-sizing-protocol/). [The follow-up](https://github.com/kovidgoyal/kitty/issues/11160#issuecomment-7978729277) proposed using the advances already present in [Simple Icons Code](https://github.com/simple-icons/simple-icons-font/pull/250). That idea became this repository. The two experiments differ in who decides where the next character goes.

| Decision | Font-Aware | Font-Provided |
| --- | --- | --- |
| Source of width | Visible outline in the terminal’s current font | Advance in a specific version of the icon font |
| Final column count | Patched terminal for configured ranges | Application, before it emits the icon |
| How both sides agree | Application can query the terminal | Application sends the chosen width with the text |
| Reference implementation | Simple Icons Fit and patched Kitty | Simple Icons Code 7 and stock Kitty |

## Where did the 600 come from?

The first version of this demo could read Go's advance of 3,000 units from the font, but both the Python and browser examples divided it by half an em. The font contained the numerator. A reader had to know the denominator in advance.

That worked for Simple Icons Code 7. Its em contains 1,200 design units and the builder uses 600 units for each column. Then the [Simple Icons font generator](https://simpleicons.org/font?style=code&maxCells=7&slug=go) made it possible to match the grid of another font, choose a different starting code point and merge the icons into a text font. A request for a Unicode lookup table raised a practical question. Which of those choices could an application recover from the exported file?

The [`cmap` table](https://learn.microsoft.com/en-us/typography/opentype/spec/cmap) maps characters to glyphs. The [`hmtx` table](https://learn.microsoft.com/en-us/typography/opentype/spec/hmtx) gives their advances and left side bearings. Neither identifies the grid the designer used. An advance of 3,000 units could mean five 600-unit cells or four 750-unit cells. Guessing wrong puts the next character a column away from where the application expects it.

The general idea is to let a font declare the size of a cell once and keep the advances in their usual place. This repository tries that idea with [Simple Icons Font Metadata](SIFM.md), a private `SIFM` record in the OpenType `meta` table. It also records which Simple Icons release and code points the file covers. Another icon family could use the same calculation with its own metadata. Kitty still receives an ordinary OSC 66 request and needs no knowledge of `SIFM`.

## Why keep the slugs?

The original demo reversed the character map and looked up icons by glyph name. That worked for the eight examples, but the full font has 3,478 icon characters and only 3,477 distinct icon glyphs. AtomGit at `U+EAFA` and GitCode at `U+EE64` share the glyph named `atomgit`. Reversing the map silently loses one of the assignments. The web subset goes further and drops glyph names altogether.

The builder now takes the slug and code point from the matching Simple Icons Font catalog before that information is lost. [`SIFM.icons`](SIFM.md#look-up-a-slug) keeps both assignments in the font. An application can start with a slug, and the rest of the width calculation stays the same.

## Follow one character through the current demo

1. The [font builder](../font/build_code.py) produces Simple Icons Code 7 and writes `cellWidth: 600` into `SIFM` alongside the seven-cell limit.
2. The [demo](../demo/osc66.py) looks up Go at `U+EE86` and divides its 3,000-unit advance by the declared 600 units per cell. The [web playground](WEB.md) reads the same values from a subset.
3. The application reserves five columns and sends `w=5`. In the [example with A and B](../README.md#try-it-in-kitty), A occupies column 1, Go occupies columns 2–6, and B begins in column 7. Selecting Go returns one character. The comparison column deliberately chooses two cells for the same glyph.

A remote application could extract the widths it needs at build time and bundle them with its icon definitions. The demo reads a local font at runtime. Neither approach requires a separate profile file or a query to the terminal.

## Scope and open questions

- **One row, one to seven columns.** Code 7 scales unusually wide wordmarks proportionally during the build. This keeps the experiment within the existing explicit width range. Plain private-use characters keep the terminal’s normal behavior.
- **Appearance and layout.** A different font can change the artwork while the explicit span stays the same. The demo uses Menlo’s vertical proportions and centers scaled icons in the two-cell comparison. [Vertical alignment](VERTICAL_ALIGNMENT.md) remains a separate question for other fonts and renderers.
- **Icon identity.** Both ends still need to agree on the icon mapping. The sample uses Simple Icons 16.41.0. [Stable code points](https://github.com/simple-icons/simple-icons-font/issues/221) are an upstream concern.
- **Shell integration.** The demo prints a specimen. An interactive line editor must also count the chosen width during editing, wrapping and redraw. Multiplexers must pass through or understand OSC 66. End-to-end tests of those paths would be a useful next experiment.
