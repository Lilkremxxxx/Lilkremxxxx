"""The portfolio's colours, and Nunito text drawn as outlines (an SVG shown by GitHub cannot load web fonts)."""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

INK, TEXT, TEXT2, ACCENT, ACCENT_INK, BLUE = '#0b0d10', '#eef1f5', '#c3cad5', '#9fd0ee', '#0f2a3f', '#3992ff'
FONT = Path(__file__).with_name('Nunito.ttf')
FONTS = {w: instantiateVariableFont(TTFont(FONT), {'wght': w}) for w in (600, 800)}
FONTS |= {k: instantiateVariableFont(TTFont(FONT.with_name('Vollkorn.ttf')), {'wght': w}) for k, w in (('bold', 700), ('medium', 500))}  # the banner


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


def path(string, x, y, size, weight=600, fill=TEXT2, anchor='start'):
    """A string as one <path>; anchor 'end' makes x its right edge."""
    if anchor == 'end':
        x -= text(string, 0, 0, size, weight)[1]
    return f'<path fill="{fill}" d="{"".join(text(string, x, y, size, weight)[0])}"/>'


def panel(width, height, label, style, defs, body):
    """The dark rounded card every picture in the README sits on."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{label}">
<style>{style}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><radialGradient id="g" cx=".9" cy="0" r=".9"><stop stop-color="{BLUE}" stop-opacity=".2"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>{defs}</defs>
<rect width="{width}" height="{height}" rx="28" fill="{INK}"/><rect width="{width}" height="{height}" rx="28" fill="url(#g)"/>
{body}
<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="27.25" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="1.5"/>
</svg>
'''
