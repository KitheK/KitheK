"""Shared helpers for the v2 profile README: fonts -> outlines, plate motifs, palettes."""
import re, os, json, functools, base64, io
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

G = '/usr/share/fonts/truetype/sand-box/google/'
CACHE = '/workspace/gh-v2-work/fonts/'
FONTS = {
    'pal':     ('/workspace/libretto-font/pal/demo/fonts/LibrettoPaleologue-Regular.ttf', None),
    'didot':   (G + 'GFS Didot/GFSDidot-Regular.ttf', None),
    'bodoni':  (G + 'Bodoni Moda/BodoniModa-VariableFont_opsz,wght.ttf', {'wght': 400, 'opsz': 11}),
    'bodoni-i':(G + 'Bodoni Moda/BodoniModa-Italic-VariableFont_opsz,wght.ttf', {'wght': 400, 'opsz': 11}),
    'news':    (G + 'Newsreader/Newsreader-VariableFont_opsz,wght.ttf', {'wght': 400, 'opsz': 16}),
    'news-m':  (G + 'Newsreader/Newsreader-VariableFont_opsz,wght.ttf', {'wght': 500, 'opsz': 24}),
    'news-i':  (G + 'Newsreader/Newsreader-Italic-VariableFont_opsz,wght.ttf', {'wght': 400, 'opsz': 16}),
    'inter':   (G + 'Inter/Inter-VariableFont_opsz,wght.ttf', {'wght': 400, 'opsz': 14}),
    'inter-m': (G + 'Inter/Inter-VariableFont_opsz,wght.ttf', {'wght': 500, 'opsz': 14}),
    'inter-b': (G + 'Inter/Inter-VariableFont_opsz,wght.ttf', {'wght': 650, 'opsz': 14}),
    'dep':     ('/workspace/libretto-work/libretto/public/fonts/DepartureMono-Regular.woff2', None),
    'lilita':  (G + 'Lilita One/LilitaOne-Regular.ttf', None),
    'lexend':  (G + 'Lexend/Lexend-VariableFont_wght.ttf', {'wght': 400}),
    'lexend-b':(G + 'Lexend/Lexend-VariableFont_wght.ttf', {'wght': 600}),
    'jb':      (G + 'JetBrains Mono/JetBrainsMono-VariableFont_wght.ttf', {'wght': 400}),
    'jb-b':    (G + 'JetBrains Mono/JetBrainsMono-VariableFont_wght.ttf', {'wght': 700}),
    'roboto':  (G + 'Roboto/Roboto-VariableFont_wdth,wght.ttf', {'wght': 400, 'wdth': 100}),
    'roboto-m':(G + 'Roboto/Roboto-VariableFont_wdth,wght.ttf', {'wght': 500, 'wdth': 100}),
    'roboto-b':(G + 'Roboto/Roboto-VariableFont_wdth,wght.ttf', {'wght': 700, 'wdth': 100}),
}

@functools.lru_cache(None)
def _font(key):
    src, axes = FONTS[key]
    path = CACHE + key + '.ttf'
    if not os.path.exists(path):
        tt = TTFont(src)
        if axes:
            from fontTools.varLib import instancer
            tt = instancer.instantiateVariableFont(tt, axes)
        tt.flavor = None
        tt.save(path)
    blob = hb.Blob.from_file_path(path)
    face = hb.Face(blob); f = hb.Font(face)
    tt = TTFont(path)
    return f, tt, face.upem

def _r(d):
    return re.sub(r'-?\d+\.\d+', lambda m: ('%.1f' % float(m.group())).rstrip('0').rstrip('.'), d)

def measure(text, size, key, tracking=0, features=None):
    return text_d(text, size, key, 0, 0, tracking=tracking, features=features)[1]

def text_d(text, size, key='pal', x=0, y=0, tracking=0, features=None, anchor='start'):
    """(path d, width). y = baseline. tracking in em/1000."""
    f, tt, upem = _font(key)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(f, buf, features or {'kern': True, 'liga': True})
    gs = tt.getGlyphSet(); order = tt.getGlyphOrder(); sc = size / upem
    tr = tracking * upem / 1000
    adv = sum(p.x_advance + tr for p in buf.glyph_positions) - (tr if text else 0)
    if anchor == 'middle': x -= adv * sc / 2
    elif anchor == 'end': x -= adv * sc
    pen = SVGPathPen(gs); cx = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        tp = TransformPen(pen, (sc, 0, 0, -sc, x + (cx + pos.x_offset) * sc, y - pos.y_offset * sc))
        gs[order[info.codepoint]].draw(tp); cx += pos.x_advance + tr
    return _r(pen.getCommands()), adv * sc

def T(text, size, x, y, fill, key='inter', anchor='start', tracking=0, extra='', features=None):
    d, w = text_d(text, size, key, x, y, tracking, features, anchor)
    return f'<path fill="{fill}" d="{d}"{(" " + extra) if extra else ""}/>' if d else ''

def glyphs(text, size, key, x, y, tracking=0, anchor='start', features=None):
    """per-glyph [(d, x0, adv)]"""
    f, tt, upem = _font(key)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(f, buf, features or {'kern': True, 'liga': True})
    gs = tt.getGlyphSet(); order = tt.getGlyphOrder(); sc = size / upem; tr = tracking * upem / 1000
    adv = sum(p.x_advance + tr for p in buf.glyph_positions) - tr
    if anchor == 'middle': x -= adv * sc / 2
    elif anchor == 'end': x -= adv * sc
    out = []; cx = 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(gs)
        gs[order[info.codepoint]].draw(TransformPen(pen, (sc, 0, 0, -sc, x + (cx + pos.x_offset) * sc, y - pos.y_offset * sc)))
        out.append((_r(pen.getCommands()), x + cx * sc, pos.x_advance * sc)); cx += pos.x_advance + tr
    return out

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

# ---------------------------------------------------------------- plate motifs (Mucha pl.30 traces)
MOT = '/workspace/libretto-ornaments/src/nouveau/motifs/'
@functools.lru_cache(None)
def motif(name):
    return json.load(open(MOT + name + '.json'))

def lite(d, min_ext=4.0):
    """Drop speckle subpaths, round to integers (motifs are drawn at <=0.5x)."""
    out = []
    for sp in re.findall(r'M[^M]+', d):
        nums = [float(v) for v in re.findall(r'-?\d+\.?\d*', sp)]
        xs, ys = nums[0::2], nums[1::2]
        if xs and ys and max(max(xs) - min(xs), max(ys) - min(ys)) < min_ext: continue
        out.append(re.sub(r'-?\d+\.\d+', lambda m: str(round(float(m.group()))), sp))
    return ''.join(out)

@functools.lru_cache(None)
def _lite_layers(name):
    return [(l['r'], l['c'], lite(l['d'])) for l in motif(name)['layers']]

def motif_g(name, colours, default=None):
    """Recolour a traced pl.30 motif. colours: role -> colour (None = drop layer)."""
    j = motif(name); out = []
    for r, c0, d in _lite_layers(name):
        c = colours.get(r, default if default is not None else c0)
        if c and d: out.append(f'<path fill="{c}" d="{d}"/>')
    return ''.join(out), j['w'], j['h']

def data_uri(path, mime=None):
    mime = mime or ('image/png' if path.endswith('.png') else 'image/jpeg' if path.endswith(('.jpg', '.jpeg')) else 'image/webp')
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()

def svg(w, h, body, extra=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"{extra}>{body}</svg>'

# ---------------------------------------------------------------- palettes
PAGE = dict(  # the three plates' own muted tones (sampled): Mulier p01 paper, pl.30 olive/gold/blush, pl.12 sepia
    paper='#f1e7cf', paper2='#e9dcbc', ink='#2a2418', sepia='#5b4a3a', sepia2='#8a7a68', grey='#b9ae9e',
    olive='#69754a', sage='#a9b07a', gold='#c8a858', blush='#e6c4a2', mauve='#a08c88')
EV1 = dict(body='#1a1a1a', cyan='#00aeef', lime='#d4ff00', white='#f4f4f4', asphalt='#0d1117', line='#30363d', navy='#0b1f4a')
SIERRA = dict(primary='#2C5926', light='#EAF0E9', light2='#DCE8DA', bg='#F6F7F6', dark='#161D15', text='#121811',
              text_dark='#F9FBF9', outline='#8FA38C', hint='#5B6B59', easy='#16a34a', pin='#E65100', sel='#FF9800',
              slate5='#64748b', slate4='#94a3b8', slate2='#e2e8f0', white='#FFFFFF')
CONDUCTOR = dict(orange='#ff8f4a', orange2='#f27f34', navy='#0d2137', canvas='#f7f9fb', surface='#ffffff', fg='#111827',
                 muted='#566069', border='#e1e5ea', ctrl='#d8c6b8', danger='#b42318', success='#2e7d32', peach='#fff3ea')
LIBRETTO = dict(ink='#000000', muted='#0c0a09', action='#103dff', canvas='#fbfbfb')
CODESWEEP = dict(navy='#1f2240', sky='#86c5ff', butter='#ffd166', rose='#ff8fa3', mint='#6fdcae', lilac='#b39cff',
                 peach='#ffab86', bg='#f4f5fa', grid='#e3e8ef', body='#8e93ad', rim='#b3b8cc', rim2='#5b607f',
                 events='#FFBF00', move='#4C97FF', sound='#CF63CF', control='#FFAB19', see='#0FBD8C',
                 teach='#C2410C', run='#1D4ED8')
