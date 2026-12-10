"""Car section: frames rendered from the real Vehicle-Model-V2 car.glb (three.js r160, headless), composited in EV1 colours."""
import os, math, subprocess, glob, sys
from PIL import Image, ImageFilter, ImageDraw
from v2lib import *
import orn
E1 = EV1; W, H = 880, 440
WORK = '/workspace/gh-v2-work/car/'; OUT = '/workspace/github-profile-v2/assets/car/'
os.makedirs(OUT, exist_ok=True)
RENDER = '/workspace/github-profile-v2/generator/render.mjs'
def shot(svgtxt, png, w, h):
    p = WORK + os.path.basename(png).replace('.png', '.svg'); open(p, 'w').write(svgtxt)
    subprocess.run(['node', RENDER, 'shot', p, png, str(w), str(h)], check=True)

def grid_floor(w, h, horizon, c, op=0.35):
    g = []
    vx = w / 2
    for i in range(-14, 15):
        x = vx + i * 70
        g.append(f'<path d="M{vx + i*8:.1f} {horizon}L{x:.1f} {h}" stroke="{c}" stroke-width=".8" opacity="{op}"/>')
    y = horizon; step = 6
    while y < h:
        g.append(f'<path d="M0 {y:.1f}H{w}" stroke="{c}" stroke-width=".8" opacity="{op}"/>'); step *= 1.32; y += step
    return ''.join(g)

def hero():
    # background
    b = f'<rect width="{W}" height="{H}" fill="{E1["white"]}"/>' + grid_floor(W, H, 300, E1['cyan'], .45)
    b += T('UBCO MOTORSPORTS', 13, 34, 50, E1['body'], 'jb-b', tracking=120)
    b += T('EV1 · VEHICLE MODEL V2', 11, 34, 68, '#5a5a5a', 'jb', tracking=80)
    b += T('car.glb  →  three.js r160', 11, W - 34, 50, '#5a5a5a', 'jb', 'end')
    b += T('rendered headless, 60 frames', 11, W - 34, 68, '#5a5a5a', 'jb', 'end')
    shot(svg(W, H, b), WORK + 'hero-bg.png', W, H)
    # ring (pl.12) — behind the car, the way the portrait breaks out of Mucha's ring
    R = 168
    rs = svg(2 * R + 20, 2 * R + 20, orn.ring(R + 10, R + 10, R, E1['body'], '#e3f5fc', E1['lime'], E1['white'], n=30, band=30))
    shot(rs, WORK + 'hero-ring.png', 2 * R + 20, 2 * R + 20)
    # foreground: pl.12 frame + ticker
    t = f'<rect x="14" y="{H-44}" width="{W-28}" height="26" fill="{E1["body"]}"/>'
    tick = 'WHEELBASE 1.62 m  ·  145 MESHES  ·  29 MATERIALS  ·  CLEARCOAT PBR  ·  kn5 → BLENDER → GLB  ·  CAR 252'
    t += T(tick, 10.5, W / 2, H - 27, E1['lime'], 'jb', 'middle', tracking=60)
    fg = t + orn.frame(W, H, E1['body'], E1['white'], E1['cyan'], draw=False)
    shot(svg(W, H, fg), WORK + 'hero-fg.png', W, H)
    bg = Image.open(WORK + 'hero-bg.png').convert('RGBA'); ring = Image.open(WORK + 'hero-ring.png').convert('RGBA')
    fgi = Image.open(WORK + 'hero-fg.png').convert('RGBA')
    frames = sorted(glob.glob(WORK + 'turn/t*.png'))
    os.makedirs(WORK + 'hero', exist_ok=True)
    for i, fp in enumerate(frames):
        im = bg.copy()
        rr = ring.rotate(-(360 / 30) * i / len(frames), resample=Image.BICUBIC)
        im.alpha_composite(rr, (W // 2 - rr.width // 2, 214 - rr.height // 2))
        sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse((W/2 - 230, 318, W/2 + 230, 372), fill=120)
        sh = sh.filter(ImageFilter.GaussianBlur(14)); im.paste((10, 10, 10, 255), (0, 0), sh) if False else im.alpha_composite(Image.merge('RGBA', (sh.point(lambda v: 26),) * 3 + (sh,)))
        car = Image.open(fp).convert('RGBA')
        im.alpha_composite(car, (W // 2 - car.width // 2, 6))
        im.alpha_composite(fgi)
        im.convert('RGB').save(WORK + f'hero/{i:03d}.png')
    gif(WORK + 'hero/%03d.png', OUT + 'ev1-turntable.gif', 15, 160)

def gif(pattern, out, fps, colors=128, scale=None):
    vf = (f'scale={scale}:-1:flags=lanczos,' if scale else '') + f'split[a][b];[a]palettegen=max_colors={colors}:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', pattern, '-vf', vf, '-loop', '0', out], check=True)
    print(out, os.path.getsize(out) // 1024, 'KB')


def crop_alpha(im, pad=6):
    bb = im.getbbox(); return im.crop((max(0, bb[0]-pad), max(0, bb[1]-pad), bb[2]+pad, bb[3]+pad))

def drive():
    w, h = 880, 170; n = 56
    b = f'<rect width="{w}" height="{h}" fill="{E1["white"]}"/>'
    b += f'<rect x="0" y="{h-40}" width="{w}" height="40" fill="#e9eef1"/>'
    b += orn.frame(w, h, E1['body'], E1['white'], E1['cyan'], draw=False, crest_on=False, inset=5, gap=4)
    shot(svg(w, h, b), WORK + 'drive-bg.png', w, h)
    bg = Image.open(WORK + 'drive-bg.png').convert('RGBA')
    spins = [crop_alpha(Image.open(p).convert('RGBA')) for p in sorted(glob.glob(WORK + 'drive/d*.png'))]
    sc = 112 / spins[0].height; spins = [s.resize((int(s.width * sc), int(s.height * sc)), Image.LANCZOS) for s in spins]
    cw = spins[0].width
    os.makedirs(WORK + 'drivef', exist_ok=True)
    for i in range(n):
        im = bg.copy(); d = ImageDraw.Draw(im)
        off = (i * 22) % 60
        for x in range(-60, w + 60, 60):   # lane dashes scroll back (camera follows)
            d.rectangle((x - off + 10, h - 22, x - off + 40, h - 19), fill=(0, 174, 239, 255))
        t = i / (n - 1); x = int(-cw + (w + cw) * t)
        for k in range(5):  # speed streaks
            yy = h - 50 - k * 16; L = 60 + 25 * k
            d.line((x - L - 10, yy, x + 10, yy), fill=(212, 255, 0, 255) if k % 2 else (0, 174, 239, 255), width=2)
        sh = Image.new('L', (w, h), 0); ImageDraw.Draw(sh).ellipse((x + 10, h - 32, x + cw - 10, h - 18), fill=140)
        sh = sh.filter(ImageFilter.GaussianBlur(5))
        im.alpha_composite(Image.merge('RGBA', (sh.point(lambda v: 26),) * 3 + (sh,)))
        im.alpha_composite(spins[i % len(spins)], (x, h - 26 - spins[0].height))
        fr = Image.open(WORK + 'drive-bg.png').convert('RGBA')  # keep frame on top
        mask = Image.new('L', (w, h), 255); ImageDraw.Draw(mask).rectangle((11, 11, w - 12, h - 12), fill=0)
        im.paste(fr, (0, 0), mask)
        im.convert('RGB').save(WORK + f'drivef/{i:03d}.png')
    gif(WORK + 'drivef/%03d.png', OUT + 'ev1-drive.gif', 20, 96)

def stills():
    tw, th = 420, 260
    for name, label in [('front', 'FRONT'), ('side', 'SIDE'), ('top', 'TOP'), ('iso', 'ISO'), ('rear', 'REAR')]:
        b = f'<rect width="{tw}" height="{th}" fill="{E1["white"]}"/>' + grid_floor(tw, th, 190, E1['cyan'], .35)
        b += f'<rect x="14" y="{th-46}" width="{len(label)*12+56}" height="28" fill="{E1["body"]}"/>'
        b += T(label, 14, 28, th - 26, E1['lime'], 'jb-b', tracking=120)
        b += T('↗', 14, len(label) * 12 + 50, th - 26, E1['cyan'], 'jb-b', 'end') if False else ''
        b += T('open 3D view', 12, tw - 20, th - 26, '#4a4a4a', 'jb', 'end')
        b += orn.frame(tw, th, E1['body'], E1['white'], E1['cyan'], draw=False, crest_on=False, inset=5, gap=4)
        shot(svg(tw, th, b), WORK + f'tile-{name}-bg.png', tw, th)
        im = Image.open(WORK + f'tile-{name}-bg.png').convert('RGBA')
        car = crop_alpha(Image.open(WORK + f'stills/{name}.png').convert('RGBA'))
        if name == 'top': car = car.rotate(90, expand=True)
        s = min((tw - 60) / car.width, (th - 80) / car.height); car = car.resize((int(car.width * s), int(car.height * s)), Image.LANCZOS)
        im.alpha_composite(car, ((tw - car.width) // 2, 18 + (th - 80 - car.height) // 2))
        im.convert('RGB').save(OUT + f'view-{name}.png', optimize=True)
        print(name, os.path.getsize(OUT + f'view-{name}.png') // 1024, 'KB')


# __main__ (keep last)
if __name__ == '__main__':
    for a in sys.argv[1:] or ['hero']: globals()[a]()
