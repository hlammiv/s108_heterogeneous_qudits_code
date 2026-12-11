#!/usr/bin/env bash
# Compile every circuits/circ_*.tex (standalone quantikz) to figures/<name>.pdf.
# Usage: circuits/build.sh [name.tex ...]   (no args = all)
set -euo pipefail
cd "$(dirname "$0")"
OUT=../figures; mkdir -p "$OUT"
files=("$@"); [ ${#files[@]} -eq 0 ] && files=(circ_*.tex)
fail=0
for f in "${files[@]}"; do
  n=${f%.tex}
  if pdflatex -interaction=nonstopmode -halt-on-error -output-directory="$OUT" "$n.tex" >/dev/null; then
    echo "wrote figures/$n.pdf"
    rm -f "${OUT:?}/${n:?}.aux" "${OUT:?}/${n:?}.log"
  else
    echo "FAILED $n  (see figures/$n.log)"; fail=1
  fi
done
exit $fail
