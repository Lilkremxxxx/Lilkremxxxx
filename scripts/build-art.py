"""Draws the README artwork (hero banner, link buttons, toolbox) as self-contained SVG files.

Run: python3 scripts/build-art.py   (needs: pip install fonttools)
"""
import base64
import json
from pathlib import Path

from brand import LIME, LIME_INK, TEXT, panel, path, text

OUT = Path(__file__).resolve().parent.parent / 'assets'
ICONS = json.loads(Path(__file__).with_name('icons.json').read_text())  # logos: simple-icons (CC0), line icons: lucide (ISC)
PORTRAIT = 'data:image/webp;base64,' + base64.b64encode(Path(__file__).with_name('portrait.webp').read_bytes()).decode()
SAGE, PINE = '#a9bfb0', '#1d2a24'  # one calm colour that sits well on GitHub's dark and light pages


def hero(name, width, height, lines, portrait):
    """The name rises letter by letter, then the portrait comes up from the bottom edge and keeps swaying a little."""
    out, order = [], 0
    for string, x, y, size, weight in lines[:2]:
        for d in text(string, x, y, size, weight)[0]:
            out.append(f'<path class="l" style="animation-delay:{0.15 + order * 0.045:.2f}s" d="{d}"/>')
            order += 1
    for i, (string, x, y, size, weight) in enumerate(lines[2:]):
        out.append(f'<path class="l" style="animation-delay:{0.85 + i * 0.14:.2f}s" d="{"".join(text(string, x, y, size, weight)[0])}"/>')
    x, y, w, h = portrait
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="Nguyễn Nhật Bằng, AI Engineer">
<style>
.l{{animation:rise .95s cubic-bezier(.16,1,.3,1) both}}
.up{{animation:up 1.3s .35s cubic-bezier(.16,1,.3,1) both}}
.sway{{transform-origin:{x + w / 2}px {y + h}px;animation:sway 4.5s ease-in-out infinite alternate}}
@keyframes rise{{from{{opacity:0;transform:translateY(34px)}}}}
@keyframes up{{from{{transform:translateY({height - y}px)}}}}
@keyframes sway{{from{{transform:rotate(-1.4deg)}}to{{transform:rotate(1.4deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><clipPath id="r"><rect width="{width}" height="{height}" rx="28"/></clipPath></defs>
<g clip-path="url(#r)">
<rect width="{width}" height="{height}" fill="{SAGE}"/>
<g fill="{PINE}">{"".join(out)}</g>
<g class="up"><image class="sway" href="{PORTRAIT}" x="{x}" y="{y}" width="{w}" height="{h}"/></g>
</g>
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


TOOLBOX = {
    'Programming': [('Python', 'python', '#6aa9e0'), ('C++', 'cplusplus', '#5aa2e0'), ('SQL', 'sql', '#c792ea')],
    'AI/ML': [('PyTorch', 'pytorch', '#ff6a45'), ('Hugging Face Transformers', 'huggingface', '#ffd21e'), ('PEFT/LoRA', 'peft', '#bdff00'),
              ('Unsloth', 'unsloth', '#5fe0a0'), ('LightGBM', 'lightgbm', '#7ddc6a'), ('scikit-learn', 'scikitlearn', '#f7931e')],
    'LLM/Agents': [('RAG', 'rag', '#7fc8ff'), ('LangGraph', 'langgraph', '#7fc8ff'), ('AI Agents', 'agents', '#bdff00'),
                   ('Vector Search', 'vector', '#c792ea'), ('Prompt Engineering', 'prompt', '#ffb86b')],
    'Data/CV': [('Pandas', 'pandas', '#a08cff'), ('NumPy', 'numpy', '#6fb7ff'), ('Matplotlib', 'matplotlib', '#ffb86b'), ('MediaPipe', 'mediapipe', '#35c4d6')],
    'Backend/Tools': [('FastAPI', 'fastapi', '#1fc7b0'), ('PostgreSQL', 'postgresql', '#7f9cff'), ('ScyllaDB', 'scylladb', '#6cd5e7'),
                      ('Docker', 'docker', '#6b9bff'), ('Git', 'git', '#ff6547'), ('Linux', 'linux', '#fcc624'), ('n8n', 'n8n', '#ff7a9c')],
}


def toolbox(name, width, pad, size, column):
    """Groups of tools with their logos; a soft light passes over the chips. column = 0 puts the group name above its chips."""
    high, gap, y, out = round(size * 2.1), round(size * .55), pad, []
    for group, tools in TOOLBOX.items():
        out.append(path(group, pad, y + (high * .5 + size * .36 if column else size), size * 1.08, 800, TEXT))
        y += 0 if column else round(size * 1.75)
        x = left = pad + column
        for label, icon, color in tools:
            wide = round(text(label, 0, 0, size, 800)[1] + size * 2.75)
            if x + wide > width - pad:
                x, y = left, y + high + gap
            art, line = ICONS[icon][1], ICONS[icon][0] is None
            mark = (f'<g fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{art}</g>' if line
                    else f'<path fill="{color}" d="{art}"/>')
            box = f'x="{x}" y="{y}" width="{wide}" height="{high}" rx="{high / 2}"'
            out.append(f'<rect {box} fill="{color}" fill-opacity=".1" stroke="{color}" stroke-opacity=".4" stroke-width="1.5"/>'
                       f'<rect {box} class="g" style="animation-delay:{x / width * 2.2 + y / 900:.2f}s" fill="{color}" fill-opacity=".16" stroke="{color}" stroke-width="2"/>'
                       f'<g transform="translate({x + size * .75:.1f} {y + (high - size * 1.1) / 2:.1f}) scale({size * 1.1 / 24:.3f})">{mark}</g>'
                       + path(label, x + size * 2.15, y + high / 2 + size * .35, size, 800, TEXT))
            x += wide + gap
        y += high + round(size * (.95 if column else 1.5))
    height = y - round(size * (.95 if column else 1.5)) + pad
    names = '; '.join(f'{g}: ' + ', '.join(t[0] for t in ts) for g, ts in TOOLBOX.items())
    style = '.g{opacity:0;animation:glow 7s ease-in-out infinite}@keyframes glow{12%{opacity:1}30%,to{opacity:0}}'
    (OUT / name).write_text(panel(width, height, names, style, '', ''.join(out)))
    return names


ROLE, STATUS = 'AI Engineer', 'Available for new opportunities'
hero('hero.svg', 1280, 460, [('Nguyễn', 72, 160, 130, 'bold'), ('Nhật Bằng', 72, 296, 130, 'bold'), (ROLE, 76, 366, 36, 'bold'), (STATUS, 76, 412, 29, 'medium')],
     (826, 14, 378, 470))
hero('hero-mobile.svg', 720, 860, [('Nguyễn', 46, 142, 122, 'bold'), ('Nhật Bằng', 46, 270, 122, 'bold'), (ROLE, 50, 342, 46, 'bold'), (STATUS, 50, 398, 36, 'medium')],
     (170, 420, 380, 473))
button('portfolio', 'View portfolio', True)
button('cv', 'CV (PDF)')
button('linkedin', 'LinkedIn')
button('email', 'Email')
toolbox('toolbox.svg', 1280, 44, 22, 196)
print('README alt text:', toolbox('toolbox-mobile.svg', 720, 40, 33, 0))
