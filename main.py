#!/usr/bin/env python3
"""Draw a corgi astronaut slurping ramen in zero gravity.

Pure PIL vector-style illustration, rendered at double size and
downscaled for smooth edges. Writes a 1024x1024 PNG to
/output/entry.png (override with ENTRY_OUTPUT_DIR) and also
refreshes preview.png next to this script when run locally.
"""

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024
SS = 2  # supersampling factor


def sc(value):
    return value * SS


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


class Canvas:
    """Thin wrapper so every coordinate is written in 1024-space."""

    def __init__(self):
        self.img = Image.new("RGB", (SIZE * SS, SIZE * SS), (10, 14, 48))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, b, **kw):
        self.d.ellipse(box(*b), **kw)

    def circle(self, cx, cy, r, **kw):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), **kw)

    def rounded(self, b, radius, **kw):
        self.d.rounded_rectangle(box(*b), radius=sc(radius), **kw)

    def polygon(self, coords, **kw):
        self.d.polygon(pts(coords), **kw)

    def line(self, coords, width=4, **kw):
        self.d.line(pts(coords), width=int(sc(width)), joint="curve", **kw)

    def arc(self, b, start, end, width=4, **kw):
        self.d.arc(box(*b), start, end, width=int(sc(width)), **kw)

    def pieslice(self, b, start, end, **kw):
        self.d.pieslice(box(*b), start, end, **kw)


# Palette
SPACE_TOP = (8, 10, 42)
SPACE_BOT = (38, 24, 86)
ORANGE = (232, 145, 62)
ORANGE_DARK = (196, 108, 38)
CREAM = (255, 243, 222)
SUIT = (240, 244, 250)
SUIT_SHADE = (196, 208, 228)
RED = (208, 44, 52)
RED_DARK = (158, 28, 40)
BROTH = (248, 196, 92)
NOODLE = (255, 224, 140)
INK = (42, 30, 34)


def paint_background(c: Canvas):
    # Vertical gradient sky.
    for y in range(SIZE):
        t = y / SIZE
        colour = tuple(
            int(SPACE_TOP[i] + (SPACE_BOT[i] - SPACE_TOP[i]) * t)
            for i in range(3)
        )
        c.d.rectangle([0, sc(y), sc(SIZE), sc(y + 1)], fill=colour)
    rng = random.Random(1223)
    # Nebula blobs, softened later by a blur pass on a copy.
    nebula = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
    nd = ImageDraw.Draw(nebula)
    for cx, cy, r, col in [
        (180, 210, 260, (90, 60, 180, 90)),
        (860, 300, 300, (40, 110, 190, 80)),
        (760, 830, 280, (170, 60, 140, 70)),
        (150, 860, 220, (30, 140, 160, 70)),
    ]:
        nd.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=col)
    nebula = nebula.filter(ImageFilter.GaussianBlur(sc(70)))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), nebula).convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")
    # Stars of assorted sizes, a few with sparkle crosses.
    for _ in range(260):
        x, y = rng.uniform(0, SIZE), rng.uniform(0, SIZE)
        r = rng.choice([1.2, 1.8, 2.6, 3.6])
        alpha = rng.randint(120, 255)
        c.circle(x, y, r, fill=(255, 255, 240, alpha))
    for x, y, r in [(120, 140, 16), (905, 120, 20), (880, 700, 14), (95, 640, 13), (700, 90, 12)]:
        c.line([(x - r, y), (x + r, y)], width=3, fill=(255, 250, 210, 220))
        c.line([(x, y - r), (x, y + r)], width=3, fill=(255, 250, 210, 220))
        c.circle(x, y, 4, fill=(255, 255, 255, 255))
    # A ringed planet, top left, and a small moon, bottom right.
    c.circle(150, 165, 62, fill=(96, 170, 220, 255))
    c.arc((88, 103, 212, 227), 200, 340, width=10, fill=(140, 205, 245, 255))
    c.ellipse((104, 128, 150, 158), fill=(70, 140, 195, 255))
    c.ellipse((152, 178, 196, 204), fill=(70, 140, 195, 255))
    ring = [(38, 205), (262, 128), (278, 148), (54, 226)]
    c.polygon(ring, fill=(250, 205, 130, 200))
    c.circle(150, 165, 62, outline=(60, 120, 180, 255), width=int(sc(3)))
    c.circle(902, 872, 46, fill=(226, 228, 238, 255))
    c.circle(884, 856, 11, fill=(192, 196, 212, 255))
    c.circle(918, 888, 8, fill=(192, 196, 212, 255))
    c.circle(906, 846, 6, fill=(200, 204, 218, 255))


def draw_suit_body(c: Canvas):
    # Stubby legs drifting apart, boots with red soles.
    for cx, tilt in [(392, -18), (636, 18)]:
        c.rounded((cx - 62, 742, cx + 62, 884), 58, fill=SUIT + (255,))
        c.rounded((cx - 70, 852, cx + 70, 922), 34, fill=RED + (255,))
        c.rounded((cx - 70, 896, cx + 70, 922), 13, fill=RED_DARK + (255,))
        c.line([(cx - 40, 800), (cx + 40, 800)], width=7, fill=SUIT_SHADE + (255,))
    # Tail poking out sideways, classic corgi loaf energy.
    c.ellipse((700, 690, 812, 782), fill=ORANGE + (255,))
    c.ellipse((748, 706, 812, 766), fill=CREAM + (255,))
    # Rounded torso.
    c.ellipse((300, 520, 724, 830), fill=SUIT + (255,))
    c.ellipse((330, 560, 694, 820), fill=(248, 250, 253, 255))
    # Belly shading crescent.
    c.arc((316, 536, 708, 822), 25, 155, width=16, fill=SUIT_SHADE + (160,))
    # Chest control panel with chunky buttons and a gauge.
    c.rounded((430, 612, 594, 716), 26, fill=(52, 66, 96, 255))
    c.rounded((444, 626, 580, 702), 18, fill=(70, 88, 124, 255))
    c.circle(478, 656, 17, fill=(255, 92, 92, 255))
    c.circle(478, 656, 7, fill=(255, 170, 170, 255))
    c.circle(524, 656, 17, fill=(92, 220, 150, 255))
    c.circle(524, 656, 7, fill=(190, 250, 215, 255))
    c.circle(478, 690, 10, fill=(255, 205, 80, 255))
    c.rounded((502, 680, 562, 700), 9, fill=(30, 40, 64, 255))
    c.rounded((506, 684, 540, 696), 6, fill=(120, 230, 255, 255))
    # Mission patch: tiny ramen bowl on the shoulder.
    c.circle(664, 606, 34, fill=(255, 214, 90, 255), outline=RED + (255,), width=int(sc(5)))
    c.pieslice((640, 592, 688, 632), 0, 180, fill=RED + (255,))
    c.line([(648, 594), (658, 578), (668, 594), (678, 578)], width=4, fill=INK + (255,))
    # Belt and harness straps.
    c.rounded((356, 724, 668, 762), 18, fill=(70, 88, 124, 255))
    c.rounded((478, 728, 546, 758), 10, fill=(255, 205, 80, 255))
    c.line([(404, 560), (470, 724)], width=20, fill=(255, 120, 90, 255))
    c.line([(620, 560), (554, 724)], width=20, fill=(255, 120, 90, 255))
    # Air hose curling from the pack to the helmet.
    hose = []
    for i in range(41):
        t = i / 40
        x = 706 + 150 * math.sin(t * math.pi * 1.15)
        y = 640 - 300 * t
        hose.append((x, y))
    c.line(hose, width=26, fill=(120, 140, 175, 255))
    c.line(hose, width=12, fill=(175, 195, 225, 255))
    for i in range(0, 41, 5):
        x, y = hose[i]
        c.circle(x, y, 15, outline=(90, 110, 150, 255), width=int(sc(4)))


def draw_head(c: Canvas):
    # Big upright ears with pink inners.
    for sign in (-1, 1):
        base_x = 512 + sign * 118
        tip_x = 512 + sign * 172
        c.polygon(
            [(base_x - 72, 316), (tip_x, 138), (base_x + 82, 288)],
            fill=ORANGE + (255,),
        )
        c.polygon(
            [(base_x - 34, 296), (tip_x - sign * 6, 184), (base_x + 42, 280)],
            fill=(255, 170, 175, 255),
        )
        c.polygon(
            [(base_x - 14, 284), (tip_x - sign * 12, 226), (base_x + 22, 274)],
            fill=(255, 205, 200, 255),
        )
    # Head: wide orange dome with a cream muzzle blaze.
    c.ellipse((318, 198, 706, 572), fill=ORANGE + (255,))
    c.ellipse((340, 216, 684, 552), fill=(240, 160, 78, 255))
    # White blaze running down the centre of the face.
    c.polygon([(474, 212), (550, 212), (580, 436), (444, 436)], fill=CREAM + (255,))
    c.ellipse((398, 392, 626, 566), fill=CREAM + (255,))
    # Cheek fluff tufts.
    for sign in (-1, 1):
        for k in range(3):
            y = 452 + k * 42
            c.polygon(
                [(512 + sign * 168, y), (512 + sign * 238, y + 22), (512 + sign * 164, y + 44)],
                fill=ORANGE + (255,),
            )
    # Happy closed-arc brows above the eyes.
    c.arc((390, 304, 466, 362), 200, 330, width=9, fill=ORANGE_DARK + (255,))
    c.arc((558, 304, 634, 362), 210, 340, width=9, fill=ORANGE_DARK + (255,))
    # Huge glossy eyes, looking down at the noodles.
    for cx in (428, 596):
        c.ellipse((cx - 36, 344, cx + 36, 434), fill=(38, 26, 30, 255))
        c.circle(cx - 12, 368, 13, fill=(255, 255, 255, 255))
        c.circle(cx + 14, 400, 7, fill=(255, 255, 255, 230))
        c.circle(cx + 4, 420, 4, fill=(160, 200, 255, 200))
    # Blush.
    c.ellipse((354, 430, 430, 470), fill=(255, 140, 140, 150))
    c.ellipse((594, 430, 670, 470), fill=(255, 140, 140, 150))
    # Nose and open slurping mouth, clear of the bowl rim.
    c.ellipse((480, 440, 544, 484), fill=(52, 36, 42, 255))
    c.ellipse((491, 446, 518, 461), fill=(130, 100, 110, 255))
    c.pieslice((464, 478, 560, 572), 0, 180, fill=(120, 44, 52, 255))
    c.ellipse((487, 516, 537, 554), fill=(255, 130, 150, 255))
    c.arc((464, 478, 560, 572), 0, 180, width=6, fill=INK + (255,))


def draw_ramen(c: Canvas):
    # Floating broth droplets and stray toppings around the bowl.
    rng = random.Random(77)
    for _ in range(26):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(250, 400)
        x = 512 + dist * math.cos(ang)
        y = 640 + dist * 0.72 * math.sin(ang)
        inside_helmet = (x - 512) ** 2 + (y - 384) ** 2 < 250 ** 2
        if 60 < x < 964 and 60 < y < 964 and not inside_helmet:
            r = rng.uniform(5, 13)
            c.circle(x, y, r, fill=(255, 205, 110, 220))
            c.circle(x - r * 0.35, y - r * 0.35, r * 0.32, fill=(255, 245, 210, 255))
    # Green onion rings drifting away.
    for x, y in [(196, 520), (828, 470), (770, 640), (238, 700), (842, 262)]:
        c.circle(x, y, 15, outline=(110, 205, 110, 255), width=int(sc(8)))
    # Bowl body: a half-disc whose flat top meets the broth surface.
    c.pieslice((252, 466, 772, 846), 0, 180, fill=RED_DARK + (255,))
    c.pieslice((266, 458, 758, 828), 0, 180, fill=RED + (255,))
    # Decorative wave band on the bowl.
    for i in range(7):
        cx = 330 + i * 62
        c.arc((cx - 30, 688, cx + 30, 744), 180, 360, width=7, fill=(255, 220, 150, 255))
        c.arc((cx - 30, 720, cx + 30, 776), 180, 360, width=7, fill=(255, 220, 150, 180))
    c.rounded((432, 810, 592, 848), 16, fill=RED_DARK + (255,))
    # Broth surface sitting exactly on the bowl rim.
    c.ellipse((266, 588, 758, 698), fill=BROTH + (255,))
    c.ellipse((290, 600, 734, 686), fill=(252, 212, 120, 255))
    # Noodle nest swirls on the surface.
    for cx, cy, r in [(400, 642, 58), (512, 654, 66), (624, 642, 58), (456, 628, 44), (572, 628, 44)]:
        c.arc((cx - r, cy - r * 0.42, cx + r, cy + r * 0.42), 15, 345, width=9, fill=NOODLE + (255,))
        c.arc((cx - r * 0.62, cy - r * 0.26, cx + r * 0.62, cy + r * 0.26), 15, 345, width=8, fill=(255, 238, 175, 255))
    # Halved ajitama egg with a jammy yolk.
    c.ellipse((596, 598, 700, 676), fill=(255, 252, 244, 255))
    c.ellipse((622, 612, 676, 664), fill=(255, 166, 40, 255))
    c.ellipse((634, 620, 656, 638), fill=(255, 205, 110, 255))
    # Narutomaki slices with pink spirals.
    for cx, cy in [(356, 628), (668, 664)]:
        c.circle(cx, cy, 34, fill=(255, 250, 246, 255), outline=(240, 200, 205, 255), width=int(sc(4)))
        spiral = []
        for i in range(31):
            t = i / 30
            ang = t * math.tau * 1.6
            r = 4 + 20 * t
            spiral.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        c.line(spiral, width=7, fill=(245, 120, 150, 255))
    # Chashu slices and nori sheet.
    c.ellipse((420, 660, 512, 700), fill=(214, 138, 110, 255))
    c.ellipse((442, 666, 492, 694), fill=(238, 190, 160, 255))
    c.polygon([(336, 596), (404, 552), (428, 636), (362, 670)], fill=(34, 66, 52, 255))
    c.polygon([(348, 596), (400, 566), (416, 630), (366, 656)], fill=(46, 88, 66, 255))
    # Chopped spring onions scattered on top.
    for x, y in [(452, 638), (486, 620), (540, 632), (576, 650), (508, 664), (430, 660), (606, 628)]:
        c.circle(x, y, 9, outline=(90, 190, 90, 255), width=int(sc(6)))


def draw_noodle_lift(c: Canvas):
    # Chopsticks reaching in from the right paw.
    c.line([(848, 402), (598, 600)], width=15, fill=(150, 96, 52, 255))
    c.line([(862, 448), (612, 622)], width=15, fill=(172, 112, 62, 255))
    c.line([(848, 402), (598, 600)], width=5, fill=(205, 150, 95, 255))
    # Strands stretching from the bowl up into the mouth.
    rng = random.Random(5)
    for k in range(9):
        sway = rng.uniform(-26, 26)
        top_x = 492 + k * 5
        strand = []
        for i in range(25):
            t = i / 24
            x = (578 + k * 6) * (1 - t) + top_x * t + sway * math.sin(t * math.pi)
            y = 624 * (1 - t) + 524 * t - 6 * math.sin(t * math.pi)
            strand.append((x, y))
        c.line(strand, width=7, fill=NOODLE + (255,))
    # A dangling loop that escaped, floating beside the cheek.
    loop = []
    for i in range(41):
        t = i / 40
        ang = t * math.tau
        loop.append((690 + 44 * math.cos(ang), 520 + 58 * math.sin(ang)))
    c.line(loop, width=8, fill=NOODLE + (255,))
    c.line([(690, 462), (664, 420)], width=8, fill=NOODLE + (255,))


def draw_arms(c: Canvas):
    # Left arm cradling the bowl, right arm raised with chopsticks.
    c.line([(348, 620), (300, 720)], width=86, fill=SUIT + (255,))
    c.circle(300, 726, 52, fill=SUIT + (255,))
    c.circle(296, 730, 40, fill=CREAM + (255,))
    for dx in (-22, 0, 22):
        c.line([(296 + dx, 706), (296 + dx, 736)], width=6, fill=(220, 190, 160, 255))
    c.line([(676, 606), (812, 452)], width=86, fill=SUIT + (255,))
    c.circle(824, 440, 54, fill=SUIT + (255,))
    c.circle(828, 436, 42, fill=CREAM + (255,))
    c.ellipse((806, 414, 850, 446), fill=(255, 180, 185, 255))
    for dx, dy in [(-26, 18), (0, 26), (26, 18)]:
        c.circle(828 + dx, 436 + dy, 10, fill=(255, 180, 185, 255))
    # Cuff rings.
    c.line([(330, 664), (318, 700)], width=16, fill=RED + (255,))
    c.line([(724, 560), (756, 520)], width=16, fill=RED + (255,))


def draw_helmet(c: Canvas):
    # Glass dome over the head, drawn after the face.
    c.circle(512, 384, 256, fill=(170, 220, 255, 46))
    c.circle(512, 384, 256, outline=(205, 235, 255, 235), width=int(sc(9)))
    c.circle(512, 384, 240, outline=(255, 255, 255, 90), width=int(sc(4)))
    # Curved reflections.
    c.arc((300, 172, 724, 596), 118, 196, width=20, fill=(255, 255, 255, 170))
    c.arc((330, 202, 694, 566), 128, 172, width=10, fill=(255, 255, 255, 200))
    c.arc((300, 172, 724, 596), -38, 18, width=13, fill=(255, 255, 255, 110))
    c.circle(356, 278, 12, fill=(255, 255, 255, 200))
    # Collar ring where dome meets suit; the bowl is drawn over it.
    c.rounded((362, 592, 662, 650), 28, fill=(150, 170, 200, 255))
    c.rounded((362, 592, 662, 618), 13, fill=(200, 218, 240, 255))
    for x in (414, 512, 610):
        c.circle(x, 632, 11, fill=(255, 205, 80, 255))
    # Side lamps on the helmet rim.
    for x in (262, 762):
        c.circle(x, 446, 26, fill=(90, 110, 150, 255))
        c.circle(x, 446, 15, fill=(255, 240, 170, 255))
        c.circle(x - 4, 440, 5, fill=(255, 255, 255, 255))


def render() -> Image.Image:
    c = Canvas()
    paint_background(c)
    draw_suit_body(c)
    draw_head(c)
    draw_helmet(c)
    draw_ramen(c)
    draw_noodle_lift(c)
    draw_arms(c)
    return c.img.resize((SIZE, SIZE), Image.LANCZOS)


def main() -> None:
    image = render()
    override = os.environ.get("ENTRY_OUTPUT_DIR", "").strip()
    folder = Path(override) if override else Path("/output")
    folder.mkdir(parents=True, exist_ok=True)
    image.save(folder / "entry.png")
    print(f"wrote {image.size[0]}x{image.size[1]} PNG to {folder / 'entry.png'}")
    # Keep a preview beside the script for the repository page.
    preview = Path(__file__).resolve().parent / "preview.png"
    try:
        image.save(preview)
        print(f"wrote preview to {preview}")
    except OSError:
        pass


if __name__ == "__main__":
    main()
