import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
_HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(_HERE, "fonts", "Poppins-Bold.ttf")
YELLOW, BLUE, CREAM = (255, 213, 0), (40, 120, 255), (248, 244, 234)
# ---------------------------------------------------------------- icons (drawn 2x, downscaled once)
def _canvas(s=1000):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def _fin(im, size=520): return im.resize((size, size), Image.LANCZOS)

def ic_door(ajar=False):
    im, d = _canvas()
    d.rectangle([250, 120, 750, 930], fill=(40, 22, 12, 255))
    if ajar:
        d.rectangle([290, 160, 710, 930], fill=(5, 5, 8, 255))
        for ex in (430, 570):
            d.ellipse([ex - 50, 480, ex + 50, 530], fill=(255, 230, 60, 255))
            d.ellipse([ex - 10, 482, ex + 10, 528], fill=(10, 10, 10, 255))
        d.polygon([(290, 160), (520, 210), (520, 900), (290, 930)], fill=(120, 72, 38, 255), outline=(20, 10, 5, 255))
        d.ellipse([470, 540, 505, 575], fill=YELLOW + (255,))
    else:
        d.rectangle([290, 160, 710, 930], fill=(120, 72, 38, 255), outline=(20, 10, 5, 255), width=8)
        d.rectangle([340, 210, 660, 500], outline=(80, 45, 22, 255), width=14)
        d.rectangle([340, 560, 660, 880], outline=(80, 45, 22, 255), width=14)
        d.ellipse([610, 520, 660, 570], fill=YELLOW + (255,))
        d.rounded_rectangle([440, 70, 560, 130], radius=12, fill=(200, 200, 210, 255))
        f = ImageFont.truetype(FONT, 46); d.text((462, 68), "001", font=f, fill=(30, 30, 30, 255))
    return _fin(im)

def ic_key():
    im, d = _canvas()
    g, o = (255, 200, 40, 255), (120, 80, 0, 255)
    d.ellipse([150, 330, 470, 650], fill=g, outline=o, width=12)
    d.ellipse([240, 420, 380, 560], fill=(0, 0, 0, 0))
    d.rectangle([440, 455, 880, 525], fill=g, outline=o, width=10)
    for x in (700, 800):
        d.rectangle([x, 520, x + 50, 640], fill=g, outline=o, width=10)
    return _fin(im)

def ic_footsteps(n=4):
    im, d = _canvas()
    c = (200, 30, 40, 255)
    pos = [(300, 820, -15), (520, 640, 15), (330, 420, -15), (560, 220, 15)]
    for i, (x, y, r) in enumerate(pos[:n]):
        fp = Image.new("RGBA", (260, 360), (0, 0, 0, 0)); fd = ImageDraw.Draw(fp)
        fd.ellipse([50, 110, 210, 340], fill=c)
        for k, (tx, ty, ts) in enumerate([(40, 50, 44), (90, 20, 50), (145, 30, 44), (190, 70, 36)]):
            fd.ellipse([tx, ty, tx + ts, ty + ts], fill=c)
        fp = fp.rotate(r, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(fp, (x - fp.width // 2, y - fp.height // 2))
    return _fin(im)

def ic_campfire():
    im, d = _canvas()
    d.ellipse([640, 80, 860, 300], fill=(240, 240, 220, 255))
    d.ellipse([700, 60, 900, 260], fill=(0, 0, 0, 0))
    for x, h in ((90, 520), (230, 640), (780, 560), (880, 480)):
        d.polygon([(x, 900 - h), (x - 110, 900), (x + 110, 900)], fill=(10, 50, 30, 255))
    d.polygon([(330, 900), (680, 800), (700, 850), (350, 950)], fill=(110, 60, 25, 255))
    d.polygon([(320, 800), (670, 900), (650, 950), (300, 850)], fill=(90, 50, 20, 255))
    d.polygon([(500, 380), (640, 640), (600, 840), (400, 840), (360, 640)], fill=(255, 110, 0, 255))
    d.polygon([(500, 520), (580, 680), (560, 830), (440, 830), (420, 680)], fill=(255, 210, 40, 255))
    return _fin(im)

def ic_eyes():
    im, d = _canvas()
    for cx in (330, 670):
        d.ellipse([cx - 150, 420, cx + 150, 580], fill=(255, 230, 60, 255))
        d.ellipse([cx - 22, 425, cx + 22, 575], fill=(15, 5, 5, 255))
    g = im.filter(ImageFilter.GaussianBlur(30)); g.alpha_composite(im)
    return _fin(g)

def ic_porthole():
    im, d = _canvas()
    d.ellipse([120, 120, 880, 880], fill=(150, 160, 170, 255), outline=(60, 65, 75, 255), width=14)
    d.ellipse([220, 220, 780, 780], fill=(0, 70, 120, 255), outline=(60, 65, 75, 255), width=14)
    for a in range(0, 360, 45):
        x = 500 + 330 * math.cos(math.radians(a)); y = 500 + 330 * math.sin(math.radians(a))
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(80, 85, 95, 255))
    for x, y, r in ((420, 620, 40), (520, 480, 28), (470, 360, 20), (600, 300, 14), (360, 470, 18)):
        d.ellipse([x - r, y - r, x + r, y + r], outline=(180, 230, 255, 255), width=8)
    return _fin(im)

def ic_warning():
    im, d = _canvas()
    d.polygon([(500, 130), (900, 840), (100, 840)], fill=YELLOW + (255,), outline=(30, 20, 0, 255))
    d.rounded_rectangle([465, 360, 535, 640], radius=30, fill=(20, 20, 20, 255))
    d.ellipse([460, 690, 540, 770], fill=(20, 20, 20, 255))
    return _fin(im)

def ic_torii():
    im, d = _canvas()
    r = (215, 40, 35, 255); k = (25, 20, 20, 255)
    d.polygon([(90, 220), (910, 220), (860, 300), (140, 300)], fill=k)
    d.rectangle([170, 300, 830, 350], fill=r)
    d.rectangle([140, 420, 860, 470], fill=r)
    for x in (260, 680):
        d.rectangle([x, 300, x + 60, 920], fill=r)
    d.rectangle([475, 350, 525, 420], fill=r)
    return _fin(im)

def ic_headphones():
    im, d = _canvas()
    c = (230, 230, 240, 255)
    d.arc([200, 150, 800, 750], 180, 360, fill=c, width=60)
    for x in (170, 690):
        d.rounded_rectangle([x, 450, x + 140, 720], radius=50, fill=BLUE + (255,), outline=c, width=12)
    return _fin(im)

def ic_trophy():
    im, d = _canvas()
    g = (255, 200, 40, 255); o = (130, 90, 0, 255)
    d.pieslice([280, 100, 720, 600], 0, 180, fill=g, outline=o, width=10)
    d.rectangle([280, 100, 720, 350], fill=g)
    d.arc([160, 160, 360, 420], 90, 270, fill=g, width=40)
    d.arc([640, 160, 840, 420], 270, 90, fill=g, width=40)
    d.rectangle([460, 590, 540, 740], fill=g)
    d.rounded_rectangle([340, 740, 660, 820], radius=20, fill=g, outline=o, width=8)
    return _fin(im)

def ic_bubble():
    im, d = _canvas()
    d.rounded_rectangle([120, 180, 880, 700], radius=120, fill=CREAM + (255,))
    d.polygon([(260, 680), (220, 880), (420, 690)], fill=CREAM + (255,))
    for x in (330, 500, 670):
        d.ellipse([x - 45, 395, x + 45, 485], fill=BLUE + (255,))
    return _fin(im)

ICONS = dict(door=ic_door(), door_eyes=ic_door(True), key=ic_key(), footsteps=ic_footsteps(), campfire=ic_campfire(),
             eyes=ic_eyes(), porthole=ic_porthole(), warning=ic_warning(), torii=ic_torii(), headphones=ic_headphones(),
             trophy=ic_trophy(), bubble=ic_bubble())

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for k, im in ICONS.items():
        im.resize((440, 440)).save(os.path.join(out, f"icon_{k}.png"))
    print("icons:", ", ".join(ICONS))
