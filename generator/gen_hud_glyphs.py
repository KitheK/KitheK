"""Bake JetBrains Mono outlines for the ASCII HUD into scripts/hud_glyphs.json, so CI needs no font file."""
import json
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from v2lib import _font, _r
CHARS = ''.join(chr(c) for c in range(33, 127)) + '▁▂▃▄▅▆▇█░▒▓╔═╗║╚╝╟╢╤╧─│┌┐└┘├┤┬┴┼▕▏▎▍▌▋▊▉▐▸▶●◆·×→↑↓▀■□›»≡╭╮╰╯┄┈'
out = {}
for key in ('jb', 'jb-b'):
    f, tt, upem = _font(key); cm = tt.getBestCmap(); gs = tt.getGlyphSet(); g = {}
    for ch in CHARS:
        if ord(ch) not in cm: continue
        pen = SVGPathPen(gs); gs[cm[ord(ch)]].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
        d = _r(pen.getCommands())
        if d: g[ch] = d
    out[key] = g
json.dump(out, open('/workspace/github-profile-v2/scripts/hud_glyphs.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print({k: len(v) for k, v in out.items()})
