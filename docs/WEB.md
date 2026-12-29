# WebAssembly Playground

[Open the playground](https://litomore.github.io/terminal-font-provided-cell-widths/#code) and select an icon. The first row places it in two cells. The second divides the glyph advance by the cell width declared in [Simple Icons Font Metadata](SIFM.md). The calculation below the grid changes with your selection.

The browser gets the eight display names and slugs from a small manifest. [WebAssembly](../web/src/lib.rs) exposes the embedded font's `meta` table and reads each glyph's outline and advance. [JavaScript](../web/site/sifm.js) resolves each slug through `SIFM.icons`. The subset contains only the selected mappings and keeps the same 600-unit cell as the full font.

- **Bluetooth** occupies one cell. The following letter moves one column left.
- **Go** occupies five cells. The following letter moves three columns right.
- **AMD** and **AMG** each occupy seven cells. The longer wordmark is shorter vertically because the font scales the entire outline to fit.

**Copy character** copies a single private-use character. **Copy command** includes the explicit OSC 66 width for Bash or Zsh. To run the command, [configure Kitty for Code 7](../README.md#try-it-in-kitty). The browser draws A and B on the Code 7 baseline using Menlo when available. It centers wide icons at two divided by their suggested width in the first row. Terminal cell proportions can vary.

## Open the offline playground

Open the standalone HTML file from [a local package](../CONTRIBUTING.md#test-and-package) or extract `index.html` from the **terminal-font-provided-cell-widths-offline** artifact of a successful [publishing run](https://github.com/LitoMore/terminal-font-provided-cell-widths/actions). JavaScript and WebAssembly are required. The icon font, code and notices are embedded. Text uses local system fonts.
