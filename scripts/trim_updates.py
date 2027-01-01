#!/usr/bin/env python3
"""Leave the three newest updates in the READMEs and file the rest.

New updates are written at the top of the Updates section, in every language.
This moves what comes after the third one out of the READMEs; the English text
goes to the top of UPDATES.md.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP = 3
LINE = re.compile(r"^- \*\*20\d\d-\d\d-\d\d\*\*: ")

for path in sorted(ROOT.glob("README*.md")):
    lines = path.read_text(encoding="utf-8").split("\n")
    at = [i for i, x in enumerate(lines) if LINE.match(x)]
    old = at[KEEP:]
    if not old:
        continue
    if path.name == "README.md":
        log = ROOT / "UPDATES.md"
        text = log.read_text(encoding="utf-8").split("\n")
        first = next((i for i, x in enumerate(text) if LINE.match(x)), len(text) - 1)
        text[first:first] = [lines[i] for i in old]
        log.write_text("\n".join(text), encoding="utf-8")
    path.write_text("\n".join(x for i, x in enumerate(lines) if i not in old), encoding="utf-8")
    print(f"{path.name}: {len(old)} update(s) moved")
