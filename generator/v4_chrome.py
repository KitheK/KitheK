"""v4: one blue system for the profile README chrome.
Name card, skill panel, frame top / bottom and section divider (the same approach as KitheK/scorecard's frame-coins46 + divider-lys33),
each in a light and a dark variant. Ornament is still pl.30 / pl.12 / Mulier p.01, recoloured to the page blue.
Palette: Libretto action blue #103dff (light) / #5b7cff (dark), EV1 cyan #00aeef, EV1 lime #d4ff00 (dark highlight)."""
import os, json, math, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2lib import *
import orn, illum_K
from headings import fade, reveal_right, write as _write
def write(path, s):
    if path.endswith('-dark.svg'): s = s.replace('>', '><style>:root{color-scheme:dark}</style>', 1)
    _write(path, s)

A = '/workspace/github-profile-v2/assets/'
WORK = '/workspace/gh-v2-work/v4/'; os.makedirs(WORK, exist_ok=True)

PALS = {
 'light': dict(bg='#ffffff', panel='#f4f7ff', tint='#e4ebff', line='#103dff', soft='#9fb4f0', ink='#0a1447', mute='#4b5a8f',
               cyan='#0086c3', hi='#103dff', chipfg='#ffffff', grid='#c3cff0',
               mot=dict(ground='#dbe4ff', band='#9fb4f0', leaf='#103dff', sage='#6f8bff', taupe='#8a96b8', violet='#4a63e0', paper='#f4f7ff', rose='#bcd0ff', ink='#0a1447',
                        shade='#9fb4f0', cream='#e4ebff', gold='#00aeef', terracotta='#00aeef', yolk='#00aeef', wash='#e4ebff', olive='#103dff', green='#103dff', yellow='#00aeef', red='#4a63e0'),
               K=dict(ink=(10, 20, 71), tint=(159, 180, 240), a=.34)),
 'dark':  dict(bg='#0d1117', panel='#0f1a3d', tint='#16245a', line='#5b7cff', soft='#2b3f8f', ink='#e6ecff', mute='#9fb0e6',
               cyan='#00aeef', hi='#d4ff00', chipfg='#0b1230', grid='#25346e',
               mot=dict(ground='#16245a', band='#2b3f8f', leaf='#5b7cff', sage='#3d58c8', taupe='#6677b0', violet='#8aa2ff', paper='#0f1a3d', rose='#2b3f8f', ink='#c9d6ff',
                        shade='#2b3f8f', cream='#16245a', gold='#00aeef', terracotta='#00aeef', yolk='#d4ff00', wash='#16245a', olive='#5b7cff', green='#5b7cff', yellow='#00aeef', red='#8aa2ff'),
               K=dict(ink=(205, 218, 255), tint=(91, 124, 255), a=.30)),
}
_T = T
def T(text, size, x, y, fill, key='inter', anchor='start', tracking=0, extra='', features=None):
    if key.startswith('jb') and features is None: features = {'kern': True, 'liga': False, 'calt': False}
    return _T(text, size, x, y, fill, key, anchor, tracking, extra, features)

def f1(v): return ('%.1f' % v).rstrip('0').rstrip('.')

# ---------------------------------------------------------------- shared components
def chip(x, y, text, P, size=9.5, key='jb-b', pad=8, h=18, fill=None, fg=None):
    """label chip: solid accent block, mono caps (the same chip every card uses)"""
    w = measure(text, size, key, 60) + pad * 2
    return (f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{h}" fill="{fill or P["line"]}"/>'
            + T(text, size, x + pad, y + h / 2 + size * .36, fg or P['chipfg'], key, tracking=60)), w

def card_frame(w, h, P, draw=True, dur=2.0, studs=True, inset=6, c=None):
    """the shared card border: double rule, corner studs and side knots (pl.12 binding), as on every blue panel"""
    c = c or P['line']; a, b = inset, inset + 5
    per = 2 * (w + h); g = []
    if draw:
        g.append(f'<style>.cf{{stroke-dasharray:{per};stroke-dashoffset:{per};animation:cfd {dur}s cubic-bezier(.6,0,.2,1) forwards}}@keyframes cfd{{to{{stroke-dashoffset:0}}}}</style>')
    for i, (q, sw) in enumerate(((a, 1.6), (b, .8))):
        g.append(f'<path class="cf" d="M{q} {q}H{w-q}V{h-q}H{q}Z" fill="none" stroke="{c}" stroke-width="{sw}"/>')
    if studs:
        m = (a + b) / 2
        for x, y, hz in [(m, m, 0), (w - m, m, 0), (m, h - m, 0), (w - m, h - m, 0), (w / 2, m, 1), (w / 2, h - m, 1), (m, h / 2, 0), (w - m, h / 2, 0)]:
            g.append(orn.knot(x, y, c, P['panel'], bool(hz) is False and False or bool(hz), .8))
    return ''.join(g)

def mgroup(name, P, x, y, s, extra=''):
    body, mw, mh = motif_g(name, P['mot'])
    return f'<g transform="translate({f1(x)} {f1(y)}) scale({s:.4f})" {extra}>{body}</g>', mw * s, mh * s

# ---------------------------------------------------------------- frame top / bottom + divider (scorecard's frame-coins46 / divider-lys33)
def frame_top(mode, bottom=False):
    P = PALS[mode]; W, H = 880, 112
    c = P['line']; g = []
    g.append(f'<defs><linearGradient id="fadeY" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".85" stop-color="#fff" stop-opacity="0"/></linearGradient>'
             f'<mask id="rail"><rect x="0" y="0" width="{W}" height="{H}" fill="url(#fadeY)"/></mask></defs>')
    per = W
    g.append(f'<style>.fd{{stroke-dasharray:900;stroke-dashoffset:900;animation:fdd 1.8s cubic-bezier(.6,0,.2,1) forwards}}@keyframes fdd{{to{{stroke-dashoffset:0}}}}'
             f'.fp{{opacity:0;animation:fpp .8s ease-out 1.1s forwards}}@keyframes fpp{{to{{opacity:1}}}}</style>')
    # top double rule (from corner to corner), the rails run down both sides and fade (mask)
    g.append(f'<path class="fd" d="M30 18H{W-30}" stroke="{c}" stroke-width="1.8" fill="none"/>')
    g.append(f'<path class="fd" d="M30 24H{W-30}" stroke="{c}" stroke-width=".8" fill="none"/>')
    g.append(f'<g mask="url(#rail)"><path class="fd" d="M14 30V{H}M20 36V{H}M{W-14} 30V{H}M{W-20} 36V{H}" stroke="{c}" stroke-width="1" fill="none"/></g>')
    # coins on the rule, as in the scorecard rail: square studs with a cross, every 220 px
    for x in (220, 440, 660):
        g.append(f'<g class="fp"><rect x="{x-9}" y="12" width="18" height="18" fill="{P["panel"]}" stroke="{c}" stroke-width="1.2"/>'
                 f'<path d="M{x-5} 21H{x+5}M{x} 16V26" stroke="{c}" stroke-width="1.2"/><rect x="{x-2}" y="19" width="4" height="4" fill="{P["cyan"]}"/></g>')
    # corner medallions: a pl.30 blossom on a ring, whiplash stems drawn along the rule
    for sx, x0 in ((1, 14), (-1, W - 14)):
        bl, bw, bh = mgroup('p30-blossom', P, 0, 0, .34)
        cx, cy = x0 + sx * 16, 28
        g.append(f'<g class="fp"><circle cx="{cx}" cy="{cy}" r="21" fill="{P["panel"]}" stroke="{c}" stroke-width="1.6"/><circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="{c}" stroke-width=".7"/>'
                 f'<clipPath id="cc{sx+1}"><circle cx="{cx}" cy="{cy}" r="16"/></clipPath><g clip-path="url(#cc{sx+1})"><g transform="translate({cx-bw/2:.1f} {cy-bh/2:.1f})">{bl}</g></g></g>')
        # stems curling off the medallion
        d = f'M{cx+sx*22} {cy+2}C{cx+sx*58} {cy+34} {cx+sx*30} {cy+52} {cx+sx*70} {cy+56}'
        d2 = f'M{cx+sx*20} {cy+10}C{cx+sx*30} {cy+30} {cx+sx*4} {cy+46} {cx+sx*14} {cy+74}'
        g.append(f'<g mask="url(#rail)"><path class="fd" d="{d}" fill="none" stroke="{c}" stroke-width="1.4"/><path class="fd" d="{d2}" fill="none" stroke="{P["cyan"]}" stroke-width="1.1"/></g>')
        for (px, py, r) in ((cx + sx * 70, cy + 56, 3.2), (cx + sx * 14, cy + 74, 2.6)):
            g.append(f'<circle class="fp" cx="{px}" cy="{py}" r="{r}" fill="{P["cyan"]}"/>')
    body = ''.join(g)
    if bottom: body = f'<g transform="translate(0 {H}) scale(1 -1)">{body}</g>'
    return svg(W, H, body, f' role="img" aria-label=""')

def divider(mode):
    P = PALS[mode]; W, H = 880, 76
    body, mw, mh = motif_g('p30-frieze', P['mot']); s = 0.30; per = mw * s
    n = int(W / per) + 2
    uses = ''.join(f'<use href="#fz" transform="translate({i*per:.1f} {-mh*s*0.12:.1f}) scale({s})"/>' for i in range(n))
    g = [f'<defs><g id="fz">{body}</g><linearGradient id="fx" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".16" stop-color="#fff"/><stop offset=".84" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         f'<mask id="mx"><rect width="{W}" height="{H}" fill="url(#fx)"/></mask><clipPath id="cl"><rect x="0" y="10" width="{W}" height="{H-20}"/></clipPath></defs>',
         f'<g mask="url(#mx)"><rect x="0" y="10" width="{W}" height="{H-20}" fill="{P["tint"]}"/><g clip-path="url(#cl)">{uses}</g>'
         f'<path d="M0 10H{W}M0 {H-10}H{W}" stroke="{P["line"]}" stroke-width="1.2"/><path d="M0 14H{W}M0 {H-14}H{W}" stroke="{P["line"]}" stroke-width=".5"/></g>']
    return svg(W, H, ''.join(g), ' role="img" aria-label=""')

# ---------------------------------------------------------------- name card
def reveal_upK(x, y, w, h, body, t=0.2, d=1.8):
    return (f'<clipPath id="kc"><rect x="{x-10}" y="{y+h+10}" width="{w+20}" height="0">'
            f'<animate attributeName="y" from="{y+h+10}" to="{y-10}" begin="{t}s" dur="{d}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/>'
            f'<animate attributeName="height" from="0" to="{h+20}" begin="{t}s" dur="{d}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect></clipPath>'
            f'<g clip-path="url(#kc)">{body}</g>')

def header(mode):
    P = PALS[mode]; W, H = 880, 392
    b = [f'<rect width="{W}" height="{H}" fill="{P["panel"]}"/>']
    fz = orn.frieze(18, 18, W - 36, 84, P['mot'], 0.36, clip_id='fzh')
    b.append(reveal_right(18, 18, W - 36, 84, fz, 0.1, 2.0, 'rh'))
    b.append(orn.hairline(18, W - 18, 106, P['line'], 1.2))
    k = PALS[mode]['K']
    kp = WORK + f'illum-K-{mode}.png'; kw, kh = illum_K.make(kp, ink=k['ink'], tint=k['tint'], tint_a=k['a'])
    small = WORK + f'illum-K-{mode}-sm.png'
    Image.open(kp).resize((kw // 2, kh // 2), Image.LANCZOS).quantize(96, method=Image.FASTOCTREE, dither=Image.NONE).save(small, optimize=True)
    Kh = 258; Kw = Kh * kw / kh; kx, ky = 52, 122
    b.append(reveal_upK(kx, ky, Kw, Kh, f'<image x="{kx}" y="{ky}" width="{Kw:.1f}" height="{Kh}" href="{data_uri(small)}"/>'))
    nx = kx + Kw * 0.93; base = ky + Kh * 0.685 + 6
    for i, (d, x0, adv) in enumerate(glyphs('ithe Kisia', 96, 'pal', nx, base, features={'kern': True, 'liga': True, 'ss01': True})):
        b.append(fade(1.0 + i * 0.07, f'<path fill="{P["ink"]}" d="{d}"/>', .6))
    ch, cw = chip(nx + 6, base + 30, 'SOFTWARE ENGINEER  ·  UBC', P, 12, 'jb-b', 12, 28)
    b.append(fade(1.9, ch))
    b.append(fade(2.0, f'<path d="M{nx+6+cw+12:.1f} {base+44}H{nx+6+cw+12+90:.1f}" stroke="{P["line"]}" stroke-width="1"/><rect x="{nx+6+cw+12+90:.1f}" y="{base+41}" width="6" height="6" fill="{P["cyan"]}"/>'))
    # pl.12 ring, blue, a pl.30 blossom at its centre
    cx, cy, r = 768, 214, 58
    ring = orn.ring(cx, cy, r, P['line'], P['tint'], P['soft'], P['panel'], n=20, band=14, spin=90)
    bl, bw, bh = mgroup('p30-blossom', P, cx - 55 * .75, cy - 52 * .75, .75)
    b.append(fade(1.4, f'<circle cx="{cx}" cy="{cy}" r="{r-12}" fill="{P["tint"]}"/>' + ring + f'<clipPath id="bc"><circle cx="{cx}" cy="{cy}" r="{r-24}"/></clipPath><g clip-path="url(#bc)">{bl}</g>', 1.2))
    b.append(card_frame(W, H, P, True, 2.2))
    return svg(W, H, ''.join(b), ' role="img" aria-label=""')

# ---------------------------------------------------------------- skills panel
SKILLS = [
    ('Languages', None, 'GitHub byte counts, 15 own public repos'),
    ('Vehicle simulation', 'Sprung 6-DOF FSAE car in C++ (fastest-lap fork), quasi-steady-state laps from G-G envelopes, tyre thermal grip, aero maps.', 'Vehicle-Model-V2'),
    ('Embedded & hardware', 'ESP32-S3 driving a Roomba 650 with a camera; dyno software for CAN decoding, pedal voltages, watchdog and run state.', 'Code-Sweep · Dyno-Project'),
    ('Computer vision', 'MediaPipe in the browser: students teach the robot an object and it becomes a variable in their code.', 'Code-Sweep'),
    ('LLM agents', 'MCP tool servers behind a gateway, a human approval before every write, agent memory; finance and outreach agents.', 'Conductor (COSC 499) · Alfred · Medici'),
    ('Web & front end', 'React and TypeScript, three.js / WebGL, Leaflet, Cloudflare Workers with Durable Objects, Python in the browser via Pyodide.', 'libretto · Vehicle-Model-V2 HUD'),
    ('GIS & mapping', 'WGS84 lines to local metres, rigid Kabsch alignment of a track onto satellite imagery, GPS route recording on Mapbox.', 'fsae-ev-endurance-map · Sierra · GISC 380'),
    ('Parallel computing', 'Taking COSC 407 at UBCO this term. No public repo for it yet.', 'COSC 407 (coursework)'),
    ('Type & design', 'Libretto Paléologue, a Belle Époque display face after Mulier and Mucha; the ornament on this page.', 'libretto'),
]
def wrap(text, size, key, maxw):
    lines = ['']
    for w_ in text.split():
        if measure((lines[-1] + ' ' + w_).strip(), size, key) > maxw: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    return lines

def skills(mode):
    P = PALS[mode]; W, H = 880, 650
    D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hud-data.json')))
    b = [f'<rect width="{W}" height="{H}" fill="{P["panel"]}"/>']
    chp, cw0 = chip(34, 32, 'SKILL SET', P, 11, 'jb-b', 10, 24)
    b.append(fade(.1, chp))
    b.append(fade(.2, T('What the repositories actually show', 34, 34 + cw0 + 16, 54, P['ink'], 'pal')))
    b.append(orn.hairline(34, W - 34, 74, P['line'], .8))
    cw, ch, gx, gy, x0, y0 = 264, 158, 14, 14, 30, 92
    for i, (name, body, ev) in enumerate(SKILLS):
        cx = x0 + (i % 3) * (cw + gx); cy = y0 + (i // 3) * (ch + gy); t = 0.5 + i * 0.18
        g = [f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="{P["bg"] if mode=="light" else P["tint"]}" stroke="{P["line"]}" stroke-width="1"/>',
             f'<path d="M{cx} {cy+10}V{cy}H{cx+10}M{cx+cw-10} {cy}H{cx+cw}V{cy+10}M{cx+cw} {cy+ch-10}V{cy+ch}H{cx+cw-10}M{cx+10} {cy+ch}H{cx}V{cy+ch-10}" fill="none" stroke="{P["line"]}" stroke-width="2.4"/>']
        c_, w_ = chip(cx + 12, cy + 12, name.upper(), P, 9.5, 'jb-b', 8, 20)
        g.append(c_); g.append(f'<rect x="{cx+12+w_+6}" y="{cy+19}" width="5" height="5" fill="{P["cyan"]}"/>')
        if body is None:
            mxv = D['langs'][0][1]
            for j, (ln, fr) in enumerate(D['langs'][:5]):
                yy = cy + 48 + j * 17; bw = 118 * fr / mxv
                g.append(T(ln, 10.5, cx + 14, yy + 8, P['ink'], 'inter-m'))
                g.append(f'<rect x="{cx+92}" y="{yy}" width="118" height="8" fill="{P["grid"]}" opacity=".5"/>')
                g.append(f'<rect x="{cx+92}" y="{yy}" width="{bw:.1f}" height="8" fill="{P["line"] if j % 2 == 0 else P["cyan"]}">'
                         f'<animate attributeName="width" from="0" to="{bw:.1f}" begin="{t+.3+j*.08:.2f}s" dur=".9s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect>')
                g.append(T(f'{fr*100:.1f}%', 9.5, cx + cw - 14, yy + 8, P['mute'], 'jb', 'end'))
        else:
            for j, l in enumerate(wrap(body, 11.5, 'inter', cw - 28)[:5]):
                g.append(T(l, 11.5, cx + 14, cy + 56 + j * 16, P['ink'], 'inter'))
        evl = wrap(ev, 9, 'jb', cw - 44)
        g.append(f'<path d="M{cx+14} {cy+ch-24-11*(len(evl)-1)}H{cx+cw-14}" stroke="{P["grid"]}" stroke-width=".8" stroke-dasharray="2 3"/>')
        for j, l in enumerate(evl):
            g.append(T(('› ' if j == 0 else '  ') + l, 9, cx + 14, cy + ch - 11 - 11 * (len(evl) - 1 - j), P['mute'], 'jb'))
        b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur=".6s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" begin="{t:.2f}s" dur=".6s" fill="freeze"/>{"".join(g)}</g>')
    b.append(card_frame(W, H, P, True, 2.0))
    return svg(W, H, ''.join(b), ' role="img" aria-label=""')

if __name__ == '__main__':
    what = sys.argv[1:] or ['frame', 'divider', 'header', 'skills']
    for m in ('light', 'dark'):
        if 'frame' in what:
            write(A + f'frame-top-{m}.svg', frame_top(m)); write(A + f'frame-bottom-{m}.svg', frame_top(m, True))
        if 'divider' in what: write(A + f'divider-{m}.svg', divider(m))
        if 'header' in what: write(A + f'header-{m}.svg', header(m))
        if 'skills' in what: write(A + f'skills-{m}.svg', skills(m))
