"""Sierra section: real curated_routes.json on OpenStreetMap tiles, styled with Sierra's colors.xml + MapboxHelper route styling."""
import json, os, io, base64, math, subprocess
import numpy as np
from PIL import Image, ImageEnhance
from v2lib import *
import orn, tiles
S = SIERRA
OUT = '/workspace/github-profile-v2/assets/sierra/'; os.makedirs(OUT, exist_ok=True)
WORK = '/workspace/gh-v2-work/sierra/'; os.makedirs(WORK, exist_ok=True)
ROUTES = json.load(open('/workspace/gh-readme-work/sierra/app/src/main/res/raw/curated_routes.json'))
ROUTES = ROUTES if isinstance(ROUTES, list) else ROUTES['routes']
BYID = {r['id']: r for r in ROUTES}
LOGO = ('<path fill="#2C4C2C" d="M54,35 L89,88 L19,88 Z"/><path fill="#F8FAF8" d="M54,48 L78,82 L30,82 Z"/>'
        '<path fill="#2C4C2C" d="M38,52 L62,88 L14,88 Z"/><path fill="#F8FAF8" d="M38,62 L52,82 L24,82 Z"/>')  # ic_launcher_base.xml

def hexrgb(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)
def style(im, theme):
    """Mute OSM toward Sierra's map look (Mapbox STANDARD light / DARK in the app)."""
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    g = a.mean(axis=2, keepdims=True)
    if theme == 'light':
        a = g + (a - g) * 0.42
        a = a * 0.8 + hexrgb(S['bg']) * 0.2
    else:
        lum = 255 - g  # invert luminance
        lo, hi = hexrgb(S['dark']), hexrgb('#4a5a48')
        t = np.clip((lum - 30) / 200, 0, 1)
        a = lo + (hi - lo) * t
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def jpg_uri(im, q=80):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

def spline(pts):
    """Catmull-Rom through the route's own points (no invented geometry)."""
    if len(pts) < 3: return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    d = [f'M{pts[0][0]:.1f} {pts[0][1]:.1f}']
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}')
    return ''.join(d)

def chip(x, y, text, fg, bg, key='roboto-m', size=11, pad=8, h=20):
    w = measure(text, size, key) + 2 * pad
    return f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{bg}"/>' + T(text, size, x + pad, y + h / 2 + size * 0.36, fg, key), w

def diff_col(d): return {'easy': S['easy'], 'hard': S['error'] if 'error' in S else '#DC2626'}.get(d.lower(), S['primary'])

FEATURE = ['seawall-loop', 'kits-point-greycliff', 'false-creek-walk', 'lynn-loop-short']

def hero(theme='light'):
    W, H = 880, 440; SC = 1.5
    mx, my, mw, mh = 300, 14, W - 314, H - 28          # map viewport (right), panel on the left
    lo = [p[0] for r in ROUTES for p in r['geometry']]; la = [p[1] for r in ROUTES for p in r['geometry']]
    z = 12
    p0 = tiles.lonlat_to_px(min(lo), max(la), z); p1 = tiles.lonlat_to_px(max(lo), min(la), z)
    need = max((p1[0] - p0[0]) / (mw - 60), (p1[1] - p0[1]) / (mh - 60))   # source px per display px
    bb = tiles.fit_bbox(min(lo), min(la), max(lo), max(la), mw * need, mh * need, z)
    im, proj = tiles.stitch('osm', z, *bb)
    k = mw / im.width
    im = style(im.resize((int(mw * SC), int(mh * SC)), Image.LANCZOS), theme)
    P = lambda lon, lat: (mx + proj(lon, lat)[0] * k, my + proj(lon, lat)[1] * k)
    dark = theme == 'dark'
    card_bg = S['dark'] if dark else S['white']; txt = S['text_dark'] if dark else S['text']; hint = S['outline'] if dark else S['hint']
    line = '#7fbf73' if dark else S['primary']
    b = [f'<rect width="{W}" height="{H}" fill="{S["dark"] if dark else S["bg"]}"/>',
         f'<clipPath id="mv"><rect x="{mx}" y="{my}" width="{mw}" height="{mh}"/></clipPath>',
         f'<image x="{mx}" y="{my}" width="{mw}" height="{mh}" href="{jpg_uri(im, 80)}"/>',
         f'<g clip-path="url(#mv)">']
    for r in ROUTES:
        d = spline([P(lo_, la_) for lo_, la_ in r['geometry']])
        b.append(f'<path d="{d}" fill="none" stroke="{S["white"] if not dark else S["dark"]}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>')
        b.append(f'<path d="{d}" fill="none" stroke="{line}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    for r in ROUTES:
        x, y = P(*r['geometry'][0])
        b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{S["pin"]}" stroke="#FFFFFF" stroke-width="1.8"/>')
    n = len(FEATURE); dur = 4.0 * n; e = 0.0001
    def win(i, vals_on='1', vals_off='0'):
        t0, t2 = i / n, (i + 1) / n
        if i == 0: return f'keyTimes="0;{t2:.4f};1" values="{vals_on};{vals_off};{vals_off}"'
        return f'keyTimes="0;{t0:.4f};{t2:.4f};1" values="{vals_off};{vals_on};{vals_off};{vals_off}"'
    panel = []
    for i, rid in enumerate(FEATURE):
        r = BYID[rid]; d = spline([P(lo_, la_) for lo_, la_ in r['geometry']])
        t0, t1 = i / n, (i + 0.6) / n
        op = f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" {win(i)}/>'
        if i == 0:
            dash = f'keyTimes="0;{t1:.4f};1" values="1;0;0"'; kp = f'keyPoints="0;1;1" keyTimes="0;{t1:.4f};1"'
        else:
            dash = f'keyTimes="0;{t0:.4f};{t1:.4f};1" values="1;1;0;0"'; kp = f'keyPoints="0;0;1;1" keyTimes="0;{t0:.4f};{t1:.4f};1"'
        b.append(f'<g opacity="{1 if i == 0 else 0}">{op}'
                 f'<path d="{d}" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" fill="none" stroke="{S["sel"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">'
                 f'<animate attributeName="stroke-dashoffset" dur="{dur}s" repeatCount="indefinite" {dash}/></path>'
                 f'<g><circle r="6.5" fill="{S["primary"]}" stroke="#FFFFFF" stroke-width="3"/><animateMotion dur="{dur}s" repeatCount="indefinite" path="{d}" calcMode="linear" {kp}/></g></g>')
        # left panel: route card for the selected route
        cx, cy, cw, ch = 26, 112, 256, 150
        g = [f'<g opacity="{1 if i == 0 else 0}">{op}',
             f'<rect x="{cx}" y="{cy+3}" width="{cw}" height="{ch}" rx="16" fill="#000" opacity=".10"/>',
             f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="16" fill="{card_bg}" stroke="{S["outline"] if dark else S["light2"]}"/>']
        name = r['name']; size = 16
        while measure(name, size, 'roboto-m') > cw - 30: size -= 0.5
        g.append(T(name, size, cx + 16, cy + 30, txt, 'roboto-m'))
        words = r['description'].split(); lines = ['']
        for w_ in words:
            if measure((lines[-1] + ' ' + w_).strip(), 11.5, 'roboto') > cw - 32: lines.append(w_)
            else: lines[-1] = (lines[-1] + ' ' + w_).strip()
        for j, l in enumerate(lines[:3]): g.append(T(l, 11.5, cx + 16, cy + 52 + j * 16, hint, 'roboto'))
        x = cx + 16; y = cy + ch - 36
        dc = diff_col(r['difficulty']) if not dark else '#9fd393'
        c, w = chip(x, y, r['difficulty'], dc, S['light'] if not dark else '#243022'); g.append(c); x += w + 6
        for t in (f'{r["distanceMeters"]/1000:.1f} km', f'{r["estimatedTimeMinutes"]} min'):
            c, w = chip(x, y, t, txt, S['bg'] if not dark else '#1d261c', 'roboto', 11); g.append(c); x += w + 6
        g.append('</g>'); panel += g
        # index list under the card
        ly = 296 + i * 26
        panel.append(f'<rect x="26" y="{ly-15}" width="256" height="22" rx="11" fill="{S["sel"]}" opacity="{1 if i == 0 else 0}">'
                     f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" {win(i, ".22", "0")}/></rect>')
        panel.append(T(f'{r["activityType"]}', 10, 38, ly, hint, 'roboto-m'))
        panel.append(T(r['name'] if measure(r['name'], 11.5, 'roboto') < 170 else r['name'][:24] + '…', 11.5, 104, ly, txt, 'roboto'))
    b.append('</g>')
    b += [f'<rect x="14" y="14" width="{mx-14}" height="{H-28}" fill="{S["dark"] if dark else S["bg"]}"/>']
    b += panel
    b.append(f'<g transform="translate(26 30) scale(.5)"><rect width="108" height="108" rx="54" fill="#F8FAF8"/>{LOGO}</g>')
    b.append(T('Sierra', 24, 90, 60, S['primary'] if not dark else '#9fd393', 'roboto-b'))
    b.append(T('Discover · 10 curated routes', 11, 90, 78, hint, 'roboto'))
    b.append(T('© OpenStreetMap contributors', 9, W - 22, H - 20, txt, 'roboto', 'end', extra='opacity=".8"'))
    b.append(f'<path d="M{mx} 14V{H-14}" stroke="{S["primary"] if not dark else S["outline"]}" stroke-width="1.2"/>')
    b.append(orn.frame(W, H, S['primary'] if not dark else S['outline'], card_bg, S['sel'], draw=False, crest_on=True))
    s = svg(W, H, ''.join(b))
    open(OUT + f'sierra-map-{theme}.svg', 'w').write(s)
    print(theme, len(s) // 1024, 'KB')

def route_tile(r):
    W, H = 430, 176; mw = 170
    lo = [p[0] for p in r['geometry']]; la = [p[1] for p in r['geometry']]
    for z in (16, 15, 14, 13):
        bb = tiles.fit_bbox(min(lo), min(la), max(lo), max(la), mw * 2, (H - 24) * 2, z)
        p0 = tiles.lonlat_to_px(min(lo), max(la), z); p1 = tiles.lonlat_to_px(max(lo), min(la), z)
        if (p1[0] - p0[0]) < mw * 2 * 0.8 and (p1[1] - p0[1]) < (H - 24) * 2 * 0.8: break
    im, proj = tiles.stitch('osm', z, *bb)
    im = style(im, 'light'); k = 0.5
    pts = [(12 + proj(a, c)[0] * k, 12 + proj(a, c)[1] * k) for a, c in r['geometry']]; d = spline(pts)
    b = [f'<rect width="{W}" height="{H}" rx="18" fill="{S["white"]}"/>',
         f'<clipPath id="m"><rect x="12" y="12" width="{mw}" height="{H-24}" rx="12"/></clipPath>',
         f'<image clip-path="url(#m)" x="12" y="12" width="{mw}" height="{H-24}" href="{jpg_uri(im, 74)}"/>',
         f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" clip-path="url(#m)"/>',
         f'<path d="{d}" pathLength="1" stroke-dasharray="1 1" fill="none" stroke="{S["primary"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" clip-path="url(#m)">'
         f'<animate attributeName="stroke-dashoffset" values="1;0" dur="2.2s" fill="freeze"/></path>',
         f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="5.5" fill="{S["pin"]}" stroke="#fff" stroke-width="2"/>']
    x0 = mw + 30
    name = r['name']; size = 16
    while measure(name, size, 'roboto-m') > W - x0 - 16 and size > 12: size -= 0.5
    b.append(T(name, size, x0, 40, S['text'], 'roboto-m'))
    words = r['description'].split(); lines = ['']
    for w_ in words:
        if measure((lines[-1] + ' ' + w_).strip(), 11.5, 'roboto') > W - x0 - 18: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    for i, l in enumerate(lines[:3]): b.append(T(l, 11.5, x0, 62 + i * 16, S['hint'], 'roboto'))
    x = x0; y = H - 46
    c, w = chip(x, y, r['difficulty'], diff_col(r['difficulty']), S['light']); b.append(c); x += w + 6
    for t in (f'{r["distanceMeters"]/1000:.1f} km', f'{r["estimatedTimeMinutes"]} min'):
        c, w = chip(x, y, t, S['text'], S['bg'], 'roboto', 11); b.append(c); x += w + 6
    b.append(T(r['activityType'] + '  ·  open on map ›', 10.5, x0, H - 14, S['primary'], 'roboto-m'))
    b.append(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="{S["light2"]}"/>')
    s = svg(W, H, ''.join(b)); open(OUT + f'route-{r["id"]}.svg', 'w').write(s)
    return len(s)

def routes():
    for r in ROUTES: print(r['id'], route_tile(r) // 1024, 'KB')


# __main__ (keep last)
if __name__ == '__main__':
    import sys
    for a in sys.argv[1:]:
        if a == 'hero': hero('light'); hero('dark')
        else: globals()[a]()
