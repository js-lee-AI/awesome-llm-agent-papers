#!/usr/bin/env python3
"""Build the search page and the README images from the list itself.

Reads README.md and papers/*.md and writes a folder that is served as is:

    index.html, fonts/       copied from site/
    papers.json              every paper on the list
    banner-*.svg             the picture at the top of the READMEs
    charts-*.svg             papers per section and per venue

Nothing here is edited by hand: change an entry in the list and build again.

    pip install fonttools brotli
    python3 scripts/build_site.py _site
    python3 -m http.server -d _site
"""
import base64
import html
import io
import json
import re
import shutil
import sys
from collections import Counter
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")

# --- the list -------------------------------------------------------------

ENTRY = re.compile(r"^- (?:\*\*)?\[(?P<t>.+?)\]\((?P<u>https?://\S+?)\)(?:\*\*)? "
                   r"\((?P<m>.+?, [^()]*\d{4}(?:, \w+)?)\)(?: - \*(?P<n>.+)\*)?(?P<r>.*)$")
ANCHOR = re.compile(r'^<a id="([\w-]+)"></a>')
SECTION = re.compile(r"^### \W*(.+?) \((\d+)\)\s*$")


def clean(s):
    s = re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", s or "")
    return html.unescape(re.sub(r"\\(.)", r"\1", s).replace("`", "")).strip()


def entry(line, sec, where):
    m = ENTRY.match(line)
    if not m:
        sys.exit(f"{where}: cannot read this entry: {line[:160]}")
    who, venue = m["m"].split(", ", 1)
    code = re.search(r"\[\[code\]\((\S+?)\)\]", m["r"])
    return dict(t=clean(m["t"]), u=m["u"], a=clean(who), v=clean(venue), y=int(re.search(r"\d{4}", venue)[0]),
                s=sec, n=clean(m["n"]), c=code[1] if code else "", k=int("⭐" in m["r"]))


def read_list():
    names, stated, anchors, papers = [], [], {}, []
    anchor = sec = None
    for i, line in enumerate((ROOT / "README.md").read_text(encoding="utf-8").split("\n"), 1):
        if ANCHOR.match(line):
            anchor = ANCHOR.match(line)[1]
        elif SECTION.match(line):
            sec = len(names)
            anchors[anchor] = sec
            names.append(SECTION.match(line)[1])
            stated.append(int(SECTION.match(line)[2]))
        elif line.startswith("## "):
            sec = None
        elif sec is not None and line.startswith("- **["):
            papers.append(entry(line, sec, f"README.md:{i}"))
    for path in sorted((ROOT / "papers").glob("*.md")):
        if path.name == "README.md":
            continue
        text = path.read_text(encoding="utf-8")
        sec = anchors[re.search(r"\.\./README\.md#([\w-]+)", text)[1]]
        stated[sec] += int(re.search(r"^(\d+) papers? beyond", text, re.M)[1])
        papers += [entry(x, sec, f"{path.name}:{i}") for i, x in enumerate(text.split("\n"), 1) if x.startswith("- ")]
    found = [sum(p["s"] == i for p in papers) for i in range(len(names))]
    if found != stated:
        sys.exit(f"the list says {stated} papers per section, the entries are {found}: run the sync scripts")
    return names, papers


def posted(p):
    """Month a paper went online, from its arXiv number; else its venue year."""
    m = re.search(r"arxiv\.org/\w+/(\d{4})\.(\d+)", p["u"])
    return (int("20" + m[1]), int(m[2])) if m else (p["y"] * 100, 0)


SECS, P = read_list()
P.sort(key=lambda p: p["t"].lower())
P.sort(key=posted, reverse=True)
BY_S = [sum(p["s"] == i for p in P) for i in range(len(SECS))]
# Venues without the year or the track ("EMNLP Findings 2026" counts as EMNLP), the nine largest and the rest.
_v = Counter(re.split(r"[ ,]", p["v"])[0] for p in P).most_common()
BY_V = _v[:9] + [("Other", sum(n for _, n in _v[9:]))]

# --- the images -----------------------------------------------------------

THEMES = {
 "light": dict(panel="#7b1e2b", track="#96434e", soft="#ecc9cd", page="#ffffff", ink="#241a1c", mute="#6a5c5f", line="#e6dfe0", accent="#8b2635", pale="#ecd9dc", mark="#f7dfa8"),
 "dark": dict(panel="#4f121c", track="#74303b", soft="#dcb3b8", page="#1c1617", ink="#f1e9ea", mute="#b3a4a7", line="#3a2f31", accent="#e58e9a", pale="#54363b", mark="#6d5518"),
}
FONTS = {("Libertine", 700): "LinLibertine_RB", ("Lato", 400): "Lato-Regular", ("Lato", 700): "Lato-Bold"}
ADV = {k: TTFont(SITE / f"fonts/{v}.woff2") for k, v in FONTS.items()}

def width(s, size, fam="Lato", w=400):
    f = ADV[fam, w]; c, h = f.getBestCmap(), f["hmtx"]
    return sum(h[c.get(ord(ch), ".notdef")][0] for ch in s) * size / f["head"].unitsPerEm

def faces(text):
    out = ""
    for (fam, w), name in FONTS.items():
        o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern", "lnum", "tnum"]
        f = subset.load_font(str(SITE / f"fonts/{name}.woff2"), o); s = subset.Subsetter(o)
        s.populate(text="".join(sorted(set(text)))); s.subset(f); b = io.BytesIO(); subset.save_font(f, b, o)
        out += f"@font-face{{font-family:{fam};font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}"
    return out

class Svg:
    def __init__(s, w, h, label, t): s.w, s.h, s.label, s.t, s.b, s.chars, s.css = w, h, label, t, [], "", ""
    def text(s, x, y, txt, size, fill, fam="Lato", w=400, anchor="start", extra=""):
        s.chars += txt
        s.b.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam},{"Georgia,serif" if fam=="Libertine" else "Arial,sans-serif"}" font-weight="{w}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(txt)}</text>')
    def rect(s, x, y, w, h, fill, r=0, extra=""): s.b.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" {extra}/>')
    def raw(s, x): s.b.append(x)
    def save(s, path):
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{escape(s.label)}"><style>{faces(s.chars)}{s.css}</style>{"".join(s.b)}</svg>\n', encoding="utf8")

def cut(s, size, w, maxw, fam="Lato"):
    if width(s, size, fam, w) <= maxw: return s
    while width(s + "…", size, fam, w) > maxw: s = s[:-1]
    return s.rstrip(" ,:;") + "…"

def banner(name, t):
    W, H, L = 1200, 440, 400
    g = Svg(W, H, f"LLM Agent Papers. Search {len(P):,} papers by title, section and year.", t)
    g.raw(f'<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#c)">')
    g.rect(0, 0, W, H, t["page"]); g.rect(0, 0, L, H, t["panel"])
    g.text(36, 70, "LLM Agent Papers", 39, "#fff", "Libertine", 700)
    hs = [sum(p["s"] == i for p in HITS) for i in range(len(SECS))]; top = max(BY_S)
    for i, s in enumerate(SECS):
        y = 108 + i * 32.2
        g.text(36, y, s, 17, "#fff"); g.text(L - 36, y, str(hs[i]), 17, t["soft"], anchor="end")
        g.rect(36, y + 7, (L - 72) * BY_S[i] / top, 5, t["track"], 2)
        g.rect(36, y + 7, (L - 72) * hs[i] / top, 5, "#fff", 2)
    x, w = L + 44, W - L - 88
    g.rect(x, 34, w, 62, t["page"], 7, f'stroke="{t["accent"]}" stroke-width="2.5"')
    g.raw(f'<g fill="none" stroke="{t["accent"]}" stroke-width="3" stroke-linecap="round"><circle cx="{x+31}" cy="63" r="9"/><path d="m{x+38} 70 8 8"/></g>')
    qw = width(QUERY, 25); g.text(x + 62, 74, QUERY, 25, t["ink"], extra='class="q"')
    g.rect(x + 62 + qw + 4, 50, 2.5, 31, t["accent"], 0, 'class="k"')
    g.text(x + w - 22, 72, f"{len(HITS)} of {len(P):,} papers", 18, t["mute"], anchor="end", extra='class="r"')
    g.raw('<g class="r">')
    for i, p in enumerate(TOP):
        y = 140 + i * 98
        if i: g.rect(x, y - 34, w, 1, t["line"])
        title = cut(p["t"], 25, 700, w, "Libertine"); low = title.lower()
        for q in QUERY.split():
            j = low.find(q)
            if j >= 0: g.rect(x + width(title[:j], 25, "Libertine", 700) - 1, y - 20, width(title[j:j+len(q)], 25, "Libertine", 700) + 2, 27, t["mark"], 2)
        g.text(x, y, title, 25, t["ink"], "Libertine", 700)
        g.text(x, y + 25, f'{p["a"]}, {p["v"]}', 18, t["mute"])
        if p["n"]: g.text(x, y + 49, cut(p["n"], 18, 400, w * .98), 18, t["ink"])
    g.raw("</g></g>")
    g.raw(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="13" fill="none" stroke="{t["line"]}" stroke-width="2"/>')
    g.css = ("@keyframes b{50%{opacity:0}}.k{animation:b 1.1s steps(1) 6}@media(prefers-reduced-motion:reduce){.k{animation:none}}")
    g.save(OUT / f"banner-{name}.svg")

def charts(name, t):
    W, H = 1200, 430
    g = Svg(W, H, "Papers per section and per venue", t)
    g.rect(1, 1, W - 2, H - 2, t["page"], 13, f'stroke="{t["line"]}" stroke-width="2"')
    g.text(40, 52, "Papers per section", 25, t["ink"], "Libertine", 700)
    lab, bx, bw, top = 40, 354, 226, max(BY_S)
    for i, s in enumerate(SECS):
        y = 92 + i * 32
        g.text(lab, y + 6, s, 19, t["ink"]); w = bw * BY_S[i] / top
        g.raw(f'<path d="M{bx} {y-8}h{w-4:.1f}q4 0 4 4v8q0 4-4 4h-{w-4:.1f}z" fill="{t["accent"]}"/>')
        g.text(bx + w + 9, y + 6, str(BY_S[i]), 19, t["mute"])
    lab, bx, bw, top = 700, 800, 300, max(n for _, n in BY_V)
    g.text(lab, 52, "Papers per venue", 25, t["ink"], "Libertine", 700)
    for i, (v, n) in enumerate(BY_V):
        y = 92 + i * 32
        g.text(lab, y + 6, v, 19, t["ink"]); w = max(5, bw * n / top)
        g.raw(f'<path d="M{bx} {y-8}h{w-4:.1f}q4 0 4 4v8q0 4-4 4h-{w-4:.1f}z" fill="{t["accent"]}"/>')
        g.text(bx + w + 9, y + 6, str(n), 19, t["mute"])
    g.save(OUT / f"charts-{name}.svg")


# The banner shows a real search, so the numbers in it are the ones the page gives.
QUERY = "memory"
HITS = [p for p in P if QUERY in " ".join([p["t"], p["a"], p["v"], p["n"], SECS[p["s"]]]).lower()]
TOP = [p for p in HITS if QUERY in p["t"].lower() and p["n"] and p["c"] and SECS[p["s"]] == "Memory"
       and width(p["t"], 25, "Libertine", 700) < 690][:3]


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SITE, OUT)
    shutil.copy(ROOT / "assets" / "social-preview.png", OUT)
    (OUT / "papers.json").write_text(json.dumps(dict(sections=SECS, papers=P), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for name, t in THEMES.items():
        banner(name, t)
        charts(name, t)
    print(f"{len(P)} papers in {len(SECS)} sections -> {OUT}")


build()
