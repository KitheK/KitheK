"""v4: hybrid ASCII + ornament animations (SMIL only, glyphs drawn as JetBrains Mono outlines, no fonts, no JS).
  ascii-name-{light,dark}.svg  : the GitHub avatar scanned into ASCII inside a pl.12 ring, 'KITHE KISIA' assembling from characters, a typed `ls projects/`
  ascii-snake-{light,dark}.svg : an ASCII snake eating ASCII glyphs of the projects (car, map pin, robot, chat bubble, dyno gauge)"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2lib import *
import orn
from v4_chrome import write
import v4_chrome as C
from v4_chrome import PALS, A, WORK, f1, chip, card_frame, mgroup

JB = 'jb'; JBB = 'jb-b'
FEAT = {'kern': True, 'liga': False, 'calt': False}
RAMP = ' .:-=+*#%@'

class Glyphs:
    def __init__(s, size, key=JB): s.size = size; s.key = key; s.used = {}
    def id(s, ch):
        k = f'{s.key[-1]}{s.size:g}_{ord(ch):x}'.replace('.', '_')
        if k not in s.used: s.used[k] = text_d(ch, s.size, s.key, 0, 0, features=FEAT)[0]
        return k
    def defs(s): return ''.join(f'<path id="{k}" d="{d}"/>' for k, d in s.used.items() if d)
    def use(s, ch, x, y, fill=None, extra=''):
        if ch == ' ': return ''
        i = s.id(ch)
        if not s.used[i]: return ''
        return f'<use href="#{i}" x="{f1(x)}" y="{f1(y)}"' + (f' fill="{fill}"' if fill else '') + f'{extra}/>'

def row_anim(t_on, t_off, T, noise=False, lead=.5):
    """discrete opacity for one row group over a looping timeline of T seconds"""
    if noise:
        k = [0, max(0, t_on - lead) / T, t_on / T, 1]; v = '0;1;0;0'
    else:
        k = [0, t_on / T, t_off / T, 1]; v = '0;1;0;0'
    kt = ';'.join(f'{x:.4f}' for x in k)
    return f'<animate attributeName="opacity" values="{v}" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>'

def avatar_grid(cols, rows, mode):
    im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'avatar.png')).convert('L')
    import cv2
    arr = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(4, 4)).apply(np.asarray(ImageOps.autocontrast(im, cutoff=1)))
    arr = cv2.resize(arr, (cols * 4, rows * 4), interpolation=cv2.INTER_AREA)
    gx = cv2.Sobel(arr, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(arr, cv2.CV_32F, 0, 1, ksize=3)
    edge = cv2.resize(np.clip(np.hypot(gx, gy) / 260, 0, 1), (cols, rows), interpolation=cv2.INTER_AREA)
    a = cv2.resize(arr, (cols, rows), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    a = np.clip((a - .5) * 1.35 + .5, 0, 1)
    ink = (1 - a) if mode == 'light' else a
    return np.clip(ink * .75 + np.clip(edge * 2.2, 0, 1) * .55, 0, 1)        # ink amount: bright pixels draw dense characters on the dark page, dark ones on the light page

def banner_grid(text, cols, rows):
    W, H = cols * 8, rows * 14
    from v2lib import _font; _font('inter-b'); fp = CACHE + 'inter-b.ttf'; tmp = Image.new('L', (W * 2, H * 2), 0); d = ImageDraw.Draw(tmp)
    ft = ImageFont.truetype(fp, int(H * .95)); bb = d.textbbox((0, 0), text, font=ft, stroke_width=3)
    d.text((-bb[0] + 4, -bb[1] + 4), text, font=ft, fill=255, stroke_width=3, stroke_fill=255)
    bb = d.textbbox((4 - bb[0], 4 - bb[1]), text, font=ft, stroke_width=3)
    crop = tmp.crop((max(0, bb[0]), max(0, bb[1]), bb[2], bb[3]))
    im = Image.new('L', (W, H), 0); im.paste(crop.resize((int(W * .94), H - 6), Image.LANCZOS), (int(W * .03), 3))
    return np.asarray(im.resize((cols, rows), Image.BOX)).astype(np.float32) / 255

def ascii_name(mode):
    P = PALS[mode]; W, H = 880, 372; random.seed(7); T = 16.0
    G = Glyphs(9.0); GN = Glyphs(11.7); b = [f'<rect width="{W}" height="{H}" fill="{P["panel"]}"/>']
    CW, CH = 5.4, 9.0
    # ---- avatar in a ring
    cols, rows = 52, 31; cx, cy = 200, 190
    grid = avatar_grid(cols, rows, mode)
    ox, oy = cx - cols * CW / 2, cy - rows * CH / 2
    tone = [P['soft'], P['soft'], P['mute'], P['line'], P['line'], P['ink']]
    body = []; t0 = .8
    for r in range(rows):
        fin, noi = [], []
        for c in range(cols):
            x = ox + c * CW; y = oy + r * CH + CH * .85
            if ((c + .5 - cols / 2) / (cols / 2)) ** 2 + ((r + .5 - rows / 2) / (rows / 2)) ** 2 > .88: continue
            v = grid[r, c]; ch = RAMP[min(9, int(v * 10))]
            col = P['cyan'] if (random.random() < .05 and v > .5) else tone[min(5, int(v * 6))]
            if ch != ' ': fin.append(G.use(ch, x, y, col))
            noi.append(G.use(random.choice('01/\\<>{}[]#+=:'), x, y, P['cyan'] if mode == 'light' else P['soft']))
        ta = t0 + r * .11
        body.append(f'<g opacity="0">{row_anim(ta, 12.2 + (rows - r) * .04, T)}{"".join(fin)}</g>')
        body.append(f'<g opacity="0">{row_anim(ta, 0, T, True, .55)}{"".join(noi)}</g>')
    # scan bar
    y0, y1 = oy, oy + rows * CH
    scan = (f'<rect x="{cx-155}" width="310" height="7" fill="{P["cyan"]}" opacity="0">'
            f'<animate attributeName="y" values="{y0:.1f};{y0:.1f};{y1:.1f};{y1:.1f}" keyTimes="0;{t0/T:.4f};{(t0+rows*.11)/T:.4f};1" dur="{T}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.55;0;0" keyTimes="0;{t0/T:.4f};{(t0+rows*.11)/T:.4f};1" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></rect>')
    ring = orn.ring(cx, cy, 162, P['line'], P['tint'], P['soft'], P['panel'], n=28, band=14, spin=120)
    b.append(f'<circle cx="{cx}" cy="{cy}" r="150" fill="{P["bg"] if mode=="light" else "#0b1230"}"/>' + ring + f'<g>{"".join(body)}{scan}</g>')
    ch1, w1 = chip(30, 20, 'AVATAR.ASC', P, 9.5, 'jb-b', 8, 20)
    b.append(ch1)
    # ---- name, assembled from characters
    ncols, nrows = 56, 9; nx0, ny0 = 428, 42
    fillc = [P['line'], P['ink']]
    for li, word in enumerate(('KITHE', 'KISIA')):
        g = banner_grid(word, ncols, nrows); rows_g = []
        for r in range(nrows):
            fin, noi = [], []
            for c in range(ncols):
                v = g[r, c]; x = nx0 + c * 7.02; y = ny0 + li * (nrows + 1) * 11.7 + r * 11.7 + 9.9
                if v > .12:
                    ch = RAMP[min(9, int(3 + v * 6.99))] if v < .95 else '@'
                    col = P['line'] if v > .55 else P['mute']
                    if v > .9 and (c + r) % 7 == 0: col = P['cyan']
                    fin.append(GN.use(ch, x, y, col))
                    noi.append(GN.use(random.choice('01#/\\+*<>'), x, y, P['soft']))
            ta = 2.0 + li * 1.0 + r * .08
            body = f'<g opacity="0">{row_anim(ta, 12.8 + r * .03, T)}{"".join(fin)}</g><g opacity="0">{row_anim(ta, 0, T, True, .6)}{"".join(noi)}</g>'
            b.append(body)
    ch2, w2 = chip(428, 20, 'NAME.ASC', P, 9.5, 'jb-b', 8, 20); b.append(ch2)
    # ---- typed terminal
    G2 = Glyphs(12.5, JBB); lines = [('$ ls projects/', P['mute'], 4.6), ('vehicle-model/  dyno/  sierra/  conductor/  code-sweep/', P['ink'], 5.6)]
    ty = 296; adv = 12.5 * .6
    b.append(f'<path d="M428 {ty-18}H{W-34}" stroke="{P["grid"]}" stroke-width="1" stroke-dasharray="2 3"/>')
    for li, (txt, col, ts) in enumerate(lines):
        y = ty + li * 22; n = len(txt); dt = .045 if li == 0 else .035
        vals = ';'.join(f'{adv*i:.1f}' for i in range(n + 1)); kts = [0] + [(ts + i * dt) / T for i in range(n + 1)]
        # values: 0 until ts, then step; then back to 0 at the dissolve
        vals = '0;' + vals + ';0'; kts = [0] + [(ts + i * dt) / T for i in range(n + 1)] + [13.2 / T]
        kt = ';'.join(f'{k:.4f}' for k in kts)
        glyph = ''.join(G2.use(ch, 428 + i * adv, y, col) for i, ch in enumerate(txt))
        b.append(f'<clipPath id="ty{li}"><rect x="426" y="{y-12}" width="0" height="18">'
                 f'<animate attributeName="width" values="{vals}" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></rect></clipPath><g clip-path="url(#ty{li})">{glyph}</g>')
    cur = G2.use('█', 428 + 2 * adv, ty + 44, P['cyan']) if False else ''
    b.append(f'<rect x="428" y="{ty+30}" width="8" height="14" fill="{P["cyan"]}"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
    b.append(G2.use('$', 440, ty + 42, P['mute']))
    b.append(card_frame(W, H, P, True, 2.0))
    defs = f'<defs>{G.defs()}{GN.defs()}{G2.defs()}</defs>'
    return svg(W, H, defs + ''.join(b), ' role="img" aria-label=""')

# ---------------------------------------------------------------- the ASCII snake
SPRITES = [
    ('vehicle-model', ['     ___ ____    ', '  __/___|____\\__ ', ' |_/ o\\____/o \\_|', '   (O)      (O)  ']),
    ('sierra', ['   .-"""-.  ', '  / .---. \\ ', '  | | o | | ', '   \\ `-\' /  ', '    \\   /   ', '     \\ /    ', '      v     ']),
    ('code-sweep', ['  [ o_o ]  ', ' ,-|_____|-,', ' | ======= |', ' |_|     |_|', '   d     b  ']),
    ('conductor', ['.-----------.', '| > run ok  |', '| > _       |', "'--.  .------'", '   | /       ', '   |/        ']),
    ('dyno', ['   .-"""-.   ', '  / \\ | / \\  ', ' |   \\|/   | ', '  \\  (@)  /  ', "   '-...-'   "]),
]

def ascii_snake(mode):
    P = PALS[mode]; W, H = 880, 214; T = 14.0
    G = Glyphs(11.5); GB = Glyphs(21, JBB); GS = Glyphs(10, JBB)
    b = [f'<rect width="{W}" height="{H}" fill="{P["panel"]}"/>',
         f'<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{P["grid"]}"/></pattern><rect x="14" y="40" width="{W-28}" height="{H-52}" fill="url(#dots)"/>']
    cyc, amp = 112, 26
    pts = [(x, cyc + amp * math.sin(x / 70)) for x in range(-170, 1051, 6)]
    s = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): s.append(s[-1] + math.hypot(x1 - x0, y1 - y0))
    L = s[-1]; speed = L / (T - 1.0)
    path = 'M' + ' L'.join(f'{x} {y:.1f}' for x, y in pts)
    N = 15; dt = 12.0 / speed
    def arc_at(xq):
        for (x, y), sv in zip(pts, s):
            if x >= xq: return sv
        return L
    times = []
    sprites = []
    for k, ((name, art), xk) in enumerate(zip(SPRITES, (112, 278, 444, 610, 776))):
        yk = cyc + amp * math.sin(xk / 70)
        t_eat = arc_at(xk) / speed - (N - 1) * dt + .5     # head reaches the sprite (head is (N-1)*dt ahead of the tail's clock)
        t_eat = t_eat % T; times.append(t_eat)
        wid = max(len(l) for l in art) * 6.9; hh = len(art) * 11.5
        rows_ = ''.join(G.use(ch, xk - wid / 2 + i * 6.9, yk - hh / 2 + r * 11.5 + 9, P['line'] if r % 2 == 0 else P['ink']) for r, l in enumerate(art) for i, ch in enumerate(l))
        lab = ''.join(GS.use(ch, xk - len(name) * 6 / 2 + i * 6, 196, P['mute']) for i, ch in enumerate(name))
        kt = f'0;{t_eat/T:.4f};{(T-.9)/T:.4f}'
        sprites.append(f'<g>{rows_}{lab}<animate attributeName="opacity" values="1;0;1" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></g>')
    b += sprites
    # a pop of "+" where each is eaten
    for k, ((name, art), xk) in enumerate(zip(SPRITES, (112, 278, 444, 610, 776))):
        yk = cyc + amp * math.sin(xk / 70); t = times[k]
        kt = f'0;{t/T:.4f};{(t+.7)/T:.4f}'
        b.append(f'<g opacity="0">{GB.use("+", xk - 5, yk - 30, P["cyan"])}{GB.use("1", xk + 4, yk - 30, P["cyan"])}'
                 f'<animate attributeName="opacity" values="0;1;0" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></g>')
    # snake: head '@' then O o o * * : .
    body_chars = ['@', 'O', 'O', 'o', 'o', 'o', '*', '*', '*', ':', ':', ':', '.', '.', '.']
    segs = []
    for i, ch in enumerate(body_chars[:N]):
        col = P['hi'] if i == 0 else (P['line'] if i < 7 else P['mute'])
        gid = GB.id(ch); begin = -(N - 1 - i) * dt
        segs.append(f'<use href="#{gid}" fill="{col}" x="-6" y="7"><animateMotion path="{path}" dur="{T}s" begin="{begin:.3f}s" repeatCount="indefinite"/></use>')
    b += segs[::-1]
    # score counter
    b.append(chip(34, 20, 'SNAKE.ASC', P, 9.5, 'jb-b', 8, 20)[0])
    chs, wsc = chip(W - 34 - 104, 20, 'EATEN', P, 9.5, 'jb-b', 8, 20, fill=P['cyan'] if mode == 'light' else P['cyan'])
    b.append(chs)
    order = sorted(range(5), key=lambda k: times[k])
    for d in range(6):
        t_on = 0 if d == 0 else times[order[d - 1]]; t_off = T - .9 if d == 5 else times[order[d]]
        if d == 0: kt, v = f'0;{times[order[0]]/T:.4f};{(T-.9)/T:.4f}', '1;0;1'
        elif d == 5: kt, v = f'0;{t_on/T:.4f};{(T-.9)/T:.4f}', '0;1;0'
        else: kt, v = f'0;{t_on/T:.4f};{times[order[d]]/T:.4f}', '0;1;0'
        b.append(f'<g opacity="{1 if d == 0 else 0}">{GB.use(str(d), W - 34 - 104 + 66 + 2, 36, P["ink"])}{GB.use("/", W - 34 - 104 + 66 + 16, 36, P["mute"])}{GB.use("5", W - 34 - 104 + 66 + 29, 36, P["mute"])}'
                 f'<animate attributeName="opacity" values="{v}" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></g>')
    b.append(card_frame(W, H, P, True, 2.0))
    # clip the whole animated layer to the panel
    inner = ''.join(b)
    defs = f'<defs>{G.defs()}{GB.defs()}{GS.defs()}</defs>'
    return svg(W, H, defs + inner, ' role="img" aria-label=""')

if __name__ == '__main__':
    what = sys.argv[1:] or ['name', 'snake']
    for m in ('light', 'dark'):
        if 'name' in what: write(A + f'ascii-name-{m}.svg', ascii_name(m))
        if 'snake' in what: write(A + f'ascii-snake-{m}.svg', ascii_snake(m))
