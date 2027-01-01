#!/usr/bin/env python3
"""Keep the pages under papers/ and the counts that point at them in step.

README.md holds the annotated list. Papers that don't fit there live in
papers/, one page per section, and every such page links back to its README
section. Three things follow from the entries and are rewritten here:

  - the number at the top of each page under papers/
  - the "N more papers on this topic" link at the end of each README section
  - the index in papers/README.md

A paper may be on the list once. The same link or title in two places is an
error.

    python3 scripts/sync_papers.py            # rewrite the counts
    python3 scripts/sync_papers.py --check    # report only, exit 1 on a difference
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "papers"
ENTRY = re.compile(r"^- (?:\*\*)?\[(.+?)\]\((https?://[^)\s]+)\)(?:\*\*)? \(")
LEAD = re.compile(r"^(\d+) papers?(?= beyond)", re.M)
HOME = re.compile(r"\.\./README\.md#([\w-]+)")
MORE = re.compile(r"(?<=\[)\d+(?= more papers? on this topic\]\(papers/([\w-]+\.md)\))")


def key(title: str) -> str:
    return re.sub(r"\W+", "", html.unescape(title).lower())


def pages() -> list[dict]:
    """The pages in the order of the README sections they belong to."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    out = []
    for path in PAGES.glob("*.md"):
        if path.name == "README.md":
            continue
        text = path.read_text(encoding="utf-8")
        anchor = HOME.search(text)[1]
        out.append(dict(path=path, text=text, anchor=anchor, title=text.split("\n")[0][2:],
                        n=sum(bool(ENTRY.match(x)) for x in text.split("\n")),
                        at=readme.index(f'<a id="{anchor}"></a>')))
    return sorted(out, key=lambda p: p["at"])


def duplicates(files: list[Path]) -> list[str]:
    seen, out = {}, []
    for path in files:
        for i, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            m = ENTRY.match(line)
            if not m or "XXXX" in m[2]:
                continue
            here = f"{path.relative_to(ROOT)}:{i}"
            for k in (m[2].rstrip("/"), key(m[1])):
                if k in seen:
                    out.append(f"{here}: already listed at {seen[k]}: {m[1][:80]}")
                    break
            else:
                seen[m[2].rstrip("/")] = seen[key(m[1])] = here
    return out


def main() -> int:
    check = "--check" in sys.argv
    found = pages()
    want = {}
    for p in found:
        want[p["path"]] = LEAD.sub(f"{p['n']} paper{'s' * (p['n'] != 1)}", p["text"], count=1)
    count = {p["path"].name: p["n"] for p in found}
    readme = ROOT / "README.md"
    want[readme] = MORE.sub(lambda m: str(count[m[1]]), readme.read_text(encoding="utf-8"))
    index = PAGES / "README.md"
    rows = "\n".join(f"| [{p['title']}]({p['path'].name}) | {p['n']} |" for p in found)
    want[index] = re.sub(r"(?<=\|---\|---\|\n).*?\Z", lambda _: rows + "\n", index.read_text(encoding="utf-8"), flags=re.S)

    stale = [p for p, text in want.items() if p.read_text(encoding="utf-8") != text]
    for p in stale:
        print(("would update " if check else "updated ") + str(p.relative_to(ROOT)))
        if not check:
            p.write_text(want[p], encoding="utf-8")
    twice = duplicates([readme] + [p["path"] for p in found])
    for d in twice:
        print(d)
    if twice or (check and stale):
        return 1
    print(f"papers/ in sync ({len(found)} pages, {sum(count.values())} papers)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
