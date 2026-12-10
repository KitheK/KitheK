"""CodeSweep section: zelos-style Blockly blocks in the app's own block colours (blocks.ts), simulator, real demo footage."""
import os, subprocess, math
from PIL import Image
from v2lib import *
import orn
K = CODESWEEP
OUT = '/workspace/github-profile-v2/assets/codesweep/'; os.makedirs(OUT, exist_ok=True)
WORK = '/workspace/gh-v2-work/codesweep/'; os.makedirs(WORK, exist_ok=True)
VIDEO = '/workspace/codesweep-final-work/codesweep-demo-fixed.mp4'
from capstone_assets import at, off, G

def darker(h, k=0.78):
    h = h.lstrip('#'); return '#' + ''.join(f'{int(int(h[i:i+2], 16) * k):02x}' for i in (0, 2, 4))

NX, NW, ND = 14, 30, 6   # zelos notch: offset, width, depth
def top_edge(x, y, w, notch=True):
    if not notch: return f'H{x+w-6}'
    return f'H{x+NX}l{ND} {ND}h{NW-2*ND}l{ND} {-ND}H{x+w-6}'
def bottom_edge(x, y, notch=True):
    if not notch: return f'H{x+6}'
    return f'H{x+NX+NW}l{-ND} {ND}h{-(NW-2*ND)}l{-ND} {-ND}H{x+6}'
def stack(x, y, w, h, col, hat=False):
    if hat:
        d = (f'M{x} {y+10}C{x+20} {y-12} {x+60} {y-12} {x+80} {y+4}H{x+w-6}q6 0 6 6V{y+h-6}q0 6 -6 6'
             f'{bottom_edge(x, y+h)}q-6 0 -6 -6Z')
    else:
        d = (f'M{x} {y+6}q0 -6 6 -6{top_edge(x, y, w)}q6 0 6 6V{y+h-6}q0 6 -6 6{bottom_edge(x, y+h)}q-6 0 -6 -6Z')
    return f'<path d="{d}" fill="{col}" stroke="{darker(col)}" stroke-width="1"/>'
def cblock(x, y, w, h_top, h_in, h_bot, col, arm=16):
    yi = y + h_top; yb = yi + h_in
    d = (f'M{x} {y+6}q0 -6 6 -6{top_edge(x, y, w)}q6 0 6 6V{yi-6}q0 6 -6 6'
         f'H{x+arm+NX+NW}l{-ND} {ND}h{-(NW-2*ND)}l{-ND} {-ND}H{x+arm+6}q-6 0 -6 6V{yb-6}q0 6 6 6'
         f'H{x+w-6}q6 0 6 6V{yb+h_bot-6}q0 6 -6 6{bottom_edge(x, yb+h_bot)}q-6 0 -6 -6Z')
    return f'<path d="{d}" fill="{col}" stroke="{darker(col)}" stroke-width="1"/>'
def field(x, y, text, w=None):
    w = w or measure(text, 12, 'lexend-b') + 16
    return f'<rect x="{x}" y="{y-11}" width="{w}" height="22" rx="11" fill="#ffffff"/>' + T(text, 12, x + w / 2, y + 4.5, '#575e75', 'lexend-b', 'middle'), w
def label(x, y, text, col='#ffffff'): return T(text, 12.5, x, y + 4.5, col, 'lexend-b')

def roomba(r=17):
    """CodeSweep mascot (codesweep-profile.svg): navy outline, grey rim, mint mouth."""
    return (f'<circle r="{r}" fill="{K["navy"]}"/><circle r="{r*0.86}" fill="{K["rim"]}"/>'
            f'<path d="M{r*0.36} {-r*0.79}A{r*0.86} {r*0.86} 0 0 1 {r*0.36} {r*0.79}" fill="none" stroke="{K["rim2"]}" stroke-width="{r*0.2}"/>'
            f'<circle r="{r*0.66}" fill="{K["body"]}"/>'
            f'<ellipse cx="{-r*0.2}" cy="{-r*0.22}" rx="{r*0.1}" ry="{r*0.14}" fill="{K["navy"]}"/><ellipse cx="{r*0.2}" cy="{-r*0.22}" rx="{r*0.1}" ry="{r*0.14}" fill="{K["navy"]}"/>'
            f'<circle cy="{r*0.24}" r="{r*0.16}" fill="{K["mint"]}" stroke="{K["navy"]}" stroke-width="{r*0.07}"/>')

def blocks():
    W, H = 880, 470; DUR = 16
    b = [f'<rect width="{W}" height="{H}" fill="{K["bg"]}"/>',
         f'<animate id="loop" attributeName="x" begin="0s;loop.end" dur="{DUR}s" values="0;0"/>']
    for gx in range(0, W, 36): b.append(f'<path d="M{gx} 0V{H}" stroke="{K["grid"]}" stroke-width="1"/>')
    for gy in range(0, H, 36): b.append(f'<path d="M0 {gy}H{W}" stroke="{K["grid"]}" stroke-width="1"/>')
    # app window
    ax, ay, aw, ah = 24, 24, W - 48, H - 48
    b.append(f'<rect x="{ax}" y="{ay+5}" width="{aw}" height="{ah}" rx="14" fill="{K["navy"]}"/>'
             f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="14" fill="#ffffff" stroke="{K["navy"]}" stroke-width="3"/>')
    b.append(f'<g transform="translate({ax+24} {ay+22}) scale(.62)">{roomba()}</g>' + T('CodeSweep', 15, ax + 40, ay + 27, K['navy'], 'lilita'))
    b.append(f'<path d="M{ax} {ay+44}H{ax+aw}" stroke="{K["navy"]}" stroke-width="2"/>')
    # level bar (butter) with Run / STOP like the app
    b.append(f'<rect x="{ax+1.5}" y="{ay+45}" width="{aw-3}" height="40" fill="{K["butter"]}"/><path d="M{ax} {ay+85}H{ax+aw}" stroke="{K["navy"]}" stroke-width="2"/>')
    b.append(T('Level 3', 10.5, ax + 18, ay + 70, K['navy'], 'lexend') + T('Square dance', 14, ax + 68, ay + 70, K['navy'], 'lilita'))
    run = (f'<rect x="{ax+aw-196}" y="{ay+53}" width="92" height="26" rx="13" fill="{K["mint"]}" stroke="{K["navy"]}" stroke-width="2"/>'
           f'<path d="M{ax+aw-178} {ay+59}l10 7-10 7z" fill="{K["navy"]}"/>' + T('Run', 12.5, ax + aw - 162, ay + 71, K['navy'], 'lexend-b'))
    b.append(run)
    b.append(G(5.6, f'<rect x="{ax+aw-196}" y="{ay+53}" width="92" height="26" rx="13" fill="#3fbf8a" stroke="{K["navy"]}" stroke-width="2"/>'
               + T('Running…', 12, ax + aw - 150, ay + 71, K['navy'], 'lexend-b', 'middle'), t_off=13.2))
    b.append(f'<rect x="{ax+aw-96}" y="{ay+53}" width="78" height="26" rx="13" fill="{K["rose"]}" stroke="{K["navy"]}" stroke-width="2"/>'
             f'<rect x="{ax+aw-82}" y="{ay+61}" width="10" height="10" rx="1.5" fill="none" stroke="{K["navy"]}" stroke-width="2"/>' + T('STOP', 12, ax + aw - 66, ay + 71, K['navy'], 'lexend-b'))
    # toolbox categories
    tby = ay + 86; tbw = 72
    b.append(f'<rect x="{ax+1.5}" y="{tby}" width="{tbw}" height="{ah-87.5}" fill="#f3f4f8"/><path d="M{ax+tbw} {tby}V{ay+ah}" stroke="{K["grid"]}" stroke-width="2"/>')
    for i, (n, c) in enumerate([('Start', K['events']), ('Move', K['move']), ('Sound', K['sound']), ('Control', K['control']), ('See', K['see'])]):
        y = tby + 22 + i * 34
        b.append(f'<rect x="{ax+8}" y="{y-11}" width="4" height="22" fill="{c}"/>' + T(n, 11, ax + 18, y + 4, K['navy'], 'lexend-b'))
    # workspace + simulator split
    split = ax + 420
    b.append(f'<path d="M{split} {tby}V{ay+ah}" stroke="{K["navy"]}" stroke-width="2"/>')
    # ---- blocks snapping (each flies in from the toolbox and snaps)
    bx, by = ax + 104, tby + 40
    def fly(t, body, fx, fy):
        return (f'<g opacity="0">{at(t, .1)}<g>{body}<animateTransform attributeName="transform" type="translate" values="{fx} {fy};{fx} {fy};0 0" keyTimes="0;.01;1" '
                f'begin="loop.begin+{t}s" dur=".7s" fill="freeze" calcMode="spline" keySplines="0 0 1 1;.2 .8 .3 1"/></g></g>')
    hw = 200
    hat = stack(bx, by, hw, 40, K['events'], hat=True) + f'<path d="M{bx+14} {by+14}l10 7-10 7z" fill="#fff"/>' + label(bx + 32, by + 21, 'when Run is pressed')
    b.append(fly(0.4, hat, -60, 40))
    rep_in = 2 * 40
    rep = cblock(bx, by + 40, 210, 40, rep_in, 22, K['control']) + label(bx + 30, by + 60, 'repeat')
    f_, fw = field(bx + 84, by + 60, '4'); rep += f_ + label(bx + 84 + fw + 6, by + 60, 'times')
    rep += f'<path d="M{bx+12} {by+53}a7 7 0 1 1 0 14" fill="none" stroke="#fff" stroke-width="2"/>'
    b.append(fly(1.3, rep, -80, 120))
    mv = stack(bx + 16, by + 80, 228, 40, K['move']) + f'<path d="M{bx+35} {by+108}v-14m-5 5l5-5 5 5" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>' + label(bx + 46, by + 100, 'move forward')
    f_, fw = field(bx + 152, by + 100, '3'); mv += f_ + label(bx + 152 + fw + 6, by + 100, 'steps')
    b.append(fly(2.2, mv, -90, 150))
    tr = stack(bx + 16, by + 120, 180, 40, K['move']) + f'<path d="M{bx+29} {by+140}h14m-5-5 5 5-5 5" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>' + label(bx + 50, by + 140, 'turn right 90°')
    b.append(fly(3.1, tr, -90, 160))
    sg = stack(bx, by + 182, 170, 40, K['sound']) + label(bx + 30, by + 202, 'play')
    f_, fw = field(bx + 66, by + 202, 'victory', 78); sg += f_ + f'<path d="M{bx+66+62} {by+200}l4 5 4-5z" fill="#575e75"/>'
    sg += f'<path d="M{bx+14} {by+196}v10m0 0a3 3 0 1 1 -1 -1" fill="none" stroke="#fff" stroke-width="2"/>'
    b.append(fly(4.0, sg, -80, 120))
    # execution glow on the running block (Blockly highlights the current block in yellow)
    def glow(y, h, w, x, t0, t1):
        return (f'<rect x="{x-3}" y="{y-3}" width="{w+6}" height="{h+6}" rx="8" fill="none" stroke="#fff200" stroke-width="4" opacity="0">'
                f'<set attributeName="opacity" to="0" begin="loop.begin"/><set attributeName="opacity" to="1" begin="loop.begin+{t0}s"/><set attributeName="opacity" to="0" begin="loop.begin+{t1}s"/></rect>')
    T0 = 6.0; SEG = 1.0; TURN = 0.55
    for k in range(4):
        t = T0 + k * (SEG + TURN)
        b.append(glow(by + 80, 40, 228, bx + 16, t, t + SEG))
        b.append(glow(by + 120, 40, 180, bx + 16, t + SEG, t + SEG + TURN))
    tend = T0 + 4 * (SEG + TURN)
    b.append(glow(by + 182, 40, 170, bx, tend, tend + 0.9))
    b.append(G(4.6, T('snap!', 13, bx + 214, by + 210, K['navy'], 'lilita'), t_off=5.6))
    # ---- simulator (Map view): grid, star, Roomba drives forward 3 / turn right, x4
    sx0, sy0 = split + 20, tby + 20; sw, sh = ax + aw - 20 - sx0, ay + ah - 20 - sy0
    b.append(f'<rect x="{sx0}" y="{sy0}" width="{sw}" height="{sh}" rx="10" fill="#ffffff" stroke="{K["navy"]}" stroke-width="2"/>')
    cell = 44; gx0 = sx0 + (sw - 6 * cell) / 2; gy0 = sy0 + 26
    for i in range(7): b.append(f'<path d="M{gx0+i*cell} {gy0}V{gy0+6*cell}M{gx0} {gy0+i*cell}H{gx0+6*cell}" stroke="{K["grid"]}" stroke-width="1"/>')
    b.append(f'<rect x="{sx0+sw-110}" y="{sy0+8}" width="96" height="20" rx="10" fill="{K["sky"]}" stroke="{K["navy"]}" stroke-width="1.5"/>' + T('Map', 10.5, sx0 + sw - 62, sy0 + 22, K['navy'], 'lexend-b', 'middle'))
    # path: start bottom-left facing up; forward 3 cells, turn right, x4 => square
    p0 = (gx0 + 1.5 * cell, gy0 + 4.5 * cell)
    pts = [p0, (p0[0], p0[1] - 3 * cell), (p0[0] + 3 * cell, p0[1] - 3 * cell), (p0[0] + 3 * cell, p0[1]), p0]
    sq = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    b.append(f'<path d="{sq}" fill="none" stroke="{K["sky"]}" stroke-width="18" stroke-linejoin="round" opacity=".25"/>')
    b.append(f'<g transform="translate({pts[2][0]-12} {pts[2][1]-12})"><path d="M12 0l3.5 8 8.5.8-6.4 5.7 1.9 8.4L12 18.6 4.5 22.9l1.9-8.4L0 8.8 8.5 8z" fill="{K["butter"]}" stroke="{K["navy"]}" stroke-width="1.5"/></g>')
    b.append(f'<circle cx="{p0[0]}" cy="{p0[1]}" r="12" fill="none" stroke="{K["see"]}" stroke-width="3"/>')
    # trail draws as it drives
    kt = []; tl = [0]
    for k in range(4): tl += [T0 + k * (SEG + TURN) + SEG, T0 + (k + 1) * (SEG + TURN)]
    # positions per keyframe
    times = [0, T0]; pos = [p0, p0]; ang = [0, 0]; a = 0
    for k in range(4):
        t = T0 + k * (SEG + TURN)
        times += [t + SEG, t + SEG + TURN]; pos += [pts[k + 1], pts[k + 1]]; ang += [a, a + 90]; a += 90
    times += [DUR]; pos += [p0]; ang += [a]
    ktimes = ';'.join(f'{t/DUR:.4f}' for t in times)
    trans = ';'.join(f'{x:.1f} {y:.1f}' for x, y in pos)
    rots = ';'.join(str(v) for v in ang)
    trail_len = 12 * cell
    dash_vals = ';'.join(f'{trail_len - min(trail_len, sum(3 * cell for k in range(4) if T0 + k * (SEG + TURN) + SEG <= t + 1e-6)):.1f}' for t in times)
    b.append(f'<path d="{sq}" fill="none" stroke="{K["move"]}" stroke-width="3" stroke-dasharray="{trail_len} {trail_len}" stroke-dashoffset="{trail_len}" stroke-linecap="round">'
             f'<animate attributeName="stroke-dashoffset" dur="{DUR}s" begin="loop.begin" keyTimes="{ktimes}" values="{dash_vals}"/></path>')
    b.append(f'<g><g><g>{roomba(15)}<path d="M0 -15V-24" stroke="{K["navy"]}" stroke-width="3" stroke-linecap="round"/>'
             f'<animateTransform attributeName="transform" type="rotate" dur="{DUR}s" begin="loop.begin" keyTimes="{ktimes}" values="{rots}"/></g>'
             f'<animateTransform attributeName="transform" type="translate" dur="{DUR}s" begin="loop.begin" keyTimes="{ktimes}" values="{trans}"/></g></g>')
    # victory song + "You did it!" + confetti
    win = T('You did it!', 24, sx0 + sw / 2, gy0 + 3 * cell + 8, K['navy'], 'lilita', 'middle')
    conf = ''
    import random; random.seed(4)
    cols = [K['sky'], K['butter'], K['rose'], K['mint'], K['lilac'], K['peach']]
    for i in range(26):
        x = sx0 + 20 + random.random() * (sw - 40); y0 = gy0 + random.random() * 40; rot = random.randint(0, 90)
        conf += (f'<rect x="{x:.0f}" y="{y0:.0f}" width="9" height="9" rx="2" fill="{cols[i%6]}" stroke="{K["navy"]}" stroke-width="1.2" transform="rotate({rot} {x:.0f} {y0:.0f})">'
                 f'<animate attributeName="y" from="{y0:.0f}" to="{y0+150+random.random()*80:.0f}" begin="loop.begin+{tend+0.2:.2f}s" dur="2.2s" fill="freeze"/></rect>')
    b.append(f'<clipPath id="simc"><rect x="{sx0}" y="{sy0}" width="{sw}" height="{sh}" rx="10"/></clipPath>')
    b.append(G(tend + 0.2, f'<g clip-path="url(#simc)">' + conf + '</g>'))
    b.append(G(tend + 0.2, f'<rect x="{sx0+sw/2-90}" y="{gy0+3*cell-22}" width="180" height="42" rx="21" fill="#ffffff" stroke="{K["navy"]}" stroke-width="2.5"/>' + win))
    b.append(orn.frame(W, H, K['navy'], K['bg'], K['lilac'], draw=False, inset=6, gap=4))
    s = svg(W, H, ''.join(b)); open(OUT + 'codesweep-blocks.svg', 'w').write(s); print('blocks', len(s) // 1024, 'KB')


CLIPS = [('sim', 30.2, 5.0, 'Simulator', 'Press Run: the simulator drives your path'),
         ('stage', 45.5, 5.0, 'Live Roomba', 'The real Roomba drives the same path on stage'),
         ('teach', 74.0, 5.0, 'Teach it to see', 'MediaPipe: hold it up, name it, it becomes a variable'),
         ('prize', 100.5, 4.0, '1st Place', 'BCHacks 2026 · 1st Place Overall')]
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def gif_from(ss, t, out, w=480, fps=8, colors=96, crop=None, overlay=None, pad_h=0):
    vf = (f'crop={crop},' if crop else '') + f'fps={fps},scale={w}:-1:flags=lanczos'
    if pad_h: vf += f',pad=iw:ih+{pad_h}:0:0:color=0xf4f5fa'
    if overlay:
        fc = f'[0:v]{vf}[v];[v][1:v]overlay=0:0,split[a][b];[a]palettegen=max_colors={colors}:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle'
        ff('-ss', str(ss), '-t', str(t), '-i', VIDEO, '-i', overlay, '-filter_complex', fc, '-loop', '0', out)
    else:
        vf += f',split[a][b];[a]palettegen=max_colors={colors}:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle'
        ff('-ss', str(ss), '-t', str(t), '-i', VIDEO, '-vf', vf, '-loop', '0', out)
    print(out, os.path.getsize(out) // 1024, 'KB')

def clips():
    for key, ss, t, title, cap in CLIPS:
        gif_from(ss, t, OUT + f'clip-{key}.gif')
        # still tile
        ff('-ss', str(ss + t * 0.5), '-i', VIDEO, '-frames:v', '1', '-vf', 'scale=420:-1', WORK + f'still-{key}.png')
        tw, th = 420, 290
        b = (f'<rect width="{tw}" height="{th}" fill="{K["bg"]}"/>'
             f'<rect x="8" y="12" width="{tw-16}" height="{th-20}" rx="14" fill="{K["navy"]}"/>'
             f'<rect x="8" y="8" width="{tw-16}" height="{th-20}" rx="14" fill="#ffffff" stroke="{K["navy"]}" stroke-width="3"/>'
             f'<clipPath id="c"><rect x="14" y="14" width="{tw-28}" height="{(tw-28)*9/16:.0f}" rx="9"/></clipPath>'
             f'<image clip-path="url(#c)" x="14" y="14" width="{tw-28}" height="{(tw-28)*9/16:.0f}" href="{data_uri(WORK + f"still-{key}.png")}"/>'
             f'<circle cx="{tw/2}" cy="{14+(tw-28)*9/32:.0f}" r="24" fill="#ffffff" stroke="{K["navy"]}" stroke-width="3"/><path d="M{tw/2-7} {14+(tw-28)*9/32-11:.0f}l19 11-19 11z" fill="{K["navy"]}"/>'
             + T(title, 18, 22, th - 44, K['navy'], 'lilita') + T(cap, 11, 22, th - 24, '#4b4f6b', 'lexend'))
        tag = {'sim': K['sky'], 'stage': K['mint'], 'teach': K['peach'], 'prize': K['butter']}[key]
        b += f'<rect x="{tw-106}" y="{th-62}" width="84" height="24" rx="12" fill="{tag}" stroke="{K["navy"]}" stroke-width="2"/>' + T('play clip', 11, tw - 64, th - 46, K['navy'], 'lexend-b', 'middle')
        open(WORK + f'tile-{key}.svg', 'w').write(svg(tw, th, b))
        subprocess.run(['node', '/workspace/github-profile-v2/generator/render.mjs', 'shot', WORK + f'tile-{key}.svg', WORK + f'tile-{key}.png', str(tw), str(th)], check=True)
        Image.open(WORK + f'tile-{key}.png').convert('RGB').save(OUT + f'tile-{key}.jpg', quality=86, optimize=True)

def teach():
    """Real CV footage (MediaPipe hand landmarks + object box), with the matching 'when I see' block under it."""
    w = 720; crop = '1520:574:296:408'
    hh = int(574 * w / 1520); ph = 64
    b = (f'<rect width="{w}" height="{hh+ph}" fill="none"/><rect y="{hh}" width="{w}" height="{ph}" fill="{K["bg"]}"/>'
         f'<path d="M0 {hh+1}H{w}" stroke="{K["navy"]}" stroke-width="3"/>')
    bx, by = 18, hh + 14
    b += stack(bx, by, 270, 38, K['see'], hat=True) + label(bx + 34, by + 21, 'when I see')
    f_, fw = field(bx + 120, by + 21, 'ketchup', 90); b += f_
    b += f'<rect x="{bx+10}" y="{by+13}" width="16" height="12" rx="3" fill="none" stroke="#fff" stroke-width="2"/><circle cx="{bx+18}" cy="{by+19}" r="3" fill="#fff"/>'
    b += T('the name you teach becomes a variable your code can use', 12, bx + 290, by + 26, K['navy'], 'lexend-b')
    open(WORK + 'teach-ov.svg', 'w').write(svg(w, hh + ph, b))
    subprocess.run(['node', '/workspace/github-profile-v2/generator/render.mjs', 'shot', WORK + 'teach-ov.svg', WORK + 'teach-ov.png', str(w), str(hh + ph)], check=True)
    gif_from(73.6, 5.4, OUT + 'codesweep-see.gif', w=w, fps=9, colors=128, crop=crop, overlay=WORK + 'teach-ov.png', pad_h=ph)

# __main__ (keep last)
if __name__ == '__main__':
    import sys
    for a in sys.argv[1:]: globals()[a]()
