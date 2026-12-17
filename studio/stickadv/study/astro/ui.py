"""screen graphics for the study remake (PIL)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random, os
OUT = "/root/.cache/stickman-studio/remake/ui"
BI = "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf"; EB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
def F(p, s): return ImageFont.truetype(p, s)
def glow(im, r=8, k=0.8):
    g = im.filter(ImageFilter.GaussianBlur(r)); return Image.blend(im, Image.eval(Image.merge("RGB", [Image.eval(c, lambda v: min(255, v * 2)) for c in g.split()]), lambda v: v), 0) if False else Image.composite(im, g, im.convert("L").point(lambda v: 255 if v > 40 else 0))
def screen(w=1600, h=900, bg=(14, 22, 52)):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    for x in range(0, w, 80): d.line([(x, 0), (x, h)], fill=(24, 36, 78), width=1)
    for y in range(0, h, 80): d.line([(0, y), (w, y)], fill=(24, 36, 78), width=1)
    return im, d
def label(d, txt, x=30, y=24, col=(150, 190, 255)): d.text((x, y), txt, font=F(EB, 34), fill=col)
def bloom(im, r=12, k=0.55):
    g = im.filter(ImageFilter.GaussianBlur(r))
    return Image.eval(Image.merge("RGB", [Image.composite(a, b, Image.new("L", im.size, 255)) for a, b in zip(im.split(), g.split())]), lambda v: v) if False else Image.blend(im, Image.blend(im, g, 1.0), 0) if False else Image.fromarray(__import__("numpy").clip(__import__("numpy").asarray(im).astype(float) + k * __import__("numpy").asarray(g).astype(float), 0, 255).astype("uint8"))
# world map with trajectory
def worldmap():
    im, d = screen(2000, 1000, (18, 34, 80)); r = random.Random(3)
    land = [(180, 180, 700, 520), (520, 540, 760, 900), (900, 180, 1300, 480), (950, 480, 1200, 820), (1250, 200, 1800, 600), (1600, 650, 1850, 830)]
    for (x0, y0, x1, y1) in land:
        pts = []
        for k in range(40):
            a = 2 * math.pi * k / 40; rx, ry = (x1 - x0) / 2, (y1 - y0) / 2; f = 0.75 + 0.25 * math.sin(a * 3 + x0) + 0.1 * r.random()
            pts.append(((x0 + x1) / 2 + rx * f * math.cos(a), (y0 + y1) / 2 + ry * f * math.sin(a)))
        d.polygon(pts, fill=(64, 120, 140), outline=(110, 170, 190))
    pts = [(x, 500 - 300 * math.sin((x / 2000) * 2.6 * math.pi + 0.4)) for x in range(0, 2001, 10)]
    d.line(pts, fill=(255, 240, 120), width=7)
    im = bloom(im, 6, 0.4); im.save(f"{OUT}/worldmap.png")
def clock():
    im = Image.new("RGB", (2400, 120), (6, 8, 16)); d = ImageDraw.Draw(im)
    for k, (lab, val) in enumerate((("GMT", "325 2 14:15:7"), ("MET", "0 12:04:17:33"), ("CST", "16:42:02"), ("LOS", "11:59"))):
        x = 40 + k * 600; d.text((x, 8), lab, font=F(EB, 22), fill=(200, 200, 210)); d.text((x, 34), val, font=F(MONO, 66), fill=(255, 190, 40))
    bloom(im, 5, 0.6).save(f"{OUT}/clock.png")
def countdown():
    for txt, col in (("3", (255, 210, 60)), ("2", (255, 210, 60)), ("1", (255, 210, 60)), ("GO", (60, 255, 170)), ("NO GO", (255, 80, 90))):
        bg = (14, 22, 52) if txt != "NO GO" else (150, 20, 34)
        im, d = screen(1600, 900, bg); label(d, "| FLUSH WINDOW")
        f = F(BI, 300 if len(txt) < 3 else 230)
        d.ellipse([800 - 230, 450 - 230, 800 + 230, 450 + 230], outline=col, width=26) if txt != "NO GO" else None
        tw = d.textlength(txt, font=f); d.text((800 - tw / 2, 450 - 190), txt, font=f, fill=col)
        if txt == "GO": d.text((800 - 130, 640), "AUTHORIZED", font=F(EB, 44), fill=col)
        bloom(im, 14, 0.7).save(f"{OUT}/cd_{txt.replace(' ', '')}.png")
def alarm(lines, name, sub="C&W FLT DIR  WCS INHIBIT", msg="MSG 0417"):
    im, d = screen(1600, 900, (26, 12, 40))
    d.rounded_rectangle([140, 220, 1460, 700], 26, fill=(222, 30, 52), outline=(255, 120, 130), width=6)
    for k in range(6): d.polygon([(180 + k * 26, 260), (196 + k * 26, 260), (182 + k * 26, 290), (166 + k * 26, 290)], fill=(255, 200, 40))
    d.text((360, 252), sub, font=F(EB, 36), fill=(255, 230, 230)); d.text((1240, 252), msg, font=F(EB, 34), fill=(255, 230, 230))
    f = F(BI, 150); y = 330 if len(lines) == 2 else 400
    for ln in lines:
        tw = d.textlength(ln, font=f); d.text((800 - tw / 2, y), ln, font=f, fill=(255, 255, 255)); y += 170
    bloom(im, 12, 0.5).save(f"{OUT}/{name}.png")
def offcourse():
    im, d = screen(1600, 1200, (40, 16, 46))
    d.rounded_rectangle([60, 40, 1540, 250], 20, fill=(222, 30, 52))
    d.text((120, 58), "C&W FIDO TRAJ DEVIATION", font=F(EB, 34), fill=(255, 230, 230)); d.text((1290, 58), "MSG 0418", font=F(EB, 32), fill=(255, 230, 230))
    d.text((110, 100), "OFF COURSE", font=F(BI, 150), fill=(255, 255, 255))
    d.text((60, 280), "FIDO  TRAJ  PLAN VS ACTUAL", font=F(EB, 30), fill=(230, 200, 220)); d.text((1290, 280), "DEV 4.1 DEG", font=F(EB, 30), fill=(230, 200, 220))
    for x in range(200, 1500, 60): d.line([(x, 700 - (x - 200) * 0.22), (x + 30, 700 - (x + 30 - 200) * 0.22)], fill=(255, 255, 255), width=8)
    d.line([(100, 780), (600, 700), (1100, 860), (1250, 900)], fill=(255, 60, 70), width=10)
    d.polygon([(1250, 900), (1200, 860), (1210, 920)], fill=(255, 60, 70)); d.text((110, 730), "PLANNED", font=F(EB, 32), fill=(230, 220, 230))
    bloom(im, 10, 0.5).save(f"{OUT}/offcourse.png")
def starmap():
    im = Image.new("RGB", (900, 1200), (240, 236, 226)); d = ImageDraw.Draw(im); r = random.Random(5)
    d.rectangle([60, 60, 840, 1140], fill=(14, 18, 40))
    pts = [(450 + 300 * math.cos(a) * r.uniform(0.3, 1), 600 + 420 * math.sin(a) * r.uniform(0.3, 1)) for a in [k * 0.7 for k in range(14)]]
    for a, b in zip(pts, pts[1:]): d.line([a, b], fill=(140, 160, 220), width=3)
    for p in pts: d.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=(255, 255, 255))
    for _ in range(80): x, y = r.randint(70, 830), r.randint(70, 1130); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(200, 210, 255))
    d.ellipse([420, 570, 480, 630], outline=(255, 90, 90), width=5)
    im.save(f"{OUT}/starmap.png")
def phone():
    im = Image.new("RGB", (600, 1200), (245, 246, 248)); d = ImageDraw.Draw(im)
    for x in range(0, 600, 60): d.line([(x, 0), (x, 1200)], fill=(222, 226, 232), width=3)
    for y in range(0, 1200, 60): d.line([(0, y), (600, y)], fill=(222, 226, 232), width=3)
    d.line([(0, 500), (600, 700)], fill=(255, 210, 90), width=22); d.line([(300, 0), (260, 1200)], fill=(255, 255, 255), width=26)
    d.rounded_rectangle([40, 120, 560, 330], 30, fill=(255, 255, 255), outline=(220, 220, 225), width=3)
    d.ellipse([70, 160, 150, 240], fill=(235, 60, 60)); d.text((92, 168), "!", font=F(EB, 56), fill=(255, 255, 255))
    d.text((175, 160), "No GPS Signal", font=F(EB, 50), fill=(20, 20, 24)); d.text((175, 230), "Searching...", font=F(EB, 34), fill=(130, 130, 140))
    d.ellipse([270, 560, 330, 620], fill=(60, 120, 255), outline=(255, 255, 255), width=8)
    d.rounded_rectangle([40, 960, 560, 1140], 30, fill=(255, 255, 255)); d.text((80, 990), "Home", font=F(EB, 48), fill=(20, 20, 24)); d.text((80, 1060), "Route unavailable", font=F(EB, 32), fill=(200, 60, 60))
    im.save(f"{OUT}/phone.png")
def hull_text():
    im = Image.new("RGBA", (2000, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((40, 30), "LODESTAR", font=F(BI, 220), fill=(240, 240, 245, 255)); im.save(f"{OUT}/lodestar.png")
worldmap(); clock(); countdown(); alarm(["NO FLUSHING", "TONIGHT"], "noflush"); offcourse(); starmap(); phone(); hull_text()
print(sorted(os.listdir(OUT)))
