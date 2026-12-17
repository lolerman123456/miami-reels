import sys, random, math
from PIL import Image, ImageDraw, ImageFilter
r = random.Random(7); W, H = 4096, 2048
im = Image.new("RGB", (W, H), (2, 3, 8)); d = ImageDraw.Draw(im)
for _ in range(9000):
    x, y = r.randrange(W), r.randrange(H); b = r.random() ** 3
    c = int(70 + 185 * b); tint = r.choice([(1, 1, 1), (0.85, 0.9, 1), (1, 0.95, 0.85)]); s = 0.6 + 2.2 * b ** 2
    d.ellipse([x - s, y - s, x + s, y + s], fill=tuple(int(c * t) for t in tint))
im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(3)), 0.35)
im.save(sys.argv[1])
