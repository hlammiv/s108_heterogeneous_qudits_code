#!/usr/bin/env bash
# Copy generated figures/*.pdf into paper/ (the git clone of the Overleaf project)
# for every figure that paper/main.tex includes.
# Safety: a figure already in paper/ that differs from the local build is NOT
# overwritten (it may be someone else's newer version, e.g. Denis regenerating with
# new data); it is listed as SKIPPED. Use FORCE=1 to overwrite.
set -euo pipefail
cd "$(dirname "$0")"
P=paper
force=${FORCE:-0}
skipped=0
for f in $(grep -v '^\s*%' $P/main.tex | grep -o '\\includegraphics\(\[[^]]*\]\)\?{[^}]*}' | sed 's/.*{\(.*\)}/\1/' | sed 's/\.pdf$//' | sort -u); do
  src=figures/$f.pdf; dst=$P/$f.pdf
  [ -f "$src" ] || { echo "no local source for $f (kept repo copy)"; continue; }
  if [ ! -f "$dst" ]; then cp "$src" "$dst"; echo "added   $f"; continue; fi
  cmp -s "$src" "$dst" && continue
  if [ "$force" = 1 ]; then cp "$src" "$dst"; echo "FORCED  $f"; else
    echo "SKIPPED $f: repo copy differs from local build (someone else's version?). FORCE=1 to overwrite"; skipped=1; fi
done
exit 0
