#!/usr/bin/env python3
"""Apply accepted cards: python3 apply_cards.py TB-02 RP-01 ...  (paths in hunks.json are relative to s108_qudits/).
Each old text must occur exactly once. Does not build or commit. Never overwrite paper/main_draft.pdf."""
import json, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
H = {}
for f in sorted(HERE.glob("hunks*.json")): H.update(json.loads(f.read_text()))
for cid in sys.argv[1:]:
    for h in H[cid]:
        p = ROOT / h["file"]; t = p.read_text(); n = t.count(h["old"])
        if n != 1: sys.exit(f"{cid}: old text found {n} times in {h['file']}; not applied")
        p.write_text(t.replace(h["old"], h["new"])); print(cid, "applied to", h["file"])
