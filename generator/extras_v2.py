"""Snake (preview + workflow) and self-hosted stats, recoloured to the plates' page tones."""
import sys, os
sys.path.insert(0, '/workspace/gh-readme-work/src')
from lib import contributions
from v2lib import *
import orn
P = PAGE; A = '/workspace/github-profile-v2/assets/'
SNAKE = dict(light_snake='#5b4a3a', light_dots='#ebe0c6,#d9c99a,#c8a858,#9aa05e,#69754a',
             dark_snake='#c8a858', dark_dots='#1e1a14,#3b3424,#69754a,#a9b07a,#e6c4a2')
STATS_PAL = dict(bg='#f1e7cf', fg='#2a2418', dim='#8a7a68', acc='#69754a', acc2='#c8a858', line='#b9ae9e', rx=0)

def snake_preview(theme='light'):
    grid, total, d0, d1 = contributions()
    dots = (SNAKE['light_dots'] if theme == 'light' else SNAKE['dark_dots']).split(',')
    snake = SNAKE['light_snake'] if theme == 'light' else SNAKE['dark_snake']
    bg = P['paper'] if theme == 'light' else '#16130e'; ink = P['ink'] if theme == 'light' else '#e9dcbc'
    cs, gap = 12, 3; ox, oy = 24, 48
    weeks = max(k[0] for k in grid) + 1
    W = ox * 2 + weeks * (cs + gap); H = oy + 7 * (cs + gap) + 30
    targets = sorted([k for k, l in grid.items() if l > 0])
    pos = (0, 0); path = [pos]; eaten = {}; rem = set(targets)
    while rem:
        nxt = min(rem, key=lambda c: abs(c[0]-pos[0]) + abs(c[1]-pos[1]) + .01 * c[0])
        while pos != nxt:
            pos = (pos[0] + (1 if nxt[0] > pos[0] else -1), pos[1]) if pos[0] != nxt[0] else (pos[0], pos[1] + (1 if nxt[1] > pos[1] else -1))
            path.append(pos)
            if pos in rem: eaten[pos] = len(path) - 1; rem.discard(pos)
    step = 0.06; hold = 3.0; TT = len(path) * step + hold
    xy = lambda c: (ox + c[0] * (cs + gap), oy + c[1] * (cs + gap))
    s = [f'<rect width="{W}" height="{H}" fill="{bg}"/>',
         T(f'{total} contributions  ·  {d0:%B %Y} – {d1:%B %Y}', 13, ox, 30, ink, 'didot'),
         T('preview · the live one is drawn by Platane/snk', 10, W - ox, 30, ink, 'bodoni-i', 'end')]
    for (wk, dy), l in sorted(grid.items()):
        x, y = xy((wk, dy)); col = dots[l]
        if (wk, dy) in eaten:
            f_ = eaten[(wk, dy)] * step / TT
            s.append(f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="2.5" fill="{col}"><animate attributeName="fill" values="{col};{dots[0]};{dots[0]}" keyTimes="0;{f_:.4f};1" calcMode="discrete" dur="{TT:.2f}s" repeatCount="indefinite"/></rect>')
        else: s.append(f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="2.5" fill="{col}"/>')
    n = len(path)
    kt = ';'.join(f'{min(1, (i*step)/TT):.4f}' for i in range(n)) + ';1'
    for k in range(5):
        sz = cs - k * 1.6; o = (cs - sz) / 2
        xs = ';'.join(str(xy(path[max(0, i-k)])[0] + o) for i in range(n)) + ';' + str(xy(path[-1])[0] + o)
        ys = ';'.join(str(xy(path[max(0, i-k)])[1] + o) for i in range(n)) + ';' + str(xy(path[-1])[1] + o)
        s.append(f'<rect width="{sz}" height="{sz}" rx="{sz/3:.1f}" fill="{snake}" opacity="{1-k*.12:.2f}"><animate attributeName="x" values="{xs}" keyTimes="{kt}" dur="{TT:.2f}s" repeatCount="indefinite"/><animate attributeName="y" values="{ys}" keyTimes="{kt}" dur="{TT:.2f}s" repeatCount="indefinite"/></rect>')
    os.makedirs(A + 'preview', exist_ok=True)
    open(A + f'preview/snake-{theme}.svg', 'w').write(svg(W, H, ''.join(s)))
    print('snake', theme, W, H)

WORKFLOW = f'''# Builds the contribution snake and the stats card for the profile README.
# Output lands on the `output` branch: snake-light.svg, snake-dark.svg, stats.svg.
name: profile-assets

on:
  schedule:
    - cron: "0 */12 * * *"   # twice a day
  workflow_dispatch:
  push:
    branches: [main]

permissions:
  contents: write

jobs:
  generate:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v4

      - name: stats card (self-hosted; no third-party service)
        run: python3 scripts/hud_stats.py "${{{{ github.repository_owner }}}}" dist/stats.svg
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}

      - name: snake, in the plates' page tones
        uses: Platane/snk/svg-only@v3
        with:
          github_user_name: ${{{{ github.repository_owner }}}}
          outputs: |
            dist/snake-light.svg?color_snake={SNAKE["light_snake"]}&color_dots={SNAKE["light_dots"]}
            dist/snake-dark.svg?color_snake={SNAKE["dark_snake"]}&color_dots={SNAKE["dark_dots"]}

      - name: push to the output branch
        uses: crazy-max/ghaction-github-pages@v4
        with:
          target_branch: output
          build_dir: dist
        env:
          GITHUB_TOKEN: ${{{{ secrets.GITHUB_TOKEN }}}}
'''

def workflow():
    R = '/workspace/github-profile-v2/'
    os.makedirs(R + '.github/workflows', exist_ok=True); os.makedirs(R + 'scripts', exist_ok=True)
    open(R + '.github/workflows/profile-assets.yml', 'w').write(WORKFLOW)
    src = open('/workspace/gh-readme-work/src/tpl/hud_stats.py').read().replace('__PALETTE__', repr(STATS_PAL))
    open(R + 'scripts/hud_stats.py', 'w').write(src)
    print('workflow + scripts/hud_stats.py written')

# __main__ (keep last)
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if a == 'snake': snake_preview('light'); snake_preview('dark')
        else: globals()[a]()
