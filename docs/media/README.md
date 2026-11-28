# Regenerate the screenshots

Run from this repo's root with `d2` 0.9.0, `uv`, ImageMagick and the cached
Playwright Chromium headless shell on macOS. No packages are installed here.
The microsite capture uses the example's `#architecture-build-pipeline` page.

```sh
set -eu
d2 --layout elk docs/media/example.d2 docs/media/d2-light.png
(cd docs/media && sed '1s/slate/slate-dark/' example.d2 | d2 --layout elk - d2-dark.png)
uv run html-docs-microsite/scripts/build.py html-docs-microsite/example /tmp/agent-skills-media/example.html
H=$(ls -d ~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-mac-arm64/chrome-headless-shell | tail -1)
URL="file:///tmp/agent-skills-media/example.html#architecture-build-pipeline"
"$H" --screenshot=docs/media/microsite-light.png --window-size=1440,900 --hide-scrollbars "$URL"
"$H" --screenshot=docs/media/microsite-dark.png --window-size=1440,900 --hide-scrollbars --blink-settings=preferredColorScheme=0 "$URL"
magick identify docs/media/*.png
find docs/media -type f -size +300k
```
