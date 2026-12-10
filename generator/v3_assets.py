"""v3 additions: illuminated-K name card, skills panel, vehicle-model pipeline / track map / numbers, Dyno card."""
import os, json, math
from PIL import Image
from v2lib import *
import orn, illum_K
from headings import fade, reveal_right, write
A = '/workspace/github-profile-v2/assets/'
WORK = '/workspace/gh-v2-work/v3/'; os.makedirs(WORK, exist_ok=True)
P = PAGE
_T = T
def T(text, size, x, y, fill, key='inter', anchor='start', tracking=0, extra='', features=None):
    if key.startswith('jb') and features is None: features = {'kern': True, 'liga': False, 'calt': False}
    return _T(text, size, x, y, fill, key, anchor, tracking, extra, features)

# ------------------------------------------------------------------ name card
def header():
    W, H = 880, 540
    b = [f'<rect width="{W}" height="{H}" fill="{P["paper"]}"/>',
         f'<radialGradient id="vg" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="{P["paper"]}" stop-opacity="0"/><stop offset="1" stop-color="#c9b48a" stop-opacity=".35"/></radialGradient>',
         f'<rect width="{W}" height="{H}" fill="url(#vg)"/>']
    fz = orn.frieze(18, 18, W - 36, 96, {'paper': P['paper'], 'ground': '#dcc387'}, 0.40, clip_id='fzh')
    b.append(reveal_right(18, 18, W - 36, 96, fz, 0.1, 2.2, 'rh'))
    b.append(orn.hairline(18, W - 18, 116, P['sepia'], 1.2))
    # the illuminated K, re-cut from Mulier's p.01 L (stem, dragon-head serif and griffin are the L's own)
    kp = WORK + 'illum-K.png'; kw, kh = illum_K.make(kp, ink=(52, 38, 22), tint=(200, 168, 88), tint_a=0.32)
    small = WORK + 'illum-K-sm.png'
    Image.open(kp).resize((kw // 2, kh // 2), Image.LANCZOS).quantize(96, method=Image.FASTOCTREE, dither=Image.NONE).save(small, optimize=True)
    Kh = 318; Kw = Kh * kw / kh; kx, ky = 46, 134
    b.append(reveal_upK(kx, ky, Kw, Kh, f'<image x="{kx}" y="{ky}" width="{Kw:.1f}" height="{Kh}" href="{data_uri(small)}"/>'))
    nx = kx + Kw * 0.93; base = 352
    t1 = glyphs('ithe Kisia', 104, 'pal', nx, base, features={'kern': True, 'liga': True, 'ss01': True})
    for i, (d, x0, adv) in enumerate(t1):
        b.append(fade(1.0 + i * 0.07, f'<path fill="{P["ink"]}" d="{d}"/>', .6))
    b.append(fade(1.8, T('Software · Embedded · Vehicle Simulation', 24, nx + 4, 396, P['ink'], 'didot')))
    b.append(fade(2.0, T('UBC OKANAGAN  ·  KELOWNA, B.C.', 13, nx + 4, 424, P['sepia'], 'didot', tracking=140)))
    def rule(x1, x2, y, t):
        return (f'<path d="M{x1} {y}H{x2}" stroke="{P["sepia"]}" stroke-width=".8" stroke-dasharray="{x2-x1}" stroke-dashoffset="{x2-x1}">'
                f'<animate attributeName="stroke-dashoffset" to="0" begin="{t}s" dur=".9s" fill="freeze"/></path>')
    b.append(rule(nx + 4, nx + 160, 440, 2.2))
    for i, line in enumerate(['BCHacks 2026: 1st Place Overall, CodeSweep.   ·   COSC 499: Conductor and Libretto.',
                              'UBCO Motorsports: Vehicle Model V2 (C++ and Python) and the Dyno Project.']):
        b.append(fade(2.5 + i * .25, T(line, 11, W / 2, 478 + i * 16, P['ink'], 'bodoni-i', 'middle')))
    b.append(fade(3.1, T('GITHUB.COM/KITHEK', 12, W / 2, 518, P['sepia'], 'didot', 'middle', tracking=120)))
    # pl.12 ring, top right, a pl.30 blossom inside
    cx, cy, r = 780, 214, 54
    ring = orn.ring(cx, cy, r, P['sepia'], P['paper2'], P['blush'], P['paper'], n=20, band=13, spin=90)
    bl, bw, bh = orn.p30('p30-blossom', {}, cx - 55 * .7, cy - 52 * .7, .7)
    b.append(fade(1.4, f'<circle cx="{cx}" cy="{cy}" r="{r-12}" fill="{P["paper2"]}"/>' + ring + f'<clipPath id="bc"><circle cx="{cx}" cy="{cy}" r="{r-22}"/></clipPath><g clip-path="url(#bc)">{bl}</g>', 1.2))
    b.append(fade(3.3, T('the K is re-cut from the L of', 8.5, cx, cy + r + 20, P['sepia2'], 'bodoni-i', 'middle')))
    b.append(fade(3.3, T('Mulier, Lettres et Enseignes p.01', 8.5, cx, cy + r + 32, P['sepia2'], 'bodoni-i', 'middle')))
    b.append(fade(0.8, T('Projects & Prototypes', 30, nx + 6, 252, P['sepia'], 'didot')))
    b.append(orn.frame(W, H, P['sepia'], P['paper'], P['gold'], draw=True, dur=2.4))
    write(A + 'header.svg', svg(W, H, ''.join(b)))

def reveal_upK(x, y, w, h, body, t=0.2, d=1.8):
    return (f'<clipPath id="kc"><rect x="{x-10}" y="{y+h+10}" width="{w+20}" height="0">'
            f'<animate attributeName="y" from="{y+h+10}" to="{y-10}" begin="{t}s" dur="{d}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/>'
            f'<animate attributeName="height" from="0" to="{h+20}" begin="{t}s" dur="{d}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>'
            f'<g clip-path="url(#kc)">{body}</g>')


# ------------------------------------------------------------------ skills panel
def wrap(text, size, key, maxw):
    lines = ['']
    for w_ in text.split():
        if measure((lines[-1] + ' ' + w_).strip(), size, key) > maxw: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    return lines

SKILLS = [
    ('Languages', None, 'GitHub byte counts, 15 own public repos', P['olive']),
    ('Vehicle simulation', 'Sprung 6-DOF FSAE car in C++ (fastest-lap fork), quasi-steady-state laps from G-G envelopes, tyre thermal grip, aero maps.', 'Vehicle-Model-V2', P['sepia']),
    ('Embedded & hardware', 'ESP32-S3 driving a Roomba 650 with a camera; dyno software for CAN decoding, pedal voltages, watchdog and run state.', 'Code-Sweep · Dyno-Project', P['gold']),
    ('Computer vision', 'MediaPipe in the browser: students teach the robot an object and it becomes a variable in their code.', 'Code-Sweep', P['mauve']),
    ('LLM agents', 'MCP tool servers behind a gateway, a human approval before every write, agent memory; finance and outreach agents.', 'Conductor (COSC 499) · Alfred · Medici', P['olive']),
    ('Web & front end', 'React and TypeScript, three.js / WebGL, Leaflet, Cloudflare Workers with Durable Objects, Python in the browser via Pyodide.', 'libretto · Vehicle-Model-V2 HUD', P['sepia']),
    ('GIS & mapping', 'WGS84 lines to local metres, rigid Kabsch alignment of a track onto satellite imagery, GPS route recording on Mapbox.', 'fsae-ev-endurance-map · Sierra · GISC 380', P['gold']),
    ('Parallel computing', 'Taking COSC 407 at UBCO this term. No public repo for it yet.', 'COSC 407 (coursework)', P['mauve']),
    ('Type & design', 'Libretto Paléologue, a Belle Époque display face after Mulier and Mucha; the ornament on this page.', 'libretto', P['olive']),
]

def skills():
    W, H = 880, 640
    D = json.load(open('/workspace/gh-v2-work/hud/hud.json'))
    b = [f'<rect width="{W}" height="{H}" fill="{P["paper"]}"/>']
    b.append(fade(0.1, T('Skill Set', 46, W / 2, 74, P['ink'], 'pal', 'middle'), .8))
    b.append(fade(0.3, T('WHAT THE REPOSITORIES ACTUALLY SHOW', 10, W / 2, 96, P['sepia'], 'didot', 'middle', tracking=160)))
    b.append(orn.hairline(W / 2 - 150, W / 2 + 150, 108, P['sepia'], .8))
    cw, ch, gx, gy, x0, y0 = 264, 158, 14, 14, 30, 124
    for i, (name, body, ev, acc) in enumerate(SKILLS):
        cx = x0 + (i % 3) * (cw + gx); cy = y0 + (i // 3) * (ch + gy); t = 0.5 + i * 0.18
        g = [f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="{P["paper2"]}" fill-opacity=".55" stroke="{P["sepia"]}" stroke-width=".9"/>',
             f'<rect x="{cx+4}" y="{cy+4}" width="{cw-8}" height="{ch-8}" fill="none" stroke="{P["sepia"]}" stroke-width=".4"/>',
             orn.knot(cx + cw / 2, cy + 2, acc, P['paper'], True, .7),
             f'<rect x="{cx+14}" y="{cy+18}" width="3" height="18" fill="{acc}"/>',
             T(name.upper(), 12.5, cx + 24, cy + 32, P['ink'], 'didot', tracking=90)]
        if body is None:   # language bars from the live REST data
            for j, (ln, fr) in enumerate(D['langs'][:5]):
                yy = cy + 52 + j * 15; mx = D['langs'][0][1]; bw = 120 * fr / mx
                g.append(T(ln, 10.5, cx + 16, yy + 8, P['ink'], 'news'))
                g.append(f'<rect x="{cx+92}" y="{yy}" width="120" height="8" fill="{P["grey"]}" opacity=".35"/>')
                g.append(f'<rect x="{cx+92}" y="{yy}" width="{bw:.1f}" height="8" fill="{acc if j % 2 == 0 else P["gold"]}">'
                         f'<animate attributeName="width" from="0" to="{bw:.1f}" begin="{t + .3 + j*.08:.2f}s" dur=".9s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect>')
                g.append(T(f'{fr*100:.1f}%', 10, cx + cw - 14, yy + 8, P['sepia'], 'news', 'end'))
        else:
            for j, l in enumerate(wrap(body, 11.5, 'news', cw - 32)[:5]):
                g.append(T(l, 11.5, cx + 16, cy + 58 + j * 16, P['ink'], 'news'))
        evl = wrap(ev, 9.5, 'news-i', cw - 32)
        g.append(orn.hairline(cx + 16, cx + cw - 16, cy + ch - 24 - 12 * (len(evl) - 1), P['grey'], .6))
        for j, l in enumerate(evl):
            g.append(T(l, 9.5, cx + 16, cy + ch - 11 - 12 * (len(evl) - 1 - j), P['sepia'], 'news-i'))
        b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur=".6s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" begin="{t:.2f}s" dur=".6s" fill="freeze"/>{"".join(g)}</g>')
    b.append(orn.frame(W, H, P['sepia'], P['paper'], P['gold'], draw=True, dur=2.0))
    write(A + 'skills.svg', svg(W, H, ''.join(b)))


# ------------------------------------------------------------------ Dyno Project (UBCO Motorsports: black and white, as their avatar and site)
DY = dict(ink='#0a0a0a', paper='#ffffff', grey='#c7c7c7', mid='#5c5c5c', soft='#f2f2f2', line='#181818')

def dyno_card():
    import headings
    headings.CARDS['dyno'] = dict(bg='#ffffff', line='#0a0a0a', acc='#0a0a0a', ink='#0a0a0a', sub='#4a4a4a', ringfill='#f2f2f2', leaf='#c7c7c7',
        kicker='UBCO MOTORSPORTS  ·  DYNO PROJECT  ·  PROJECT LEAD', title='Dyno Project', key='inter-m',
        desc='Laptop software for the team’s water-brake dynamometer: torque, speed, power, logged runs and a safe stop.',
        chips=['Python', 'CAN', 'tkinter', 'pytest', 'GitHub Actions'],
        mot={'sage': '#c7c7c7', 'leaf': '#0a0a0a', 'gold': '#5c5c5c', 'violet': '#181818', 'taupe': '#8a8a8a', 'ink': '#0a0a0a', 'cream': '#f2f2f2'})
    old = headings.portrait
    def portrait(k, cx, cy, r):
        if k != 'dyno': return old(k, cx, cy, r)
        im = Image.open(WORK + 'ubcom.png').convert('L')
        p = WORK + 'ubcom-logo.png'
        a = Image.eval(im, lambda v: 255 - v); blk = Image.new('RGBA', im.size, (10, 10, 10, 255)); blk.putalpha(a); blk.crop(blk.getbbox()).save(p)
        w = r * 1.6; bw, bh = Image.open(p).size; h = w * bh / bw
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff"/><image x="{cx-w/2:.1f}" y="{cy-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" href="{data_uri(p)}"/>'
    headings.portrait = portrait
    headings.card('dyno')

def dyno_rig():
    W, H = 880, 560; K = DY
    tr = json.load(open(WORK + 'dyno_sim.json'))
    b = [f'<rect width="{W}" height="{H}" fill="{K["paper"]}"/>',
         f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2" height="6" fill="{K["grey"]}"/></pattern>']
    b.append(T('HOW THE RIG IS SPLIT, AND WHAT EXISTS', 11, 32, 46, K['ink'], 'inter-b', tracking=120))
    b.append(T('as of main @ 8c87a56 · 134 tests pass on a local run today · the hardware side has not started', 10, 32, 62, K['mid'], 'inter'))
    blocks = [
        ('MECHANICAL', 'Land and Sea water brake,', 'EV2 motor + controller', 'ON HAND', 'built'),
        ('SENSING', 'load cell, strain, speed', 'from the VCU over CAN', 'EXAMPLE VALUES · 0/18 ANSWERS', 'pending'),
        ('REAL-TIME CONTROLLER', 'safe state without the laptop', 'firmware #42 · board #37', 'NOT STARTED', 'none'),
        ('SUPERVISORY LAPTOP', '18 modules in src/dyno', 'readout, logs, run state', 'BUILT · SIMULATOR ONLY', 'built'),
    ]
    bw, bh, gx, y0 = 196, 92, 12, 78
    for i, (t, l1, l2, st, kind) in enumerate(blocks):
        x = 32 + i * (bw + gx); tt = .3 + i * .25
        fill = K['paper'] if kind != 'none' else 'url(#hatch)'
        g = [f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" fill="{fill}" stroke="{K["ink"]}" stroke-width="{1.6 if kind == "built" else 1}" {"stroke-dasharray=\"5 4\"" if kind != "built" else ""}/>',
             T(t, 10.5, x + 12, y0 + 22, K['ink'], 'inter-b', tracking=60),
             T(l1, 10.5, x + 12, y0 + 42, K['ink'], 'inter'), T(l2, 10.5, x + 12, y0 + 57, K['mid'], 'inter')]
        sw = measure(st, 8.5, 'inter-b', tracking=60) + 14
        g.append(f'<rect x="{x+12}" y="{y0+66}" width="{sw:.1f}" height="16" fill="{K["ink"] if kind == "built" else K["paper"]}" stroke="{K["ink"]}"/>'
                 + T(st, 8.5, x + 19, y0 + 77.5, K['paper'] if kind == 'built' else K['ink'], 'inter-b', tracking=60))
        b.append(fade(tt, ''.join(g), .5))
        if i < 3:
            ax = x + bw; b.append(f'<path d="M{ax+1} {y0+bh/2}H{ax+gx-1}" stroke="{K["ink"]}" stroke-width="1.2"/>')
    # link protocol PR #90 between controller and laptop
    b.append(fade(1.4, T('laptop-to-controller messages: PR #90, written and reviewed, not merged', 9.5, 32 + 3 * (bw + gx) - 6, y0 + bh + 16, K['mid'], 'inter', 'end')))
    # -------------------------------------------- run state machine (src/dyno/run_state.py), animated token
    sy = 236
    b.append(T('RUN STATE MACHINE', 10.5, 32, sy - 22, K['ink'], 'inter-b', tracking=120))
    b.append(T('src/dyno/run_state.py · every stop and fault lands in SAFE, which forces pedals released and the valve to its safe setting', 9.5, 170, sy - 22, K['mid'], 'inter'))
    xs = {'IDLE': 92, 'ARMED': 262, 'RUNNING': 432, 'SAFE': 602}
    for n, x in xs.items():
        b.append(f'<rect x="{x-54}" y="{sy}" width="108" height="34" rx="17" fill="{K["paper"]}" stroke="{K["ink"]}" stroke-width="1.4"/>' + T(n, 11, x, sy + 21.5, K['ink'], 'inter-b', 'middle', tracking=80))
    ev = [('arm', 'IDLE', 'ARMED'), ('start', 'ARMED', 'RUNNING'), ('stop / fault', 'RUNNING', 'SAFE')]
    for lab, a, c_ in ev:
        x1, x2 = xs[a] + 54, xs[c_] - 54
        b.append(f'<path d="M{x1} {sy+17}H{x2-6}" stroke="{K["ink"]}" stroke-width="1.2"/><polygon points="{x2-7},{sy+13} {x2-7},{sy+21} {x2},{sy+17}" fill="{K["ink"]}"/>' + T(lab, 9, (x1 + x2) / 2, sy + 11, K['mid'], 'inter', 'middle'))
    ack = f'M{xs["SAFE"]} {sy+34}V{sy+58}H{xs["IDLE"]}V{sy+40}'
    b.append(f'<path d="{ack}" fill="none" stroke="{K["ink"]}" stroke-width="1.2" stroke-dasharray="4 3"/><polygon points="{xs["IDLE"]-4},{sy+41} {xs["IDLE"]+4},{sy+41} {xs["IDLE"]},{sy+35}" fill="{K["ink"]}"/>'
             + T('acknowledge', 9, (xs['IDLE'] + xs['SAFE']) / 2, sy + 72, K['mid'], 'inter', 'middle'))
    b.append(f'<path d="M{xs["IDLE"]} {sy}V{sy-10}H{xs["SAFE"]}V{sy}" fill="none" stroke="{K["grey"]}" stroke-width="1" stroke-dasharray="2 3"/>'
             + T('fault from any state', 8.5, xs['ARMED'] + 85, sy - 4, K['mid'], 'inter-m', 'middle'))
    loop = (f'M{xs["IDLE"]} {sy+17}H{xs["SAFE"]}V{sy+58}H{xs["IDLE"]}Z')
    b.append(f'<circle r="6" fill="{K["ink"]}"><animateMotion path="{loop}" dur="7s" repeatCount="indefinite" keyPoints="0;.18;.36;.55;1" keyTimes="0;.2;.45;.6;1" calcMode="linear"/></circle>')
    # safe command readout beside SAFE
    b.append(f'<rect x="682" y="{sy-4}" width="168" height="62" fill="{K["soft"]}" stroke="{K["ink"]}" stroke-width=".8"/>'
             + T('SAFE COMMAND', 8.5, 692, sy + 10, K['ink'], 'inter-b', tracking=80)
             + T('pedal A, B → released', 9.5, 692, sy + 26, K['ink'], 'jb') + T('torque cmd → 0 N·m', 9.5, 692, sy + 40, K['ink'], 'jb')
             + T('valve → safe setpoint', 9.5, 692, sy + 54, K['ink'], 'jb'))
    # -------------------------------------------- simulator trace
    cy0, ch, cx0, cw = 358, 120, 32, 560
    b.append(T('SIMULATED RUN', 10.5, cx0, cy0 - 10, K['ink'], 'inter-b', tracking=120))
    b.append(T('DynoSimulator with its example constants (k = 6e-4, J = 0.1), pedal 30 % then 55 %, then released. Not a rig run.', 9.5, 140, cy0 - 10, K['mid'], 'inter'))
    b.append(f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" fill="{K["soft"]}"/>')
    tmax = tr[-1][0]
    def poly(idx, vmax):
        return ' '.join(f'{cx0 + cw * r[0] / tmax:.1f},{cy0 + ch - ch * r[idx] / vmax:.1f}' for r in tr)
    series = [(2, 7000, K['ink'], 'speed, rpm (axis 0–7000, the confirmed limit)', '2'), (1, 150, K['mid'], 'torque, N·m (axis 0–150, the confirmed peak)', '1.4'), (3, 80, K['ink'], 'power, kW (axis 0–80, the cap)', '1.2')]
    for j, (idx, vmax, col, lab, sw) in enumerate(series):
        dash = ' stroke-dasharray="5 3"' if j == 2 else ''
        L = 2000
        b.append(f'<polyline points="{poly(idx, vmax)}" fill="none" stroke="{col}" stroke-width="{sw}"{dash} pathLength="{L}" '
                 f'style="stroke-dasharray:{L if not dash else "5 3"}"/>' if False else
                 f'<g clip-path="url(#sweep)"><polyline points="{poly(idx, vmax)}" fill="none" stroke="{col}" stroke-width="{sw}"{dash}/></g>')
        b.append(f'<path d="M{cx0 + cw + 14} {cy0 + 16 + j*18}h18" stroke="{col}" stroke-width="{sw}"{dash}/>' + T(lab, 9.5, cx0 + cw + 38, cy0 + 19.5 + j * 18, K['ink'], 'inter'))
    b.insert(2, f'<clipPath id="sweep"><rect x="{cx0}" y="{cy0-2}" width="0" height="{ch+4}"><animate attributeName="width" values="0;{cw};{cw}" keyTimes="0;.7;1" dur="9s" repeatCount="indefinite"/></rect></clipPath>')
    b.append(f'<rect x="{cx0}" y="{cy0}" width="1.2" height="{ch}" fill="{K["ink"]}"><animate attributeName="x" values="{cx0};{cx0+cw};{cx0+cw}" keyTimes="0;.7;1" dur="9s" repeatCount="indefinite"/></rect>')
    pk = max(tr, key=lambda r: r[3])
    b.append(T(f'peak: {max(r[2] for r in tr):,.0f} rpm · {max(r[1] for r in tr):.0f} N·m · {pk[3]:.1f} kW', 9.5, cx0 + cw + 14, cy0 + 82, K['ink'], 'inter-m'))
    b.append(T('power-cap flag never raised (limits.py)', 9.5, cx0 + cw + 14, cy0 + 97, K['mid'], 'inter'))
    b.append(T('maths: torque.py, power.py; the plant: simulator.py', 9.5, cx0 + cw + 14, cy0 + 112, K['mid'], 'inter'))
    # -------------------------------------------- timeline
    ty = 510; x1, x2 = 32, W - 32
    d0, d1 = (2026, 11, 5), (2027, 1, 11)
    import datetime as dt
    def X(y, m, d):
        a, z = dt.date(*d0), dt.date(*d1); return x1 + (x2 - x1) * (dt.date(y, m, d) - a).days / (z - a).days
    b.append(f'<path d="M{x1} {ty}H{x2}" stroke="{K["ink"]}" stroke-width="1.2"/>')
    b.append(f'<rect x="{X(2026,12,4):.1f}" y="{ty-4}" width="{X(2027,1,3)-X(2026,12,4):.1f}" height="8" fill="url(#hatch)"/>' + T('exams and break', 8.5, (X(2026,12,4) + X(2027,1,3)) / 2 + 40, ty - 10, K['mid'], 'inter', 'middle'))
    for (y, m, d), lab, miss, up in [((2026, 11, 5), 'sprint 1 · 5 Nov', False, True), ((2026, 11, 26), 'MVP spin · 26 Nov · not run', True, True), ((2026, 12, 3), 'validation · 3 Dec · not run', True, False),
                                 ((2027, 1, 7), 'final review · 7 Jan', False, False), ((2027, 1, 11), 'project ends · 11 Jan 2027', False, True)]:
        x = X(y, m, d)
        b.append(f'<circle cx="{x:.1f}" cy="{ty}" r="4.5" fill="{K["paper"] if miss else K["ink"]}" stroke="{K["ink"]}" stroke-width="1.4"/>')
        anc = 'start' if x < 60 else ('end' if x > W - 80 else 'middle')
        if not up and x > W - 120: anc = 'end'
        b.append(T(lab, 8.5, x + (6 if anc == 'end' and not up else 0), ty - 10 if up else ty + 20, K['ink'], 'inter-m', anc))
    xt = X(2026, 12, 9)
    b.append(f'<path d="M{xt:.1f} {ty-9}V{ty+9}" stroke="{K["ink"]}" stroke-width="2"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></path>' + T('today', 8.5, xt, ty - 12, K['ink'], 'inter-b', 'middle'))
    b.append(orn.frame(W, H, K['ink'], K['paper'], K['mid'], draw=True, dur=1.8))
    write(A + 'dyno/dyno-rig.svg', svg(W, H, ''.join(b)))


# ------------------------------------------------------------------ Vehicle Model: pipeline (EV1 colours)
E = EV1
def _node(x, y, w, h, title, sub, kind='py', t=0.0):
    acc = {'cpp': E['lime'], 'py': E['cyan'], 'data': '#9aa4ad', 'web': E['cyan'], 'art': '#9aa4ad'}[kind]
    fill = E['body'] if kind == 'cpp' else '#ffffff'
    ink = E['white'] if kind == 'cpp' else E['body']
    g = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{E["body"]}" stroke-width="1.3"/>'
         f'<rect x="{x}" y="{y}" width="4" height="{h}" fill="{acc}"/>'
         + T(title, 11, x + 12, y + 19, ink, 'jb-b') + ''.join(T(l, 9, x + 12, y + 33 + i * 12, '#9aa4ad' if kind == 'cpp' else '#5a5a5a', 'jb') for i, l in enumerate(sub)))
    return fade(t, g, .4)

def car_pipeline():
    W, H = 880, 520
    b = [f'<rect width="{W}" height="{H}" fill="{E["white"]}"/>']
    b.append(T('VEHICLE MODEL V2 · HOW A LAP IS MADE', 11, 32, 44, E['body'], 'jb-b', tracking=80))
    b.append(T('every box is a file in the repo; lime = C++, cyan = Python / web', 9.5, W - 32, 44, '#5a5a5a', 'jb', 'end'))
    cols = [32, 200, 368, 536, 704]; nw = 150
    lanes = {'PHYSICS': 74, 'MAP': 232, 'MODEL': 390}
    for k, y in lanes.items():
        b.append(T(k, 8.5, 32, y - 8, E['cyan'], 'jb-b', tracking=160))
    N = {}
    def node(key, col, lane, h, title, sub, kind, t, dy=0):
        x, y = cols[col], lanes[lane] + dy; N[key] = (x, y, nw, h); b.append(_node(x, y, nw, h, title, sub, kind, t))
    node('veh', 0, 'PHYSICS', 64, 'ubco-2026-ev.xlsx', ['OpenVEHICLE workbook', 'Car · Format sheets'], 'data', .2)
    node('xml', 1, 'PHYSICS', 64, 'xlsx_to_xml.py', ['→ ubco-2026-ev.xml', 'fastest-lap schema'], 'py', .4)
    node('cpp', 2, 'PHYSICS', 92, 'fsae6dof<T>', ['Chassis_car_6dof_fsae', '2× Axle_car_6dof_fsae', '4× Tire_pacejka_std', 'CppAD + Ipopt', 'src/core/vehicles/'], 'cpp', .6)
    node('capi', 3, 'PHYSICS', 64, 'libfastestlapc', ['C API → ctypes', 'gg_diagram()'], 'cpp', .8)
    node('ggpy', 4, 'PHYSICS', 64, 'qss_job.py', ['gg_from_vehicle()', 'G-G from car fields'], 'py', 1.0)
    node('trk', 0, 'MAP', 76, 'fsae_ev_2026_', ['endurance.xlsx', 'Shape: 449 rows', 'OfficialLine: 165'], 'data', .5)
    node('ot', 1, 'MAP', 64, 'opentrack_xlsx.py', ['mesh_opentrack()', '1 m mesh'], 'py', .7)
    node('qss', 2, 'MAP', 64, 'qss_lap.py', ['3-pass QSS', 'corner · accel · brake'], 'py', .9)
    node('ch', 3, 'MAP', 64, 'qss_channels.py', ['throttle · brake', 'steer · tyre loads'], 'py', 1.1)
    node('hud', 4, 'MAP', 76, 'hud.html', ['Leaflet + Esri', 'hud_georef.py', '(WGS84, Kabsch)'], 'web', 1.3)
    node('kn5', 0, 'MODEL', 64, 'Assetto Corsa', ['.kn5 car model', 'third-party mod'], 'art', .9)
    node('bl', 1, 'MODEL', 64, 'Blender', ['glTF 2.0 exporter', 'v5.3.43'], 'art', 1.1)
    node('glb', 2, 'MODEL', 64, 'public/car.glb', ['145 meshes', '29 materials'], 'data', 1.3)
    node('three', 3, 'MODEL', 64, 'three.js', ['GLTFLoader', 'WHEEL_* pivots'], 'web', 1.5)
    node('wk', 4, 'MODEL', 76, 'src/index.js', ['Cloudflare Worker', 'Durable Object', 'QssStore'], 'web', 1.7)
    def R(k): x, y, w, h = N[k]; return x + w, y + 32
    def Lf(k): x, y, w, h = N[k]; return x, y + 32
    def Bm(k): x, y, w, h = N[k]; return x + w / 2, y + h
    def Tp(k): x, y, w, h = N[k]; return x + w / 2, y
    edges = [(R('veh'), Lf('xml')), (R('xml'), Lf('cpp')), (R('cpp'), Lf('capi')),
             (R('trk'), Lf('ot')), (R('ot'), Lf('qss')), (R('qss'), Lf('ch')), (R('ch'), Lf('hud')),
             (R('kn5'), Lf('bl')), (R('bl'), Lf('glb')), (R('glb'), Lf('three'))]
    paths = [(f'M{x1} {y1}H{x2}', False) for (x1, y1), (x2, y2) in edges]
    cx_, cy_ = Bm('capi'); gx_, gy_ = Bm('ggpy'); qx, qy = Tp('qss')
    paths.append((f'M{cx_} {cy_}V{cy_+46}H{qx-25}V{qy}', True))          # C++ G-G (optional path)
    paths.append((f'M{gx_} {gy_}V{cy_+70}H{qx+25}V{qy}', False))         # Python G-G (published lap)
    tx, ty = R('three'); hx, hy, hw, hh = N['hud']
    paths.append((f'M{tx} {ty}H{tx+10}V{hy+hh-14}H{hx}', False))         # car into the HUD
    paths.append((f'M{hx+hw/2} {hy+hh}V{N["wk"][1]}', False))           # HUD published by the Worker
    for i, (d, dash) in enumerate(paths):
        b.append(f'<path d="{d}" fill="none" stroke="{E["body"]}" stroke-width="1.2"{" stroke-dasharray=\"5 4\"" if dash else ""}/>')
        b.append(f'<rect x="-3" y="-3" width="6" height="6" fill="{E["lime"] if dash or i < 3 else E["cyan"]}" stroke="{E["body"]}" stroke-width=".6">'
                 f'<animateMotion path="{d}" dur="{1.6 + (i % 4) * .3:.1f}s" begin="{.4 + i * .15:.2f}s" repeatCount="indefinite"/></rect>')
    b.append(T('G-G from C++ (optional)', 8.5, cx_ + 6, cy_ + 22, '#5a5a5a', 'jb'))
    b.append(T('G-G used for the published lap', 8.5, gx_ - 6, cy_ + 64, '#5a5a5a', 'jb', 'end'))
    # honesty strip
    note = ['The published HUD lap (102.16 s) used the Python G-G built from car fields. The C++ gg_diagram() path runs',
            'when the car XML exists and synthetic mode is off; the transient optimal_laptime() is registered but not yet green for FSAE.']
    for i, l in enumerate(note): b.append(T(l, 9.2, 32, H - 46 + i * 14, '#5a5a5a', 'jb'))
    b.append(orn.frame(W, H, E['body'], E['white'], E['cyan'], draw=True, dur=1.8))
    write(A + 'car/vm-pipeline.svg', svg(W, H, ''.join(b)))


# ------------------------------------------------------------------ Vehicle Model: the real QSS lap on the 2026 endurance map
HUDC = dict(bg='#0d1117', panel='#161b22', line='#30363d', fg='#c9d1d9', muted='#8b949e', thr='#00a65a', brk='#e53935')
def _mix(a, b, t):
    a = [int(a[i:i+2], 16) for i in (1, 3, 5)]; b = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
def track_map():
    D = json.load(open('/workspace/gh-v2-work/hudD.json')); C = HUDC
    W, H = 880, 600
    xs0, ys0, v, s_, t_ = D['x'], D['y'], D['v'], D['s'], D['time']
    n = len(xs0); T_lap = D['lapTime']; S = s_[-1]
    # rotate so the long axis lies across the page (principal axis)
    import numpy as np
    XY = np.array([xs0, ys0]).T; c0 = XY.mean(0); U, Sv, Vt = np.linalg.svd(XY - c0, full_matrices=False)
    R2 = (XY - c0) @ Vt.T; xs, ys = list(R2[:, 0]), list(R2[:, 1])
    mx0, my0, mw, mh = 28, 70, 824, 250
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    sc = min(mw / (maxx - minx), mh / (maxy - miny)) * .92
    ox = mx0 + (mw - (maxx - minx) * sc) / 2; oy = my0 + (mh - (maxy - miny) * sc) / 2
    pts = [(ox + (xs[i] - minx) * sc, oy + (maxy - ys[i]) * sc) for i in range(n)]
    d_all = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'
    b = [f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>',
         f'<rect x="{mx0}" y="{my0}" width="{mw}" height="{mh}" fill="#010409" stroke="{C["line"]}"/>']
    g = 25 * sc
    b.append(f'<pattern id="grid" width="{g:.2f}" height="{g:.2f}" patternUnits="userSpaceOnUse" x="{ox:.1f}" y="{oy:.1f}"><path d="M{g:.2f} 0H0V{g:.2f}" fill="none" stroke="{C["line"]}" stroke-width=".5"/></pattern>'
             f'<rect x="{mx0}" y="{my0}" width="{mw}" height="{mh}" fill="url(#grid)" opacity=".6"/>')
    b.append(T('FSAE ELECTRIC ENDURANCE 2026 · QSS LAP · UBCO 2026 EV', 11, 28, 40, E['white'], 'jb-b', tracking=60))
    b.append(T('real data: the lap payload inside public/hud.html, 1,224 samples, one per metre', 9.5, 28, 56, C['muted'], 'jb'))
    b.append(f'<path d="{d_all}" fill="none" stroke="{C["line"]}" stroke-width="{2 * D["halfWidth"] * sc:.1f}" stroke-linejoin="round"/>')
    vmin, vmax = min(v), max(v); q = lambda x: min(7, int(8 * (x - vmin) / (vmax - vmin + 1e-9)))
    runs = []; cur = [0]
    for i in range(1, n):
        if q(v[i]) != q(v[cur[0]]): runs.append(cur + [i]); cur = [i]
        else: cur.append(i)
    runs.append(cur + [0])
    for r in runs:
        dd = 'M' + ' L'.join(f'{pts[i][0]:.1f} {pts[i][1]:.1f}' for i in r)
        b.append(f'<path d="{dd}" fill="none" stroke="{_mix(E["cyan"], E["lime"], q(v[r[0]]) / 7)}" stroke-width="2.4" stroke-linejoin="round"/>')
    x0_, y0_ = pts[0]
    b.append(f'<rect x="{x0_-5:.1f}" y="{y0_-5:.1f}" width="10" height="10" fill="none" stroke="{E["white"]}" stroke-width="1.4"/>' + T('S/F', 9, x0_ + 9, y0_ - 7, E['white'], 'jb-b'))
    step = 6; idx = list(range(0, n, step)) + [n - 1]
    kt = ';'.join(f'{t_[i] / T_lap:.4f}' for i in idx); kp = ';'.join(f'{s_[i] / S:.4f}' for i in idx)
    dur = T_lap / 4
    d_open = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    b.append(f'<g><animateMotion path="{d_open}" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="linear" keyTimes="{kt}" keyPoints="{kp}"/>'
             f'<circle r="10" fill="{E["lime"]}" opacity=".25"/><circle r="4.5" fill="{E["lime"]}" stroke="{E["body"]}" stroke-width="1.2"/></g>')
    for k in range(8):
        b.append(f'<rect x="{mx0 + 14 + k*14}" y="{my0 + mh - 20}" width="14" height="6" fill="{_mix(E["cyan"], E["lime"], k/7)}"/>')
    b.append(T(f'{vmin*3.6:.0f}', 8.5, mx0 + 14, my0 + mh - 25, C['muted'], 'jb') + T(f'{vmax*3.6:.0f} km/h', 8.5, mx0 + 14 + 8*14, my0 + mh - 25, C['muted'], 'jb', 'end'))
    b.append(T('grid 25 m · car marker runs on the lap’s own time channel at 4× speed', 8.5, mx0 + mw - 12, my0 + mh - 12, C['muted'], 'jb', 'end'))
    # charts
    rx, rw = 28, 540
    def chart(y, h, vals, col, label, top, fill=False):
        g_ = [f'<rect x="{rx}" y="{y}" width="{rw}" height="{h}" fill="{C["panel"]}" stroke="{C["line"]}"/>']
        pts_ = [(rx + rw * s_[i] / S, y + h - (h - 6) * vals[i] / top) for i in range(n)]
        dd = 'M' + ' L'.join(f'{x:.1f} {yy:.1f}' for x, yy in pts_)
        if fill: g_.append(f'<path d="{dd} L{rx+rw} {y+h} L{rx} {y+h} Z" fill="{col}" opacity=".14"/>')
        g_.append(f'<path d="{dd}" fill="none" stroke="{col}" stroke-width="1.2"/>')
        g_.append(T(label, 8.5, rx + 6, y + 12, C['muted'], 'jb'))
        return ''.join(g_)
    cy = 346
    b.append(chart(cy, 110, v, E['cyan'], 'SPEED  0–30 m/s', 30, True))
    b.append(chart(cy + 118, 34, D['tps'], C['thr'], 'THROTTLE', 1.05, True))
    b.append(chart(cy + 158, 34, D['bps'], C['brk'], 'BRAKE', 1.05, True))
    vals = ';'.join(f'{rx + rw * s_[i] / S:.1f}' for i in idx)
    b.append(f'<rect x="{rx}" y="{cy}" width="1.4" height="192" fill="{E["lime"]}"><animate attributeName="x" dur="{dur:.2f}s" repeatCount="indefinite" calcMode="linear" keyTimes="{kt}" values="{vals}"/></rect>')
    b.append(T('distance along the lap, 0 – 1,225 m', 8.5, rx + rw, cy + 206, C['muted'], 'jb', 'end'))
    nums = [('lap time', f'{T_lap:.2f} s'), ('lap length', f'{S:,.1f} m'), ('top speed', f'{vmax*3.6:.0f} km/h'),
            ('slowest corner', f'{vmin*3.6:.0f} km/h'), ('peak lateral', f'{max(map(abs, D["ay"])):.2f} g'), ('peak braking', f'{-min(D["ax"]):.2f} g'),
            ('peak accel', f'{max(D["ax"]):.2f} g'), ('full throttle', f'{100*sum(1 for x in D["tps"] if x > .99)/n:.0f} % of lap')]
    nx0 = 596
    for i, (k, val) in enumerate(nums):
        yy = cy + 10 + (i // 2) * 46; xx = nx0 + (i % 2) * 132
        b.append(fade(.3 + i * .1, T(k.upper(), 8, xx, yy, C['muted'], 'jb', tracking=60) + T(val, 15, xx, yy + 20, E['white'], 'jb-b'), .4))
    b.append(T('G-G for this lap: Python, from car fields. Track: OpenTRACK Shape, 449 segments, traced from the official FSAE map.', 8.5, 28, H - 22, C['muted'], 'jb'))
    b.append(orn.frame(W, H, C['line'], C['bg'], E['cyan'], draw=True, dur=1.8))
    write(A + 'car/vm-track.svg', svg(W, H, ''.join(b)))


# ------------------------------------------------------------------ Vehicle Model: the numbers (from ubco-2026-ev.xml and the C++)
VM_NUMS = [
    ('CAR · ubco-2026-ev.xml', [('mass', '277.2 kg'), ('wheelbase', '1.620 m'), ('track F / R', '1.225 / 1.220 m'),
                                ('Ixx · Iyy · Izz', '30 · 90 · 110 kg·m²'), ('tyre radius', '0.203 m')]),
    ('POWERTRAIN · AERO', [('motor', '80 kW · 240 N·m'), ('gear ratio', '4.8 : 1'), ('regen coefficient', '0.3'),
                           ('CL · CD · area', '3.77 · 1.40 · 1.14 m²'), ('brake bias', '53 % front')]),
    ('SUSPENSION · TYRES', [('wheel rate F / R', '130.0 / 143.9 kN/m'), ('static camber', '−1.0°'), ('camber gain', '0.3 × roll angle'),
                            ('tyre optimum', '80 °C (353.15 K)'), ('model', 'Pacejka, 4 tyres')]),
    ('THE C++', [('FSAE model code', '1,146 lines'), ('tests', '18 GTest cases'), ('steady state', '10 unknowns · 14 eqns'),
                 ('extra states', '4 tyre temperatures'), ('scalar types', 'double · CppAD::AD')]),
]
def vm_numbers():
    W, H = 880, 250
    b = [f'<rect width="{W}" height="{H}" fill="{E["white"]}"/>']
    cw = (W - 64 - 3 * 12) / 4
    for i, (title, rows) in enumerate(VM_NUMS):
        x = 32 + i * (cw + 12); y = 34; cpp = title == 'THE C++'
        g = [f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{H-70}" fill="{E["body"] if cpp else "#ffffff"}" stroke="{E["body"]}" stroke-width="1.2"/>',
             f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="4" fill="{E["lime"] if cpp else E["cyan"]}"/>',
             T(title, 9.5, x + 12, y + 24, E['white'] if cpp else E['body'], 'jb-b', tracking=50)]
        for j, (k, v) in enumerate(rows):
            yy = y + 48 + j * 26
            g.append(T(k, 8.5, x + 12, yy, '#9aa4ad' if cpp else '#5a5a5a', 'jb'))
            g.append(T(v, 11, x + 12, yy + 13, E['lime'] if cpp else E['body'], 'jb-b'))
        b.append(fade(.2 + i * .2, ''.join(g), .5))
    b.append(T('Wheel rate kw in series with tyre radial stiffness kt (240 kN/m), plus damper and anti-roll; contact load Fz = smooth_pos(kt·w + cs·ṡ).', 8.5, 32, H - 20, '#5a5a5a', 'jb'))
    b.append(orn.frame(W, H, E['body'], E['white'], E['cyan'], draw=True, dur=1.4, crest_on=False))
    write(A + 'car/vm-numbers.svg', svg(W, H, ''.join(b)))

# __main__ (keep last)
if __name__ == '__main__':
    import sys
    for k in sys.argv[1:]: globals()[k]()
