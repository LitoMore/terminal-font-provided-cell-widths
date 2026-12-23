#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$#" -eq 0 ] || [ "$1" = --code ]; then
    if [ "$#" -gt 0 ]; then shift; fi
    if [ -n "${KITTY_BIN:-}" ]; then
        kitty_bin=$KITTY_BIN
    elif command -v kitty >/dev/null; then
        kitty_bin=kitty
    elif [ -x /Applications/kitty.app/Contents/MacOS/kitty ]; then
        kitty_bin=/Applications/kitty.app/Contents/MacOS/kitty
    elif [ -x build/kitty-stock/kitty/launcher/kitty ]; then
        kitty_bin=build/kitty-stock/kitty/launcher/kitty
    else
        echo "Install kitty or set KITTY_BIN to its executable. See README.md." >&2
        exit 1
    fi
    command -v uv >/dev/null || { echo "Install uv to run the demo." >&2; exit 1; }
    exec "$kitty_bin" +launch demo/code_window.py "$@"
fi
echo "Usage: ./demo.command [--code [kitty options]]" >&2
exit 2
