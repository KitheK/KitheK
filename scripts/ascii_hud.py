#!/usr/bin/env python3
"""ASCII telemetry HUD for the profile README (replaces the old stats card).

Box-drawing frame, block-character bars, a three-row activity sparkline, streak monitor and a terminal readout,
all drawn as JetBrains Mono outlines baked into hud_glyphs.json (no font needed at view time or in CI).
Animation is SMIL: odometer count-up, bars filling a cell at a time, sparkline sweep, scan line, blinking cursor.

usage: python3 scripts/ascii_hud.py <user> <outdir>            -> <outdir>/hud-light.svg, hud-dark.svg
       python3 scripts/ascii_hud.py <user> <outdir> --dump d.json  (also save the numbers)
       python3 scripts/ascii_hud.py <user> <outdir> --from d.json  (offline: render from saved numbers)
GITHUB_TOKEN is optional and only raises the REST rate limit.
"""
import datetime as dt, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CARD = dict(bg='#f4f4f4', panel='#ececec', fg='#1a1a1a', dim='#5c5c5c', faint='#d4d4d4', acc='#1a1a1a', acc2='#8a8a8a', hot='#00aeef', scan='#00aeef')
THEMES = {   # the project-card convention (Vehicle Model card ground / ink / accent, Dyno card greys), the same on GitHub light and dark like the cards
    'light': CARD, 'dark': CARD,
}
COLS, ROWS = 98, 24
FS, ADV, LH, X0, Y0 = 20, 12.0, 24, 12, 36       # font size, cell width, row height, left pad, first baseline
W, H = int(X0 * 2 + COLS * ADV), Y0 + ROWS * LH - 6

def collect(user):
    import hud_stats as h
    cal, total = h.calendar(user); cur, longest = h.streaks(cal); own, langs = h.repos(user)
    tot_b = sum(langs.values()) or 1
    return dict(user=user, date=str(dt.date.today()), total=total, cur=cur, longest=longest,
                days=[[str(d), lv, c] for d, lv, c in cal], repos=len(own), stars=sum(x['stargazers_count'] for x in own),
                langs=[[k, v / tot_b] for k, v in langs.most_common(6)],
                recent=[[x['name'], x['pushed_at'][:10]] for x in sorted(own, key=lambda x: x['pushed_at'], reverse=True)[:5]])

class Canvas:
    def __init__(s, P):
        s.P = P; s.G = json.load(open(os.path.join(HERE, 'hud_glyphs.json'))); s.used = set(); s.out = []
    def gid(s, ch, bold):
        k = ('b' if bold else 'r') + format(ord(ch), 'x'); s.used.add((k, ch, bold)); return k
    def run(s, text, col, row, fill, bold=False, size=FS, extra='', dy=0):
        x = X0 + col * ADV; y = Y0 + row * LH + dy; sc = size / 1000
        u = ''.join(f'<use href="#{s.gid(ch, bold)}" x="{i*600}"/>' for i, ch in enumerate(text) if ch != ' ' and ch in s.G['jb-b' if bold else 'jb'])
        return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({sc:g})"{extra}>{u}</g>'
    def defs(s):
        return ''.join(f'<path id="{k}" d="{s.G["jb-b" if b else "jb"][ch]}"/>' for k, ch, b in sorted(s.used))

def odometer(c, value, col, row, fill, size, delay, cid):
    """count-up: each digit is a clipped column 0-9 0-9 that rolls to its final digit."""
    s = f'{value:,}'; sc = size / 1000; x = X0 + col * ADV; y = Y0 + row * LH
    g = [f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({sc:g})">',
         f'<clipPath id="{cid}"><rect x="-50" y="-880" width="{600*len(s)+100}" height="1030"/></clipPath><g clip-path="url(#{cid})">']
    n = sum(ch.isdigit() for ch in s); k = 0
    for i, ch in enumerate(s):
        if not ch.isdigit():
            g.append(f'<use href="#{c.gid(ch, True)}" x="{i*600}"/>'); continue
        d = int(ch); spins = 1 + (n - k - 1) % 3; k += 1      # lower digits spin more
        stack = ''.join(f'<use href="#{c.gid(str(j % 10), True)}" x="{i*600}" y="{j*1000}"/>' for j in range(10 * spins + d + 1))
        end = -(10 * spins + d) * 1000
        g.append(f'<g transform="translate(0 {end})">'
                 f'<animateTransform attributeName="transform" type="translate" from="0 0" to="0 {end}" begin="{delay + i*.08:.2f}s" dur="1.6s" '
                 f'fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".15 .7 .25 1"/>{stack}</g>')
    g.append('</g></g>')
    return ''.join(g)

def stepper(x, y, w, h, cells, begin, dur, cid):
    """clip that reveals `cells` character cells one at a time"""
    vals = ';'.join(f'{w * i / cells:.1f}' for i in range(cells + 1))
    return (f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="0" height="{h}">'
            f'<animate attributeName="width" values="{vals}" calcMode="discrete" begin="{begin}s" dur="{dur}s" fill="freeze"/></rect></clipPath>')

EIGHTHS = ' ▁▂▃▄▅▆▇█'
PART = ['', '▏', '▎', '▍', '▌', '▋', '▊', '▉']

def card_border(w, h, P):
    """the project cards' frame: pl.12 double rule, a zig-zag crest on top, binding knots at the corners and mid-sides (see generator/orn.py)"""
    a, b = 8, 13; m = (a + b) / 2; ln, ac = P['fg'], P['hot']
    g = [f'<path d="M{a} {a}H{w-a}V{h-a}H{a}Z" fill="none" stroke="{ln}" stroke-width="1.6"/><path d="M{b} {b}H{w-b}V{h-b}H{b}Z" fill="none" stroke="{ln}" stroke-width=".9"/>']
    def knot(x, y):
        o = [f'<rect x="{x-8:.1f}" y="{y-5:.1f}" width="16" height="10" rx="2" fill="{P["bg"]}" stroke="{ac}" stroke-width="1.2"/>']
        o += [f'<path d="M{x-8:.1f} {y+i*3-2:.1f}L{x+8:.1f} {y+i*3+2:.1f}" stroke="{ac}" stroke-width="1.2"/>' for i in (-1, 0, 1)]
        return ''.join(o)
    for x, y in ((m, m), (w - m, m), (m, h - m), (w - m, h - m), (m, h / 2), (w - m, h / 2)): g.append(knot(x, y))
    cx, cy = w / 2, m
    g.append(f'<rect x="{cx-21:.1f}" y="{cy-6.4:.1f}" width="42" height="13" rx="2.4" fill="{P["bg"]}" stroke="{ac}" stroke-width="1.4"/>')
    g.append(f'<path d="M{" ".join(f"{cx+i*8-4:.1f},{cy-4.8:.1f} {cx+i*8:.1f},{cy+4.8:.1f}" for i in range(-2, 3))}" fill="none" stroke="{ac}" stroke-width="1.3" transform="translate(0 0)"/>'.replace('M', 'M', 1).replace(' ', ' ', 1))
    return ''.join(g)

def render(D, theme):
    P = THEMES[theme]; c = Canvas(P); o = []
    days = [(dt.date.fromisoformat(d), lv, n) for d, lv, n in D['days']]
    today = dt.date.fromisoformat(D['date'])
    # ---------------------------------------------------------------- frame
    title = f'[ {D["user"].upper()} // TELEMETRY ]'
    stamp = f'[ {today:%d %b %Y}'.upper() + ' · LIVE ]'
    top = '╔══' + title + '═' * (COLS - 6 - len(title) - len(stamp)) + stamp + '══╗'
    bot_l = '[ SRC github.com/users/' + D['user'] + '/contributions + REST · REFRESH 12H ]'
    bot = '╚══' + bot_l + '═' * (COLS - 5 - len(bot_l)) + '═══╝'
    o.append(c.run(top, 0, 0, P['dim']))
    for r in range(1, ROWS - 1):
        o.append(c.run('║', 0, r, P['dim'])); o.append(c.run('║', COLS - 1, r, P['dim']))
    o.append(c.run(bot, 0, ROWS - 1, P['dim']))
    o.append(c.run(title, 3, 0, P['acc'], True)); o.append(c.run('LIVE', COLS - 9, 0, P['hot'], True,
             extra='><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/'))
    # ---------------------------------------------------------------- counters (odometers)
    active = sum(1 for _, _, n in days if n > 0)
    best = max(days, key=lambda d: d[2]) if days else None
    last30 = sum(n for d, _, n in days if (today - d).days < 30)
    tiles = [('CONTRIBUTIONS · 12 MO', D['total']), ('ACTIVE DAYS', active), ('LAST 30 DAYS', last30), ('PUBLIC REPOS', D['repos']), ('STARS', D['stars'])]
    cw = 19
    for i, (k, v) in enumerate(tiles):
        col = 3 + i * cw
        o.append(c.run(k, col, 1.9, P['dim'], size=13))
        o.append(odometer(c, v, col, 3.55, P['fg'], 38, .3 + i * .15, f'od{i}'))
        o.append(c.run('▔' if False else '─' * (cw - 3), col, 4.25, P['faint']))
    # ---------------------------------------------------------------- activity sparkline: 3 rows, weekly totals
    weeks = {}
    for d, _, n in days: weeks.setdefault((d - days[0][0]).days // 7, 0); weeks[(d - days[0][0]).days // 7] += n
    wk = [weeks[k] for k in sorted(weeks)][-53:]
    mx = max(wk) or 1
    lv = [round(24 * w / mx) if w else 0 for w in wk]
    o.append(c.run('ACTIVITY', 3, 6, P['acc'], True)); o.append(c.run('52 WEEKS', 3, 7, P['dim'], size=13))
    o.append(c.run(f'PEAK {mx}/WK', 3, 8, P['dim'], size=13))
    sx = 16
    spark = []
    for rr, base in ((0, 16), (1, 8), (2, 0)):
        row = ''.join(EIGHTHS[max(0, min(8, v - base))] if v > base else (' ' if rr < 2 else ('·' if v == 0 else ' ')) for v in lv)
        spark.append(c.run(row, sx, 6 + rr, P['acc'] if rr == 2 else (P['acc2'] if rr == 1 else P['hot'])))
    x = X0 + sx * ADV; y = Y0 + 5.2 * LH
    o.append(stepper(x, y, len(lv) * ADV, 3.2 * LH, len(lv), .8, 2.2, 'spk') + f'<g clip-path="url(#spk)">{"".join(spark)}</g>')
    first = today - dt.timedelta(weeks=len(lv) - 1)
    axis = '└' + '─' * (len(lv) - 2) + '┘'
    o.append(c.run(axis, sx, 9, P['faint']))
    o.append(c.run(f'{first:%b %Y}'.upper(), sx, 9.75, P['dim'], size=12)); o.append(c.run(f'{today:%b %Y}'.upper(), sx + len(lv) - 8, 9.75, P['dim'], size=12))
    # right of sparkline: weekday profile
    wd = [0] * 7
    for d, _, n in days: wd[d.weekday()] += n
    wmx = max(wd) or 1
    o.append(c.run('BY WEEKDAY', 72, 6, P['acc'], True))
    wl = [max(1, round(16 * v / wmx)) for v in wd]
    o.append(c.run(' '.join(EIGHTHS[max(0, min(8, v - 8))] if v > 8 else ' ' for v in wl), 72, 7, P['hot']))
    o.append(c.run(' '.join(EIGHTHS[min(8, v)] for v in wl), 72, 8, P['acc2']))
    o.append(c.run('M T W T F S S', 72, 9.75, P['dim'], size=12))
    # ---------------------------------------------------------------- languages, block bars
    o.append(c.run('LANGUAGES', 3, 11, P['acc'], True)); o.append(c.run('· OWN PUBLIC REPOS, EXCL. NOTEBOOKS + HTML', 13, 11, P['dim'], size=13))
    BW = 30
    for j, (name, frac) in enumerate(D['langs'][:6]):
        r = 12 + j
        cells8 = round(frac * BW * 8 / max(f for _, f in D['langs'][:1]))   # longest bar = full width
        full, part = divmod(min(cells8, BW * 8), 8)
        bar = '█' * full + PART[part]
        o.append(c.run(name[:12].ljust(12), 3, r, P['fg']))
        o.append(c.run('░' * BW, 16, r, P['faint']))
        o.append(stepper(X0 + 16 * ADV, Y0 + (r - 1) * LH + 4, BW * ADV, LH, BW, 1.0 + j * .18, 1.4, f'lb{j}') +
                 f'<g clip-path="url(#lb{j})">{c.run(bar, 16, r, P["acc"] if j % 2 == 0 else P["acc2"])}</g>')
        o.append(c.run(f'{frac*100:5.1f}%', 47, r, P['fg']))
    # ---------------------------------------------------------------- streak monitor
    bx = 56; bw = COLS - bx - 3
    o.append(c.run('┌─ STREAK MONITOR ' + '─' * (bw - 19) + '┐', bx, 11, P['dim']))
    for r in range(12, 18): o.append(c.run('│', bx, r, P['dim'])); o.append(c.run('│', bx + bw - 1, r, P['dim']))
    o.append(c.run('└' + '─' * (bw - 2) + '┘', bx, 18, P['dim']))
    o.append(c.run('STREAK MONITOR', bx + 3, 11, P['acc'], True))
    L = 20; lm = max(D['longest'], 1)
    for k, (lab, val) in enumerate((('CURRENT', D['cur']), ('LONGEST', D['longest']))):
        r = 12.6 + k
        n8 = round(L * 8 * val / lm); full, part = divmod(n8, 8)
        o.append(c.run(lab, bx + 2, r, P['fg']))
        o.append(c.run('▕' + '░' * L + '▏', bx + 10, r, P['faint']))
        o.append(stepper(X0 + (bx + 11) * ADV, Y0 + (r - 1) * LH + 4, L * ADV, LH, L, 1.4 + k * .3, 1.2, f'st{k}') +
                 f'<g clip-path="url(#st{k})">{c.run("█" * full + PART[part], bx + 11, r, P["hot"] if k == 0 else P["acc"])}</g>')
        o.append(c.run(f'{val:>3} d', bx + 33, r, P['fg'], True))
    # last 28 days heat strip
    lv28 = {d: l for d, l, _ in days}
    heat = ''.join(' ░▒▓█'[lv28.get(today - dt.timedelta(days=27 - i), 0)] if lv28.get(today - dt.timedelta(days=27 - i), 0) else '·' for i in range(28))
    o.append(c.run('LAST 28D', bx + 2, 15, P['fg'])); o.append(c.run(heat, bx + 11, 15, P['acc']))
    o.append(c.run(f'ACTIVE  {active}/{len(days)} days · {active*100//max(len(days),1)}%', bx + 2, 16, P['dim']))
    if best: o.append(c.run(f'BEST    {best[0]:%d %b %Y} · {best[2]} commits'.upper().replace('COMMITS', 'contribs'), bx + 2, 17, P['dim']))
    # ---------------------------------------------------------------- terminal readout
    o.append(c.run('╟' + '─' * (COLS - 2) + '╢', 0, 19.6, P['faint']))
    prompt = f'{D["user"].lower()}@ubco:~$ '
    cmd = 'repos --recent'
    o.append(c.run(prompt, 3, 20.8, P['acc'], True))
    tx = X0 + (3 + len(prompt)) * ADV
    o.append(stepper(tx, Y0 + 19.8 * LH, len(cmd) * ADV, LH, len(cmd), 2.2, .9, 'cmd') + f'<g clip-path="url(#cmd)">{c.run(cmd, 3 + len(prompt), 20.8, P["fg"])}</g>')
    res = '   '.join(f'{n.lower()} {(today - dt.date.fromisoformat(p)).days}d' for n, p in D['recent'][:4])
    res = res[:COLS - 8]
    o.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="3.3s" fill="freeze"/>{c.run("› " + res, 3, 21.8, P["dim"], size=15)}</g>')
    # blinking block cursor after the command
    cx = tx + len(cmd) * ADV + 6
    o.append(f'<rect x="{cx:.1f}" y="{Y0 + 20.8*LH - 17:.1f}" width="{ADV-1}" height="20" fill="{P["hot"]}" opacity="0">'
             f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.05s" begin="3.1s" repeatCount="indefinite"/></rect>')
    # ---------------------------------------------------------------- scan line + CRT rows
    scan = (f'<linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P["scan"]}" stop-opacity="0"/>'
            f'<stop offset=".85" stop-color="{P["scan"]}" stop-opacity=".10"/><stop offset="1" stop-color="{P["scan"]}" stop-opacity=".28"/></linearGradient>'
            f'<rect x="2" y="-80" width="{W-4}" height="80" fill="url(#sg)"><animate attributeName="y" values="-80;{H}" dur="5.5s" repeatCount="indefinite"/></rect>')
    rows = f'<pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="{P["fg"]}" opacity=".035"/></pattern><rect width="{W}" height="{H}" fill="url(#crt)"/>'
    body = ''.join(o)
    PAD = 30; TW, TH = W + 2 * PAD, H + 2 * PAD
    inner = f'<g transform="translate({PAD} {PAD})"><clipPath id="hc"><rect width="{W}" height="{H}"/></clipPath><g clip-path="url(#hc)">{rows}{body}{scan}</g></g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {TH}" width="{TW}" height="{TH}" role="img" aria-label="GitHub activity HUD for {D["user"]}">'
            f'<defs>{c.defs()}</defs><rect width="{TW}" height="{TH}" fill="{P["bg"]}"/>{inner}{card_border(TW, TH, P)}</svg>')

if __name__ == '__main__':
    user, outdir = sys.argv[1], sys.argv[2]
    if '--from' in sys.argv: D = json.load(open(sys.argv[sys.argv.index('--from') + 1]))
    else: D = collect(user)
    if '--dump' in sys.argv: json.dump(D, open(sys.argv[sys.argv.index('--dump') + 1], 'w'))
    os.makedirs(outdir, exist_ok=True)
    for t in THEMES:
        s = render(D, t); open(os.path.join(outdir, f'hud-{t}.svg'), 'w').write(s)
        print(f'hud-{t}.svg {len(s)//1024} KB')
    print(f"{D['total']} contributions, streak {D['cur']}/{D['longest']}, {D['repos']} repos")
