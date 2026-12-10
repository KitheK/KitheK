"""Render README.md through GitHub's markdown API (real sanitiser), then screenshot light + dark at profile width."""
import json, urllib.request, os, re, subprocess, sys
R = '/workspace/github-profile-v2/'; OUT = R + 'previews/'; os.makedirs(OUT, exist_ok=True)
RAW = 'https://raw.githubusercontent.com/KitheK/KitheK/output'
def api(md):
    req = urllib.request.Request('https://api.github.com/markdown', data=json.dumps({'text': md, 'mode': 'gfm', 'context': 'KitheK/KitheK'}).encode(),
                                 headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'kithe-readme-preview'})
    return urllib.request.urlopen(req, timeout=60).read().decode()
def page(body, theme):
    css = open(f'/workspace/gh-readme-work/preview/{theme}.css').read()
    body = body.replace(f'{RAW}/', 'assets/preview/')
    body = re.sub(r'https://camo\.githubusercontent\.com/[^"]+" data-canonical-src="([^"]+)"', r'\1"', body)
    bg = '#ffffff' if theme == 'light' else '#0d1117'
    return (f'<!doctype html><html><head><meta charset="utf-8"><base href="http://127.0.0.1:8767/"><style>{css}'
            f'body{{margin:0;background:{bg}}}.box{{width:870px;margin:16px auto;border:1px solid {"#d0d7de" if theme=="light" else "#30363d"};border-radius:6px;padding:24px}}'
            f'</style></head><body><div class="box"><article class="markdown-body">{body}</article></div></body></html>')
if __name__ == '__main__':
    for name in sys.argv[1:] or ['README']:
        html = api(open(R + name + '.md').read())
        open(OUT + f'{name}.api.html', 'w').write(html)
        for theme in ('light', 'dark'):
            open(R + f'previews/{name}-{theme}.html', 'w').write(page(html, theme))
            subprocess.run(['node', R + 'generator/pageshot.mjs', f'http://127.0.0.1:8767/previews/{name}-{theme}.html', OUT + f'{name}-{theme}.png', theme], check=True)
