"""Page header (Mulier p.01 title-page layout) and per-project plate cards (Mucha pl.12 ring + pl.30 stems, recoloured)."""
import os, subprocess, json, re
from PIL import Image, ImageDraw
from v2lib import *
import orn, mulier_L
A = '/workspace/github-profile-v2/assets/'
WORK = '/workspace/gh-v2-work/head/'; os.makedirs(WORK, exist_ok=True)
P = PAGE

def write(path, s): open(path, 'w').write(s); print(os.path.basename(path), len(s) // 1024, 'KB')

def reveal_up(x, y, w, h, body, t=0.4, d=1.6, cid='rv'):
    return (f'<clipPath id="{cid}"><rect x="{x}" y="{y+h}" width="{w}" height="0">'
            f'<animate attributeName="y" from="{y+h}" to="{y}" begin="{t}s" dur="{d}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/>'
            f'<animate attributeName="height" from="0" to="{h}" begin="{t}s" dur="{d}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>'
            f'<g clip-path="url(#{cid})">{body}</g>')
def reveal_right(x, y, w, h, body, t=0.2, d=1.8, cid='rr'):
    return (f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="0" height="{h}">'
            f'<animate attributeName="width" from="0" to="{w}" begin="{t}s" dur="{d}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".3 .6 .2 1"/></rect></clipPath>'
            f'<g clip-path="url(#{cid})">{body}</g>')
def fade(t, body, d=.8):
    return f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t}s" dur="{d}s" fill="freeze"/>{body}</g>'

# ------------------------------------------------------------------ header
def header():
    W, H = 880, 560
    b = [f'<rect width="{W}" height="{H}" fill="{P["paper"]}"/>',
         f'<radialGradient id="vg" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="{P["paper"]}" stop-opacity="0"/><stop offset="1" stop-color="#c9b48a" stop-opacity=".35"/></radialGradient>',
         f'<rect width="{W}" height="{H}" fill="url(#vg)"/>']
    # pl.30 frieze in the plate's own tones, across the head of the page
    fz = orn.frieze(18, 18, W - 36, 104, {'paper': P['paper'], 'ground': '#dcc387'}, 0.42, clip_id='fzh')
    b.append(reveal_right(18, 18, W - 36, 104, fz, 0.1, 2.2, 'rh'))
    b.append(orn.hairline(18, W - 18, 124, P['sepia'], 1.2))
    # Mulier's title block: big line, indented second line, small "Art nouveau" line
    t1 = glyphs('Kithe Kisia', 82, 'pal', 110, 232, features={'kern': True, 'liga': True, 'ss01': True})
    for i, (d, x0, adv) in enumerate(t1):
        b.append(fade(0.6 + i * 0.07, f'<path fill="{P["ink"]}" d="{d}"/>', .6))
    b.append(fade(1.5, T('Projects & Prototypes', 40, 250, 292, P['ink'], 'didot')))
    b.append(fade(1.9, T('Art nouveau, in code', 22, W / 2 - 40, 332, P['ink'], 'didot', 'middle')))
    b.append(fade(2.2, T('PAR', 7.5, W / 2 - 40, 360, P['sepia'], 'didot', 'middle', tracking=200)))
    b.append(fade(2.3, T('UBC OKANAGAN  ·  KELOWNA, B.C.', 15, W / 2 - 40, 388, P['ink'], 'didot', 'middle', tracking=100)))
    b.append(fade(2.4, T('Computer science: parallel computing, GIS, mathematics, robots and race cars.', 9.6, W / 2 - 40, 406, P['sepia'], 'bodoni', 'middle')))
    def rule(x1, x2, y, t):
        return (f'<path d="M{x1} {y}H{x2}" stroke="{P["sepia"]}" stroke-width=".8" stroke-dasharray="{x2-x1}" stroke-dashoffset="{x2-x1}">'
                f'<animate attributeName="stroke-dashoffset" to="0" begin="{t}s" dur=".9s" fill="freeze"/></path>')
    b.append(rule(W / 2 - 80, W / 2, 424, 2.6))
    for i, line in enumerate(['BCHacks, 2026. — 1st Place Overall, CodeSweep.',
                              'COSC 499 Capstone. — Conductor, and Libretto its manual.',
                              'UBCO Motorsports. — Vehicle Model V2 and the Dyno Project.']):
        b.append(fade(2.8 + i * .25, T(line, 10.5, W / 2 - 40, 448 + i * 15, P['ink'], 'bodoni-i', 'middle')))
    b.append(rule(W / 2 - 80, W / 2, 500, 3.6))
    b.append(fade(3.8, T('GITHUB.COM/KITHEK', 15, W / 2 - 40, 528, P['ink'], 'didot', 'middle', tracking=60)))
    b.append(fade(3.9, T('Plates after E. Mulier, Lettres et Enseignes p.01, and A. Mucha, Documents décoratifs pl.12 & pl.30', 8.5, W / 2 - 40, 544, P['sepia'], 'bodoni', 'middle')))
    # pl.12 ring standing at the right of the title, a blossom (pl.30) at its centre
    ring = orn.ring(758, 236, 70, P['sepia'], P['paper2'], P['blush'], P['paper'], n=22, band=17, spin=90)
    bl, bw, bh = orn.p30('p30-blossom', {}, 758 - 55 * .9, 236 - 52 * .9, .9)
    b.append(fade(1.2, f'<circle cx="758" cy="236" r="56" fill="{P["paper2"]}"/>' + ring + f'<clipPath id="bc"><circle cx="758" cy="236" r="40"/></clipPath><g clip-path="url(#bc)">{bl}</g>', 1.2))
    b.append(orn.frame(W, H, P['sepia'], P['paper'], P['gold'], draw=True, dur=2.4))
    write(A + 'header.svg', svg(W, H, ''.join(b)))

# ------------------------------------------------------------------ project plate cards
CARDS = {
    'car': dict(bg='#f4f4f4', line='#1a1a1a', acc='#00aeef', ink='#1a1a1a', sub='#4a4a4a', ringfill='#e3f5fc', leaf='#d4ff00',
                kicker='UBCO MOTORSPORTS  ·  EV1  ·  VEHICLE MODEL V2', title='Vehicle Model', key='jb',
                desc='Lap-time and energy model of the team’s FSAE EV, with a live 3D HUD built on the real car.glb.',
                chips=['Python', 'three.js', 'WebGL', 'Cloudflare Workers'],
                mot={'sage': '#7fd3f2', 'leaf': '#1a1a1a', 'gold': '#d4ff00', 'violet': '#00aeef', 'taupe': '#5a5a5a', 'ink': '#1a1a1a', 'cream': '#f4f4f4'}),
    'sierra': dict(bg='#F6F7F6', line='#2C5926', acc='#FF9800', ink='#121811', sub='#5B6B59', ringfill='#EAF0E9', leaf='#DCE8DA',
                   kicker='ANDROID  ·  ROUTES  ·  GPS', title='Sierra', key='roboto-m',
                   desc='Discover, record and share walking, running and cycling routes on Mapbox maps.',
                   chips=['Java', 'Android', 'Mapbox', 'Material 3'],
                   mot={'sage': '#8FA38C', 'leaf': '#2C5926', 'gold': '#FF9800', 'violet': '#E65100', 'taupe': '#5B6B59', 'ink': '#161D15', 'cream': '#EAF0E9'}),
    'capstone': dict(bg='#f7f9fb', line='#0d2137', acc='#ff8f4a', ink='#111827', sub='#566069', ringfill='#fff3ea', leaf='#ff8f4a',
                     kicker='COSC 499 CAPSTONE  ·  499TEAM1.COM', title='Conductor', key='inter-m',
                     desc='Manage Canvas courses in plain language. Every write pauses for a human to approve.',
                     chips=['React', 'Kong', 'FastAPI', 'MCP', 'Redis', 'Postgres'],
                     mot={'sage': '#9aa9ba', 'leaf': '#0d2137', 'gold': '#ff8f4a', 'violet': '#103dff', 'taupe': '#566069', 'ink': '#0d2137', 'cream': '#fff3ea'}),
    'codesweep': dict(bg='#f4f5fa', line='#1f2240', acc='#b39cff', ink='#1f2240', sub='#4b4f6b', ringfill='#ffffff', leaf='#ffd166',
                      kicker='BCHACKS 2026  ·  1ST PLACE OVERALL', title='CodeSweep', key='lexend-b',
                      desc='A retired Roomba, an ESP32-S3 and a camera, coded with blocks or Python in the browser.',
                      chips=['TypeScript', 'Blockly', 'MediaPipe', 'ESP32-S3', 'Python'],
                      mot={'sage': '#6fdcae', 'leaf': '#1f2240', 'gold': '#ffd166', 'violet': '#b39cff', 'taupe': '#ff8fa3', 'ink': '#1f2240', 'cream': '#86c5ff'}),
}

def portrait(k, cx, cy, r):
    if k == 'car':
        im = Image.open('/workspace/gh-v2-work/car/stills/front.png').convert('RGBA'); im = im.crop(im.getbbox())
        p = WORK + 'car-front.png'; im.save(p)
        w = r * 2.1; h = w * im.height / im.width
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff"/><image x="{cx-w/2:.1f}" y="{cy-h/2+4:.1f}" width="{w:.1f}" height="{h:.1f}" href="{data_uri(p)}"/>'
    if k == 'sierra':
        from sierra_assets import LOGO
        s = 2 * r / 108
        return f'<g transform="translate({cx-r} {cy-r}) scale({s:.3f})"><rect width="108" height="108" rx="54" fill="#F8FAF8"/>{LOGO}</g>'
    if k == 'capstone':
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0d2137"/><circle cx="{cx}" cy="{cy}" r="{r*0.56}" fill="#ff8f4a"/>'
                + T('C', r * 0.62, cx, cy + r * 0.22, '#0d2137', 'inter-b', 'middle'))
    if k == 'codesweep':
        from codesweep_assets import roomba
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#f4f5fa"/><g transform="translate({cx} {cy})">{roomba(r*0.82)}</g>'

def card(k):
    c = CARDS[k]; W, H = 880, 200
    b = [f'<rect width="{W}" height="{H}" fill="{c["bg"]}"/>']
    # pl.30 pods + whiplash stems, recoloured, growing up the right edge (and mirrored on the far left of the text)
    cap, cw, ch = orn.p30('p30-cap', c['mot'], W - 30 - 300 * 0.3, 14, 0.3)
    b.append(reveal_up(W - 30 - 90, 14, 90, 172, cap, 0.3, 1.8, 'cap' + k))
    lyre, lw, lh = orn.p30('p30-lyre', c['mot'], W - 140 - 300 * 0.3, 60, 0.3)
    b.append(reveal_up(W - 230, 60, 90, 126, lyre, 0.8, 1.6, 'ly' + k))
    # pl.12 ring portrait
    cx, cy, R = 104, 100, 70
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{c["ringfill"]}"/>' + portrait(k, cx, cy, R - 18))
    b.append(orn.ring(cx, cy, R, c['line'], c['ringfill'], c['leaf'], c['bg'], n=22, band=15, spin=60))
    x0 = 204
    b.append(fade(0.2, T(c['kicker'], 10.5, x0, 52, c['acc'] if k != 'codesweep' else c['ink'], 'jb', tracking=90)))
    b.append(fade(0.4, T(c['title'], 50, x0, 100, c['ink'], 'pal', features={'kern': True, 'liga': True, 'ss01': True}), 1.0))
    dk = c['key'] if not c['key'].startswith('jb') else 'inter'
    lines = ['']
    for w_ in c['desc'].split():
        if measure((lines[-1] + ' ' + w_).strip(), 12, dk) > 420: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    b.append(fade(0.8, ''.join(T(l, 12, x0, 128 + i * 16, c['sub'], dk) for i, l in enumerate(lines[:2]))))
    x = x0
    for ch_ in c['chips']:
        w = measure(ch_, 10.5, c['key']) + 18
        b.append(fade(1.0, f'<rect x="{x}" y="{156}" width="{w:.1f}" height="22" rx="{11 if k in ("sierra", "codesweep") else 3}" fill="none" stroke="{c["line"]}"/>'
                     + T(ch_, 10.5, x + 9, 171, c['ink'], c['key'])))
        x += w + 6
    b.append(orn.frame(W, H, c['line'], c['bg'], c['acc'], draw=True, dur=1.6, crest_on=True))
    write(A + f'card-{k}.svg', svg(W, H, ''.join(b)))

# ------------------------------------------------------------------ Libretto: Mulier's illuminated L + chapter tiles
def libretto_title():
    W, H = 880, 150
    p = WORK + 'mulier-L.png'; w, h = mulier_L.make(p, ink=(0, 0, 0), tint=(16, 61, 255), tint_a=0.18)
    Lh = 132; Lw = Lh * w / h
    b = [f'<rect width="{W}" height="{H}" fill="{LIBRETTO["canvas"]}"/>',
         fade(0.1, f'<image x="30" y="10" width="{Lw:.1f}" height="{Lh}" href="{data_uri(p)}"/>', 1.0)]
    b.append(fade(0.5, T('ibretto', 64, 30 + Lw * 0.78, 112, LIBRETTO['ink'], 'pal'), 1.0))
    b.append(fade(0.9, T('A nine-chapter manual for Conductor  ·  499team1.com', 13, 470, 78, LIBRETTO['ink'], 'news-i')))
    b.append(fade(1.1, T('FIG. 001 – FIG. 010   ·   PARTS I – V', 10.5, 470, 100, LIBRETTO['action'], 'dep')))
    b.append(orn.hairline(470, W - 30, 116, LIBRETTO['ink'], .8))
    b.append(fade(1.3, T('the L is Mulier’s, from Lettres et Enseignes p.01', 9, W - 30, 134, '#57534e', 'news-i', 'end')))
    write(A + 'capstone/libretto-title.svg', svg(W, H, ''.join(b)))

def chapter_tiles():
    src = open('/workspace/libretto-work/libretto/src/content/manual.ts').read()
    chs = re.findall(r'number: "(\d+)",\s*slug: "([^"]+)",\s*part: "([^"]+)",\s*title: "([^"]+)",\s*standfirst:\s*"([^"]+)"', src)
    parts = dict(re.findall(r'id: "([IVX]+)",\s*title: "([^"]+)"', src))
    out = []
    for num, slug, part, title, stand in chs:
        W, H = 284, 164
        b = [f'<rect width="{W}" height="{H}" fill="{LIBRETTO["canvas"]}"/>',
             f'<rect x="6" y="6" width="{W-12}" height="{H-12}" fill="#ffffff" stroke="#000" stroke-width="1"/>',
             T(num, 22, 20, 40, LIBRETTO['action'], 'dep'),
             T(f'PART {part} · {parts.get(part, "").upper()}', 8.5, W - 20, 34, '#57534e', 'dep', 'end'),
             T(title.replace("'", '’'), 19, 20, 70, '#000', 'news-m')]
        words = stand.replace("'", '’').split(); lines = ['']
        for w_ in words:
            if measure((lines[-1] + ' ' + w_).strip(), 11, 'news') > W - 40: lines.append(w_)
            else: lines[-1] = (lines[-1] + ' ' + w_).strip()
        if len(lines) > 3: lines = lines[:3]; lines[2] = lines[2].rstrip('.,;') + '…'
        for i, l in enumerate(lines): b.append(T(l, 11, 20, 92 + i * 15, '#0c0a09', 'news'))
        b.append(T(f'read ch.{num} ›', 9.5, W - 20, H - 18, LIBRETTO['action'], 'dep', 'end'))
        b.append(f'<path d="M20 {H-26}H{W-20}" stroke="#000" stroke-width=".6"/>')
        b.append(orn.knot(6, 6, '#000', '#fff', False, .7) + orn.knot(W - 6, H - 6, LIBRETTO['action'], '#fff', False, .7))
        write(A + f'capstone/chapter-{slug}.svg', svg(W, H, ''.join(b)))
        out.append((num, slug, title))
    json.dump(out, open(WORK + 'chapters.json', 'w'))

SHOTS = [('00-login', 'Sign in', 'Auth issues a JWT through Kong.'), ('01-dashboard', 'Read the dashboard', 'Grading queue, alerts, quick actions.'),
         ('08-canvas-token', 'Connect Canvas', 'A token fills the course list.'), ('05-ai-assistant', 'Ask in ordinary language', 'The agent proposes tools.'),
         ('06-action-history', 'Audit what happened', 'Approved, pending and denied.'), ('02-system-health', 'Watch health', 'Live logs for admins.')]
def shots():
    os.makedirs(A + 'capstone', exist_ok=True)
    for i, (f, t, cap) in enumerate(SHOTS):
        im = Image.open(f'/workspace/libretto-work/libretto/public/conductor/{f}.png').convert('RGB').resize((416, 260), Image.LANCZOS)
        p = WORK + f'shot-{f}.jpg'; im.save(p, quality=88)
        W, H = 432, 318
        b = (f'<rect width="{W}" height="{H}" fill="{CONDUCTOR["canvas"]}"/><rect x="8" y="8" width="{W-16}" height="{H-16}" rx="10" fill="#fff" stroke="{CONDUCTOR["border"]}"/>'
             f'<clipPath id="s"><rect x="8" y="8" width="416" height="260" rx="10"/></clipPath><image clip-path="url(#s)" x="8" y="8" width="416" height="260" href="{data_uri(p)}"/>'
             f'<path d="M8 268H424" stroke="{CONDUCTOR["border"]}"/>'
             f'<circle cx="28" cy="291" r="11" fill="{CONDUCTOR["orange"]}"/>' + T(f'{i+1:02d}', 9.5, 28, 294.5, CONDUCTOR['navy'], 'inter-b', 'middle')
             + T(t, 13, 46, 289, CONDUCTOR['fg'], 'inter-b') + T(cap, 10.5, 46, 304, CONDUCTOR['muted'], 'inter'))
        open(WORK + f'shot-{f}.svg', 'w').write(svg(W, H, b))
        subprocess.run(['node', '/workspace/github-profile-v2/generator/render.mjs', 'shot', WORK + f'shot-{f}.svg', WORK + f'shot-{f}.png', str(W), str(H), '0', '1'], check=True)
        Image.open(WORK + f'shot-{f}.png').convert('RGB').save(A + f'capstone/shot-{f}.jpg', quality=85, optimize=True)
        print(f, os.path.getsize(A + f'capstone/shot-{f}.jpg') // 1024, 'KB')

# __main__ (keep last)
if __name__ == '__main__':
    import sys
    for a in sys.argv[1:]:
        if a == 'cards': [card(k) for k in CARDS]
        else: globals()[a]()
