"""An illuminated K derived from Mulier's p.01 L: the L's own knotwork stem, its dragon-head serif and its griffin,
re-assembled; the two arms are cut from the same stem band and edged with engraved double rules."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import mulier_L

def soft_crop(L, box, feather=10):
    x0, y0, x1, y1 = box
    p = L.crop(box)
    m = Image.new('L', p.size, 0); ImageDraw.Draw(m).rectangle((feather, feather, p.width - feather, p.height - feather), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(feather / 2))
    a = np.asarray(p.split()[3]).astype(np.float32) * np.asarray(m).astype(np.float32) / 255
    p.putalpha(Image.fromarray(a.astype(np.uint8)))
    return p

def arm(L, ink, length, width=86, src=(100, 600, 190, 760)):
    tile = L.crop(src)
    tile = tile.resize((width - 16, int(tile.height * (width - 16) / tile.width)), Image.LANCZOS)
    a = Image.new('RGBA', (width, length))
    y = 0; flip = False
    while y < length:
        a.alpha_composite(tile.transpose(Image.FLIP_TOP_BOTTOM) if flip else tile, (8, y)); y += tile.height; flip = not flip
    d = ImageDraw.Draw(a); c = tuple(ink) + (255,)
    for y_ in (1, 6, length - 7, length - 2):
        d.line([(0, y_), (width, y_)], fill=c, width=2 if y_ in (1, length - 2) else 1)
    for x in (1, 6, width - 7, width - 2):
        d.line([(x, 0), (x, length)], fill=c, width=2 if x in (1, width - 2) else 1)
    return a

def place_rot(canvas, piece, p0, p1):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    ang = math.degrees(math.atan2(dx, dy))
    r = piece.rotate(ang, resample=Image.BICUBIC, expand=True)
    cx, cy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    canvas.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))

def make(out, ink=(60, 40, 20), tint=(200, 168, 88), tint_a=0.3):
    tmp = out + '.L.png'
    mulier_L.make(tmp, ink=ink, tint=tint, tint_a=0.0)
    L = Image.open(tmp).convert('RGBA')
    W, H = 740, 990
    K = Image.new('RGBA', (W, H))
    # stem: the L's pillar, crest and lower scrolls; the foot is faded out where it used to turn right
    st = L.crop((0, 0, 250, H))
    m = np.ones((H, 250), np.float32)
    xs = np.arange(250)[None, :]
    fadeR = np.clip((236 - xs) / 30, 0, 1)
    m[330:, :] = np.where(xs[0] > 205, 0, 1)[None, :]
    m[760:, :] = fadeR
    m = cv2.GaussianBlur(m, (0, 0), 3)
    a = np.asarray(st.split()[3]).astype(np.float32) * m
    st.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    # arms
    P = (190, 545)
    place_rot(K, arm(L, ink, 420), (P[0] + 300, P[1] - 345), P)   # upper arm (drawn top -> junction)
    place_rot(K, arm(L, ink, 400), P, (P[0] + 270, P[1] + 330))   # lower leg
    K.alpha_composite(st, (0, 0))
    # the L's diamond knot becomes the boss where the arms meet the stem
    # the griffin, now standing at the end of the leg
    K.alpha_composite(soft_crop(L, (425, 500, 660, 965), 12), (430, 520))
    # the dragon-head serif, now the finial of the upper arm
    dh = soft_crop(L, (250, 225, 420, 335), 8)
    dh = dh.resize((int(dh.width * 1.15), int(dh.height * 1.15)), Image.LANCZOS).rotate(48, resample=Image.BICUBIC, expand=True)
    K.alpha_composite(dh, (414, 52))
    # one tint ground under the whole letter, as in the L
    al = np.asarray(K.split()[3]).astype(np.float32) / 255
    sil = cv2.morphologyEx((al > .15).astype(np.uint8) * 255, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    sil = cv2.GaussianBlur(sil, (0, 0), 2.5).astype(np.float32) / 255 * tint_a
    rgb = np.asarray(K).astype(np.float32)[..., :3]
    A = al + sil * (1 - al)
    out_rgb = (rgb * al[..., None] + np.array(tint, np.float32) * (sil * (1 - al))[..., None]) / np.maximum(A, 1e-6)[..., None]
    res = np.dstack([out_rgb, A * 255]).clip(0, 255).astype(np.uint8)
    Image.fromarray(res).save(out, optimize=True)
    return W, H

if __name__ == '__main__':
    import sys
    o = sys.argv[1] if len(sys.argv) > 1 else '/workspace/gh-v2-work/head/K-test2.png'
    print(make(o))
    im = Image.open(o); bg = Image.new('RGBA', im.size, (244, 236, 214, 255)); bg.alpha_composite(im); bg.convert('RGB').save(o.replace('.png', '-view.png'))
