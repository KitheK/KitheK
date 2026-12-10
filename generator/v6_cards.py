"""v6: Tech Stack & Skills panel (simpler: one card, six ruled rows of outlined chips) and the interactivity cue chips on the project cards.
Everything listed is read off the repositories / coursework files, each row carries its sources."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from v5_cards import *          # M palette, T, outline_chip, orn, fade, reveal_up, write, svg, measure
import v5_cards as V5
import v7_icons as ICO

LANGS = ['TypeScript', 'JavaScript', 'Python', 'C++', 'C', 'Java', 'Go', 'SQL', 'MATLAB', 'HTML & CSS', 'Shell', 'Ruby']
ROWS = [
    ('Languages', LANGS, 'GitHub byte counts · Code-Sweep (Go recorder, C firmware) · Sierra (Java) · Alfred (SQL) · fastest-lap fork (C++, MATLAB) · 499-Group-1-Canvas (Ruby)'),
    ('Frameworks & libraries', ['React', 'React Native · Expo', 'Vite', 'Blockly', 'CodeMirror', 'MediaPipe', 'three.js', 'Leaflet', 'Pyodide', 'FastAPI', 'Android SDK', 'Mapbox', 'Room',
                                'Material 3', 'Supabase', 'tkinter', 'NumPy', 'GeoPandas', 'Shapely', 'rasterio', 'pyproj', 'OpenMP', 'Ipopt · CppAD', 'GoogleTest'],
     'package.json, pyproject.toml and READMEs of Code-Sweep, Sierra, Alfred, Dyno-Project, Vehicle-Model-V2, Conductor · GISC 380 lab · COSC 407 labs'),
    ('Infrastructure & tools', ['Cloudflare Workers · Pages', 'Durable Objects', 'Docker', 'Kong', 'Postgres', 'Redis', 'ClickHouse', 'WebSockets', 'MCP', 'LiteLLM', 'GitHub Actions',
                                'pytest · Vitest · go test', 'Wrangler'],
     'Vehicle-Model-V2 · Libretto · Conductor architecture (FIG. 001) · Code-Sweep relay · Dyno-Project workflows'),
    ('Hardware & embedded', ['ESP32-S3 · ESP-IDF', 'UART', 'Roomba 650', 'CAN bus', 'Watchdog & run state', 'GPS'],
     'Code-Sweep firmware-idf · Dyno-Project (can_decode, watchdog, run_state) · Sierra recording'),
    ('Concepts', ['Numerical simulation', 'Vehicle dynamics', 'Numerical optimisation', 'Parallel computing · GPU offload', 'Computer vision', 'LLM agents · ReAct',
                  'Human-in-the-loop approval', 'GIS & georeferencing', 'REST APIs', '3D graphics · glTF', 'CI/CD', 'Automated testing', 'MVVM', 'Typography'],
     'Vehicle-Model-V2 (6-DOF, QSS lap, G-G) · COSC 407 OpenMP target labs · Code-Sweep · Conductor harness · fsae-ev-endurance-map · Sierra · Libretto'),
]
CUES = {'car': '↗ OPEN REPO', 'dyno': '↗ OPEN REPO', 'sierra': '↗ OPEN REPO', 'codesweep': '↗ OPEN REPO', 'capstone': '↗ OPEN SITE'}

BAR = {'CSS': '#663399', 'C': '#7d8b9c'}     # share-bar languages that have no chip of their own
ISZ, IGAP, ILEFT, ITXT = 12, 5, 7, 5       # icon size, gap between two icons, chip-left -> icon, icon -> text
def extra(it):
    n = len(ICO.ICONS[it]); return ILEFT + n * ISZ + (n - 1) * IGAP + ITXT

def flow(items, x0, y0, maxw, key='jb', size=10, h=20, pad=8, gap=6, rowgap=6):
    x, y, out, k = x0, y0, [], 0
    for it in items:
        w = measure(it, size, key) + pad + extra(it)
        if x + w > x0 + maxw: x = x0; y += h + rowgap
        out.append((x, y, w, it)); x += w + gap
    return out, y + h

def chip7(x, y, w, it, concept=False, h=20):
    """outlined chip: light brand tint, brand-coloured left stripe, brand border shade, icon(s), ink label"""
    brand = ICO.ACC if concept else ICO.ICONS[it][0][2]
    tint = ICO.mix('#ffffff', brand, .07)
    border = ICO.mix(brand, '#1a1a1a', .38) if not concept else '#1a1a1a'
    stripe = ICO.readable(brand)
    cid = 'ch%d' % (abs(hash((it, round(x), round(y)))) % 10**8)
    s = (f'<clipPath id="{cid}"><rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{h}" rx="3"/></clipPath>'
         f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{h}" rx="3" fill="{tint}" stroke="{border}" stroke-width=".8"/>'
         f'<rect x="{f1(x)}" y="{f1(y)}" width="3" height="{h}" fill="{stripe}" clip-path="url(#{cid})"/>')
    ic, iw = ICO.icon_svg(it, x + ILEFT, y + (h - ISZ) / 2, ISZ, IGAP)
    return s + ic + T(it, 10, x + ILEFT + iw + ITXT, y + 14, M['ink'], 'jb')

def skills2():
    W = 880; X0, XC = 36, 214; CWID = W - 36 - XC
    b = []; y = 118
    rows_svg = []
    t = .5
    for ri, (name, items, src) in enumerate(ROWS):
        chips, yend = flow(items, XC, y + 14, CWID)
        g = [f'<path d="M{X0} {y}H{W-X0}" stroke="{M["grid"]}" stroke-width="1"/>',
             T(name.upper(), 10, X0, y + 29, M['acc'], 'jb', tracking=70)]
        for (x, yy, w, it) in chips:
            g.append(chip7(x, yy, w, it, concept=(name == 'Concepts')))
        ys = yend + 10
        if name == 'Languages':
            D = json.load(open(os.path.join(HERE, 'hud-data.json')))['langs'][:6]
            tot = sum(v for _, v in D); bx = XC; cols = [ICO.readable(BAR.get(ln) or ICO.ICONS[ln][0][2]) for ln, _ in D]      # brand colours of the languages
            g.append(T('SHARE OF BYTES', 8.5, X0, ys + 7, M['sub'], 'jb', tracking=50))
            for j, (ln, v) in enumerate(D):
                wj = CWID * v / tot - 2
                g.append(f'<rect x="{f1(bx)}" y="{ys}" width="{f1(wj)}" height="8" fill="{cols[j]}"><animate attributeName="width" from="0" to="{f1(wj)}" begin="{t+.4+j*.1:.2f}s" dur=".8s" fill="freeze"/></rect>')
                if wj > 60: g.append(T(f'{ln} {v/tot*100:.0f}%', 8.5, bx, ys + 20, M['sub'], 'jb'))
                bx += wj + 2
            ys += 28
        for j, l in enumerate(C_wrap(src)):
            g.append(T(('› ' if j == 0 else '  ') + l, 8.5, XC, ys + 8 + j * 11, M['mid'] if False else M['sub'], 'jb'))
        ys += 8 + 11 * len(C_wrap(src)) + 8
        rows_svg.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur=".5s" fill="freeze"/>{"".join(g)}</g>')
        y = ys; t += .22
    H = int(y + 6)
    cap, cw, ch = orn.p30('p30-cap', M['mot'], W - 30 - 56, 20, .16)
    b += [f'<rect width="{W}" height="{H}" fill="{M["bg"]}"/>', reveal_up(W - 30 - 56, 20, 56, 92, cap, 0.3, 1.6, 'caps'),
          fade(.2, T('WHAT THE PROJECTS ACTUALLY USE', 10.5, 36, 52, M['acc'], 'jb', tracking=90)),
          fade(.4, T('Tech Stack & Skills', 46, 36, 100, M['ink'], 'pal', features={'kern': True, 'liga': True, 'ss01': True}), 1.0)]
    b += rows_svg
    b.append(orn.frame(W, H, M['line'], M['bg'], M['acc'], draw=True, dur=1.8, crest_on=True))
    return svg(W, H, ''.join(b), ' role="img" aria-label=""')

def C_wrap(text, w=620):
    lines = ['']
    for w_ in text.split():
        if measure((lines[-1] + ' ' + w_).strip(), 8.5, 'jb') > w: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    return lines

def add_cues():
    """one small filled 'open' chip on each project card (top right of the text column, above the ornaments)"""
    for k, label in CUES.items():
        p = A + f'card-{k}.svg'; s = open(p).read()
        s = re.sub(r'<g id="cue">.*?</g>(?=</svg>)', '', s, flags=re.S)
        w = measure(label, 9.5, 'jb-b') + 18; x = 636 - w
        chip = (f'<g id="cue" opacity="0"><set attributeName="opacity" to="1" begin="1.6s" fill="freeze"/>'
                f'<rect x="{f1(x)}" y="38" width="{f1(w)}" height="20" rx="3" fill="{M["line"]}"/>' + T(label, 9.5, x + 9, 51.5, '#ffffff', 'jb-b') +
                f'<rect x="{f1(x)}" y="38" width="{f1(w)}" height="20" rx="3" fill="none" stroke="{M["acc"]}" stroke-width="1.2" opacity="0"><animate attributeName="opacity" values="0;.9;0" dur="2.4s" begin="2.2s" repeatCount="indefinite"/></rect></g>')
        s = s.replace('</svg>', chip + '</svg>'); open(p, 'w').write(s); print('cue', k, round(x), 'to 636')

if __name__ == '__main__':
    what = sys.argv[1:] or ['skills', 'cues']
    if 'skills' in what: write(A + 'skills.svg', skills2())
    if 'cues' in what: add_cues()
