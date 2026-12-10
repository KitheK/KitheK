"""v10b: one small stack-chip SVG per project for the <details> sections. Same outlined chip as the Tech Stack & Skills panel
(v6_cards.chip7: brand tint, brand left stripe, brand border, Simple Icons / Lucide glyph, outlined JetBrains Mono label)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import v6_cards as V6
from v5_cards import svg, measure
import v7_icons as ICO

ICO.ICONS.update({
    'Firebase': [('si', 'firebase', '#DD2C00')],
    'Node': [('si', 'nodedotjs', '#5FA04E')],
    'YOLOv8': [('si', 'yolo', '#111F68')],
    'gRPC': [('lu', 'waypoints', '#3A7CA5')],
    'Cloudflare Pages': [('si', 'cloudflarepages', '#F38020')],
    'Cloudflare Workers': [('si', 'cloudflareworkers', '#F38020')],
    'pytest': [('si', 'pytest', '#0A9EDC')],
    'Python 3.11+': [('si', 'python', '#3776AB')],
    'Android': [('si', 'android', '#3DDC84')],
})

STACKS = {
    'vehicle': (['C++', 'Python', 'three.js', 'Leaflet', 'Pyodide', 'Cloudflare Workers'], 'Vehicle Model stack: C++, Python, three.js, Leaflet, Pyodide, Cloudflare Workers'),
    'dyno': (['Python 3.11+', 'pytest', 'tkinter', 'GitHub Actions'], 'Dyno Project stack: Python 3.11+, pytest, tkinter, GitHub Actions'),
    'sierra': (['Java', 'Android', 'Material 3', 'Mapbox', 'Room', 'Firebase'], 'Sierra stack: Java, Android, Material 3, Mapbox, Room, Firebase'),
    'conductor': (['React', 'TypeScript', 'Vite', 'Cloudflare Pages', 'Python', 'Docker', 'Kong', 'gRPC', 'Redis', 'Postgres'], 'Conductor stack: React, TypeScript, Vite, Cloudflare Pages, Python; team system: Docker, Kong, gRPC, Redis, Postgres'),
    'codesweep': (['React', 'TypeScript', 'Blockly', 'MediaPipe', 'YOLOv8', 'Node', 'ESP32-S3 · ESP-IDF', 'GitHub Actions'], 'CodeSweep stack: React, TypeScript, Blockly, MediaPipe, YOLOv8, Node, ESP32-S3 with ESP-IDF, GitHub Actions'),
}
H, PAD, GAP, ROW = 22, 9, 6, 6
MAXW = 824      # README content width at 870 px box minus padding

def build(key):
    items, alt = STACKS[key]
    size = 10.5
    x = y = 1; rows = [[]]
    for it in items:
        w = measure(it, size, 'jb') + PAD + V6.extra(it)
        if x + w > MAXW and rows[-1]:
            rows.append([]); x = 1; y += H + ROW
        rows[-1].append((x, y, w, it)); x += w + GAP
    out = []
    for row in rows:
        for (cx, cy, w, it) in row:
            out.append(V6.chip7(cx, cy, w, it, h=H))
    right = max(cx + w for row in rows for (cx, cy, w, it) in row) + 1
    height = max(cy for row in rows for (cx, cy, w, it) in row) + H + 1
    s = svg(int(round(right)), int(round(height)), ''.join(out), f' role="img" aria-label="{alt}"')
    path = f'/workspace/github-profile-v2/assets/stack-{key}.svg'
    open(path, 'w').write(s)
    return path, int(round(right)), int(round(height)), len(rows)

if __name__ == '__main__':
    for k in STACKS: print(build(k))
