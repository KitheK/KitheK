#!/usr/bin/env python3
"""Self-hosted stats card for the profile README (replaces github-readme-stats).

Reads the public contribution calendar and the public REST API (no third-party
service), then writes an animated, palette-matched SVG.
usage: python3 scripts/hud_stats.py <user> <out.svg>   (GITHUB_TOKEN optional, raises rate limits)
"""
import datetime as dt, json, os, re, sys, urllib.request, html
from collections import Counter

PALETTE = {'bg': '#f1e7cf', 'fg': '#2a2418', 'dim': '#8a7a68', 'acc': '#69754a', 'acc2': '#c8a858', 'line': '#b9ae9e', 'rx': 0}   # filled in per draft
EXCLUDE = {'Jupyter Notebook', 'HTML'}   # notebook outputs / generated pages would swamp the bars
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

def get(url, accept='application/vnd.github+json'):
    h = {'User-Agent': 'hud-stats', 'Accept': accept}
    if os.environ.get('GITHUB_TOKEN') and 'api.github.com' in url:
        h['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return r.read().decode()

def calendar(user):
    s = get(f'https://github.com/users/{user}/contributions', 'text/html')
    days = {}
    for m in re.finditer(r'<td[^>]*?data-date="([\d-]+)"[^>]*?id="([^"]+)"[^>]*?data-level="(\d)"', s):
        days[m.group(2)] = [dt.date.fromisoformat(m.group(1)), int(m.group(3)), 0]
    for m in re.finditer(r'<tool-tip[^>]*?for="([^"]+)"[^>]*>([^<]*)</tool-tip>', s):
        if m.group(1) in days:
            n = re.match(r'(\d[\d,]*) contribution', m.group(2))
            days[m.group(1)][2] = int(n.group(1).replace(',', '')) if n else 0
    cal = sorted(days.values())
    tot = re.search(r'([\d,]+)\s+contributions\s+in the last year', s)
    total = int(tot.group(1).replace(',', '')) if tot else sum(c for _, _, c in cal)
    return cal, total

def streaks(cal):
    longest = cur = run = 0
    for _, _, c in cal:
        run = run + 1 if c > 0 else 0; longest = max(longest, run)
    for i, (_, _, c) in enumerate(reversed(cal)):
        if c > 0: cur += 1
        elif i == 0: continue          # today may still be empty
        else: break
    return cur, longest

def repos(user):
    out, page = [], 1
    while True:
        r = json.loads(get(f'https://api.github.com/users/{user}/repos?per_page=100&type=owner&page={page}'))
        out += r
        if len(r) < 100: break
        page += 1
    own = [x for x in out if not x['fork']]
    langs = Counter()
    for x in own:
        try:
            for k, v in json.loads(get(x['languages_url'])).items():
                if k not in EXCLUDE: langs[k] += v
        except Exception:
            pass   # skip a repo whose language breakdown can't be read
    return own, langs

def render(user, cal, total, cur, longest, own, langs):
    P = PALETTE; W, H = 1200, 260
    stars = sum(x['stargazers_count'] for x in own)
    best = max(cal, key=lambda d: d[2]) if cal else None
    active = sum(1 for d in cal if d[2] > 0)
    e = lambda s: html.escape(str(s))
    tiles = [('CONTRIBUTIONS · 12 MO', f'{total:,}'), ('ACTIVE DAYS', f'{active}'), ('CURRENT STREAK', f'{cur} d'),
             ('LONGEST STREAK', f'{longest} d'), ('PUBLIC REPOS', f'{len(own)}'), ('STARS', f'{stars}')]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<style>.k{{font:700 10.5px {MONO};letter-spacing:1.4px;fill:{P["dim"]}}}.v{{font:700 30px {MONO};fill:{P["fg"]}}}'
         f'.l{{font:600 12px {MONO};fill:{P["fg"]}}}.in{{opacity:0;animation:in 10s infinite}}@keyframes in{{0%{{opacity:0}}5%,95%{{opacity:1}}100%{{opacity:0}}}}'
         f'.bar{{transform-box:fill-box;transform-origin:left;animation:bar 10s ease-out infinite}}@keyframes bar{{0%{{transform:scaleX(0)}}15%,100%{{transform:scaleX(1)}}}}</style>',
         f'<rect width="{W}" height="{H}" rx="{P["rx"]}" fill="{P["bg"]}"/><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{P["rx"]}" fill="none" stroke="{P["line"]}"/>',
         f'<text x="28" y="34" class="k" style="fill:{P["acc"]}">INSTRUMENTS · @{e(user).upper()} · UPDATED {dt.date.today():%d %b %Y}</text>']
    for i, (k, v) in enumerate(tiles):
        x = 28 + (i % 3) * 190; y = 64 + (i // 3) * 92
        s.append(f'<g class="in" style="animation-delay:{i*.15:.2f}s"><text x="{x}" y="{y+14}" class="k">{k}</text><text x="{x}" y="{y+52}" class="v">{e(v)}</text>'
                 f'<rect x="{x}" y="{y+64}" width="150" height="2" fill="{P["acc"]}" class="bar" style="animation-delay:{i*.15:.2f}s"/></g>')
    # language bars
    lx = 640; tot_b = sum(langs.values()) or 1
    s.append(f'<text x="{lx}" y="78" class="k">LANGUAGES · OWN PUBLIC REPOS · EXCL. NOTEBOOKS + HTML</text>')
    for j, (name, b) in enumerate(langs.most_common(6)):
        y = 96 + j * 24; frac = b / tot_b
        s.append(f'<text x="{lx}" y="{y+10}" class="l">{e(name)}</text><rect x="{lx+150}" y="{y}" width="360" height="10" fill="{P["line"]}" opacity=".35"/>'
                 f'<rect x="{lx+150}" y="{y}" width="{max(2, 360*frac):.1f}" height="10" fill="{P["acc2"] if j % 2 else P["acc"]}" class="bar" style="animation-delay:{.3+j*.1:.2f}s"/>'
                 f'<text x="{W-28}" y="{y+10}" class="l" text-anchor="end">{frac*100:.1f}%</text>')
    if best and best[2]:
        s.append(f'<text x="{W-28}" y="{H-14}" text-anchor="end" class="k">BEST DAY · {best[0]:%d %b %Y} · {best[2]} CONTRIBUTIONS</text>')
    s.append('</svg>')
    return ''.join(s)

if __name__ == '__main__':
    user, out = sys.argv[1], sys.argv[2]
    cal, total = calendar(user); cur, longest = streaks(cal); own, langs = repos(user)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    open(out, 'w').write(render(user, cal, total, cur, longest, own, langs))
    print(f'{out}: {total} contributions, streak {cur}/{longest}, {len(own)} repos, {len(langs)} languages')
