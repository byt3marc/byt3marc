"""Builds every animated SVG used by README.md into ./assets/dark and
./assets/light. The README picks one or the other with <picture>, so the
panels follow the reader's GitHub theme.

Run from the repo root:   python scripts/build_assets.py

Edit the data blocks (INFO, PROJECTS, SECTIONS), the THEMES colors, or
scripts/ascii_art.txt and re-run. Everything is plain SVG + CSS keyframes,
which is what GitHub allows inside a README: no scripts, no external fonts.
"""

import hashlib
import html
import re
from pathlib import Path
from types import SimpleNamespace
from typing import NamedTuple
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
README = HERE.parent / "README.md"
W = 760

MONO = ('ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,'
        '"Liberation Mono","DejaVu Sans Mono",monospace')

# Dark: off-white #f1ede6, tan #bba590, cream #f9ebc7 and sky blue #5ab1ef
# on GitHub's own near-black. Light: no background at all, just a border in
# that same near-black, with black text and portrait. (#1a73c7 is the blue
# deepened so it stays readable on a white page.)
THEMES = {
    "dark": dict(
        BG="#0d1117", EDGE="#30363d",
        INK="#f1ede6", DIM="#948a7b",
        KEY="#5ab1ef", VALUE="#f9ebc7",
        ART="#bba590", ART_HI="#f9ebc7",
        RULE="#1f4a70", LEAD="#2f6a9c",
        ACCENT="#f9ebc7",
        WELL="#1b4a73", WELL_EDGE="#2a6396", CELL_OFF="#173f63", CELL_ON="#f9ebc7",
        WIP="#5ab1ef", LIVE="#f9ebc7",
    ),
    "light": dict(
        BG="none", EDGE="#0d1117",
        INK="#0d1117", DIM="#59636e",
        KEY="#1a73c7", VALUE="#0d1117",
        ART="#0d1117", ART_HI="#1a73c7",
        RULE="#c3d3e3", LEAD="#9fb6cd",
        ACCENT="#0d1117",
        WELL="none", WELL_EDGE="#0d1117", CELL_OFF="#dbe7f3", CELL_ON="#1a73c7",
        WIP="#1a73c7", LIVE="#0d1117",
    ),
}
C = SimpleNamespace(**THEMES["dark"])  # the theme being built

BASE_CSS = f"""
text{{font-family:{MONO}}}
.b{{font-weight:700}}
@keyframes blink{{0%,49%{{fill-opacity:1}}50%,100%{{fill-opacity:0}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
.cur{{animation:blink 1.1s step-end infinite}}
.pulse{{animation:pulse 2.2s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def svg(h, body, css="", title="", w=W, rx=12):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img">\n'
        f"<title>{escape(title)}</title>\n"
        f"<style>{BASE_CSS}{css}</style>\n"
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" '
        f'fill="{C.BG}" stroke="{C.EDGE}"/>\n'
        f"{body}\n</svg>\n"
    )


def mono(x, y, s, fill, size, bold=False, extra=""):
    """Text locked to a character grid (0.6em per glyph) whatever font the
    viewer has, so columns and dotted leaders line up everywhere."""
    s_xml = escape(s).replace(" ", " ")
    cls = ' class="b"' if bold else ""
    return (f'<text{cls} x="{x:.1f}" y="{y}" font-size="{size}" fill="{fill}" '
            f'textLength="{len(s) * size * 0.6:.1f}" lengthAdjust="spacing"{extra}>{s_xml}</text>')


# --------------------------------------------------------------------------
# The card: neofetch-style. ASCII portrait on the left, facts on the right.
# --------------------------------------------------------------------------

USER, HOST = "marce", "byt3marc"

# A string is a section rule, a tuple is a "key: ..... value" line,
# None is a blank line. Keep key + value under ~50 characters.
INFO = [
    ("OS", "Windows 11, Kali Linux, Android"),
    ("Host", "UTEC, Lima, Perú"),
    ("Kernel", "Cybersecurity student"),
    ("IDE", "VS Code"),
    None,
    ("Languages.Code", "Python, TypeScript, JS, C++, Java"),
    ("Languages.Markup", "HTML, CSS"),
    ("Languages.Real", "Spanish, English"),
    None,
    "Learning",
    ("Learning.Networks", "TCP/IP, DNS, HTTP"),
    ("Learning.Web", "OWASP Top 10"),
    ("Learning.Tools", "Kali, Burp Suite, Wireshark, Nmap"),
    ("Learning.Practice", "CTFs, Python automation"),
    None,
    "Projects",
    ("Projects.Mobile", "PocketAnt, watch-AI"),
    ("Projects.Tools", "BMC-Setup, MRC-Launcher"),
    ("Projects.Web", "Emulator-GBA"),
    None,
    "Contact",
    ("Email", "marcelo.revilla@utec.edu.pe"),
    ("Discord", "MarC(byt3marc)"),
    ("GitHub", "byt3marc"),
]


def neofetch():
    size, lh = 11.67, 16
    cw = size * 0.6
    art = (HERE / "ascii_art.txt").read_text(encoding="utf-8").splitlines()
    while art and not art[0].strip():
        art.pop(0)
    art_cols, info_cols = 42, 58
    ax = 18
    ix = ax + (art_cols + 3) * cw
    right = ix + info_cols * cw
    lines = 1 + len(INFO)
    y0 = 36
    height = y0 + (lines - 1) * lh + 24
    art_y = y0 + ((lines - len(art)) // 2) * lh

    css = f"""
@keyframes on{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes wave{{0%,7%,100%{{fill:{C.ART}}}3.5%{{fill:{C.ART_HI}}}}}
.ln{{animation:on .45s ease-out both}}
.art{{animation:on .45s ease-out both,wave 9s linear infinite}}
"""
    p = []
    for r, row in enumerate(art):
        if not row.strip():
            continue
        p.append(mono(ax, art_y + r * lh, row, C.ART, size,
                      extra=f' class="art" style="animation-delay:{0.15 + r * 0.06:.2f}s,{3.5 + r * 0.1:.2f}s"'))

    def rule(x, y):
        return f'<path d="M{x:.1f} {y - 4}H{right:.1f}" stroke="{C.RULE}"/>'

    def line(i, parts):
        return f'<g class="ln" style="animation-delay:{0.15 + i * 0.06:.2f}s">{"".join(parts)}</g>'

    y = y0
    head = f"{USER}@{HOST}"
    p.append(line(0, [
        mono(ix, y, USER, C.KEY, size, bold=True),
        mono(ix + len(USER) * cw, y, "@", C.DIM, size),
        mono(ix + (len(USER) + 1) * cw, y, HOST, C.KEY, size, bold=True),
        rule(ix + (len(head) + 1) * cw, y),
    ]))
    for i, item in enumerate(INFO, start=1):
        y = y0 + i * lh
        if item is None:
            continue
        if isinstance(item, str):
            p.append(line(i, [
                mono(ix, y, "-", C.DIM, size),
                mono(ix + 2 * cw, y, item, C.INK, size, bold=True),
                rule(ix + (len(item) + 3) * cw, y),
            ]))
            continue
        key, value = item
        dots = info_cols - (2 + len(key) + 1 + 1) - (len(value) + 1)
        assert dots >= 3, f"line too long for the card: {key}"
        p.append(line(i, [
            mono(ix, y, ".", C.LEAD, size),
            mono(ix + 2 * cw, y, key + ":", C.KEY, size),
            mono(ix + (2 + len(key) + 2) * cw, y, "." * dots, C.LEAD, size),
            mono(right - len(value) * cw, y, value, C.VALUE, size),
        ]))
    return svg(height, "\n".join(p), css, f"{head}: profile card in the style of neofetch")


# --------------------------------------------------------------------------
# Section rules ("- Projects ------") and the closing prompt
# --------------------------------------------------------------------------

SECTIONS = [  # (file, title)
    ("s-projects", "Projects"),
    ("s-certificates", "Certificates"),
    ("s-contact", "Contact"),
]


def section(title):
    size = 15
    cw = size * 0.6
    start, end = 20 + (len(title) + 3) * cw, 740
    span = end - start
    css = (f"@keyframes run{{from{{stroke-dashoffset:{span + 18:.0f}}}to{{stroke-dashoffset:0}}}}"
           f".spark{{stroke-dasharray:18 {span:.0f};animation:run 5s linear infinite}}")
    body = "\n".join([
        mono(20, 26, "-", C.KEY, size, bold=True),
        mono(20 + 2 * cw, 26, title, C.INK, size, bold=True),
        f'<path d="M{start:.1f} 21.5H{end}" stroke="{C.RULE}"/>',
        f'<path class="spark" d="M{start:.1f} 21.5H{end}" stroke="{C.ACCENT}" '
        f'stroke-width="1.5" stroke-linecap="round"/>',
    ])
    return svg(42, body, css, title)


def footer():
    size = 15
    cw = size * 0.6
    head = f"{USER}@{HOST}"
    body = "\n".join([
        mono(20, 26, head, C.KEY, size, bold=True),
        mono(20 + len(head) * cw, 26, ":~$", C.DIM, size),
        mono(20 + (len(head) + 4) * cw, 26, "exit", C.INK, size),
        f'<rect class="cur" x="{20 + (len(head) + 9) * cw:.1f}" y="13" width="{cw:.1f}" '
        f'height="17" fill="{C.ACCENT}"/>',
    ])
    return svg(42, body, "", "End of file")


# --------------------------------------------------------------------------
# Project cards: dot-matrix icon, "name ....... status", two lines, stack
# --------------------------------------------------------------------------

def cells(rows, order):
    """Lit cells of an 8x8 icon, sorted by the order they should draw in."""
    lit = [(c, r) for r, row in enumerate(rows) for c, bit in enumerate(row) if bit == "#"]
    return sorted(lit, key=order)


ICONS = {
    # three bars, each growing from the baseline
    "bars": cells(["........", "...##...", "...##...", "...##.##",
                   "...##.##", "##.##.##", "##.##.##", "##.##.##"],
                  lambda p: (p[0] // 3, -p[1], p[0])),
    # play
    "play": cells(["........", ".##.....", ".####...", ".######.",
                   ".######.", ".####...", ".##.....", "........"],
                  lambda p: (p[0], p[1])),
    # two nodes joined by a bridge deck, drawn left to right
    "bridge": cells(["........", "........", "##....##", "##....##",
                     "########", "........", "........", "........"],
                    lambda p: (p[0], p[1])),
    # d-pad and two buttons
    "pad": cells(["........", "..#.....", "..#....#", "#####...",
                  "..#...#.", "..#.....", "........", "........"],
                 lambda p: (p[0] > 4, abs(p[0] - 2) + abs(p[1] - 3), p[1], p[0])),
    # smartwatch: strap columns above and below a case
    "watch": cells(["...##...", "...##...", ".######.", ".#....#.",
                    ".#....#.", ".######.", "...##...", "...##..."],
                   lambda p: (p[1], p[0])),
    # knight-ish chess piece: head, body, base
    "chess": cells(["........", "..###...", "..###...", "...#....",
                    "..###...", ".#####..", ".#####..", "........"],
                   lambda p: (p[1], p[0])),
    # hash sign for "numbers into words"
    "hash": cells([".#..#...", ".#..#...", "######..", ".#..#...",
                   "######..", ".#..#...", ".#..#...", "........"],
                  lambda p: (p[1], p[0])),
    # calculator: display bar over a 2x2 button pad
    "calc": cells(["........", ".#####..", ".#####..", ".#...#..",
                   ".##.##..", ".##.##..", ".#####..", "........"],
                  lambda p: (p[1], p[0])),
    # isometric cube silhouette with the front edge
    "cube": cells(["..####..", ".#....#.", "#..##..#", "#..##..#",
                   ".#.##.#.", "..####..", "........", "........"],
                  lambda p: (p[1], p[0])),
    # wireframe box: two offset squares joined at the corners
    "box3d": cells([".#####..", ".#...#..", ".#...#..", ".######.",
                    "..#...#.", "..#...#.", "..#####.", "........"],
                   lambda p: (p[1], p[0])),
    # globe: circle with a meridian and an equator
    "globe": cells(["..####..", ".#....#.", "#..#...#", "#.####.#",
                    "#..#...#", ".#....#.", "..####..", "........"],
                   lambda p: (p[1], p[0])),
}

# status kind: "active"/"wip" (pulsing dot), "live" (solid dot), "done" (dim
# solid dot), "archived" (hollow ring), "private" (hollow square)
class Project(NamedTuple):
    slug: str        # asset file name, without .svg
    title: str
    icon: str        # key into ICONS
    status: str
    kind: str
    line1: str
    line2: str
    stack: str
    url: str | None  # None = private repo, not linked in the README


PROJECTS = [
    Project("p-pocketant", "PocketAnt", "bars", "active", "active",
            "Expense tracker for small daily spends.",
            "Charts, recurring charges, on-device AI.",
            "typescript · react native · expo · gemma",
            "https://github.com/byt3marc/PocketAnt"),
    Project("p-bmc-setup", "BMC-Setup", "bridge", "active", "active",
            "Shared-memory MCP bridge (.agent/) for",
            "multi-agent workflows across editors.",
            "typescript · node · mcp",
            "https://github.com/byt3marc/BMC-Setup"),
    Project("p-emulator-gba", "Emulator-GBA", "pad", "live", "live",
            "A web page that plays Game Boy Advance ROMs",
            "in the browser. Nothing to install.",
            "html · runs client-side",
            "https://github.com/byt3marc/Emulator-GBA"),
    Project("p-mrc-launcher", "MRC-Launcher", "play", "archived", "archived",
            "A lightweight Minecraft launcher: pick a",
            "version, manage your skin and name, play.",
            "python · customtkinter",
            "https://github.com/byt3marc/MRC-Launcher"),
    Project("p-ajedrez", "ajedrez-mediocre", "chess", "archived", "archived",
            "Chess in C++ with a class per piece,",
            "built for a UTEC course.",
            "c++",
            "https://github.com/byt3marc/ajedrez-mediocre"),
    Project("p-lectura-numeros", "Lectura-de-numeros", "hash", "archived", "archived",
            "Reads a number and writes it out",
            "in words.",
            "python",
            "https://github.com/byt3marc/Lectura-de-numeros"),
    Project("p-calculadora", "Calculadora", "calc", "archived", "archived",
            "A calculator, and my first weekly project:",
            "built to practise styling.",
            "html · css · js",
            "https://github.com/byt3marc/Calculadora"),
    Project("p-watch-ai", "watch-AI", "watch", "private", "private",
            "Sends text answers to your questions",
            "straight to your smartwatch.",
            "ai · smartwatch",
            None),
    Project("p-brossard-plugin", "brossard_plugin", "cube", "private", "private",
            "Minecraft server plugin.",
            "Private repo.",
            "java",
            None),
    Project("p-img-to-3d", "img-to-3d", "box3d", "private", "private",
            "Turning images into 3D models.",
            "Private repo.",
            "python",
            None),
    Project("p-proyecto-web", "Proyecto_web", "globe", "private", "private",
            "Web project.",
            "Private repo.",
            "css",
            None),
]


CARD_W, CARD_H = 372, 148  # 2.51:1 tile; two cards + a 16px gutter span the 760px panels


def card(title, icon, status, kind, line1, line2, stack):
    assert len(stack) <= 48, f"stack too long: {title!r}"
    assert len(line1) <= 48 and len(line2) <= 48, f"description too long: {title!r}"
    lit = ICONS[icon]
    css = ("@keyframes cell{0%{opacity:0}3%,82%{opacity:1}88%,100%{opacity:0}}"
           ".c{animation:cell 7s linear infinite backwards}")
    ix, iy, pitch = 19, 19, 5
    p = [
        f'<defs><pattern id="m" x="{ix}" y="{iy}" width="{pitch}" height="{pitch}" '
        f'patternUnits="userSpaceOnUse"><rect x="0.5" y="0.5" width="4" height="4" rx="0.8" '
        f'fill="{C.CELL_OFF}"/></pattern></defs>',
        f'<rect x="14.5" y="14.5" width="49" height="49" rx="7" fill="{C.WELL}" stroke="{C.WELL_EDGE}"/>',
        f'<rect x="{ix}" y="{iy}" width="40" height="40" fill="url(#m)"/>',
    ]
    for n, (c, r) in enumerate(lit):
        p.append(f'<rect class="c" style="animation-delay:{n * 0.05:.2f}s" '
                 f'x="{ix + c * pitch + 0.5}" y="{iy + r * pitch + 0.5}" '
                 f'width="4" height="4" rx="0.8" fill="{C.CELL_ON}"/>')

    if kind in ("active", "wip"):
        dot = f'<circle class="pulse" cx="354" cy="29.5" r="3.5" fill="{C.WIP}"/>'
        status_color = C.VALUE
    elif kind == "live":
        dot = f'<circle cx="354" cy="29.5" r="3.5" fill="{C.LIVE}"/>'
        status_color = C.VALUE
    elif kind == "done":
        dot = f'<circle cx="354" cy="29.5" r="3.5" fill="{C.DIM}"/>'
        status_color = C.DIM
    elif kind == "archived":
        dot = (f'<circle cx="354" cy="29.5" r="3.5" fill="none" '
               f'stroke="{C.DIM}" stroke-width="1.4"/>')
        status_color = C.DIM
    elif kind == "private":
        dot = (f'<rect x="351" y="26.5" width="6" height="6" rx="1" fill="none" '
               f'stroke="{C.DIM}" stroke-width="1.3"/>')
        status_color = C.DIM
    else:
        raise ValueError(f"unknown status kind: {kind!r}")

    title_end = 74 + len(title) * 15 * 0.6
    status_x = 345 - len(status) * 11 * 0.6
    assert status_x - title_end >= 12, f"header too wide: {title!r} + {status!r}"
    header = []
    if status_x - title_end >= 18:
        header.append(f'<path d="M{title_end + 8:.1f} 30.5H{status_x - 8:.1f}" stroke="{C.LEAD}" '
                      f'stroke-width="1.3" stroke-linecap="round" stroke-dasharray=".1 5.5"/>')
    header += [
        mono(74, 34, title, C.KEY, 15, bold=True),
        mono(status_x, 34, status, status_color, 11),
        dot,
        f'<path d="M74 50H356" stroke="{C.RULE}" stroke-width="1"/>',
    ]
    p += header + [
        f'<text x="16" y="88" font-size="12.5" fill="{C.INK}">{escape(line1)}</text>',
        f'<text x="16" y="107" font-size="12.5" fill="{C.INK}">{escape(line2)}</text>',
        f'<text x="16" y="132" font-size="11.5" fill="{C.DIM}">{escape(stack)}</text>',
    ]
    return svg(CARD_H, "\n".join(p), css, f"{title}: {line1} {line2}", w=CARD_W, rx=10)


def build(theme):
    global C
    C = SimpleNamespace(**THEMES[theme])
    out = OUT / theme
    out.mkdir(parents=True, exist_ok=True)
    files = {"card": neofetch(), "footer": footer()}
    files.update({name: section(title) for name, title in SECTIONS})
    files.update({p.slug: card(p.title, p.icon, p.status, p.kind,
                               p.line1, p.line2, p.stack) for p in PROJECTS})
    for name, content in files.items():
        (out / f"{name}.svg").write_text(content, encoding="utf-8", newline="\n")
    for stale in out.glob("*.svg"):
        if stale.stem not in files:
            stale.unlink()
    print(f"  assets/{theme}/  {len(files)} files, "
          f"{sum(len(c) for c in files.values()) / 1024:.0f} KB")
    return files


# --------------------------------------------------------------------------
# README grid: the project cards are generated into README.md between the
# <!-- PROJECTS:START --> / <!-- PROJECTS:END --> markers.
# --------------------------------------------------------------------------

PROJECTS_MD_START = "<!-- PROJECTS:START -->"
PROJECTS_MD_END = "<!-- PROJECTS:END -->"


def render_projects_md():
    """The projects grid: pairs of cards in <p>, linked unless private."""
    blocks = []
    for i in range(0, len(PROJECTS), 2):
        cards = []
        for p in PROJECTS[i:i + 2]:
            alt = html.escape(f"{p.title}, {p.status}. {p.line1} {p.line2} {p.stack}.",
                              quote=True)
            img = (f'<picture>'
                   f'<source media="(prefers-color-scheme: dark)" srcset="./assets/dark/{p.slug}.svg"/>'
                   f'<source media="(prefers-color-scheme: light)" srcset="./assets/light/{p.slug}.svg"/>'
                   f'<img src="./assets/dark/{p.slug}.svg" width="49%" alt="{alt}"/></picture>')
            cards.append(f'<a href="{p.url}">{img}</a>' if p.url is not None else img)
        blocks.append("<p>\n" + "\n".join(cards) + "\n</p>")
    return "\n".join(blocks)


def sync_readme(hashes):
    """Swap the grid between the markers in README.md, keeping the markers,
    then pin ?v=<hash> on every generated SVG URL: GitHub's Camo CDN caches
    by URL, so only a changed query string forces it to fetch new bytes."""
    text = README.read_text(encoding="utf-8")
    if PROJECTS_MD_START not in text or PROJECTS_MD_END not in text:
        raise ValueError(f"README.md is missing {PROJECTS_MD_START} or {PROJECTS_MD_END}")
    head, rest = text.split(PROJECTS_MD_START, 1)
    grid, tail = rest.split(PROJECTS_MD_END, 1)
    new = f"{head}{PROJECTS_MD_START}\n{render_projects_md()}\n{PROJECTS_MD_END}{tail}"
    updated = re.sub(
        r"(\./assets/(?:dark|light)/([a-z0-9-]+)\.svg)(?:\?v=[0-9a-f]+)?",
        lambda m: f"{m.group(1)}?v={hashes[m.group(2)]}" if m.group(2) in hashes else m.group(0),
        new,
    )
    if updated != text:
        README.write_text(updated, encoding="utf-8", newline="\n")
        print("  README.md  projects grid synced")
    else:
        print("  README.md  projects grid up to date")


if __name__ == "__main__":
    print("Building README assets:")
    built = {theme: build(theme) for theme in THEMES}
    # One content hash per SVG stem (both themes combined): deterministic,
    # so ?v= only changes when the SVG bytes actually change.
    hashes = {
        stem: hashlib.sha256(
            (built["dark"][stem] + built["light"][stem]).encode("utf-8")
        ).hexdigest()[:8]
        for stem in built["dark"]
    }
    sync_readme(hashes)
