"""Draws the README artwork (hero banner and link buttons) as self-contained SVG files.

GitHub shows an SVG as a plain image, so it cannot load web fonts: every letter is drawn as an outline.
Run: python3 scripts/build-art.py path/to/Nunito[wght].ttf   (needs: pip install fonttools)
"""
import math
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / 'assets'
INK, TEXT, TEXT2, LIME, LIME_INK, BLUE = '#0b0d10', '#eef1f5', '#c3cad5', '#bdff00', '#142000', '#3992ff'
FONTS = {w: instantiateVariableFont(TTFont(sys.argv[1]), {'wght': w}) for w in (600, 800)}


def text(string, x, y, size, weight=600):
    """Outlines of a string: (list of path data, one per letter; width)."""
    font = FONTS[weight]
    glyphs, cmap, scale = font.getGlyphSet(), font.getBestCmap(), size / font['head'].unitsPerEm
    paths, start = [], x
    for char in string:
        glyph = glyphs[cmap[ord(char)]]
        pen = SVGPathPen(glyphs, ntos=lambda n: f'{n:.1f}'.rstrip('0').rstrip('.'))
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        if pen.getCommands():
            paths.append(pen.getCommands())
        x += glyph.width * scale
    return paths, x - start


def attractor(cx, cy, size, frames=7, points=1700):
    """The Lorenz curve from the portfolio, seen from angles that sway from left to right (played back and forth)."""
    x, y, z, dt, curve = 0.1, 0.0, 20.0, 0.004, []
    for i in range(1500 + points * 5):
        x, y, z = x + 10 * (y - x) * dt, y + (x * (28 - z) - y) * dt, z + (x * y - 8 / 3 * z) * dt
        if i >= 1500 and (i - 1500) % 5 == 0:
            curve.append((x, y, z - 25))
    views = []
    for f in range(frames):
        a = math.radians(-38 - 32 * math.cos(math.pi * f / (frames - 1)))
        views.append('M' + ' '.join(
            f'{cx + (px * math.cos(a) - py * math.sin(a)) * size:.1f} {cy - pz * size:.1f}' for px, py, pz in curve))
    return views


def hero(name, width, height, lines, title, body, curve, veil):
    views = attractor(*curve)
    turn = ''.join(f'{100 * i / (len(views) - 1):.2f}%{{d:path("{v}")}}' for i, v in enumerate(views))
    letters, order = [], 0
    for string, x, y in lines:
        for d in text(string, x, y, title, 800)[0]:
            letters.append(f'<path class="l" style="animation-delay:{0.15 + order * 0.045:.2f}s" d="{d}"/>')
            order += 1
    soft = []
    for i, (string, x, y, size, weight, fill) in enumerate(body):
        soft.append(f'<path class="s" style="animation-delay:{0.85 + i * 0.14:.2f}s" fill="{fill}" d="{"".join(text(string, x, y, size, weight)[0])}"/>')
    dot_x, dot_y = body[-1][1] - 20, body[-1][2] - body[-1][3] * 0.34
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Nguyễn Nhật Bằng, AI Engineer">
<style>
#k{{animation:turn 18s linear infinite alternate}}
.a{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
.p{{stroke-dasharray:.1 8.9;animation:flow 1.5s linear infinite}}
.c{{stroke:{LIME};stroke-dasharray:180 9820;animation:run 26s linear infinite}}
.c2{{animation-delay:-13s}}
.l,.s{{animation:rise .95s cubic-bezier(.16,1,.3,1) both}}
.b{{animation:rise .95s 1.27s both,beat 2.6s 2.3s ease-in-out infinite}}
@keyframes turn{{{turn}}}
@keyframes flow{{to{{stroke-dashoffset:-9}}}}
@keyframes run{{to{{stroke-dashoffset:-10000}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(34px)}}}}
@keyframes beat{{50%{{opacity:.35}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<path id="k" pathLength="10000" d="{views[0]}"/>
<clipPath id="r"><rect width="{width}" height="{height}" rx="28"/></clipPath>
<radialGradient id="g1" cx=".82" cy=".1" r=".75"><stop stop-color="{BLUE}" stop-opacity=".3"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx=".62" cy="1.1" r=".6"><stop stop-color="{LIME}" stop-opacity=".13"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
<linearGradient id="v" {veil}><stop stop-color="{INK}" stop-opacity=".96"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#r)">
<rect width="{width}" height="{height}" fill="{INK}"/>
<rect width="{width}" height="{height}" fill="url(#g1)"/>
<rect width="{width}" height="{height}" fill="url(#g2)"/>
<use href="#k" class="a" stroke="{BLUE}" stroke-opacity=".3"/>
<use href="#k" class="a p" stroke="#a8c8ff" stroke-opacity=".85" stroke-width="2.2"/>
<use href="#k" class="a c" stroke-opacity=".22" stroke-width="10"/>
<use href="#k" class="a c" stroke-width="3"/>
<use href="#k" class="a c c2" stroke-opacity=".22" stroke-width="10"/>
<use href="#k" class="a c c2" stroke-width="3"/>
<rect width="{width}" height="{height}" fill="url(#v)"/>
<g fill="{TEXT}">{"".join(letters)}</g>
{"".join(soft)}
<circle class="b" cx="{dot_x}" cy="{dot_y:.1f}" r="6" fill="{LIME}"/>
</g>
<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="27.25" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="1.5"/>
</svg>
'''
    (OUT / name).write_text(svg)


def button(name, label, primary=False):
    size, height, pad = 17, 44, 22
    width = round(text(label, 0, 0, size, 800)[1] + pad * 2)
    fill, ink, line = (LIME, LIME_INK, LIME) if primary else ('#181d25', TEXT, '#3a4350')
    d = ''.join(text(label, pad, 28, size, 800)[0])
    (OUT / f'btn-{name}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="21" fill="{fill}" stroke="{line}"/><path fill="{ink}" d="{d}"/></svg>\n')


ROLE, STATUS = 'AI Engineer', 'Available for new opportunities'
hero('hero.svg', 1280, 460, [('Nguyễn', 64, 150), ('Nhật Bằng', 64, 256)], 106,
     [(ROLE, 68, 338, 36, 800, LIME), ('LLM systems, computer vision, speech and FastAPI services', 68, 378, 22, 600, TEXT2), (STATUS, 94, 416, 21, 600, TEXT2)],
     (960, 236, 9.6), 'x1=".36" x2=".6"')
hero('hero-mobile.svg', 720, 800, [('Nguyễn', 48, 476), ('Nhật Bằng', 48, 592)], 116,
     [(ROLE, 52, 678, 46, 800, LIME), (STATUS, 84, 742, 33, 600, TEXT2)],
     (360, 215, 8.2), 'x1="0" x2="0" y1=".6" y2=".4"')
button('portfolio', 'View portfolio', True)
button('cv', 'CV (PDF)')
button('linkedin', 'LinkedIn')
button('email', 'Email')
