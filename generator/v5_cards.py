"""v5: everything that is not a project card, drawn in the project-card convention (sampled from card-car / card-dyno / headings.card):
880 px wide plate, flat near-white ground, pl.12 double rule with a crest and corner / mid-side knots (orn.frame), mono kicker in the accent,
Libretto Paleologue display title, outlined mono chips, pl.30 pods and whiplash stems at the right edge, a pl.12 ring portrait on the left.
One palette (the Vehicle Model card's #f4f4f4 ground, #1a1a1a ink and #00aeef accent with the Dyno card's greys), the same on GitHub light and dark,
as the project cards already are."""
import os, sys, math, random, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from v2lib import *
import orn
from headings import fade, reveal_up, reveal_right
from v4_ascii import Glyphs, row_anim, avatar_grid, RAMP, SPRITES
A = '/workspace/github-profile-v2/assets/'
M = dict(bg='#f4f4f4', white='#ffffff', line='#1a1a1a', ink='#1a1a1a', sub='#4a4a4a', mid='#8a8a8a', grid='#d4d4d4', acc='#00aeef', ringfill='#ececec', leaf='#c7c7c7',
         mot={'sage': '#c7c7c7', 'leaf': '#1a1a1a', 'gold': '#00aeef', 'violet': '#1a1a1a', 'taupe': '#8a8a8a', 'ink': '#1a1a1a', 'cream': '#f4f4f4', 'paper': '#f4f4f4',
              'ground': '#e6e6e6', 'band': '#9a9a9a', 'rose': '#d9d9d9'})
def write(path, s): open(path, 'w').write(s); print(os.path.basename(path), len(s) // 1024, 'KB')
_T = T
def T(text, size, x, y, fill, key='inter', anchor='start', tracking=0, extra='', features=None):
    if key.startswith('jb') and features is None: features = {'kern': True, 'liga': False, 'calt': False}
    return _T(text, size, x, y, fill, key, anchor, tracking, extra, features)
def f1(v): return ('%.1f' % v).rstrip('0').rstrip('.')
def outline_chip(x, y, text, key='jb', size=10.5, h=22, pad=9, rx=3, fill='none'):
    w = measure(text, size, key) + pad * 2
    return f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{h}" rx="{rx}" fill="{fill}" stroke="{M["line"]}"/>' + T(text, size, x + pad, y + h / 2 + size * .36, M['ink'], key), w

# ------------------------------------------------------------------ intro card (the ASCII avatar, name and role)
def intro():
    W, H = 880, 330; random.seed(11)
    G = Glyphs(9.0); b = [f'<rect width="{W}" height="{H}" fill="{M["bg"]}"/>']
    cap, cw, ch = orn.p30('p30-cap', M['mot'], W - 30 - 105, (H - 202) / 2, .35)
    b.append(reveal_up(W - 30 - 105, (H - 202) / 2, 105, 202, cap, 0.3, 1.8, 'capi'))
    # ring portrait with the avatar as ASCII
    cx, cy, R = 150, H / 2, 122
    CW, CH = 5.4, 9.0; cols, rows = 36, 22
    grid = avatar_grid(cols, rows, 'light'); ox, oy = cx - cols * CW / 2, cy - rows * CH / 2
    tone = [M['grid'], M['mid'], M['mid'], M['sub'], M['ink'], M['ink']]
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{M["ringfill"]}"/><circle cx="{cx}" cy="{cy}" r="{R-24}" fill="{M["white"]}"/>')
    body = []; t0 = 0.8
    for r in range(rows):
        fin, noi = [], []
        for c in range(cols):
            if ((c + .5 - cols / 2) / (cols / 2)) ** 2 + ((r + .5 - rows / 2) / (rows / 2)) ** 2 > .9: continue
            x = ox + c * CW; y = oy + r * CH + CH * .85; v = grid[r, c]; chh = RAMP[min(9, int(v * 10))]
            col = M['acc'] if (random.random() < .05 and v > .5) else tone[min(5, int(v * 6))]
            if chh != ' ': fin.append(G.use(chh, x, y, col))
            noi.append(G.use(random.choice('01/\\<>{}[]#+=:'), x, y, M['acc']))
        ta = t0 + r * .09
        body.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{ta:.2f}s" fill="freeze"/>{"".join(fin)}</g>')
        body.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{max(0, ta-.45):.2f}s"/><set attributeName="opacity" to="0" begin="{ta:.2f}s" fill="freeze"/>{"".join(noi)}</g>')
    y0, y1 = oy, oy + rows * CH
    scan = (f'<rect x="{cx-R+26}" width="{2*R-52}" height="6" fill="{M["acc"]}" opacity="0"><animate attributeName="y" values="{y0:.1f};{y1:.1f}" dur="6s" begin="3.2s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.45;.45;0" keyTimes="0;.08;.92;1" dur="6s" begin="3.2s" repeatCount="indefinite"/></rect>')
    b.append(f'<clipPath id="avc"><circle cx="{cx}" cy="{cy}" r="{R-24}"/></clipPath><g clip-path="url(#avc)">{"".join(body)}{scan}</g>')
    b.append(orn.ring(cx, cy, R, M['line'], M['ringfill'], M['leaf'], M['bg'], n=30, band=21, spin=60))
    # text column
    x0 = 316
    b.append(fade(0.2, T('SOFTWARE ENGINEER  ·  UBC', 11, x0, 84, M['acc'], 'jb', tracking=90)))
    size = 62; base = 150
    for i, (d, gx, adv) in enumerate(glyphs('Kithe Kisia', size, 'pal', x0, base, features={'kern': True, 'liga': True, 'ss01': True})):
        t = .5 + i * .11
        if d:
            nz = ''.join(Glyphs.use(G, random.choice('01#/\\+*<>@%'), gx + adv * .12 + k * 5.4, base - 6 - random.random() * 30, M['acc']) for k in range(max(1, int(adv / 5.4))))
            b.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{max(0, t-.4):.2f}s"/><set attributeName="opacity" to="0" begin="{t:.2f}s" fill="freeze"/>{nz}</g>')
            b.append(fade(t, f'<path fill="{M["ink"]}" d="{d}"/>', .5))
    b.append(f'<path d="M{x0} 170H{x0+360}" stroke="{M["line"]}" stroke-width=".8" stroke-dasharray="360" stroke-dashoffset="360"><animate attributeName="stroke-dashoffset" to="0" begin="1.6s" dur=".9s" fill="freeze"/></path>')
    # typed `ls projects/`, then the five projects as chips
    G2 = Glyphs(12.5); line = '$ ls projects/'; adv = 12.5 * .6; ty = 202
    vals = ';'.join(f'{adv*i:.1f}' for i in range(len(line) + 1)); st = 2.2
    kt = ';'.join(f'{(i*.05)/(len(line)*.05):.4f}' for i in range(len(line) + 1))
    glyph = ''.join(G2.use(chh, x0 + i * adv, ty, M['sub']) for i, chh in enumerate(line))
    b.append(f'<clipPath id="tyi"><rect x="{x0-2}" y="{ty-12}" width="0" height="18"><animate attributeName="width" values="{vals}" keyTimes="{kt}" calcMode="discrete" dur="{len(line)*.05:.2f}s" begin="{st}s" fill="freeze"/></rect></clipPath><g clip-path="url(#tyi)">{glyph}</g>')
    x = x0; cy2 = 222
    for i, name in enumerate(['Vehicle', 'Dyno', 'Sierra', 'Conductor', 'CodeSweep']):
        c_, w_ = outline_chip(x, cy2, name, 'jb', 10.5)
        b.append(fade(3.1 + i * .22, c_, .4)); x += w_ + 6
    b.append(f'<rect x="{x0 + (len(line)+1)*adv:.1f}" y="{ty-11}" width="7" height="14" fill="{M["acc"]}" opacity="0"><set attributeName="opacity" to="1" begin="2.9s"/><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.05s" begin="3.0s" repeatCount="indefinite"/></rect>')
    b.append(orn.frame(W, H, M['line'], M['bg'], M['acc'], draw=True, dur=1.6, crest_on=True))
    return svg(W, H, f'<defs>{G.defs()}{G2.defs()}</defs>' + ''.join(b), ' role="img" aria-label=""')

# ------------------------------------------------------------------ skills card
SK_ACC = ['#1a1a1a', '#00aeef', '#b39cff', '#b39cff', '#ff8f4a', '#00aeef', '#2C5926', '#1a1a1a', '#1a1a1a']   # each cell's dot is its project card's accent
def skills():
    import v4_chrome as C
    W, H = 880, 664
    D = json.load(open(os.path.join(HERE, 'hud-data.json')))
    b = [f'<rect width="{W}" height="{H}" fill="{M["bg"]}"/>']
    cap, cw, ch = orn.p30('p30-cap', M['mot'], W - 30 - 56, 20, .16)
    b.append(reveal_up(W - 30 - 56, 20, 56, 92, cap, 0.3, 1.6, 'caps'))
    b.append(fade(.2, T('WHAT THE REPOSITORIES ACTUALLY SHOW', 10.5, 36, 52, M['acc'], 'jb', tracking=90)))
    b.append(fade(.4, T('Skill Set', 46, 36, 100, M['ink'], 'pal', features={'kern': True, 'liga': True, 'ss01': True}), 1.0))
    cw, chh, gx, gy, x0, y0 = 264, 162, 12, 12, 34, 124
    for i, (name, body, ev) in enumerate(C.SKILLS):
        cx = x0 + (i % 3) * (cw + gx); cy = y0 + (i // 3) * (chh + gy); t = .6 + i * .16
        g = [f'<rect x="{cx}" y="{cy}" width="{cw}" height="{chh}" rx="3" fill="{M["white"]}" stroke="{M["line"]}"/>']
        c_, w_ = outline_chip(cx + 12, cy + 12, name, 'jb', 10, 20, 8)
        g.append(c_); g.append(f'<rect x="{cx+12+w_+7}" y="{cy+19}" width="6" height="6" fill="{SK_ACC[i]}" stroke="{M["line"]}" stroke-width=".6"/>')
        if body is None:
            mxv = D['langs'][0][1]
            for j, (ln, fr) in enumerate(D['langs'][:5]):
                yy = cy + 50 + j * 17; bw = 118 * fr / mxv
                g.append(T(ln, 10.5, cx + 14, yy + 8, M['ink'], 'inter-m'))
                g.append(f'<rect x="{cx+92}" y="{yy}" width="118" height="8" fill="{M["grid"]}" opacity=".6"/>')
                g.append(f'<rect x="{cx+92}" y="{yy}" width="{bw:.1f}" height="8" fill="{M["line"] if j % 2 == 0 else M["acc"]}">'
                         f'<animate attributeName="width" from="0" to="{bw:.1f}" begin="{t+.3+j*.08:.2f}s" dur=".9s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .7 .2 1"/></rect>')
                g.append(T(f'{fr*100:.1f}%', 9.5, cx + cw - 14, yy + 8, M['sub'], 'jb', 'end'))
        else:
            for j, l in enumerate(C.wrap(body, 11.5, 'inter', cw - 28)[:5]):
                g.append(T(l, 11.5, cx + 14, cy + 58 + j * 16, M['sub'], 'inter'))
        evl = C.wrap(ev, 9, 'jb', cw - 44)
        g.append(f'<path d="M{cx+14} {cy+chh-26-11*(len(evl)-1)}H{cx+cw-14}" stroke="{M["grid"]}" stroke-width="1"/>')
        for j, l in enumerate(evl):
            g.append(T(('› ' if j == 0 else '  ') + l, 9, cx + 14, cy + chh - 12 - 11 * (len(evl) - 1 - j), M['sub'], 'jb'))
        b.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur=".6s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" begin="{t:.2f}s" dur=".6s" fill="freeze"/>{"".join(g)}</g>')
    b.append(orn.frame(W, H, M['line'], M['bg'], M['acc'], draw=True, dur=1.8, crest_on=True))
    return svg(W, H, ''.join(b), ' role="img" aria-label=""')

# ------------------------------------------------------------------ bands: frame top / bottom and section divider (thin plates)
BAND = dict(M['mot'], leaf='#5c5c5c', violet='#5c5c5c', ink='#3a3a3a', band='#c7c7c7', ground='#ececec', sage='#d9d9d9', taupe='#a8a8a8')
def band(kind, flip=False):
    H = {'frame': 76, 'divider': 52}[kind]; W = 880
    body, mw, mh = motif_g('p30-frieze', BAND)
    s = (H - 24) / mh * 1.9 if kind == 'frame' else (H - 22) / mh * 1.9
    per = mw * s; n = int(W / per) + 2
    uses = ''.join(f'<use href="#fzb" transform="translate({i*per:.1f} {-mh*s*.18:.1f}) scale({s:.4f})"/>' for i in range(n))
    b = [f'<rect width="{W}" height="{H}" fill="{M["bg"]}"/>',
         f'<defs><g id="fzb">{body}</g><clipPath id="fzc"><rect x="22" y="12" width="{W-44}" height="{H-24}"/></clipPath></defs>',
         f'<rect x="22" y="12" width="{W-44}" height="{H-24}" fill="{M["white"]}"/>',
         reveal_right(22, 12, W - 44, H - 24, f'<g clip-path="url(#fzc)">{uses}</g>', .1, 1.6, 'rb')]
    b.append(orn.frame(W, H, M['line'], M['bg'], M['acc'], inset=5, gap=4, draw=True, dur=1.4, feet=False, crest_on=kind == 'frame', knots=True))
    inner = ''.join(b)
    if flip: inner = f'<g transform="translate(0 {H}) scale(1 -1)">{inner}</g>'
    return svg(W, H, inner, ' role="img" aria-label=""')

# ------------------------------------------------------------------ ASCII snake card
PROJ = {'vehicle-model': ('#1a1a1a', '#00aeef'), 'sierra': ('#2C5926', '#FF9800'), 'code-sweep': ('#1f2240', '#b39cff'), 'conductor': ('#0d2137', '#ff8f4a'), 'dyno': ('#0a0a0a', '#8a8a8a')}
def snake():
    W, H = 880, 214; T_ = 14.0
    G = Glyphs(11.5); GB = Glyphs(21, 'jb-b'); GS = Glyphs(10, 'jb-b')
    b = [f'<rect width="{W}" height="{H}" fill="{M["bg"]}"/>',
         f'<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{M["grid"]}"/></pattern><rect x="20" y="46" width="{W-40}" height="{H-62}" fill="url(#dots)"/>']
    cyc, amp = 116, 24
    pts = [(x, cyc + amp * math.sin(x / 70)) for x in range(-170, 1051, 6)]
    s = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): s.append(s[-1] + math.hypot(x1 - x0, y1 - y0))
    L = s[-1]; speed = L / (T_ - 1.0)
    path = 'M' + ' L'.join(f'{x} {y:.1f}' for x, y in pts)
    N = 15; dt = 12.0 / speed
    def arc_at(xq):
        for (x, y), sv in zip(pts, s):
            if x >= xq: return sv
        return L
    times = []
    for k, ((name, art), xk) in enumerate(zip(SPRITES, (112, 278, 444, 610, 776))):
        yk = cyc + amp * math.sin(xk / 70)
        t_eat = (arc_at(xk) / speed - (N - 1) * dt + .5) % T_; times.append(t_eat)
        wid = max(len(l) for l in art) * 6.9; hh = len(art) * 11.5; c1, c2 = PROJ[name]
        rows_ = ''.join(G.use(ch, xk - wid / 2 + i * 6.9, yk - hh / 2 + r * 11.5 + 9, c1 if r % 2 == 0 else c2) for r, l in enumerate(art) for i, ch in enumerate(l))
        lab = ''.join(GS.use(ch, xk - len(name) * 6 / 2 + i * 6, 196, M['sub']) for i, ch in enumerate(name))
        b.append(f'<g>{rows_}{lab}<animate attributeName="opacity" values="1;0;1" keyTimes="0;{t_eat/T_:.4f};{(T_-.9)/T_:.4f}" calcMode="discrete" dur="{T_}s" repeatCount="indefinite"/></g>')
    for k, ((name, art), xk) in enumerate(zip(SPRITES, (112, 278, 444, 610, 776))):
        yk = cyc + amp * math.sin(xk / 70); t = times[k]
        b.append(f'<g opacity="0">{GB.use("+", xk - 5, yk - 32, M["acc"])}{GB.use("1", xk + 4, yk - 32, M["acc"])}'
                 f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{t/T_:.4f};{(t+.7)/T_:.4f}" calcMode="discrete" dur="{T_}s" repeatCount="indefinite"/></g>')
    body_chars = ['@', 'O', 'O', 'o', 'o', 'o', '*', '*', '*', ':', ':', ':', '.', '.', '.']
    segs = []
    for i, ch in enumerate(body_chars[:N]):
        col = M['acc'] if i == 0 else (M['line'] if i < 7 else M['mid'])
        segs.append(f'<use href="#{GB.id(ch)}" fill="{col}" x="-6" y="7"><animateMotion path="{path}" dur="{T_}s" begin="{-(N-1-i)*dt:.3f}s" repeatCount="indefinite"/></use>')
    b += segs[::-1]
    b.append(T('SNAKE.ASC  ·  ONE BITE PER PROJECT', 10.5, 36, 44, M['acc'], 'jb', tracking=90))
    cx_ = W - 36 - 112
    c_, w_ = outline_chip(cx_, 28, 'EATEN', 'jb', 10, 22, 9); b.append(c_)
    order = sorted(range(5), key=lambda k: times[k])
    for d in range(6):
        t_on = 0 if d == 0 else times[order[d - 1]]
        if d == 0: kt, v = f'0;{times[order[0]]/T_:.4f};{(T_-.9)/T_:.4f}', '1;0;1'
        elif d == 5: kt, v = f'0;{t_on/T_:.4f};{(T_-.9)/T_:.4f}', '0;1;0'
        else: kt, v = f'0;{t_on/T_:.4f};{times[order[d]]/T_:.4f}', '0;1;0'
        b.append(f'<g opacity="{1 if d == 0 else 0}">{GB.use(str(d), cx_ + w_ + 10, 46, M["ink"])}{GB.use("/", cx_ + w_ + 24, 46, M["mid"])}{GB.use("5", cx_ + w_ + 37, 46, M["mid"])}'
                 f'<animate attributeName="opacity" values="{v}" keyTimes="{kt}" calcMode="discrete" dur="{T_}s" repeatCount="indefinite"/></g>')
    b.append(orn.frame(W, H, M['line'], M['bg'], M['acc'], draw=True, dur=1.6, crest_on=True, feet=False))
    return svg(W, H, f'<defs>{G.defs()}{GB.defs()}{GS.defs()}</defs>' + ''.join(b), ' role="img" aria-label=""')

if __name__ == '__main__':
    what = sys.argv[1:] or ['intro', 'skills', 'band', 'snake']
    if 'intro' in what: write(A + 'ascii-name.svg', intro())
    if 'skills' in what: write(A + 'skills.svg', skills())
    if 'band' in what:
        write(A + 'frame-top.svg', band('frame'))
        write(A + 'frame-bottom.svg', band('frame', True))
        write(A + 'divider.svg', band('divider'))
    if 'snake' in what: write(A + 'ascii-snake.svg', snake())
