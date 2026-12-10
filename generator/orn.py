"""Ornament language from the three plates only.
 - Mucha, Documents décoratifs pl.12: arched panel, double rules, ring with heart-leaf band, wrapped knots.
 - Mucha pl.30: traced pods / whiplash stems / blossoms (recoloured per project).
 - Mulier, Lettres et Enseignes p.01: cream title page, hairline rules, illuminated L.
"""
import math
from v2lib import motif, motif_g

def f(v): return ('%.1f' % v).rstrip('0').rstrip('.')

def knot(x, y, c, bg, horiz=False, s=1.0, sw=1.4):
    """pl.12 binding: a short band wrapped three times round the rule."""
    w, h = (16 * s, 10 * s) if not horiz else (10 * s, 16 * s)
    g = [f'<rect x="{f(x-w/2)}" y="{f(y-h/2)}" width="{f(w)}" height="{f(h)}" rx="{f(2*s)}" fill="{bg}" stroke="{c}" stroke-width="{sw}"/>']
    for i in (-1, 0, 1):
        if not horiz:
            g.append(f'<path d="M{f(x-w/2)} {f(y+i*3*s-2*s)}L{f(x+w/2)} {f(y+i*3*s+2*s)}" stroke="{c}" stroke-width="{sw}"/>')
        else:
            g.append(f'<path d="M{f(x+i*3*s-2*s)} {f(y-h/2)}L{f(x+i*3*s+2*s)} {f(y+h/2)}" stroke="{c}" stroke-width="{sw}"/>')
    return ''.join(g)

def heart(cx, cy, s, rot, fill, stroke, sw=1.1):
    # heart-leaf (pl.12 ring and foot band use these leaves)
    d = f'M0 {f(s*0.55)}C{f(-s*0.9)} {f(-s*0.05)} {f(-s*0.55)} {f(-s*0.75)} 0 {f(-s*0.32)}C{f(s*0.55)} {f(-s*0.75)} {f(s*0.9)} {f(-s*0.05)} 0 {f(s*0.55)}Z'
    vein = f'M0 {f(s*0.5)}L0 {f(-s*0.25)}'
    return (f'<g transform="translate({f(cx)} {f(cy)}) rotate({f(rot)})"><path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            f'<path d="{vein}" stroke="{stroke}" stroke-width="{sw*0.7}" fill="none"/></g>')

def ring(cx, cy, r, c, fill, leaf, bg, n=18, band=None, spin=None, sw=1.6, leaf_s=0.62):
    """pl.12 ring: two concentric rules with a band of heart leaves and lattice arcs between them."""
    band = band or r * 0.16
    r1, r2 = r - band, r
    g = [f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f((r1+r2)/2)}" fill="none" stroke="{fill}" stroke-width="{f(band)}"/>']
    lat = []
    for i in range(n):
        a = 2 * math.pi * i / n; a2 = 2 * math.pi * (i + 0.5) / n
        rm = (r1 + r2) / 2
        lat.append(heart(cx + rm * math.cos(a), cy + rm * math.sin(a), band * leaf_s, math.degrees(a) + 90, leaf, c, 1))
        x1, y1 = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
        x2, y2 = cx + r2 * math.cos(a2), cy + r2 * math.sin(a2)
        lat.append(f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" stroke="{c}" stroke-width=".8" opacity=".55"/>')
    inner = ''.join(lat)
    if spin:
        inner = f'<g>{inner}<animateTransform attributeName="transform" type="rotate" from="0 {f(cx)} {f(cy)}" to="360 {f(cx)} {f(cy)}" dur="{spin}s" repeatCount="indefinite"/></g>'
    g.append(inner)
    for rr in (r1, r2, r2 + 3.5):
        g.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rr)}" fill="none" stroke="{c}" stroke-width="{sw if rr != r2 + 3.5 else 0.9}"/>')
    # four bindings on the ring (top / bottom / sides), as in the plate
    for a in (0, 90, 180, 270):
        x = cx + (r1 + r2) / 2 * math.cos(math.radians(a)); y = cy + (r1 + r2) / 2 * math.sin(math.radians(a))
        g.append(f'<g transform="rotate({a} {f(x)} {f(y)})">{knot(x, y, c, bg, True, band / 14)}</g>')
    return ''.join(g)

def crest(x, y, c, bg, s=1.0):
    """The 'VVV' bundle crowning pl.12's arch."""
    g = [f'<rect x="{f(x-26*s)}" y="{f(y-8*s)}" width="{f(52*s)}" height="{f(16*s)}" rx="{f(3*s)}" fill="{bg}" stroke="{c}" stroke-width="1.4"/>']
    for i in range(-2, 3):
        g.append(f'<path d="M{f(x+i*10*s-5*s)} {f(y-6*s)}L{f(x+i*10*s)} {f(y+6*s)}L{f(x+i*10*s+5*s)} {f(y-6*s)}" fill="none" stroke="{c}" stroke-width="1.3"/>')
    return ''.join(g)

def frame(w, h, c, bg, accent=None, inset=8, gap=5, draw=True, dur=2.2, feet=True, crest_on=True, knots=True):
    """pl.12 panel: double rule, knots at corners and mid-sides, crest, flared feet. Returns svg body."""
    accent = accent or c
    a, b = inset, inset + gap
    rules = [
        f'M{a} {a}H{w-a}V{h-a}H{a}Z',
        f'M{b} {b}H{w-b}V{h-b}H{b}Z',
    ]
    css = ''
    if draw:
        per = 2 * (w + h)
        css = (f'<style>.fr{{stroke-dasharray:{per};stroke-dashoffset:{per};animation:frd {dur}s cubic-bezier(.6,0,.2,1) forwards}}'
               f'@keyframes frd{{to{{stroke-dashoffset:0}}}}</style>')
    g = [css] + [f'<path class="fr" d="{d}" fill="none" stroke="{c}" stroke-width="{1.6 if i == 0 else 0.9}"/>' for i, d in enumerate(rules)]
    if feet:
        for x, sx in ((a, 1), (w - a, -1)):
            g.append(f'<path d="M{f(x)} {f(h-a-26)}C{f(x)} {f(h-a-8)} {f(x+sx*4)} {f(h-a)} {f(x+sx*18)} {f(h-a)}" fill="none" stroke="{accent}" stroke-width="2.2"/>')
    if knots:
        mid = (a + b) / 2
        for (x, y, hz) in [(mid, mid, False), (w - mid, mid, False), (mid, h - mid, False), (w - mid, h - mid, False),
                           (mid, h / 2, False), (w - mid, h / 2, False)]:
            g.append(knot(x, y, accent, bg, hz, 0.9))
    if crest_on:
        g.append(crest(w / 2, (a + b) / 2, accent, bg, 0.8))
    return ''.join(g)

def frieze(x, y, wtot, hcrop, colours, scale=1.0, period=None, clip_id='fz'):
    """Tile pl.30's pod frieze horizontally (recoloured)."""
    body, mw, mh = motif_g('p30-frieze', colours)
    period = period or mw
    n = int(wtot / (period * scale)) + 2
    uses = ''.join(f'<use href="#{clip_id}m" transform="translate({f(i*period*scale)} 0) scale({scale})"/>' for i in range(n))
    return (f'<defs><g id="{clip_id}m">{body}</g></defs><clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{wtot}" height="{hcrop}"/></clipPath>'
            f'<g clip-path="url(#{clip_id})"><g transform="translate({x} {y})">{uses}</g></g>')

def p30(name, colours, x, y, s, extra=''):
    body, mw, mh = motif_g(name, colours)
    return f'<g transform="translate({f(x)} {f(y)}) scale({s})" {extra}>{body}</g>', mw * s, mh * s

def hairline(x1, x2, y, c, w=0.8):
    return f'<path d="M{f(x1)} {f(y)}H{f(x2)}" stroke="{c}" stroke-width="{w}"/>'
