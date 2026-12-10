"""v7: brand logos (Simple Icons, CC0) and generic outlined glyphs (Lucide, ISC) for the Tech Stack & Skills chips.
Each entry: (kind, source, brand colour). kind 'si' = filled 24x24 logo path, 'lu' = stroked 24x24 glyph."""
import re, os
SI = '/tmp/si/node_modules/simple-icons/icons/'
LU = '/tmp/si/node_modules/lucide-static/icons/'
ACC = '#00aeef'

def _si(slug):
    s = open(SI + slug + '.svg').read()
    return ''.join(f'<path d="{d}"/>' for d in re.findall(r'<path[^>]*\sd="([^"]+)"', s))

def _lu(name):
    s = open(LU + name + '.svg').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    body = s[s.index('<svg'):]
    body = body[body.index('>') + 1:]
    body = body[:body.rindex('</svg>')]
    return re.sub(r'\s+', ' ', body).strip()

# chip -> list of (kind, source, colour). Two icons where the chip names two brands that both have a logo.
ICONS = {
    'TypeScript': [('si', 'typescript', '#3178C6')],
    'JavaScript': [('si', 'javascript', '#F7DF1E')],
    'Python': [('si', 'python', '#3776AB')],
    'C++': [('si', 'cplusplus', '#00599C')],
    'C': [('si', 'c', '#A8B9CC')],
    'Java': [('lu', 'coffee', '#5382A1')],
    'Go': [('si', 'go', '#00ADD8')],
    'SQL': [('lu', 'database', '#00758F')],
    'MATLAB': [('lu', 'chart-spline', '#E16737')],
    'HTML & CSS': [('si', 'html5', '#E34F26'), ('si', 'css', '#663399')],
    'Shell': [('si', 'gnubash', '#4EAA25')],
    'Ruby': [('si', 'ruby', '#CC342D')],
    'React': [('si', 'react', '#61DAFB')],
    'React Native · Expo': [('si', 'react', '#61DAFB'), ('si', 'expo', '#1C2024')],
    'Vite': [('si', 'vite', '#9135FF')],
    'Blockly': [('lu', 'blocks', '#4285F4')],
    'CodeMirror': [('si', 'codemirror', '#D30707')],
    'MediaPipe': [('si', 'mediapipe', '#0097A7')],
    'three.js': [('si', 'threedotjs', '#3a3a3a')],
    'Leaflet': [('si', 'leaflet', '#199900')],
    'Pyodide': [('lu', 'code-xml', '#3776AB')],
    'FastAPI': [('si', 'fastapi', '#009688')],
    'Android SDK': [('si', 'android', '#3DDC84')],
    'Mapbox': [('si', 'mapbox', '#3a3a3a')],
    'Room': [('lu', 'database', '#3DDC84')],
    'Material 3': [('si', 'materialdesign', '#6750A4')],
    'Supabase': [('si', 'supabase', '#3FCF8E')],
    'tkinter': [('lu', 'app-window', '#3776AB')],
    'NumPy': [('si', 'numpy', '#4DABCF')],
    'GeoPandas': [('si', 'geopandas', '#139C5A')],
    'Shapely': [('lu', 'shapes', '#5B8C2A')],
    'rasterio': [('lu', 'layers', '#4C7A34')],
    'pyproj': [('lu', 'globe', '#3F7CAC')],
    'OpenMP': [('lu', 'cpu', '#3A7CA5')],
    'Ipopt · CppAD': [('lu', 'trending-down', '#6B5B95')],
    'GoogleTest': [('si', 'google', '#4285F4')],
    'Cloudflare Workers · Pages': [('si', 'cloudflareworkers', '#F38020')],
    'Durable Objects': [('si', 'cloudflare', '#F38020')],
    'Docker': [('si', 'docker', '#2496ED')],
    'Kong': [('si', 'kong', '#003459')],
    'Postgres': [('si', 'postgresql', '#4169E1')],
    'Redis': [('si', 'redis', '#FF4438')],
    'ClickHouse': [('si', 'clickhouse', '#FFCC01')],
    'WebSockets': [('lu', 'arrow-left-right', '#3A7CA5')],
    'MCP': [('si', 'modelcontextprotocol', '#3a3a3a')],
    'LiteLLM': [('lu', 'sparkles', '#6B5B95')],
    'GitHub Actions': [('si', 'githubactions', '#2088FF')],
    'pytest · Vitest · go test': [('si', 'pytest', '#0A9EDC'), ('si', 'vitest', '#6E9F18')],
    'Wrangler': [('si', 'cloudflare', '#F38020')],
    'ESP32-S3 · ESP-IDF': [('si', 'espressif', '#E7352C')],
    'UART': [('lu', 'cable', '#3A7CA5')],
    'Roomba 650': [('si', 'irobot', '#6CB86A')],
    'CAN bus': [('lu', 'network', '#C77D0A')],
    'Watchdog & run state': [('lu', 'shield-check', '#3F7A5A')],
    'GPS': [('lu', 'satellite', '#3A7CA5')],
    # concepts: generic glyphs in the page accent
    'Numerical simulation': [('lu', 'chart-spline', ACC)],
    'Vehicle dynamics': [('lu', 'car-front', ACC)],
    'Numerical optimisation': [('lu', 'trending-down', ACC)],
    'Parallel computing · GPU offload': [('lu', 'cpu', ACC)],
    'Computer vision': [('lu', 'scan-eye', ACC)],
    'LLM agents · ReAct': [('lu', 'bot', ACC)],
    'Human-in-the-loop approval': [('lu', 'user-check', ACC)],
    'GIS & georeferencing': [('lu', 'globe', ACC)],
    'REST APIs': [('lu', 'server', ACC)],
    '3D graphics · glTF': [('lu', 'box', ACC)],
    'CI/CD': [('lu', 'workflow', ACC)],
    'Automated testing': [('lu', 'list-checks', ACC)],
    'MVVM': [('lu', 'layers', ACC)],
    'Typography': [('lu', 'type', ACC)],
}
_cache = {}
def icon_body(kind, src):
    k = (kind, src)
    if k not in _cache: _cache[k] = _si(src) if kind == 'si' else _lu(src)
    return _cache[k]

def _rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def _hex(c): return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in c)
def mix(a, b, t):
    """t of b into a"""
    A, B = _rgb(a), _rgb(b); return _hex(tuple(A[i] + (B[i] - A[i]) * t for i in range(3)))
def lum(h):
    def f(c): c /= 255; return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    r, g, b = _rgb(h); return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)
def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + .05) / (lb + .05)
def darken(h, bg='#f6f6f6', target=2.6):
    out = h
    while contrast(out, bg) < target: out = mix(out, '#000000', .08)
    return out
def readable(h, bg='#ffffff', target=3.2):
    """icons: darken too-light brand colours"""
    return darken(h, bg, target)

def icon_svg(chip, x, y, size=12, gap=2):
    """draw the chip's icon(s) with top-left (x, y); returns (svg, width used)"""
    out = []; cx = x
    for kind, src, col in ICONS[chip]:
        c = readable(col)
        s = size / 24
        if kind == 'si':
            out.append(f'<g transform="translate({cx:.1f} {y:.1f}) scale({s:.4f})" fill="{c}">{icon_body(kind, src)}</g>')
        else:
            out.append(f'<g transform="translate({cx:.1f} {y:.1f}) scale({s:.4f})" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{icon_body(kind, src)}</g>')
        cx += size + gap
    return ''.join(out), cx - x - gap
