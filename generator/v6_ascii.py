"""v6 ASCII illustrations: whole compositions, not isolated ornaments.

 avatar : Mucha Documents decoratifs pl.12 as a composition: an arched double-ruled panel, the ring (heart-leaf band) as a halo round the
          portrait, pl.30 blossoms radiating round the ring, pl.30 pods and whiplash stems rising from the foot, the lyre under it.
 name   : Mulier Lettres et Enseignes p.01 as a composition: the illuminated initial (K, cut from Mulier's L), the title lines set in
          Libretto Paleologue with a hatched face and a drop shadow, pl.30 vines and blossoms around them.

Each composition is first drawn as a normal vector picture (white ground), rasterised, then translated into characters:
every character cell (a JetBrains Mono glyph) is the glyph whose bitmap best matches the picture patch under it (structure-aware, so edges become
/ \\ | - _ and shading becomes . : ; + o % & @ ...), and coloured by tone (ink greys) or cyan where the picture was cyan.
Output: SMIL only, glyphs as outlines (no fonts, no JS)."""
import os, sys, re, math, random, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from v2lib import *
import orn
from v4_ascii import Glyphs, FEAT
RO = os.path.dirname(HERE) + '/'
A = RO + 'assets/'; WK = '/workspace/gh-v2-work/v6/'
INK, ACC, ACC_D = '#1a1a1a', '#00aeef', '#0086c3'
CW, CH, FS = 3.6, 7.2, 6.0           # one character cell in svg px, and the glyph size
SW, SH = 6, 12                          # matching bitmap per cell
def f1(v): return ('%.1f' % v).rstrip('0').rstrip('.')

# ------------------------------------------------------------------ glyph bank
def _bank():
    f = ImageFont.truetype(FONTS['jb'][0], 10); f.set_variation_by_axes([400])
    chars = [chr(c) for c in range(33, 127)]
    bm = []
    for ch in chars:
        im = Image.new('L', (SW * 4, SH * 4), 0); d = ImageDraw.Draw(im)
        f4 = ImageFont.truetype(FONTS['jb'][0], 40); f4.set_variation_by_axes([400])
        d.text((0, SH * 4 * .85), ch, font=f4, fill=255, anchor='ls')
        bm.append(np.asarray(im.resize((SW, SH), Image.BOX), np.float32) / 255)
    return chars, np.stack(bm).reshape(len(chars), -1)
CHARS, BANK = _bank(); BANK = np.vstack([np.zeros((1, BANK.shape[1]), np.float32), BANK]); CHARS = [' '] + CHARS

def rasterise(svg_str, w, h, name, cw=None):
    p = WK + name + '.svg'; open(p, 'w').write(svg_str)
    subprocess.run(['node', HERE + '/render.mjs', 'shot', p, WK + name + '.png', str(int(w)), str(int(h)), '0', f'{SW / (cw or CW):.4f}'], check=True, capture_output=True)
    return Image.open(WK + name + '.png').convert('RGB')

RAMP = ' .,:;-~=+*oxX%&#@'
_cov = BANK.sum(1) / SW / SH
def _ramp_idx():
    idx = []
    for ch in RAMP: idx.append(CHARS.index(ch))
    c = _cov[idx]; o = np.argsort(c); return [idx[i] for i in o], c[o]
RAMP_IDX, RAMP_COV = _ramp_idx()

def to_cells(im, cols, rows, gamma=.9, gain=1.0, floor=.0, edge=.30, norm=None, crisp=False):
    """-> chars (rows x cols of str), ink (0..1 per cell), cyan (0..1 per cell).
    flat patches take the ramp glyph whose coverage is nearest the patch tone; patches with structure take the glyph whose bitmap matches best."""
    im = im.resize((cols * SW, rows * SH), Image.LANCZOS); a = np.asarray(im, np.float32) / 255
    lum = a.mean(2); ink = np.clip(((1 - lum) * gain) ** gamma - floor, 0, 1)
    if norm:
        lo, hi = np.percentile(ink[ink > 0.02], norm); ink = np.clip((ink - lo) / max(hi - lo, 1e-3), 0, 1)
    if crisp: ink = np.clip((ink - .2) / .55, 0, 1)
    ink_ = np.where(lum < .985, ink, 0)
    cy = ((a[..., 1] + a[..., 2]) / 2 - a[..., 0] > .25) & (lum < .93)
    T = ink_.reshape(rows, SH, cols, SW).transpose(0, 2, 1, 3).reshape(rows * cols, -1)
    mean = T.mean(1); sd = T.std(1)
    d = (T ** 2).sum(1)[:, None] - 2 * T @ BANK.T + (BANK ** 2).sum(1)[None, :]
    d = d + 5.0 * SW * SH * (_cov[None, :] - mean[:, None]) ** 2       # keep the glyph's overall darkness close to the patch tone
    idx = d.argmin(1)
    ri = np.abs(mean[:, None] - RAMP_COV[None, :]).argmin(1); flat = np.array(RAMP_IDX)[ri]
    idx = np.where((sd > edge) & (not crisp), idx, flat); idx = np.where(mean < .02, 0, idx)
    idx = idx.reshape(rows, cols)
    cell = lambda x: x.reshape(rows, SH, cols, SW).mean((1, 3))
    m_ink = cell(ink_); n_ink = cell((ink_ > .08).astype(np.float32)); m_cy = cell((cy & (ink_ > .08)).astype(np.float32)) / np.maximum(n_ink, 1e-3)
    chars = [[CHARS[i] for i in r] for r in idx]
    return chars, m_ink, np.clip(m_cy, 0, 1)

TONES = ['#a8a8a8', '#929292', '#767676', '#5a5a5a', '#3c3c3c', '#222222', '#0e0e0e']
TONES_P = ['#b4b4b4', '#8e8e8e', '#686868', '#464646', '#2a2a2a', '#141414', '#000000']
def tone(v, cyan, tones=None):
    tones = tones or TONES
    if cyan > .28: return ACC if v < .5 else ACC_D
    return tones[min(len(tones) - 1, int(v * 9))]

def _rowsvg(G, items, y):
    """items: [(x, ch, colour)] of one row -> <g translate> with one <g fill> per tone (compact: x only)"""
    by = {}
    for x, ch, col in items: by.setdefault(col, []).append(f'<use href="#{G.id(ch)}" x="{f1(x)}"/>')
    return f'<g transform="translate(0 {f1(y)})">' + ''.join(f'<g fill="{c}">{"".join(u)}</g>' for c, u in by.items()) + '</g>'

def cells_svg(G, chars, ink, cyan, ox, oy, rows_t, minv=.025, tones=None, cw=None, chh=None):
    """one <g> per row, revealed at rows_t[r]; returns (svg, dense cells per row for the shimmer layer)"""
    rows, cols = ink.shape; out = []; dense = {}
    for r in range(rows):
        its, dn = [], []
        for c in range(cols):
            v = ink[r, c]; ch = chars[r][c]
            if ch == ' ' or v < minv or not G.id(ch) or not G.used[G.id(ch)]: continue
            x = ox + c * (cw or CW); col = tone(v, cyan[r, c], tones); its.append((x, ch, col))
            if v > .45 and cyan[r, c] <= .28: dn.append((x, ch, ACC_D))
        y = oy + r * (chh or CH) + (chh or CH) * .85
        if its: out.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{rows_t[r]:.2f}s" fill="freeze"/>{_rowsvg(G, its, y)}</g>')
        if dn: dense[y] = dn
    return ''.join(out), dense

# ------------------------------------------------------------------ source pictures
M12 = dict(sage='#9a9a9a', leaf='#222222', gold=ACC, violet='#555555', taupe='#777777', ink='#111111', cream='#eeeeee', rose='#bdbdbd', shade='#666666', terracotta=ACC, ground='#e8e8e8', band='#999999', paper='#ffffff')
def avatar_source(cols, rows, framed=True):
    W, H = cols * CW, rows * CH
    cx, cy, R = W / 2, 190, 176
    import cv2
    im = Image.open(HERE + '/avatar.png').convert('L')
    arr = np.asarray(ImageOps.autocontrast(im, cutoff=1))[30:380, 0:350]; arr = cv2.GaussianBlur(arr, (0, 0), 1.6)
    arr = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(3, 3)).apply(arr)
    a32 = arr.astype(np.float32) / 255
    gx = cv2.Sobel(a32, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(a32, cv2.CV_32F, 0, 1, ksize=3); ed = np.clip(np.hypot(gx, gy) * 2.6 - .12, 0, 1)
    ink = np.clip(1.05 * (1 - a32) ** 2.0 + .85 * ed, 0, 1)          # line-art + shadows: bright surfaces stay paper, darks and contours carry the ink
    arr = (255 * (1 - ink)).astype(np.uint8)
    p = WK + 'avatar-g.png'; Image.fromarray(arr).save(p)
    rd = R - 22 - 3
    portrait = (f'<rect width="{W}" height="{H}" fill="#fff"/><clipPath id="d"><circle cx="{cx}" cy="{cy}" r="{rd}"/></clipPath>'
                f'<image href="{data_uri(p)}" x="{cx-rd}" y="{cy-rd}" width="{2*rd}" height="{2*rd}" clip-path="url(#d)" preserveAspectRatio="xMidYMid slice"/>')
    o = [f'<rect width="{W}" height="{H}" fill="#fff"/>']
    if framed: o.append(orn.frame(W, H, INK, '#fff', ACC, draw=False, crest_on=True, feet=True))
    # halo: dotted concentric rules and rays round the ring
    for rr, dash in ((R + 6, '1 5'),):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="#555" stroke-width="1.6" stroke-dasharray="{dash}"/>')
    o.append(orn.ring(cx, cy, R, '#000', '#ededed', ACC, '#fff', n=28, band=22, spin=None, sw=3.0, leaf_s=.80))
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{rd}" fill="#fff" stroke="{INK}" stroke-width="2"/>')
    # pl.30 blossoms fill the corners the ring leaves free, and flank its lower sides
    bl, bw, bh = motif_g('p30-blossom', M12)
    for (x, y, sc, rot) in ((38, 38, .42, -14), (W - 38, 38, .42, 14), (24, 156, .30, -30), (W - 24, 156, .30, 30), (30, 330, .30, 20), (W - 30, 330, .30, -20), (86, 14, .24, 0), (W - 86, 14, .24, 0)):
        o.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({sc}) translate({-bw/2:.1f} {-bh/2:.1f})">{bl}</g>')
    # pl.30 pods and stems rising from the foot, mirrored; the lyre between them
    cap, cw_, ch_ = orn.p30('p30-cap', M12, 0, 0, .19)
    o.append(f'<g transform="translate(50 {H-ch_-6})">{cap}</g><g transform="translate({W-50} {H-ch_-6}) scale(-1 1)">{cap}</g>')
    lyre, lw, lh = orn.p30('p30-lyre', M12, 0, 0, .21)
    o.append(f'<g transform="translate({W/2-lw/2:.1f} {H-lh-6:.1f})">{lyre}</g>')
    return portrait, ''.join(o), W, H

def name_source(cols, rows, framed=True, layer='o', cw=CW, chh=CH, tstyle='fill'):
    """layer 'k': the illuminated K; 't': the two title lines, solid; 'o': shadows, hairlines, blossoms, lyre"""
    W, H = cols * cw, rows * chh
    kp = WK + 'K-g.png'
    k = Image.open('/workspace/gh-v2-work/v4/illum-K-light.png').convert('RGBA')
    bg = Image.new('RGBA', k.size, (255, 255, 255, 255)); bg.alpha_composite(k); g = ImageOps.autocontrast(bg.convert('L'), cutoff=1)
    g = ImageOps.autocontrast(g.point(lambda v: int(255 * (v / 255) ** 1.3)), cutoff=0); g.save(kp)
    kh = 244; kw = kh * g.width / g.height
    ft = {'kern': True, 'liga': True, 'ss01': True}
    sz = 118; _, w2_ = text_d('Kisia', sz, 'pal', 0, 0, features=ft); sz2 = min(sz, sz * (W - 30 - 200) / w2_); _, w1_ = text_d('ithe', sz, 'pal', 0, 0, features=ft); sz1 = sz * (W - 30 - 156) / w1_
    d1, w1 = text_d('ithe', sz1, 'pal', 156, 142, features=ft); d2, w2 = text_d('Kisia', sz2, 'pal', 200, 264, features=ft)
    o = [f'<rect width="{W}" height="{H}" fill="#fff"/>']
    if layer == 'k':
        o.append(f'<image href="{data_uri(kp)}" x="18" y="22" width="{kw:.1f}" height="{kh}"/>')
    elif layer == 't':
        if tstyle == 'fill': o.append(f'<path d="{d1}{d2}" fill="#000" stroke="#000" stroke-width="3" stroke-linejoin="round"/>')
        else: o.append(f'<path d="{d1}{d2}" fill="none" stroke="#000" stroke-width="{3.2 if tstyle == "thin" else 5.5}" stroke-linejoin="round"/>')
    else:
        if framed: o.append(f'<rect x="3" y="3" width="{W-6}" height="{H-6}" fill="none" stroke="{INK}" stroke-width="2.4"/><rect x="9" y="9" width="{W-18}" height="{H-18}" fill="none" stroke="{INK}" stroke-width="1"/>')
        o.append(f'<path d="M156 178H{156+w1:.0f}" stroke="#000" stroke-width="1.6"/><path d="M200 {H-18}H{W-22}" stroke="#000" stroke-width="1.6"/>')
        b, bw, bh = motif_g('p30-blossom', M12)
        for (x, y, s_, rot) in ((W - 22, 44, .36, 12), (200 + w2 + 10, 232, .40, 14), (24, H - 26, .38, 0)):
            o.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({s_}) translate({-bw/2:.1f} {-bh/2:.1f})">{b}</g>')
        lyre, lw, lh = orn.p30('p30-lyre', M12, 0, 0, .24)
        o.append(f'<g transform="translate({W-lw-18:.1f} {H-lh-22:.1f})">{lyre}</g>')
    return ''.join(o), W, H


# ------------------------------------------------------------------ v7: simpler lettering, a single-weight pixel block face (Silkscreen, OFL)
SILK = '/workspace/gh-v2-work/v7/fonts/Silkscreen-Regular.ttf'
def pixgrid(text, px=160):
    f = ImageFont.truetype(SILK, px)
    im = Image.new('L', (px * len(text) * 2, px * 2), 255); d = ImageDraw.Draw(im); d.text((40, 40), text, font=f, fill=0)
    a = np.asarray(im) < 128; ys, xs = np.nonzero(a); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return a[10::20, 10::20]

PIX = 14.4             # one font pixel, svg px
PIX_ROWS = 1.5          # one font pixel = 1.5 fine-grid rows (14.4 px) tall and 3 fine-grid columns (14.4 px) wide -> square pixels
PIX_CH = '#'
def pixel_letters(WN, P1=13.2, P2=10.2):
    """-> [(x, baseline_y, char)], boxes [(x, y, w, h, pixel)]. One font pixel is a square of side P, drawn with two glyphs side by side."""
    out = []; boxes = []
    g1 = pixgrid('ithe'); g2 = pixgrid('Kisia')
    x1 = 188 + ((WN - 18) - 188 - g1.shape[1] * P1) / 2; y1 = 16
    x2 = 192; y2 = 188
    for g, (x0, y0, P) in ((g1, (x1, y1, P1)), (g2, (x2, y2, P2))):
        R, C = g.shape
        for r in range(R):
            for c in range(C):
                if not g[r, c]: continue
                for k in range(2):
                    out.append((x0 + c * P + k * P / 2, y0 + (r + 1) * P - P * .12, PIX_CH, P))
        boxes.append((x0, y0, C * P, R * P, P))
    return out, boxes

def pixel_svg(items, t0=.9, dt=.12):
    """one Glyphs bank per pixel size; rows revealed top -> bottom"""
    banks = {}; out = []; dense = {}
    rows = {}
    for x, y, ch, P in items: rows.setdefault((round(y, 1), P), []).append((x, ch))
    keys = sorted(rows, key=lambda k: k[0])
    order = sorted(set(k[0] for k in keys))
    for (y, P) in keys:
        if P not in banks: banks[P] = Glyphs(P / 2 / .6)
        Gp = banks[P]
        i = order.index(y)
        its = [(x, ch, '#141414') for x, ch in rows[(y, P)]]
        out.append(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t0 + i * dt:.2f}s" fill="freeze"/>{_rowsvg(Gp, its, y)}</g>')
        dense.setdefault(P, {})[y] = [(x, ch, ACC_D) for x, ch in rows[(y, P)]]
    return ''.join(out), dense, banks

def pshim(frag, uid):
    return ''.join(shimmer(d, 0, 0, frag['W'], frag['H'], frag['Pbanks'][P], f'{uid}_{i}') for i, (P, d) in enumerate(frag.get('pdense', {}).items()))
def pdefs(frag): return ''.join(b.defs() for b in frag.get('Pbanks', {}).values())

# ------------------------------------------------------------------ animated fragments
def shimmer(dense, ox, oy, W, H, G, uid, t0=3.6, period=7.0, color=ACC_D):
    """a diagonal band sweeps over the dense characters and tints them cyan (the density ramp lighting up)"""
    cells = ''.join(_rowsvg(G, its, y) for y, its in dense.items())
    bw = 70
    return (f'<clipPath id="{uid}"><path d="M{ox-H-bw:.0f} {oy+H:.0f}L{ox-H:.0f} {oy+H:.0f}L{ox:.0f} {oy:.0f}L{ox-bw:.0f} {oy:.0f}Z">'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{W+H+bw:.0f} 0;{W+H+bw:.0f} 0" keyTimes="0;.45;1" dur="{period}s" begin="{t0}s" repeatCount="indefinite"/></path></clipPath>'
            f'<g clip-path="url(#{uid})" opacity="0"><set attributeName="opacity" to="1" begin="{t0}s"/>{cells}</g>')

def build(cols_a=109, rows_a=64, cols_n=87, rows_n=35, seed=3, framed=True, tag=''):
    random.seed(seed)
    G = Glyphs(FS)
    # ---- avatar panel
    portrait, orn_src, WA, HA = avatar_source(cols_a, rows_a, framed)
    ip = rasterise(svg(WA, HA, portrait), WA, HA, 'av-portrait' + tag); io = rasterise(svg(WA, HA, orn_src), WA, HA, 'av-orn' + tag)
    cp, vp, yp = to_cells(ip, cols_a, rows_a, gamma=1.0, gain=1.0, norm=(5, 99))
    co, vo, yo = to_cells(io, cols_a, rows_a, gamma=.8, gain=1.1)
    # portrait wins inside the disc; ornaments elsewhere
    cx, cy, rd = cols_a * CW / 2, 190, 176 - 22 - 3 + 1
    P = np.zeros((rows_a, cols_a), bool)
    for r in range(rows_a):
        for c in range(cols_a):
            P[r, c] = math.hypot(c * CW + CW / 2 - cx, r * CH + CH / 2 - cy) < rd
    ch_p = [[(cp[r][c] if cp[r][c] != ' ' else '.') if P[r, c] else ' ' for c in range(cols_a)] for r in range(rows_a)]; v_p = np.where(P, np.maximum(vp, .11), 0); y_p = np.where(P, 0, 0)
    ch_o = [[co[r][c] if not P[r, c] else ' ' for c in range(cols_a)] for r in range(rows_a)]; v_o = np.where(P, 0, vo); y_o = np.where(P, 0, yo)
    # reveal: the portrait scans in top -> bottom, the ornament grows bottom -> top
    t_p = [.5 + r * .045 for r in range(rows_a)]; t_o = [.5 + (rows_a - 1 - r) * .05 for r in range(rows_a)]
    gp, dp = cells_svg(G, ch_p, v_p, y_p, 0, 0, t_p, tones=TONES_P); go, do = cells_svg(G, ch_o, v_o, y_o, 0, 0, t_o)
    avatar_frag = dict(body=gp + go, dense={**dp, **do}, W=WA, H=HA)
    # ---- name panel: K (structure matched) + ornaments, with the solid title lines on top
    CWN, CHN = 4.8, 9.6; G2 = Glyphs(8.0)
    srcs = {l: name_source(cols_n, rows_n, framed, l, CWN, CHN) for l in 'kto'}; WN, HN = srcs['o'][1], srcs['o'][2]
    ims = {l: rasterise(svg(WN, HN, srcs[l][0]), WN, HN, f'name-{l}{tag}', CWN) for l in 'kto'}
    ct_f, vt_f, _ = to_cells(ims['t'], cols_n, rows_n, gamma=1.0, crisp=True)
    mt_f = vt_f > .05
    mt_f = mt_f | np.roll(mt_f, 1, 0) | np.roll(mt_f, -1, 0) | np.roll(mt_f, 1, 1) | np.roll(mt_f, -1, 1)       # make room round the lettering
    # the lettering is set in a coarser, heavier character grid (multiple glyph densities in one picture)
    COLS_T, ROWS_T = 72, 29; CWT, CHT = WN / COLS_T, HN / ROWS_T; G3 = Glyphs(CWT / .6)
    it = rasterise(svg(WN, HN, srcs['t'][0]), WN, HN, f'name-tc{tag}', CWT)
    ct, vt, yt = to_cells(it, COLS_T, ROWS_T, gamma=1.0, crisp=True)
    ck, vk, yk = to_cells(ims['k'], cols_n, rows_n, gamma=.9)
    co2, vo2, yo2 = to_cells(ims['o'], cols_n, rows_n, gamma=.9)
    mt = vt > .12; mk = (vk > .04) & ~mt_f
    ch_t = [[ct[r][c] if mt[r, c] else ' ' for c in range(COLS_T)] for r in range(ROWS_T)]; v_t = np.where(mt, np.maximum(vt, .6), 0)
    ch_k = [[ck[r][c] if mk[r, c] else ' ' for c in range(cols_n)] for r in range(rows_n)]; v_k = np.where(mk, vk, 0); y_k = np.where(mk, yk, 0)
    mo = ~mt_f & ~mk
    items, boxes = pixel_letters(WN)
    # keep the ornaments and the illuminated K clear of the new pixel lettering (plus a small margin)
    pl = np.zeros((rows_n, cols_n), bool)
    for (bx, by, bw, bh, P) in boxes:
        for r in range(rows_n):
            for c in range(cols_n):
                cx_ = c * CWN + CWN / 2; cy_ = r * CHN + CHN / 2
                if bx - 7 < cx_ < bx + bw + 7 and by - 7 < cy_ < by + bh + 7: pl[r, c] = True
    mo = mo & ~pl; mk = mk & ~pl
    ch_o = [[co2[r][c] if mo[r, c] else ' ' for c in range(cols_n)] for r in range(rows_n)]; v_o2 = np.where(mo, vo2, 0); y_o2 = np.where(mo, yo2, 0)
    t_t = [.9 + r * .09 for r in range(ROWS_T)]; t_k = [.6 + r * .045 for r in range(rows_n)]; t_oo = [.5 + (rows_n - 1 - r) * .04 for r in range(rows_n)]
    g2, d2_ = cells_svg(G2, ch_k, v_k, y_k, 0, 0, t_k, cw=CWN, chh=CHN); g3, d3_ = cells_svg(G2, ch_o, v_o2, y_o2, 0, 0, t_oo, cw=CWN, chh=CHN)
    gp, dp, Gp = pixel_svg(items)
    name_frag = dict(body=g3 + g2 + gp, dense={**d3_, **d2_}, pdense=dp, W=WN, H=HN, Pbanks=Gp, boxes=boxes)
    return G, G2, avatar_frag, name_frag, (ip, io, ims['t'])

def standalone(G, frag, title, uid):
    W, H = frag['W'], frag['H']
    sh = shimmer(frag['dense'], 0, 0, W, H, G, uid) + pshim(frag, uid)
    scan = (f'<rect x="0" width="{W}" height="5" fill="{ACC}" opacity="0"><animate attributeName="y" values="0;{H}" dur="5s" begin="3.6s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.35;.35;0" keyTimes="0;.08;.92;1" dur="5s" begin="3.6s" repeatCount="indefinite"/></rect>')
    return svg(W, H, f'<title>{title}</title><defs>{G.defs()}{pdefs(frag)}</defs><rect width="{W}" height="{H}" fill="#f4f4f4"/>{frag["body"]}{sh}', f' role="img" aria-label="{title}"')

if __name__ == '__main__' and 'hero' not in sys.argv[1:]:
    G, G2, av, nm, imgs = build()
    for im, n in zip(imgs, ('src-portrait', 'src-orn', 'src-name')): im.save(WK + n + '.png')
    for frag, n, ttl in ((av, 'ascii-avatar', 'ASCII portrait of the GitHub avatar in a Mucha-style ring'),):   # v8: the standalone ASCII name art was scrapped
        s = standalone(G if frag is av else G2, frag, ttl, 'shm_' + n[6:9]); open(A + n + '.svg', 'w').write(s); print(n, len(s) // 1024, 'KB', frag['W'], frag['H'])


W_RIGHT = 854          # inner right edge of the card frame

def name_type(NX, NY, WN, HN, size=76):
    """'Kithe' and 'Kisia' in Libretto Paleologue (outlined), two separate lines, centred in the right half of the top card,
    x unused; subtle fade-in."""
    from v5_cards import T as T5, M
    ft = {'kern': True, 'liga': True, 'ss01': True}
    w1 = text_d('Kithe', size, 'pal', 0, 0, features=ft)[1]; w2 = text_d('Kisia', size, 'pal', 0, 0, features=ft)[1]
    x = NX + ((W_RIGHT - NX) - max(w1, w2)) / 2                 # centre the wider line in the right half (between the avatar panel and the frame)
    lead = size * 1.12
    cy = NY + HN * 0.47                                         # optical centre of the area above the rule
    b1 = cy - lead / 2 + size * 0.36; b2 = b1 + lead
    f = lambda t, g: f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t}s" dur="1.1s" fill="freeze"/>{g}</g>'
    return f(0.6, T5('Kithe', size, x, b1, M['ink'], 'pal', features=ft)) + f(1.1, T5('Kisia', size, x, b2, M['ink'], 'pal', features=ft))

# ------------------------------------------------------------------ the top card: avatar + name + role + recent projects
def hero():
    from v5_cards import T as T5, M, outline_chip
    G, G2, av, nm, _ = build(framed=False, tag='-h')
    W, H = 880, 518; AX, AY, NX, NY = 30, 28, 437, 28
    b = [f'<rect width="{W}" height="{H}" fill="{M["bg"]}"/>']
    b.append(f'<g transform="translate({AX} {AY})">{av["body"]}{shimmer(av["dense"], 0, 0, av["W"], av["H"], G, "shmA", 3.6, 7.0)}</g>')
    # v8: the ASCII name art (illuminated K, block letters, vines) is scrapped; the name is set as real type, two separate lines
    b.append(name_type(NX, NY, nm['W'], nm['H']))
    def fade(t, x, d=.5): return f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t}s" dur="{d}s" fill="freeze"/>{x}</g>'
    y0 = NY + nm['H'] + 30
    b.append(fade(3.2, T5('SOFTWARE ENGINEER  ·  UBC', 11.5, NX, y0, M['acc'], 'jb-b', tracking=90)))
    b.append(f'<path d="M{NX} {y0+14}H{W-26}" stroke="{M["line"]}" stroke-width=".8"/>')
    b.append(fade(3.5, T5('RECENT PROJECTS', 10.5, NX, y0 + 42, M['ink'], 'jb', tracking=120) + T5('05', 10.5, W - 26, y0 + 42, M['sub'], 'jb', 'end')))
    x = NX; cy = y0 + 54
    for i, n in enumerate(['Vehicle Model', 'Dyno', 'Sierra', 'Conductor', 'CodeSweep']):
        c_, w_ = outline_chip(x, cy, n, 'jb', 10.5); b.append(fade(3.8 + i * .18, c_, .4)); x += w_ + 6
    b.append(fade(5.0, T5('▸ click a card below to open it', 9.5, NX, cy + 44, M['sub'], 'jb')))
    b.append(orn.frame(W, H, M['line'], M['bg'], M['acc'], draw=True, dur=1.6, crest_on=True))
    return svg(W, H, f'<title>Kithe Kisia, Software Engineer, UBC</title><defs>{G.defs()}</defs>' + ''.join(b), ' role="img" aria-label="Kithe Kisia, Software Engineer, UBC. An ASCII portrait of the GitHub avatar in a ring with blossoms, the name set in Libretto Paleologue on two lines, and the recent projects."')

if __name__ == '__main__' and 'hero' in sys.argv[1:]:
    s = hero(); open(A + 'ascii-hero.svg', 'w').write(s); print('ascii-hero', len(s) // 1024, 'KB')
