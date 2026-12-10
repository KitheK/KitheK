"""Open raster basemap tiles (OpenStreetMap standard tiles) -> stitched PIL images. No tokens."""
import math, os, io, urllib.request
from PIL import Image
CACHE = '/workspace/gh-v2-work/tiles/'
STYLES = {'osm': 'https://tile.openstreetmap.org/{z}/{x}/{y}.png'}
def lonlat_to_px(lon, lat, z, ts=256):
    n = 2 ** z; x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x * ts, y * ts
def tile(style, z, x, y):
    p = f'{CACHE}{style}/{z}/{x}/{y}.png'
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        req = urllib.request.Request(STYLES[style].format(z=z, x=x, y=y), headers={'User-Agent': 'kithe-profile-readme-builder/1.0'})
        open(p, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
    return Image.open(p).convert('RGB')
def stitch(style, z, lon0, lat0, lon1, lat1):
    """Return (image, project) covering bbox; project(lon,lat)->(px,py) in image coords."""
    x0, y0 = lonlat_to_px(lon0, lat1, z); x1, y1 = lonlat_to_px(lon1, lat0, z)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    big = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            big.paste(tile(style, z, tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    ox, oy = tx0 * 256, ty0 * 256
    im = big.crop((int(x0 - ox), int(y0 - oy), int(x1 - ox), int(y1 - oy)))
    def proj(lon, lat):
        px, py = lonlat_to_px(lon, lat, z); return px - x0, py - y0
    return im, proj
def fit_bbox(lon0, lat0, lon1, lat1, w, h, z):
    """Expand bbox to aspect w:h at zoom z (centre kept). Returns lon0,lat0,lon1,lat1."""
    cx, cy = lonlat_to_px((lon0 + lon1) / 2, 0, z)[0], (lonlat_to_px(0, lat0, z)[1] + lonlat_to_px(0, lat1, z)[1]) / 2
    def inv(px, py):
        n = 2 ** z * 256; lon = px / n * 360 - 180
        lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py / n)))); return lon, lat
    a = inv(cx - w / 2, cy + h / 2); b = inv(cx + w / 2, cy - h / 2)
    return a[0], a[1], b[0], b[1]
