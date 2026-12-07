"""Draws all the meow & meow artwork: server icon, welcome banner, emojis and stickers.

Everything is drawn at 3-4x size and scaled down, so edges come out smooth.
Run:  .venv\\Scripts\\python art.py   ->  writes PNGs into ./assets
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).parent / "assets"

INK = (61, 43, 43, 255)
WHITE = (255, 255, 255, 255)
PINK = (242, 128, 152, 255)
RED = (232, 72, 95, 255)
YELLOW = (255, 210, 90, 255)
BLUE = (110, 190, 238, 255)
BLUSH = (247, 110, 140, 90)
COATS = {
    "orange": dict(fur=(246, 167, 91, 255), stripe=(222, 118, 52, 255),
                   muzzle=(255, 234, 212, 255), ear=(247, 168, 184, 255)),
    "grey": dict(fur=(170, 182, 198, 255), stripe=(118, 131, 152, 255),
                 muzzle=(236, 240, 246, 255), ear=(247, 168, 184, 255)),
}


def font(size):
    for name in ("seguibl.ttf", "ariblk.ttf", "segoeuib.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def canvas(w, h=None):
    return Image.new("RGBA", (w, h or w), (0, 0, 0, 0))


# ---------------------------------------------------------------- small shapes

def star(d, x, y, r, fill, outline=None, w=0, inner=0.45):
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * inner
        a = math.radians(-90 + i * 36)
        pts.append((x + math.cos(a) * rad, y + math.sin(a) * rad))
    d.polygon(pts, fill=fill, outline=outline, width=w)


def burst(d, x, y, r, w):
    """A 'high five!' impact star with little rays."""
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        d.line([(x + math.cos(a) * r * 1.3, y + math.sin(a) * r * 1.3),
                (x + math.cos(a) * r * 1.75, y + math.sin(a) * r * 1.75)], fill=YELLOW, width=int(w * 1.4))
    star(d, x, y, r, YELLOW, INK, w)


def raised_paw(d, x, y, r, coat, w):
    d.ellipse([x - r, y - r * 0.95, x + r, y + r * 0.95], fill=COATS[coat]["fur"], outline=INK, width=w)
    for k in (-1, 0, 1):
        d.line([x + k * r * 0.38, y - r * 0.9, x + k * r * 0.38, y - r * 0.45], fill=INK, width=max(2, int(w * 0.8)))


def sparkle(d, x, y, s, fill=WHITE):
    k = s * 0.22
    d.polygon([(x, y - s), (x + k, y - k), (x + s, y), (x + k, y + k),
               (x, y + s), (x - k, y + k), (x - s, y), (x - k, y - k)], fill=fill)


def zzz(d, x, y, s):
    """Three z's rising up and to the right; (x, y) is the baseline of the biggest one."""
    for i, k in enumerate((1.0, 0.75, 0.55)):
        f = font(int(s * k))
        d.text((x + i * s * 0.6, y - i * s * 0.62), "z", font=f, fill=INK, anchor="ls",
               stroke_width=max(2, int(s * 0.07)), stroke_fill=WHITE)


def moon(img, cx, cy, r, w):
    def crescent(grow):
        m = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(m)
        md.ellipse([cx - r - grow, cy - r - grow, cx + r + grow, cy + r + grow], fill=255)
        bx, by, br = cx + r * 0.45, cy - r * 0.35, r * 0.85 - grow
        md.ellipse([bx - br, by - br, bx + br, by + br], fill=0)
        return m
    for grow, col in ((w, INK), (0, YELLOW)):
        img.paste(Image.new("RGBA", img.size, col), (0, 0), crescent(grow))


def lightbulb(d, x, y, r, w):
    for a in range(-150, -20, 26):
        t = math.radians(a)
        d.line([(x + math.cos(t) * r * 1.35, y + math.sin(t) * r * 1.35),
                (x + math.cos(t) * r * 1.75, y + math.sin(t) * r * 1.75)], fill=YELLOW, width=int(w * 1.3))
    d.rectangle([x - r * 0.42, y + r * 0.7, x + r * 0.42, y + r * 1.25], fill=(170, 170, 185, 255), outline=INK, width=w)
    d.line([x - r * 0.42, y + r * 0.97, x + r * 0.42, y + r * 0.97], fill=INK, width=max(1, w // 2))
    d.ellipse([x - r, y - r, x + r, y + r * 0.95], fill=YELLOW, outline=INK, width=w)
    d.arc([x - r * 0.6, y - r * 0.6, x + r * 0.2, y + r * 0.2], 180, 260, fill=WHITE, width=w)


def party_hat(d, cx, cy, R, w):
    base_y = cy - 0.7 * R
    apex = (cx + 0.1 * R, cy - 1.5 * R)
    d.polygon([(cx - 0.3 * R, base_y), (cx + 0.32 * R, base_y), apex], fill=(125, 196, 255, 255), outline=INK, width=w)
    for t in (0.35, 0.65):
        px = cx - 0.3 * R + (apex[0] - cx + 0.3 * R) * t + 0.12 * R * (1 - t)
        py = base_y + (apex[1] - base_y) * t
        d.ellipse([px - 0.05 * R, py - 0.05 * R, px + 0.05 * R, py + 0.05 * R], fill=YELLOW)
    d.ellipse([apex[0] - 0.1 * R, apex[1] - 0.1 * R, apex[0] + 0.1 * R, apex[1] + 0.1 * R], fill=PINK, outline=INK, width=w)


def confetti(d, box, n, seed, size):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        col = rnd.choice([PINK, YELLOW, BLUE, (140, 220, 160, 255), (190, 150, 240, 255)])
        a = rnd.uniform(0, math.pi)
        dx, dy = math.cos(a) * size, math.sin(a) * size
        d.line([x - dx, y - dy, x + dx, y + dy], fill=col, width=int(size * 0.7))


# ---------------------------------------------------------------- the cat

def cat(img, cx, cy, R, coat="orange", face="normal", tilt=0, whiskers=True):
    """Draws a chubby cat head centred on (cx, cy); R is half the head width."""
    layer = canvas(*img.size)
    d = ImageDraw.Draw(layer)
    c = COATS[coat]
    w = max(2, round(R * 0.07))

    def P(x, y):
        return (cx + x * R, cy + y * R)

    def box(x0, y0, x1, y1):
        return [*P(x0, y0), *P(x1, y1)]

    for s in (-1, 1):
        d.polygon([P(s * 0.95, -0.2), P(s * 0.8, -1.12), P(s * 0.15, -0.72)], fill=c["fur"], outline=INK, width=w)
        d.polygon([P(s * 0.79, -0.37), P(s * 0.74, -0.9), P(s * 0.37, -0.65)], fill=c["ear"])
    head = box(-1, -0.86, 1, 0.8)
    d.ellipse(head, fill=c["fur"])
    d.polygon([P(-0.07, -0.85), P(0.07, -0.85), P(0, -0.55)], fill=c["stripe"])
    for s in (-1, 1):
        d.polygon([P(s * 0.17, -0.81), P(s * 0.29, -0.78), P(s * 0.2, -0.56)], fill=c["stripe"])
        d.polygon([P(s * 0.99, -0.05), P(s * 0.97, 0.12), P(s * 0.74, 0.03)], fill=c["stripe"])
    d.ellipse(box(-0.42, 0.04, 0.42, 0.58), fill=c["muzzle"])
    d.ellipse(head, outline=INK, width=w)

    blush = canvas(*img.size)
    bd = ImageDraw.Draw(blush)
    for s in (-1, 1):
        bd.ellipse(box(s * 0.62 - 0.14, 0.15, s * 0.62 + 0.14, 0.31), fill=BLUSH)
    layer.alpha_composite(blush)
    d = ImageDraw.Draw(layer)

    if whiskers:
        for s in (-1, 1):
            for k, (y0, y1) in enumerate(((0.2, 0.1), (0.28, 0.28), (0.36, 0.46))):
                d.line([P(s * 0.62, y0), P(s * 1.1, y1)], fill=INK, width=max(1, int(w * 0.5)))

    eye_y = -0.08
    eyes = [(cx + s * 0.4 * R, cy + eye_y * R) for s in (-1, 1)]

    def oval_eyes(scale=1.0):
        for x, y in eyes:
            ew, eh = 0.11 * R * scale, 0.14 * R * scale
            d.ellipse([x - ew, y - eh, x + ew, y + eh], fill=INK)
            d.ellipse([x - 0.065 * R * scale, y - 0.1 * R * scale, x + 0.005 * R * scale, y - 0.03 * R * scale], fill=WHITE)
            d.ellipse([x + 0.02 * R * scale, y + 0.03 * R * scale, x + 0.06 * R * scale, y + 0.07 * R * scale], fill=WHITE)

    def happy_eyes():
        for x, y in eyes:
            d.arc([x - 0.14 * R, y - 0.06 * R, x + 0.14 * R, y + 0.18 * R], 200, 340, fill=INK, width=int(w * 1.3))

    def closed_eyes():
        for x, y in eyes:
            d.arc([x - 0.14 * R, y - 0.14 * R, x + 0.14 * R, y + 0.08 * R], 20, 160, fill=INK, width=int(w * 1.2))

    def nose():
        d.polygon([P(-0.08, 0.12), P(0.08, 0.12), P(0, 0.21)], fill=PINK)

    def w_mouth():
        d.arc(box(-0.17, 0.12, 0, 0.3), 0, 180, fill=INK, width=w)
        d.arc(box(0, 0.12, 0.17, 0.3), 0, 180, fill=INK, width=w)

    def frown():
        d.arc(box(-0.12, 0.27, 0.12, 0.43), 200, 340, fill=INK, width=w)

    if face == "normal":
        oval_eyes(); nose(); w_mouth()
    elif face == "happy":
        happy_eyes(); nose(); w_mouth()
    elif face == "sleepy":
        closed_eyes(); nose(); w_mouth()
    elif face == "stars":  # star-struck "wow!"
        for x, y in eyes:
            star(d, x, y - 0.02 * R, 0.17 * R, YELLOW, INK, max(1, int(w * 0.7)))
        nose()
        d.chord(box(-0.13, 0.14, 0.13, 0.4), 0, 180, fill=INK)
        d.chord(box(-0.06, 0.29, 0.06, 0.4), 180, 360, fill=PINK)
    elif face == "shock":
        for x, y in eyes:
            d.ellipse([x - 0.15 * R, y - 0.15 * R, x + 0.15 * R, y + 0.15 * R], fill=WHITE, outline=INK, width=w)
            d.ellipse([x - 0.05 * R, y - 0.05 * R, x + 0.05 * R, y + 0.05 * R], fill=INK)
        nose()
        d.ellipse(box(-0.07, 0.25, 0.07, 0.4), fill=INK)
    elif face == "angry":
        oval_eyes(0.85)
        for s, (x, y) in zip((-1, 1), eyes):
            d.line([x + s * 0.18 * R, y - 0.32 * R, x - s * 0.12 * R, y - 0.16 * R], fill=INK, width=int(w * 1.3))
        nose(); frown()
    elif face == "cry":
        oval_eyes()
        for x, y in eyes:
            tx, ty = x + 0.02 * R, y + 0.3 * R
            d.polygon([(tx - 0.055 * R, ty), (tx + 0.055 * R, ty), (tx, ty - 0.13 * R)], fill=BLUE)
            d.ellipse([tx - 0.06 * R, ty - 0.05 * R, tx + 0.06 * R, ty + 0.08 * R], fill=BLUE)
        nose(); frown()
    elif face == "cool":
        nose(); w_mouth()
        for x, y in eyes:
            d.rounded_rectangle([x - 0.23 * R, y - 0.15 * R, x + 0.23 * R, y + 0.13 * R], radius=0.08 * R, fill=(35, 32, 42, 255))
            d.line([x - 0.12 * R, y - 0.06 * R, x - 0.02 * R, y - 0.1 * R], fill=WHITE, width=max(1, w // 2))
        d.line([P(-0.17, -0.13), P(0.17, -0.13)], fill=(35, 32, 42, 255), width=w)
        for s in (-1, 1):
            d.line([P(s * 0.63, -0.12), P(s * 0.92, -0.2)], fill=(35, 32, 42, 255), width=w)
    elif face == "nerd":
        oval_eyes(0.9)
        for x, y in eyes:
            d.ellipse([x - 0.22 * R, y - 0.22 * R, x + 0.22 * R, y + 0.22 * R], outline=INK, width=w)
        d.arc(box(-0.18, -0.2, 0.18, 0.02), 200, 340, fill=INK, width=w)
        nose(); w_mouth()
        d.rectangle(box(-0.045, 0.24, 0.045, 0.34), fill=WHITE, outline=INK, width=max(1, w // 2))
    elif face == "sus":
        oval_eyes()
        for x, y in eyes:
            d.rectangle([x - 0.14 * R, y - 0.18 * R, x + 0.14 * R, y - 0.01 * R], fill=c["fur"])
            d.line([x - 0.15 * R, y - 0.01 * R, x + 0.15 * R, y - 0.01 * R], fill=INK, width=int(w * 1.2))
        nose()
        d.line([P(-0.02, 0.32), P(0.15, 0.28)], fill=INK, width=w)
    elif face == "blep":
        happy_eyes(); nose()
        d.ellipse(box(-0.07, 0.2, 0.07, 0.4), fill=PINK, outline=INK, width=max(1, int(w * 0.6)))
        d.line([P(0, 0.27), P(0, 0.35)], fill=(205, 90, 115, 255), width=max(1, w // 2))
        w_mouth()
    elif face == "party":
        happy_eyes(); nose()
        d.chord(box(-0.14, 0.12, 0.14, 0.42), 0, 180, fill=INK)
        d.chord(box(-0.07, 0.3, 0.07, 0.42), 180, 360, fill=PINK)
        party_hat(d, cx, cy, R, w)
    elif face == "idea":
        oval_eyes(); nose(); w_mouth()
        lightbulb(d, cx, cy - 1.28 * R, 0.24 * R, w)

    if tilt:
        layer = layer.rotate(tilt, center=(cx, cy), resample=Image.BICUBIC)
    img.alpha_composite(layer)


# ---------------------------------------------------------------- other emojis

def paw(img, cx, cy, s):
    d = ImageDraw.Draw(img)
    fill, w = (247, 160, 182, 255), max(2, int(s * 0.06))
    shapes = [(cx, cy + s * 0.25, s * 0.55, s * 0.45)]
    for ang, dist, r in ((-62, 0.78, 0.2), (-22, 0.88, 0.22), (22, 0.88, 0.22), (62, 0.78, 0.2)):
        t = math.radians(ang - 90)
        shapes.append((cx + math.cos(t) * s * dist, cy + s * 0.15 + math.sin(t) * s * dist, s * r, s * r * 1.25))
    for grow, col in ((w, INK), (0, fill)):
        for x, y, rx, ry in shapes:
            d.ellipse([x - rx - grow, y - ry - grow, x + rx + grow, y + ry + grow], fill=col)


def fish(img, cx, cy, s):
    layer = canvas(*img.size)
    d = ImageDraw.Draw(layer)
    w = max(2, int(s * 0.06))
    d.polygon([(cx - s * 0.75, cy), (cx - s * 1.15, cy - s * 0.45), (cx - s * 1.1, cy + s * 0.45)], fill=BLUE, outline=INK, width=w)
    d.ellipse([cx - s * 0.9, cy - s * 0.5, cx + s * 0.9, cy + s * 0.5], fill=BLUE, outline=INK, width=w)
    for i in range(3):
        x = cx - s * 0.35 + i * s * 0.25
        d.arc([x - s * 0.15, cy - s * 0.2, x + s * 0.15, cy + s * 0.2], 300, 60, fill=(70, 150, 210, 255), width=w)
    d.arc([cx + s * 0.2, cy - s * 0.3, cx + s * 0.5, cy + s * 0.3], 120, 240, fill=INK, width=w)
    d.ellipse([cx + s * 0.5, cy - s * 0.2, cx + s * 0.7, cy], fill=INK)
    d.ellipse([cx + s * 0.55, cy - s * 0.17, cx + s * 0.61, cy - s * 0.11], fill=WHITE)
    img.alpha_composite(layer.rotate(18, center=(cx, cy), resample=Image.BICUBIC))


def yarn(img, cx, cy, r):
    d = ImageDraw.Draw(img)
    w = max(2, int(r * 0.06))
    d.line([(cx + r * 0.6, cy + r * 0.75), (cx + r * 1.0, cy + r * 1.05), (cx + r * 0.7, cy + r * 1.25)],
           fill=(190, 78, 130, 255), width=w * 2, joint="curve")
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(236, 122, 172, 255), outline=INK, width=w)
    for off in (-0.55, -0.15, 0.25, 0.65):
        d.arc([cx - r * 1.6 + off * r, cy - r * 1.3, cx + r * 0.4 + off * r, cy + r * 1.3], -50, 50, fill=(190, 78, 130, 255), width=w)
    d.arc([cx - r * 0.9, cy - r * 0.2, cx + r * 0.9, cy + r * 1.5], 200, 340, fill=(190, 78, 130, 255), width=w)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=w)


# ---------------------------------------------------------------- finishing

def white_border(img, px):
    """Adds a sticker-style white outline so art stays readable on dark mode."""
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(px / 2))
    a = a.point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.GaussianBlur(1.5))
    base = Image.new("RGBA", img.size, WHITE)
    base.putalpha(a)
    base.alpha_composite(img)
    return base


def finish(img, size, path, border=0):
    if border:
        img = white_border(img, border)
    img.resize((size, size) if isinstance(size, int) else size, Image.LANCZOS).save(path, optimize=True)


def gradient(w, h, top, bottom):
    g = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    return g


EMOJIS = {
    "meow_happy": ("orange", "happy"), "meow_stars": ("grey", "stars"), "meow_sleepy": ("orange", "sleepy"),
    "meow_nerd": ("grey", "nerd"), "meow_idea": ("orange", "idea"), "meow_cool": ("grey", "cool"),
    "meow_angry": ("orange", "angry"), "meow_cry": ("grey", "cry"), "meow_shock": ("orange", "shock"),
    "meow_sus": ("grey", "sus"), "meow_party": ("orange", "party"), "meow_blep": ("grey", "blep"),
}


def make_emojis():
    (OUT / "emojis").mkdir(parents=True, exist_ok=True)
    for name, (coat, face) in EMOJIS.items():
        img = canvas(512)
        if face in ("idea", "party"):
            cat(img, 256, 318, 158, coat, face)
        elif face == "sleepy":
            cat(img, 222, 318, 152, coat, face)
            zzz(ImageDraw.Draw(img), 372, 170, 96)
        else:
            cat(img, 256, 290, 172, coat, face)
        finish(img, 128, OUT / "emojis" / f"{name}.png", border=22)
    for name, fn in (("paw", lambda i: paw(i, 256, 270, 190)), ("fish", lambda i: fish(i, 270, 256, 175)),
                     ("yarn", lambda i: yarn(i, 236, 226, 165))):
        img = canvas(512)
        fn(img)
        finish(img, 128, OUT / "emojis" / f"{name}.png", border=22)


def make_icon():
    """Two buddies side by side, bumping paws."""
    S = 1024
    img = gradient(S, S, (255, 220, 168), (158, 212, 250))
    glow = canvas(S)
    ImageDraw.Draw(glow).ellipse([140, 160, 884, 904], fill=(255, 255, 255, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(img)
    for x, y, s in ((210, 250, 32), (815, 240, 28), (150, 690, 22), (880, 700, 26), (512, 270, 24)):
        sparkle(d, x, y, s)
    pair = canvas(S)
    cat(pair, 300, 555, 185, "orange", "happy")
    cat(pair, 724, 555, 185, "grey", "blep")
    pd = ImageDraw.Draw(pair)
    for (x0, y0, x1, y1), coat in (((420, 900, 470, 742), "orange"), ((604, 900, 554, 742), "grey")):
        pd.line([(x0, y0), (x1, y1)], fill=INK, width=84)  # forearms reaching in from below
        pd.line([(x0, y0), (x1, y1)], fill=COATS[coat]["fur"], width=60)
    raised_paw(pd, 466, 730, 50, "orange", 13)
    raised_paw(pd, 558, 730, 50, "grey", 13)
    img.alpha_composite(white_border(pair, 26))
    burst(ImageDraw.Draw(img), 512, 628, 40, 9)
    finish(img, 512, OUT / "icon.png")


def make_banner():
    W, H = 2400, 960
    img = gradient(W, H, (255, 226, 186), (170, 216, 250))
    faint = canvas(W, H)
    rnd = random.Random(7)
    for _ in range(26):
        p = canvas(240)
        paw(p, 120, 120, 70)
        p.putalpha(p.getchannel("A").point(lambda v: v * 45 // 255))
        p = p.rotate(rnd.uniform(-40, 40), resample=Image.BICUBIC)
        faint.alpha_composite(p, (rnd.randint(-40, W - 200), rnd.randint(-40, H - 200)))
    img.alpha_composite(faint)

    cats = canvas(W, H)
    cat(cats, 330, 862, 240, "orange", "happy", tilt=6)
    cat(cats, 2070, 862, 240, "grey", "blep", tilt=-6)
    d = ImageDraw.Draw(cats)
    for cx, coat in ((330, "orange"), (2070, "grey")):
        for s in (-1, 1):
            x = cx + s * 215
            d.ellipse([x - 80, 885, x + 80, 1020], fill=COATS[coat]["fur"], outline=INK, width=16)
            for k in (-1, 1):
                d.line([x + k * 28, 893, x + k * 28, 930], fill=INK, width=11)
    img.alpha_composite(white_border(cats, 24))

    d = ImageDraw.Draw(img)
    title, sub = "meow & meow", "projects  ·  papers  ·  brainstorms  ·  zoomies"
    tf, sf = font(250), font(76)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2 + 10, 120 + 12), title, font=tf, fill=(90, 130, 180, 140))
    d.text(((W - tw) / 2, 120), title, font=tf, fill=WHITE, stroke_width=16, stroke_fill=INK)
    sw = d.textlength(sub, font=sf)
    d.text(((W - sw) / 2, 470), sub, font=sf, fill=INK)
    for x, y, s in ((420, 180, 40), (1980, 150, 50), (1180, 640, 30), (820, 560, 24), (1580, 590, 26)):
        sparkle(d, x, y, s)
    raised_paw(d, 1141, 830, 66, "orange", 14)  # a high five in the middle
    raised_paw(d, 1259, 830, 66, "grey", 14)
    burst(d, 1200, 700, 44, 9)
    finish(img, (1200, 480), OUT / "banner.png")


STICKERS = {
    "paper_time": ("Paper Time", "📚", "A nerdy cat reading a research paper"),
    "big_brain": ("Big Brain", "💡", "A cat that just had a great idea"),
    "nap_time": ("Nap Time", "😴", "A sleepy cat taking a nap"),
    "ship_it": ("Ship It", "🎉", "A party cat celebrating a finished project"),
    "meow": ("Meow!", "🐱", "A happy cat saying meow"),
}


def make_stickers():
    (OUT / "stickers").mkdir(parents=True, exist_ok=True)
    S = 960

    img = canvas(S)
    cat(img, 480, 400, 300, "grey", "nerd")
    d = ImageDraw.Draw(img)
    sheet = canvas(S)
    sd = ImageDraw.Draw(sheet)
    sd.rounded_rectangle([230, 590, 730, 930], radius=24, fill=WHITE, outline=INK, width=18)
    sd.rectangle([290, 640, 560, 672], fill=(90, 90, 110, 255))
    for i, ln in enumerate((380, 340, 360, 300, 370)):
        sd.rectangle([290, 705 + i * 42, 290 + ln, 719 + i * 42], fill=(185, 185, 200, 255))
    img.alpha_composite(sheet.rotate(-6, center=(480, 760), resample=Image.BICUBIC))
    for x in (250, 710):
        d.ellipse([x - 70, 570, x + 70, 680], fill=COATS["grey"]["fur"], outline=INK, width=18)
    finish(img, 320, OUT / "stickers" / "paper_time.png", border=30)

    img = canvas(S)
    cat(img, 480, 590, 285, "orange", "idea")
    d = ImageDraw.Draw(img)
    for x, y, s in ((170, 230, 55), (800, 260, 45), (130, 500, 30), (840, 520, 35)):
        sparkle(d, x, y, s, YELLOW)
    finish(img, 320, OUT / "stickers" / "big_brain.png", border=30)

    img = canvas(S)
    moon(img, 170, 170, 105, 16)
    cat(img, 450, 610, 270, "orange", "sleepy")
    zzz(ImageDraw.Draw(img), 690, 300, 130)
    finish(img, 320, OUT / "stickers" / "nap_time.png", border=30)

    img = canvas(S)
    d = ImageDraw.Draw(img)
    confetti(d, (60, 60, 900, 900), 60, 3, 26)
    cat(img, 480, 590, 285, "grey", "party")
    finish(img, 320, OUT / "stickers" / "ship_it.png", border=30)

    speech_sticker("meow!", OUT / "stickers" / "meow.png")


# ---------------------------------------------------------------- any word as a sticker / emoji

def fit_font(d, text, max_w, start):
    size = start
    while size > 24 and d.textlength(text, font=font(size)) > max_w:
        size -= 4
    return font(size)


def speech_sticker(text, path, coat="orange", face="happy"):
    """A cat saying `text` in a speech bubble (320x320 sticker)."""
    img = canvas(960)
    cat(img, 360, 600, 270, coat, face)
    d = ImageDraw.Draw(img)
    d.polygon([(570, 270), (660, 270), (500, 400)], fill=WHITE, outline=INK, width=16)
    d.rounded_rectangle([470, 60, 940, 290], radius=80, fill=WHITE, outline=INK, width=16)
    d.polygon([(582, 282), (648, 282), (520, 380)], fill=WHITE)
    d.text((705, 178), text, font=fit_font(d, text, 400, 108), fill=INK, anchor="mm")
    finish(img, 320, path, border=30)


def word_emoji(text, path, coat="orange"):
    """`text` as chunky letters with cat ears on top (128x128 emoji). Longer single words
    are stacked on two lines ("Mu" / "mu") so the letters stay big enough to read."""
    img = canvas(512)
    d = ImageDraw.Draw(img)
    half = (len(text) + 1) // 2
    lines = [text[:half], text[half:]] if len(text) > 3 and " " not in text else [text]
    f = fit_font(d, max(lines, key=len), 440, 250 if len(lines) == 2 else 230)
    ys = (190, 375) if len(lines) == 2 else (290,)
    left, top, right, _ = d.textbbox((256, ys[0]), lines[0], font=f, anchor="mm")
    for side in (-1, 1):  # cat ears peeking over the first line
        x = 256 + side * (right - left) * 0.3
        ear = [(x - side * 70, top + 40), (x - side * 10, top - 95), (x + side * 60, top + 30)]
        d.polygon(ear, fill=COATS[coat]["fur"], outline=INK, width=16)
        cx, cy = sum(p[0] for p in ear) / 3, sum(p[1] for p in ear) / 3 + 10
        d.polygon([(cx + (px - cx) * 0.5, cy + (py - cy) * 0.5) for px, py in ear], fill=COATS[coat]["ear"])
    for line, y in zip(lines, ys):
        d.text((256, y), line, font=f, anchor="mm", fill=COATS[coat]["fur"], stroke_width=18, stroke_fill=INK)
    finish(img, 128, path, border=22)


if __name__ == "__main__":
    import sys
    if "--text" in sys.argv:  # python art.py --text "Mumu" [--grey]
        word = sys.argv[sys.argv.index("--text") + 1]
        coat = "grey" if "--grey" in sys.argv else "orange"
        slug = "".join(ch for ch in word.lower() if ch.isalnum()) or "word"
        (OUT / "custom").mkdir(parents=True, exist_ok=True)
        speech_sticker(word, OUT / "custom" / f"{slug}_sticker.png", coat)
        word_emoji(word, OUT / "custom" / f"{slug}_emoji.png", coat)
        print("made", OUT / "custom" / f"{slug}_sticker.png", "and", OUT / "custom" / f"{slug}_emoji.png")
    else:
        OUT.mkdir(exist_ok=True)
        make_emojis()
        make_icon()
        make_banner()
        make_stickers()
        print("art written to", OUT)
