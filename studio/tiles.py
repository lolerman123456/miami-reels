#!/usr/bin/env python3
"""Stitch free Esri World_Imagery (or World_Shaded_Relief) tiles for a lon/lat box into one JPEG + meta (Web Mercator).
   python3 studio/tiles.py out.jpg lon_min lat_min lon_max lat_max zoom [service]
Writes out.jpg and out.json {w,h,x0,y0,x1,y1,z} (x/y in tile units at zoom z) so the page can place lon/lat exactly.
Owner, Dec 10: free tools only (Vox-style map infographics from the finn-vox-maps skill)."""
import io, json, math, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

def xy(lon, lat, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y

def get(url):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'miami-reels-studio/1.0'})
            return Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=30).read())).convert('RGB')
        except Exception:
            time.sleep(1 + i * 2)
    return Image.new('RGB', (256, 256), (30, 40, 50))

def main():
    out, lo0, la0, lo1, la1, z = sys.argv[1], *map(float, sys.argv[2:6]), int(sys.argv[6])
    svc = sys.argv[7] if len(sys.argv) > 7 else 'World_Imagery'
    x0, y0 = xy(lo0, la1, z); x1, y1 = xy(lo1, la0, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(math.ceil(x1)), int(math.ceil(y1))
    W, H = (tx1 - tx0) * 256, (ty1 - ty0) * 256
    img = Image.new('RGB', (W, H))
    jobs = [(x, y) for x in range(tx0, tx1) for y in range(ty0, ty1)]
    url = lambda x, y: f'https://server.arcgisonline.com/ArcGIS/rest/services/{svc}/MapServer/tile/{z}/{y}/{x % (2 ** z)}'
    with ThreadPoolExecutor(4) as ex:
        for (x, y), t in zip(jobs, ex.map(lambda j: get(url(*j)), jobs)):
            img.paste(t, ((x - tx0) * 256, (y - ty0) * 256))
    # power-of-two texture (WebGL mipmaps), aspect kept in meta
    img.resize((2048, 2048), Image.LANCZOS).save(out, quality=90)
    json.dump({'w': W, 'h': H, 'x0': tx0, 'y0': ty0, 'x1': tx1, 'y1': ty1, 'z': z}, open(out.rsplit('.', 1)[0] + '.json', 'w'))
    print(f'{out}: {len(jobs)} tiles, {W}x{H}')

if __name__ == '__main__':
    main()
