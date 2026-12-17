import math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
import os, json
_HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(_HERE, "fonts", "Poppins-Bold.ttf")
SPEC = json.load(open(os.environ["SHORT_SPEC"]))
NAVY, NAVY2, STRIPE = (9, 14, 40), (20, 40, 110), (16, 24, 62)
YELLOW, BLUE, CREAM, INK, WHITE = (255, 213, 0), (40, 120, 255), (248, 244, 234), (18, 18, 28), (255, 255, 255)
random.seed(7)
PARTS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(3, 9), random.uniform(0, 6.28)) for _ in range(38)]

def F(s): return ImageFont.truetype(FONT, s)
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):  # overshoot pop
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def wrap(text, f, maxw, d):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out

SCENES = [dict(dur=s['dur'], head=[tuple(h) for h in s['head']], tag=s['tag'], cards=[(s['card'], s.get('card_size', 54))], badge=s.get('badge'), wav=s['wav']) for s in SPEC['scenes']]
for _s in SCENES:
    pass  # longer holds on each scene, no new audio
TOTAL = sum(s["dur"] for s in SCENES)

# static background layer (stripes + glow), pre-rendered once
def make_bg():
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for x in range(-H, W + H, 70):
        d.polygon([(x, 0), (x + 34, 0), (x + 34 + H, H), (x + H, H)], fill=STRIPE)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-300, 500, 900, 1700], fill=NAVY2)
    gd.ellipse([400, -200, 1400, 700], fill=(30, 60, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    from PIL import ImageChops
    im = ImageChops.add(im, glow)
    return im
BG = make_bg()

def background(t, total_t):
    img = BG.copy().convert("RGBA")
    d = ImageDraw.Draw(img)
    # drifting particles
    for px, py, sp, ph in PARTS:
        y = (py - t * sp * 30) % H
        x = px + math.sin(t * 1.3 + ph) * 18
        r = 3 + (sp - 3) * 0.6
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 213, 0, 170))
    # top bar
    d.rectangle([0, 0, W, 16], fill=(40, 40, 70, 255))
    d.rectangle([0, 0, int(W * clamp(t / total_t)), 16], fill=YELLOW + (255,))
    # bottom ticker
    tk = SPEC.get("ticker", "ROBLOX  •  GAMING  •  ") 
    f = F(34); tw = int(d.textlength(tk, font=f))
    d.rectangle([0, H - 110, W, H - 40], fill=YELLOW + (255,))
    off = -(t * 140) % tw
    x = off - tw
    while x < W:
        d.text((x, H - 102), tk, font=f, fill=NAVY + (255,))
        x += tw
    return img

def text_layer(txt, size, col, stroke=10):
    f = F(size); tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    tw = int(tmp.textlength(txt, font=f)); th = int(size * 1.3)
    layer = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text((22, 22), txt, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))  # shadow
    ld.text((20, 20), txt, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=NAVY + (255,))
    return layer

def card_img(text, size, reveal, pad=46):
    f = F(size); tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines = wrap(text, f, W - 260 - 2 * pad, tmp)
    lh = int(size * 1.25)
    cw = max(tmp.textlength(l, font=f) for l in lines) + 2 * pad + 30
    ch = lh * len(lines) + 2 * pad
    im = Image.new("RGBA", (int(cw) + 24, int(ch) + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12 + 10, 12 + 12, cw + 22, ch + 22], radius=30, fill=(0, 0, 0, 150))   # shadow
    d.rounded_rectangle([12, 12, cw + 12, ch + 12], radius=30, fill=CREAM + (255,))
    d.rounded_rectangle([12, 12, 32, ch + 12], radius=10, fill=BLUE + (255,))                  # blue accent bar
    shown = int(reveal * sum(len(l) for l in lines))
    for i, line in enumerate(lines):
        n = max(0, min(len(line), shown)); shown -= len(line)
        d.text((12 + 50, 12 + pad + i * lh), line[:n], font=f, fill=INK + (255,))
    return im

def badge(num, scale):
    s = int(150 * scale)
    if s < 4: return None
    im = Image.new("RGBA", (s + 20, s + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([10, 10, s + 10, s + 10], fill=BLUE + (255,), outline=WHITE + (255,), width=max(2, s // 16))
    f = F(int(s * 0.55)); w = d.textlength(num, font=f)
    d.text(((s + 20 - w) / 2, (s + 20) / 2 - s * 0.36), num, font=f, fill=WHITE + (255,))
    return im

def paste_center(base, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1.0:
        im = im.copy(); a = im.split()[3].point(lambda v: int(v * alpha)); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def frame(t):
    start, s = 0.0, SCENES[-1]
    for cand in SCENES:
        if t < start + cand["dur"]:
            s = cand; break
        start += cand["dur"]
    lt = t - start
    img = background(t, TOTAL)
    # giant faded number + rotating ring for depth
    big = {"1": "01", "2": "02", "3": "03", "4": "04", "5": "05"}.get(s["badge"], None)
    ring_t = t
    rl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rl)
    for k in range(12):
        a0 = (ring_t * 40 + k * 30) % 360
        rd.arc([540 - 430, 1330 - 430, 540 + 430, 1330 + 430], a0, a0 + 14, fill=YELLOW + (150,), width=14)
    rd.arc([540 - 300, 1330 - 300, 540 + 300, 1330 + 300], -ring_t * 60, -ring_t * 60 + 240, fill=BLUE + (160,), width=10)
    img.alpha_composite(rl)
    if big:
        fb = F(640); bw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(big, font=fb)
        bl = Image.new("RGBA", (int(bw) + 40, 760), (0, 0, 0, 0))
        ImageDraw.Draw(bl).text((20, 0), big, font=fb, fill=(255, 255, 255, 26))
        paste_center(img, bl, W / 2, 1330, scale=0.9 + 0.1 * ease(lt / 0.6))
    # tag pill at top
    p_tag = ease(lt / 0.4)
    if p_tag > 0:
        f = F(40); tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(s["tag"], font=f)
        pill = Image.new("RGBA", (int(tw) + 70, 84), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width - 1, 83], radius=42, fill=BLUE + (255,))
        ImageDraw.Draw(pill).text((35, 14), s["tag"], font=f, fill=WHITE + (255,))
        paste_center(img, pill, W / 2, 230 + (1 - p_tag) * -60, alpha=p_tag)
    # headline lines with pop + tilt
    y = 500
    for i, (txt, size) in enumerate(s["head"]):
        p = back((lt - 0.1 - i * 0.12) / 0.5)
        if p > 0.01:
            layer = text_layer(txt, size, YELLOW)
            rot = (1 - ease((lt - i * 0.12) / 0.6)) * 8 * (1 if i % 2 == 0 else -1) - 2
            paste_center(img, layer, W / 2, y + size * 0.65, scale=min(p, 1.15), alpha=clamp(p * 1.5), rot=rot)
        y += int(size * 1.12)
    # underline swoosh
    uw = int(clamp((lt - 0.5) / 0.6) * 620)
    if uw > 0:
        ImageDraw.Draw(img).rounded_rectangle([W // 2 - 310, y + 14, W // 2 - 310 + uw, y + 34], radius=10, fill=BLUE + (255,))
    # cards
    cy = y + 130
    for k, (text, size) in enumerate(s["cards"]):
        st = 0.9 + k * 0.7
        p = back((lt - st) / 0.45)
        if p <= 0.01: continue
        reveal = clamp((lt - st - 0.2) / 1.3)
        im = card_img(text, size, reveal)
        bob = math.sin((lt - st) * 2.5) * 6 if p >= 1 else 0
        paste_center(img, im, W / 2, cy + im.height / 2 + bob, scale=min(p, 1.08), alpha=clamp(p * 1.5), rot=-1.5 if k % 2 == 0 else 1.5)
        if k == 0 and s["badge"]:
            pass
        cy += im.height + 40
    # numbered badge above the first card, popping in
    if s["badge"]:
        pb = back((lt - 0.7) / 0.5)
        b = badge(s["badge"], clamp(pb))
        if b is not None:
            paste_center(img, b, 150, 600 + 110, scale=1.0, alpha=1.0)
    # white flash on each scene start
    if lt < 0.18:  # scene start flash
        flash = Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - lt / 0.18))))
        img.alpha_composite(flash)
    return img.convert("RGB")

if __name__ == "__main__":
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), SPEC["video_only"]], stdin=subprocess.PIPE)
    for i in range(int(round(TOTAL * FPS))):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    print("frames done")
