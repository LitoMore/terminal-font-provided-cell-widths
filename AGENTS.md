# Working on Font-Provided Cell Widths

Start with [the design history](docs/BACKGROUND.md) for the original Kitty discussion, the reason for the repository split and the remaining questions. The [README](README.md) shows the current behavior. [Contributing](CONTRIBUTING.md) covers builds and tests.

The application owns the column count. It reads a recommendation from Simple Icons Code 7, accounts for the chosen span in its layout and sends that span with OSC 66. The current demo uses stock Kitty and one row of 1–7 cells. The [Font-Aware repository](https://github.com/LitoMore/terminal-font-aware-cell-widths) contains the earlier Kitty patches and glyph width query.

- Follow the width calculation from `font/build_code.py` into `demo/osc66.py` and `web/site/font.js`. Keep the terminal and playground examples consistent.
- For baseline or clipping changes, see [the separate alignment measurements](docs/VERTICAL_ALIGNMENT.md).
- Run `make code-font` after changing the font builder and `make test` for the font and web checks. The optional Kitty rendering check is documented in [Contributing](CONTRIBUTING.md#check-the-terminal-demo).
