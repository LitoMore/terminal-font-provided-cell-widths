# Vertical alignment of terminal icons

**Open question.** Can a terminal center the visible outline of an icon within a row while leaving its requested width and the surrounding text baseline unchanged?

## Current demo with Menlo

Run `./demo.command` on macOS to open the [Code 7 demo](../README.md#try-it-in-kitty) with Menlo at 17 pt. Compare these three captures from the same unmodified Kitty build.

| Screenshot | Font placement | Two-cell column |
| --- | --- | --- |
| [Original](alignment-original.png) | Entirely above the baseline | Plain `w=2` |
| [Menlo metrics only](alignment-menlo.png) | Centered in Menlo’s line box | Plain `w=2` |
| [Current demo](code.png) | Centered in Menlo’s line box | Centered fractional scaling for wide icons |

The [builder](../font/build_code.py) converts Menlo Regular’s vertical metrics from 2,048 units per em to Code’s 1,200. The `hhea` ascent and descent change from 1,901 and −483 in Menlo to 1,114 and −283 in Code 7. This places the outline midpoint 415.5 units above the baseline. The horizontal step remains 600 units. The build uses the numeric proportions and needs no Menlo font file.

With the new metrics alone, the full-size Go logo sits at the row center. The two-cell version sits 6 px low. The demo now uses the fractional scaling from experiment 2 below in the left column. The right column still sends only `w=N`. Across all 16 samples the visible midpoint is within 0.5 px of the row center at 144 dpi.

## Original behavior

The following captures and measurements document the earlier font. To compare the two plain width requests with the current font in a [configured Kitty window](../README.md#try-it-in-kitty), run these commands in Bash or Zsh.

```sh
printf 'H\033]66;w=5;\uEE86\aH\n'
printf 'H\033]66;w=2;\uEE86\aH\n'
```

![The original specimen. Several full-size icons touch the top of the row, while small wordmarks sit low.](alignment-original.png)

The reference measurements used [Kitty 2db6238](https://github.com/kovidgoyal/kitty/tree/2db6238af56fe81f1bc26cc5df39a92b97ebeb17) on macOS with Menlo at 17 pt and 144 dpi. Each cell measured 21 × 40 px. The baseline sat 32 px below the top of the row.

The original font builder centered each outline in a 1,200-unit design box entirely above the baseline. At this size an em spans 34 px. An icon filling that box extends 2 px above the row, and its center lies 5 px above the row midpoint. Conversely, when Kitty shrinks a wide mark to fit two cells, the smaller outline stays near the baseline and can sit too low.

## Experiment 1 · Move the outlines within the font

In a temporary copy of Code 7, I moved every outline down by 180 design units (0.15 em). I set the ascent and descent in `hhea` and the typographic metrics in `OS/2` to 1,020 and −180, with Windows ascent and descent of 1,020 and 180. The Unicode map and horizontal metrics stayed identical.

![With the adjusted font, the right column is centered. The two-cell Go, Audi, AMD and AMG marks still sit low.](alignment-font.png)

The right column came within half a pixel of the row center. The left column shows why a single font adjustment cannot cover every scale. The two-cell Go mark moved from 3.5 px below center to 6 px below center.

## Experiment 2 · Center the scaled area

I kept the adjusted font. For icons wider than two cells, I changed only the left column to request a scale of two divided by the suggested width. For Go, the application still reserves two cells.

```sh
printf 'H\033]66;w=2:n=2:d=5:v=2:h=2;\uEE86\aH\n'
```

[OSC 66](https://sw.kovidgoyal.net/kitty/text-sizing-protocol/) applies `v=2` and `h=2` to the fractionally scaled rendering area. A full-size `w=5` request has no smaller area to reposition. Centering the visible ink at full size is a separate operation.

![The adjusted font with fractional scaling in the two-cell column. Both columns now sit near the middle of the row.](alignment-centered.png)

## Measured offsets for the two earlier experiments

The offset is the midpoint of the first and last painted pixel rows relative to the cell center. Negative values mean above center. The measurements use the visible pixels after clipping. Each entry shows **original → experiment 2** in pixels. The right column changed only in experiment 1.

| Icon | Two cells | Suggested width | At suggested width |
| --- | ---: | ---: | ---: |
| Bluetooth | −5 → 0 | 1 | −5 → 0 |
| GitHub | −4 → 0 | 2 | −4 → 0 |
| Android | −2 → −1 | 3 | −5 → 0 |
| Arduino | +1.5 → 0 | 4 | −4 → 0 |
| Go | +3.5 → 0 | 5 | −4.5 → 0 |
| Audi | +4.5 → 0 | 6 | −4 → +0.5 |
| AMD | +6 → −0.5 | 7 | −5 → 0 |
| AMG | +6 → −0.5 | 7 | −5 → 0 |

## What remains open

The earlier `center` experiment positioned the visible ink within the cell. A future test could apply that idea to explicitly sized icons after scaling and before clipping. It should keep the application’s 1–7 column span, cursor movement, wrapping, selection and copied character unchanged.

The 180-unit shift is specific to this measurement setup. Compare other primary fonts, line heights, display scales and FreeType rendering before choosing a default. Also check whether icons next to text look better centered on the row or on the height of a capital letter.
