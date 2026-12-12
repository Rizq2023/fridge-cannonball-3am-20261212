#!/usr/bin/env python3
"""One fridge picture: a strawberry cannonballs into whipped cream at 3 a.m.

Everything is drawn with Pillow primitives on a supersampled canvas and
shrunk to 1024x1024, so the single gag stays readable at thumbnail size:
red berry mid-air, white splash crown, chocolate cake catching the spray.
No words anywhere; the food tells the story.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S
OUT = os.environ.get("ENTRY_OUT", "/output/entry.png")

INK = (24, 28, 44)
CREAM = (255, 250, 238)
CREAM_SH = (232, 222, 198)


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def poly(d, pts, fill, outline=None, width=0):
    d.polygon([P(x, y) for x, y in pts], fill=fill)
    if outline and width:
        d.line([P(x, y) for x, y in pts] + [P(*pts[0])],
               fill=outline, width=width * S, joint="curve")


def line(d, pts, fill, width):
    d.line([P(x, y) for x, y in pts], fill=fill, width=width * S, joint="curve")


def ell(d, x0, y0, x1, y1, fill, outline=None, width=0):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=width * S if width else 1)


def face(d, cx, cy, mood, scale=1.0):
    """Two eyes and a mouth; mood picks the expression."""
    e = 26 * scale
    if mood == "bliss":                       # squeezed shut, diving
        for sx in (-1, 1):
            line(d, [(cx + sx * e - 14 * scale, cy), (cx + sx * e, cy + 9 * scale),
                     (cx + sx * e + 14 * scale, cy)], INK, max(3, int(6 * scale)))
        ell(d, cx - 13 * scale, cy + 22 * scale, cx + 13 * scale, cy + 52 * scale, (120, 20, 30))
        ell(d, cx - 8 * scale, cy + 38 * scale, cx + 8 * scale, cy + 50 * scale, (235, 110, 120))
    elif mood == "shock":
        for sx in (-1, 1):
            ell(d, cx + sx * e - 13 * scale, cy - 14 * scale,
                cx + sx * e + 13 * scale, cy + 14 * scale, (255, 255, 255), INK, 3)
            ell(d, cx + sx * e - 5 * scale, cy - 5 * scale,
                cx + sx * e + 5 * scale, cy + 7 * scale, INK)
        ell(d, cx - 10 * scale, cy + 24 * scale, cx + 10 * scale, cy + 50 * scale, INK)
    elif mood == "annoyed":
        for sx in (-1, 1):
            ell(d, cx + sx * e - 6 * scale, cy - 4 * scale,
                cx + sx * e + 6 * scale, cy + 10 * scale, INK)
            line(d, [(cx + sx * e - 16 * scale, cy - 20 * scale + (6 if sx < 0 else 0)),
                     (cx + sx * e + 16 * scale, cy - 12 * scale - (6 if sx < 0 else 0))],
                 INK, max(3, int(6 * scale)))
        line(d, [(cx - 20 * scale, cy + 44 * scale), (cx - 6 * scale, cy + 34 * scale),
                 (cx + 8 * scale, cy + 44 * scale), (cx + 20 * scale, cy + 34 * scale)],
             INK, max(3, int(5 * scale)))


def backdrop(d, img):
    # dark fridge interior, lighter toward the bulb
    for y in range(0, 1024, 4):
        t = y / 1024
        c = (int(16 + 26 * (1 - t)), int(34 + 44 * (1 - t)), int(58 + 52 * (1 - t)))
        d.rectangle(box(0, y, 1024, y + 4), fill=c)
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(512 - 460, -330, 512 + 460, 430), fill=150)
    glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
    warm = Image.new("RGB", (W, H), (255, 214, 130))
    img.paste(Image.composite(warm, img, glow.point(lambda v: v // 3)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # fridge walls + door seal
    d.rectangle(box(28, 28, 996, 996), outline=(120, 170, 190), width=10 * S)
    d.rectangle(box(52, 52, 972, 972), outline=(52, 92, 116), width=5 * S)
    # bulb
    ell(d, 482, 58, 542, 118, (255, 226, 150), (255, 190, 90), 4)
    d.rectangle(box(500, 44, 524, 62), fill=(150, 160, 170))
    # shelves (glass, catching the light)
    for sy in (318, 884):
        d.rectangle(box(56, sy, 968, sy + 14), fill=(140, 190, 205, 150))
        d.rectangle(box(56, sy, 968, sy + 4), fill=(220, 245, 250, 200))
    return d


def background_food(d):
    """Dim, big silhouettes so the fridge reads instantly, never competing."""
    # pickle jar, top right
    d.rounded_rectangle(box(842, 168, 946, 318), radius=18 * S,
                        fill=(70, 110, 80, 210), outline=(30, 60, 44), width=4 * S)
    d.rectangle(box(838, 146, 950, 172), fill=(196, 60, 60))
    for px in (868, 902):
        ell(d, px, 196, px + 30, 300, (96, 150, 84))
    # cheese wedge, bottom left behind the milk
    poly(d, [(64, 884), (64, 770), (216, 884)], (240, 190, 70), (160, 110, 30), 4)
    for hx, hy, r in ((104, 842, 17), (150, 862, 12), (92, 806, 10)):
        ell(d, hx - r, hy - r, hx + r, hy + r, (214, 158, 48))
    # leftover spaghetti tub, top left corner
    d.rounded_rectangle(box(74, 196, 238, 318), radius=14 * S,
                        fill=(196, 210, 218, 200), outline=(90, 120, 135), width=4 * S)
    for i in range(6):
        x = 96 + i * 22
        line(d, [(x, 238), (x + 12, 218), (x + 22, 240)], (240, 205, 120), 7)
    ell(d, 128, 214, 172, 252, (168, 62, 48))          # one meatball on top


def egg_spectators(d):
    """Three eggs in their carton on the top shelf, mouths open."""
    d.rounded_rectangle(box(646, 268, 826, 322), radius=10 * S,
                        fill=(176, 150, 116), outline=(120, 96, 66), width=4 * S)
    for i, cx in enumerate((682, 736, 790)):
        ell(d, cx - 27, 196 + (i % 2) * 8, cx + 27, 282, (252, 246, 232), (190, 170, 140), 3)
        face(d, cx, 232 + (i % 2) * 8, "shock", 0.42)


def diving_board(d):
    """A carrot laid across the shelf edge is the springboard."""
    poly(d, [(120, 268), (448, 322), (448, 348), (128, 306)],
         (242, 126, 44), (170, 76, 22), 5)
    for t in (0.25, 0.45, 0.65, 0.85):                 # carrot rings
        x = 120 + 328 * t
        y = 268 + 62 * t
        line(d, [(x, y + 4), (x - 6, y + 30)], (200, 92, 30), 6)
    for a in (-38, -14, 12):                           # leafy top
        line(d, [(126, 284), (126 + a, 226 - abs(a))], (74, 168, 84), 11)
    # the olive is next in line, holding its nose
    ell(d, 196, 196, 262, 272, (110, 160, 70), (64, 104, 40), 4)
    ell(d, 218, 206, 240, 228, (206, 84, 70))          # pimento
    face(d, 229, 238, "shock", 0.45)
    line(d, [(206, 256), (186, 282)], (64, 104, 40), 8)
    line(d, [(252, 256), (272, 282)], (64, 104, 40), 8)


def strawberry(d):
    """The star: huge, mid-cannonball, arms up, totally committed."""
    cx, cy = 566, 372
    # short speed lines trailing up-left toward the board
    for dx, dy, ln in ((-196, -96, 64), (-216, -34, 78), (-208, 30, 62)):
        line(d, [(cx + dx, cy + dy), (cx + dx - ln * 0.72, cy + dy - ln * 0.7)],
             (190, 230, 245), 9)
    # arms flung up, little legs tucked
    line(d, [(cx - 96, cy - 30), (cx - 168, cy - 128)], (196, 34, 52), 26)
    line(d, [(cx + 96, cy - 30), (cx + 172, cy - 118)], (196, 34, 52), 26)
    ell(d, cx - 188, cy - 152, cx - 146, cy - 110, (228, 52, 72), INK, 4)
    ell(d, cx + 152, cy - 142, cx + 194, cy - 100, (228, 52, 72), INK, 4)
    line(d, [(cx - 66, cy + 104), (cx - 116, cy + 138)], (196, 34, 52), 24)
    line(d, [(cx + 66, cy + 104), (cx + 118, cy + 132)], (196, 34, 52), 24)
    # body: round top tapering to a point, built from two shapes
    ell(d, cx - 138, cy - 138, cx + 138, cy + 96, (228, 52, 72), INK, 6)
    poly(d, [(cx - 122, cy + 30), (cx + 122, cy + 30), (cx + 44, cy + 140), (cx, cy + 162), (cx - 44, cy + 140)],
         (228, 52, 72))
    line(d, [(cx - 122, cy + 30), (cx - 44, cy + 140), (cx, cy + 162), (cx + 44, cy + 140), (cx + 122, cy + 30)], INK, 6)
    ell(d, cx - 96, cy - 118, cx - 30, cy - 52, (248, 120, 132))   # shine
    for row in range(7):                               # seed grid, off the face
        y = cy - 104 + row * 36
        spread = 104 - max(0, row - 4) * 26
        for col in range(-3, 4):
            x = cx + col * 34 + (17 if row % 2 else 0)
            if abs(x - cx) > spread or (abs(x - cx) < 80 and -50 < y - cy < 64):
                continue
            ell(d, x - 5, y - 8, x + 5, y + 8, (255, 214, 170))
    # leafy hair + stem
    for dx, dy in ((-92, -104), (-46, -132), (0, -140), (46, -132), (92, -104)):
        poly(d, [(cx + dx - 30, cy + dy + 34), (cx + dx, cy + dy - 26),
                 (cx + dx + 30, cy + dy + 34)], (64, 168, 84), (36, 110, 52), 4)
    line(d, [(cx, cy - 148), (cx + 16, cy - 192)], (52, 140, 70), 13)
    face(d, cx, cy - 6, "bliss", 1.25)
    ell(d, cx - 104, cy + 26, cx - 58, cy + 58, (246, 130, 140))   # cheeks
    ell(d, cx + 58, cy + 26, cx + 104, cy + 58, (246, 130, 140))


def cream_bowl(d):
    """The pool: a mixing bowl of whipped cream, splash already flying."""
    # rounded splash crown: overlapping blobs, tallest in the middle
    for x, y, r in ((300, 652, 48), (360, 580, 56), (428, 538, 60),
                    (500, 520, 64), (572, 538, 60), (640, 582, 54),
                    (692, 654, 46)):
        ell(d, x - r, y - r, x + r, y + r, CREAM, CREAM_SH, 4)
    for x, y, r in ((356, 500, 18), (500, 436, 22), (642, 504, 17),
                    (262, 580, 13), (736, 588, 14)):
        ell(d, x - r, y - r, x + r, y + r, CREAM, CREAM_SH, 4)
    # bowl body: a true half-ellipse chord, rim at y=692, base near shelf
    pts = []
    for i in range(41):
        a = math.pi * i / 40
        pts.append((496 + 272 * math.cos(a), 692 + 196 * math.sin(a)))
    poly(d, pts, (64, 140, 190), INK, 6)
    for i in range(5):
        x = 330 + i * 84
        line(d, [(x, 742), (x - 12, 818)], (44, 108, 152), 12)
    ell(d, 224, 652, 768, 726, CREAM, CREAM_SH, 5)     # cream surface
    ell(d, 320, 668, 460, 702, (255, 255, 250))
    ell(d, 540, 670, 680, 704, (255, 255, 250))


def spray(d):
    """Droplets arcing right, on their way to ruin the cake's night."""
    rng = random.Random(11)
    for i in range(17):
        t = i / 16
        x = 690 + 180 * t + rng.uniform(-14, 14)
        y = 600 - 190 * math.sin(math.pi * t) + rng.uniform(-16, 16)
        r = 7 + 11 * (1 - t) + rng.uniform(0, 5)
        ell(d, x - r, y - r, x + r, y + r, CREAM, CREAM_SH, 3)


def cake_victim(d):
    """Chocolate slice on a plate, wearing the splash, furious about it."""
    ell(d, 742, 852, 972, 892, (210, 224, 232), (120, 150, 165), 4)   # plate
    poly(d, [(778, 856), (778, 668), (938, 756), (938, 856)],
         (122, 72, 48), INK, 6)
    poly(d, [(778, 668), (938, 756), (938, 800), (778, 716)], (88, 48, 34))
    line(d, [(778, 782), (938, 782)], (246, 214, 170), 13)            # cream layer
    for x, y in ((812, 700), (856, 724), (900, 746)):                 # cherries gone? no: drips
        ell(d, x - 9, y - 9, x + 9, y + 16, (88, 48, 34))
    face(d, 852, 756, "annoyed", 0.95)
    # the blob that landed on its head, still sliding
    ell(d, 792, 634, 898, 700, CREAM, CREAM_SH, 5)
    ell(d, 820, 606, 874, 662, CREAM, CREAM_SH, 5)
    ell(d, 884, 656, 912, 724, CREAM, CREAM_SH, 4)
    ell(d, 768, 700, 796, 748, CREAM, CREAM_SH, 4)


def milk_bystander(d):
    """Milk carton recoiling on the left, already speckled."""
    poly(d, [(104, 884), (104, 664), (150, 606), (228, 606), (228, 884)],
         (250, 250, 246), INK, 6)
    poly(d, [(104, 664), (228, 664), (228, 884), (104, 884)], (232, 240, 246))
    d.rectangle(box(104, 700, 228, 762), fill=(70, 140, 210))
    ell(d, 140, 712, 192, 752, (255, 255, 255))
    face(d, 166, 796, "shock", 0.8)
    line(d, [(104, 800), (64, 748)], INK, 10)          # arms up
    line(d, [(228, 800), (266, 742)], INK, 10)
    for x, y, r in ((126, 640, 9), (206, 632, 11), (240, 700, 8)):
        ell(d, x - r, y - r, x + r, y + r, CREAM, CREAM_SH, 3)


def main():
    img = Image.new("RGB", (W, H), (18, 40, 66))
    d = backdrop(ImageDraw.Draw(img), img)
    ell(d, 268, 84, 372, 188, (240, 246, 248), INK, 6)
    for a in range(12):
        x1 = 320 + 40 * math.sin(a * math.pi / 6)
        y1 = 136 - 40 * math.cos(a * math.pi / 6)
        x2 = 320 + 46 * math.sin(a * math.pi / 6)
        y2 = 136 - 46 * math.cos(a * math.pi / 6)
        line(d, [(x1, y1), (x2, y2)], INK, 4)
    line(d, [(320, 136), (352, 136)], INK, 8)          # hour hand on three
    line(d, [(320, 136), (320, 100)], INK, 6)          # minute hand up
    ell(d, 313, 129, 327, 143, (228, 52, 72))
    background_food(d)
    egg_spectators(d)
    diving_board(d)
    milk_bystander(d)
    cake_victim(d)
    cream_bowl(d)
    spray(d)
    strawberry(d)
    img = img.resize((1024, 1024), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
