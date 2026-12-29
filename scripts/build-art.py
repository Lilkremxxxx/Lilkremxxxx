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
STEP, PERIOD = 22, 1012  # gap between dots and length of one wave, in px of the nearest row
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


def wave(width, top, bottom, rise, rows=26):
    """A field of dots in perspective. Each row slides by one full wave, so the loop has no visible seam."""
    turn, out = 2 * math.pi, []
    for r in range(rows):
        depth = r / (rows - 1)                       # 0 = horizon, 1 = nearest row
        scale = 0.3 + 0.7 * depth ** 1.5
        y = top + (bottom - top) * (scale - 0.3) / 0.7
        z = 3.4 / scale
        half = width / 2 / scale
        dots = []
        for i in range(math.floor(-half / STEP) - 1, math.ceil((half + PERIOD) / STEP) + 2):
            u = turn * i * STEP / PERIOD
            height = 0.55 * math.sin(u + z * 0.9) + 0.3 * math.sin(2 * u - z * 1.3) + 0.15 * math.sin(3 * u + z * 2.1)
            dots.append(f'M{i * STEP} {-height * rise:.0f}h.01')
        out.append(f'<g transform="translate({width / 2} {y:.1f}) scale({scale:.3f})" opacity="{0.5 + 0.5 * depth:.2f}">'
                   f'<g class="u" style="animation-delay:{-depth * 9:.2f}s"><path class="w" d="{"".join(dots)}"/></g></g>')
    return ''.join(out)


def hero(name, width, height, lines, title, body, field, veil):
    rise = field[2]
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
.w{{fill:none;stroke:url(#h);stroke-width:6.6;stroke-linecap:round;animation:slide 26s linear infinite}}
.u{{animation:swell 4.5s ease-in-out infinite alternate}}
.l,.s{{animation:rise .95s cubic-bezier(.16,1,.3,1) both}}
.b{{animation:rise .95s 1.27s both,beat 2.6s 2.3s ease-in-out infinite}}
@keyframes slide{{to{{transform:translateX(-{PERIOD}px)}}}}
@keyframes swell{{from{{transform:translateY(-16px)}}to{{transform:translateY(16px)}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(34px)}}}}
@keyframes beat{{50%{{opacity:.35}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<linearGradient id="h" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{-rise}" y2="{rise}"><stop offset=".08" stop-color="{LIME}"/><stop offset=".45" stop-color="#5aa8ff"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".5"/></linearGradient>
<clipPath id="r"><rect width="{width}" height="{height}" rx="28"/></clipPath>
<radialGradient id="g1" cx=".82" cy=".1" r=".75"><stop stop-color="{BLUE}" stop-opacity=".3"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx=".62" cy="1.1" r=".6"><stop stop-color="{LIME}" stop-opacity=".13"/><stop offset="1" stop-color="{LIME}" stop-opacity="0"/></radialGradient>
<linearGradient id="v" {veil}><stop stop-color="{INK}" stop-opacity=".96"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>
</defs>
<g clip-path="url(#r)">
<rect width="{width}" height="{height}" fill="{INK}"/>
<rect width="{width}" height="{height}" fill="url(#g1)"/>
<rect width="{width}" height="{height}" fill="url(#g2)"/>
{wave(width, *field)}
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
     (150, 440, 92), 'x1=".42" x2=".72"')
hero('hero-mobile.svg', 720, 800, [('Nguyễn', 48, 476), ('Nhật Bằng', 48, 592)], 116,
     [(ROLE, 52, 678, 46, 800, LIME), (STATUS, 84, 742, 33, 600, TEXT2)],
     (120, 400, 88), 'x1="0" x2="0" y1=".6" y2=".4"')
button('portfolio', 'View portfolio', True)
button('cv', 'CV (PDF)')
button('linkedin', 'LinkedIn')
button('email', 'Email')
