#!/usr/bin/env python3
"""Generates the README's SVGs. Edit INFO / PROMPTS, then: python3 assets/generate.py"""
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
GREEN, PURPLE, TEXT, BG = "#68fc1f", "#a45cff", "#c9d1d9", "#050805"
FONT = "ui-monospace,'JetBrains Mono','DejaVu Sans Mono',Menlo,Consolas,monospace"

INFO = [
    ("OS", "Arch Linux"),
    ("Uptime", "10+ years, self-taught"),
    ("Role", "Professional Tinkerer"),
    ("Stack", "JS, TS, Node.js, MongoDB"),
    ("Work", "PowerApps, Power Automate"),
    ("Hardware", "ESP32, Cardputer, HackBerry Pi"),
    ("Running", "kvxputer, siteXplorer"),
    ("Idle", "gaming, analog photography"),
]

# file name -> command
PROMPTS = {
    "whoami": "whoami",
    "active": "systemctl status --active",
    "projects": "ls -l ~/projects",
    "links": "cat ~/.links",
    "stats": "journalctl -xe",
    "systems": "uname -a",
    "stack": "pacman -Q",
    "creative": "ls /usr/share/pixmaps",
    "exit": "exit",
}


def text(x, y, s, fill, size, width=None, extra=""):
    # textLength pins the width, so alignment survives whatever font the viewer has
    fit = f' textLength="{width:.1f}" lengthAdjust="spacingAndGlyphs"' if width else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}"{fit}'
            f' xml:space="preserve" {extra}>{escape(s)}</text>')


def rain(w, h):
    rnd = random.Random(17)
    glyphs = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホ0123456789"
    out = []
    for x in range(8, w, 20):
        n = rnd.randint(8, 18)
        dur = rnd.uniform(6, 14)
        spans = "".join(
            f'<tspan x="{x}" dy="15" fill-opacity="{(i + 1) / n:.2f}"'
            f'{" fill=%s" % chr(34) + "#d8ffc4" + chr(34) if i == n - 1 else ""}>{rnd.choice(glyphs)}</tspan>'
            for i in range(n))
        out.append(f'<text class="r" y="{-15 * n - 15}" style="animation-duration:{dur:.1f}s;'
                   f'animation-delay:-{rnd.uniform(0, dur):.1f}s">{spans}</text>')
    return f'<g fill="{GREEN}" font-size="13" opacity=".3">{"".join(out)}</g>'


def header():
    w, h = 900, 400
    p = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" role="img" aria-label="kvx17 terminal running neofetch">
<style>
.r{{animation:fall 10s linear infinite}}
.l{{animation:show .01s both}}
.c{{animation:blink 1.1s steps(1) infinite}}
@keyframes fall{{to{{transform:translateY({h + 320}px)}}}}
@keyframes show{{from{{opacity:0}}}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.r,.l,.c{{animation:none}}}}
</style>
<clipPath id="k"><rect width="{w}" height="{h}" rx="4"/></clipPath>
<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{BG}"/>''',
         rain(w, h),
         f'<rect width="{w}" height="28" fill="#10180f"/>',
         # Linux-style window buttons on the right: minimise, maximise, close
         f'<path d="M{w - 78} 18h10M{w - 50} 9h10v10h-10zM{w - 22} 9l10 10m0-10l-10 10" '
         f'fill="none" stroke="{GREEN}" stroke-width="1.5"/>',
         # terminal icon on the left
         f'<rect x="12" y="7" width="18" height="14" rx="2" fill="{BG}" stroke="{GREEN}"/>'
         f'<path d="M16 11l3 3-3 3M21 17h5" fill="none" stroke="{GREEN}" stroke-width="1.3"/>',
         f'<text x="{w / 2}" y="18" fill="#7d8b78" font-size="12" text-anchor="middle">root@arch: ~</text>']

    lines = (OUT / "computer.txt").read_text().splitlines()
    left = min(len(s) - len(s.lstrip()) for s in lines if s.strip())
    cw = 4.9
    for i, s in enumerate(lines):
        body = s.strip()
        if body:
            indent = len(s) - len(s.lstrip()) - left
            p.append(text(20 + indent * cw, 58 + i * 9, body, GREEN, 8, len(body) * cw))

    x, y, cw = 470, 92, 7.8
    rows = [text(x, y, "root", PURPLE, 13, 4 * cw, 'font-weight="bold"')
            + text(x + 4 * cw, y, "@kvx17", GREEN, 13, 6 * cw, 'font-weight="bold"'),
            text(x, y + 22, "-" * 10, TEXT, 13, 10 * cw)]
    for i, (k, v) in enumerate(INFO):
        yy = y + 46 + i * 23
        rows.append(text(x, yy, k, PURPLE, 13, len(k) * cw, 'font-weight="bold"')
                    + text(x + 11 * cw, yy, v, TEXT, 13, len(v) * cw))
    yy = y + 46 + len(INFO) * 23
    colours = ["#1c2b18", "#2f6b14", "#45a818", GREEN, "#b8ff94", "#3d1a66", "#6f35b8", PURPLE]
    rows.append("".join(f'<rect x="{x + i * 24}" y="{yy - 6}" width="24" height="14" fill="{c}"/>'
                        for i, c in enumerate(colours)))
    p += [f'<g class="l" style="animation-delay:{.3 + i * .15:.2f}s">{r}</g>' for i, r in enumerate(rows)]
    p.append(f'<rect class="c" x="{x}" y="{yy + 26}" width="8" height="16" fill="{GREEN}"/>')
    p.append(f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="4" fill="none" stroke="#2f6b14"/>')
    return "\n".join(p) + "</g></svg>\n"


def prompt(cmd):
    cw, y = 9.0, 22
    parts, x = [], 0
    for s, c, k in (("[", GREEN, "g"), ("root", PURPLE, "p"), ("@arch ~]# ", GREEN, "g"), (cmd, "#ffffff", "w")):
        # trailing space is skipped by some renderers when fitting, so measure without it
        parts.append(text(x, y, s.rstrip(), c, 15, len(s.rstrip()) * cw, f'class="{k}" font-weight="bold"'))
        x += len(s) * cw
    w = round(x + 24)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 34" width="{w}" height="34" '
            f'font-family="{FONT}" role="img" aria-label="{escape(cmd)}"><style>.c{{animation:b 1.1s steps(1) infinite}}'
            f'@keyframes b{{50%{{opacity:0}}}}@media (prefers-reduced-motion:reduce){{.c{{animation:none}}}}'
            # transparent background, so light theme needs darker text
            f'@media (prefers-color-scheme:light){{.g{{fill:#2a7d0c}}.p{{fill:#7a2fd0}}.w{{fill:#1f2328}}}}</style>'
            f'{"".join(parts)}<rect class="c g" x="{x + 4:.0f}" y="9" width="8" height="16" fill="{GREEN}"/></svg>\n')


(OUT / "header.svg").write_text(header())
for name, cmd in PROMPTS.items():
    (OUT / f"prompt-{name}.svg").write_text(prompt(cmd))
