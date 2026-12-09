#!/usr/bin/env bash
# Regenerates every SVG in assets/ (panels, lettering, sound effects, spacers).
# Needs python3 with fonttools, and npm to fetch the fonts. Lettering is converted
# to outlines, so the fonts are never shipped: Protest Revolution, IM Fell English SC,
# Dela Gothic One and Reggae One, all under the SIL Open Font License.
# Output is deterministic: the same script always draws the same ink.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p fonts
for f in protest-revolution im-fell-english-sc dela-gothic-one reggae-one; do
  if [ ! -d "fonts/$f" ]; then
    (cd fonts && npm pack "@fontsource/$f" --silent >/dev/null && mkdir "$f" \
      && tar xzf fontsource-"$f"-*.tgz -C "$f" --strip-components=1 && rm fontsource-"$f"-*.tgz)
  fi
done
python3 cover.py ../../assets
python3 pages.py ../../assets
