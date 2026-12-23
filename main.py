"""Draw the entry image: a corgi astronaut slurping ramen in zero gravity.

One square 1024x1024 picture, drawn programmatically with PIL (rendered
at 2x and downscaled for smooth edges): PEPPER the cheerful corgi fills
the frame inside her bubble helmet and tiny white suit, floating beside
the round station window with Earth outside, lifting instant ramen from
a floating "ZERO-G RAMEN" cup with two chopsticks while nine amber
broth spheres and loose noodle curls drift around her. One noodle is
already being slurped. The scene reads in one glance. Writes entry.png
to the output directory (and beside this file, so the committed
picture matches the generated one).
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
SS = 2  # supersampling factor; final image is downscaled to SIZE
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

INK = (26, 28, 44)
SPACE = (10, 14, 38)
PANEL = (38, 52, 84)
PANEL_DARK = (28, 40, 68)
PANEL_LIGHT = (58, 76, 112)
STEEL = (168, 182, 200)
STEEL_DARK = (110, 126, 150)
CREAM = (255, 246, 226)
SUIT = (244, 246, 250)
SUIT_SHADE = (196, 206, 222)
ORANGE = (238, 146, 56)
ORANGE_DARK = (204, 108, 34)
ORANGE_DEEP = (168, 82, 26)
FUR_CREAM = (255, 240, 218)
PINK = (250, 170, 176)
RED = (222, 64, 58)
RED_DARK = (172, 44, 44)
TEAL = (36, 178, 178)
EARTH = (52, 132, 226)
EARTH_DARK = (34, 96, 186)
LAND = (84, 196, 116)
LAND_DARK = (56, 156, 92)
BROTH = (244, 168, 56)
BROTH_DARK = (214, 128, 32)
NOODLE = (252, 220, 140)
GOLD = (244, 190, 72)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def font(size):
    for path in FONT_PATHS:
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size * SS))
    try:
        return ImageFont.load_default(size=int(size * SS))
    except TypeError:
        return ImageFont.load_default()


class Canvas:
    """Thin wrapper: draw in 1024-space, render at SS x for smoothness."""

    def __init__(self, bg, transparent=False):
        if transparent:
            self.img = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
        else:
            self.img = Image.new("RGB", (SIZE * SS, SIZE * SS), bg)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def composite_clipped_circle(self, layer, cx, cy, r):
        """Paste a transparent layer, clipped to a circle (the window)."""
        mask = Image.new("L", (SIZE * SS, SIZE * SS), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([(cx - r) * SS, (cy - r) * SS,
                    (cx + r) * SS, (cy + r) * SS], fill=255)
        base = self.img.convert("RGBA")
        base.paste(layer.img, (0, 0), Image.composite(
            layer.img.split()[3], Image.new("L", layer.img.size, 0), mask))
        self.img = base.convert("RGB")
        self.d = ImageDraw.Draw(self.img, "RGBA")

    @staticmethod
    def _box(b):
        return [v * SS for v in b]

    @staticmethod
    def _pts(p):
        if p and isinstance(p[0], (list, tuple)):
            return [(x * SS, y * SS) for x, y in p]
        return [v * SS for v in p]

    def ellipse(self, b, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.ellipse(self._box(b), **kw)

    def rect(self, b, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.rectangle(self._box(b), **kw)

    def rrect(self, b, radius, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.rounded_rectangle(self._box(b), radius * SS, **kw)

    def line(self, p, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        kw.setdefault("joint", "curve")
        self.d.line(self._pts(p), **kw)

    def poly(self, p, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.polygon(self._pts(p), **kw)

    def arc(self, b, start, end, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.arc(self._box(b), start, end, **kw)

    def pieslice(self, b, start, end, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.pieslice(self._box(b), start, end, **kw)

    def chord(self, b, start, end, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.chord(self._box(b), start, end, **kw)

    def text(self, xy, s, size, fill, anchor="mm"):
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=font(size),
                    fill=fill, anchor=anchor)

    def finish(self):
        return self.img.resize((SIZE, SIZE), Image.LANCZOS)


def noodle_strand(c, x0, y0, x1, y1, waves, amp, width=9, fill=NOODLE):
    """A wavy noodle from (x0, y0) to (x1, y1)."""
    pts = []
    for i in range(49):
        t = i / 48.0
        x = x0 + (x1 - x0) * t + amp * math.sin(t * waves * 2 * math.pi)
        y = y0 + (y1 - y0) * t
        pts.append((x, y))
    c.line(pts, fill=fill, width=width)
    c.line([(x - 2, y) for x, y in pts], fill=(255, 240, 190), width=3)


def broth_sphere(c, cx, cy, r):
    c.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BROTH,
              outline=BROTH_DARK, width=4)
    c.ellipse([cx - r * 0.55, cy - r * 0.62, cx - r * 0.05, cy - r * 0.18],
               fill=(255, 226, 160))
    c.arc([cx - r * 0.7, cy - r * 0.2, cx + r * 0.7, cy + r * 0.8],
          30, 150, fill=BROTH_DARK, width=4)


def draw_scene():
    c = Canvas(PANEL_DARK)

    # --- Station wall: panels, rivets, pipes ------------------------------
    c.rect([0, 0, SIZE, SIZE], fill=PANEL)
    c.rect([0, 820, SIZE, SIZE], fill=PANEL_DARK)
    c.line([0, 820, SIZE, 820], fill=INK, width=6)
    for x in (170, 512, 854):
        c.line([x, 0, x, 820], fill=PANEL_DARK, width=6)
    c.line([0, 150, 512, 150], fill=PANEL_DARK, width=6)
    for rx in range(42, SIZE, 128):
        for ry in (42, 786, 972):
            c.ellipse([rx - 7, ry - 7, rx + 7, ry + 7], fill=STEEL_DARK,
                      outline=INK, width=3)
    # Pipes along the top left, with elbow joints.
    c.line([0, 84, 420, 84], fill=STEEL, width=34)
    c.line([0, 72, 420, 72], fill=(210, 220, 234), width=8)
    for px in (90, 230, 370):
        c.rrect([px, 58, px + 34, 110], 8, fill=STEEL_DARK, outline=INK, width=4)
    c.line([420, 84, 420, 210], fill=STEEL, width=34)
    c.ellipse([388, 52, 452, 116], fill=STEEL_DARK, outline=INK, width=4)
    # Small wall gauge, top left corner.
    c.ellipse([36, 176, 140, 280], fill=CREAM, outline=INK, width=6)
    c.arc([52, 192, 124, 264], 140, 400, fill=TEAL, width=10)
    c.line([88, 228, 116, 204], fill=RED, width=7)
    c.ellipse([80, 220, 96, 236], fill=INK)

    # --- Round window with Earth outside -----------------------------------
    wx, wy, wr = 762, 318, 252
    c.ellipse([wx - wr - 26, wy - wr - 26, wx + wr + 26, wy + wr + 26],
              fill=STEEL, outline=INK, width=8)
    c.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill=SPACE,
              outline=INK, width=6)
    # Stars, Earth, continents and clouds go on a layer clipped to the
    # round glass, so nothing bleeds onto the station wall.
    w = Canvas(SPACE, transparent=True)
    for sx, sy, sr in ((600, 150, 5), (680, 110, 4), (880, 130, 6),
                       (950, 250, 4), (560, 300, 4), (920, 420, 5),
                       (640, 470, 4), (800, 96, 4)):
        w.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=CREAM)
        w.line([sx - sr * 2.4, sy, sx + sr * 2.4, sy], fill=(255, 246, 226, 140),
               width=3)
        w.line([sx, sy - sr * 2.4, sx, sy + sr * 2.4], fill=(255, 246, 226, 140),
               width=3)
    # Earth: big blue limb filling the lower window.
    w.ellipse([wx - 300, wy - 40, wx + 300, wy + 560], fill=EARTH)
    w.ellipse([wx - 300, wy - 40, wx + 300, wy + 560], outline=(140, 210, 255),
              width=10)
    for bx, by, bw, bh, col in ((648, 368, 118, 74, LAND), (812, 342, 132, 84, LAND),
                                (726, 460, 150, 82, LAND_DARK), (884, 458, 96, 66, LAND),
                                (606, 468, 88, 60, LAND_DARK)):
        w.ellipse([bx, by, bx + bw, by + bh], fill=col)
        w.ellipse([bx + bw * 0.18, by - bh * 0.22, bx + bw * 0.72, by + bh * 0.55],
                  fill=col)
        w.ellipse([bx + bw * 0.42, by + bh * 0.3, bx + bw * 0.95, by + bh * 0.95],
                  fill=LAND_DARK if col == LAND else LAND)
    # Cloud swirls.
    for cx0, cy0, cw in ((620, 410, 170), (790, 392, 200), (690, 512, 220),
                         (860, 500, 140)):
        w.arc([cx0, cy0, cx0 + cw, cy0 + 52], 10, 170,
              fill=(255, 255, 255), width=16)
        w.arc([cx0 + 30, cy0 + 22, cx0 + cw - 20, cy0 + 66], 10, 170,
              fill=(220, 240, 255), width=11)
    w.ellipse([wx - 300, wy - 40, wx + 300, wy + 560], outline=(170, 224, 255),
              width=6)
    c.composite_clipped_circle(w, wx, wy, wr)
    # Frame ring and its bolts, over the clipped glass.
    c.ellipse([wx - wr - 26, wy - wr - 26, wx + wr + 26, wy + wr + 26],
              outline=STEEL, width=52)
    c.ellipse([wx - wr - 52, wy - wr - 52, wx + wr + 52, wy + wr + 52],
              outline=INK, width=7)
    c.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], outline=INK, width=6)
    c.arc([wx - wr + 26, wy - wr + 26, wx + wr - 26, wy + wr - 26],
          150, 235, fill=(255, 255, 255, 120), width=14)
    for k in range(10):
        a = math.radians(k * 36 + 8)
        bx = wx + (wr + 26) * math.cos(a)
        by = wy + (wr + 26) * math.sin(a)
        c.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=STEEL_DARK,
                  outline=INK, width=3)
    # --- Tether curling from the backpack to the left wall -----------------
    tether = [(196, 640), (120, 700), (66, 790), (110, 880), (206, 906),
              (300, 872)]
    c.line(tether, fill=GOLD, width=13)
    c.line(tether, fill=INK, width=3)
    c.ellipse([52, 776, 84, 808], fill=STEEL_DARK, outline=INK, width=4)

    # --- Backpack (life support) behind the suit ---------------------------
    c.rrect([96, 520, 268, 820], 44, fill=STEEL, outline=INK, width=7)
    c.rrect([122, 552, 242, 660], 20, fill=PANEL_LIGHT, outline=INK, width=5)
    for i, col in enumerate((RED, TEAL, GOLD)):
        c.ellipse([140 + i * 36, 584, 166 + i * 36, 610], fill=col,
                  outline=INK, width=3)
    c.rrect([122, 686, 242, 786], 16, fill=SUIT_SHADE, outline=INK, width=5)
    for vy in (706, 732, 758):
        c.line([140, vy, 224, vy], fill=STEEL_DARK, width=8)
    c.line([182, 520, 182, 452], fill=STEEL_DARK, width=10)   # antenna
    c.ellipse([168, 424, 196, 452], fill=RED, outline=INK, width=4)

    # --- Suit body: round little torso, floating ---------------------------
    c.ellipse([168, 540, 612, 952], fill=SUIT, outline=INK, width=8)
    c.ellipse([420, 570, 612, 952], fill=SUIT_SHADE)          # shaded side
    c.ellipse([168, 540, 612, 952], outline=INK, width=8)
    c.arc([196, 640, 584, 940], 20, 160, fill=ORANGE, width=22)  # belly stripe
    # Chest control panel with chunky buttons.
    c.rrect([286, 648, 494, 790], 24, fill=PANEL, outline=INK, width=6)
    c.rrect([306, 666, 474, 716], 10, fill=(18, 34, 44), outline=INK, width=4)
    c.text((390, 692), "O2 98%", 32, (120, 255, 170))
    for i, col in enumerate((RED, GOLD, TEAL, (120, 200, 255))):
        bx = 314 + i * 46
        c.ellipse([bx, 730, bx + 34, 764], fill=col, outline=INK, width=4)
        c.ellipse([bx + 6, 736, bx + 16, 746], fill=(255, 255, 255))
    # Name patch below the chest panel, clear of the helmet collar,
    # with a tiny Earth mission patch beside it.
    c.rrect([238, 806, 398, 860], 14, fill=RED, outline=INK, width=5)
    c.text((318, 834), "PEPPER", 33, CREAM)
    c.ellipse([420, 798, 492, 870], fill=EARTH, outline=INK, width=5)
    c.ellipse([438, 818, 476, 846], fill=LAND)
    c.arc([428, 812, 486, 858], 20, 160, fill=(255, 255, 255), width=7)

    # Short floating legs with suit boots, kicked happily apart.
    for lx, ly, ang in ((218, 872, -1), (452, 872, 1)):
        c.rrect([lx, ly, lx + 118, ly + 92], 40, fill=SUIT, outline=INK, width=7)
        c.rrect([lx - 6, ly + 62, lx + 124, ly + 118], 26, fill=ORANGE,
                outline=INK, width=6)
        c.line([lx + 14, ly + 92, lx + 104, ly + 92], fill=ORANGE_DEEP, width=7)
    # Tail nub peeking out behind, wagging.
    c.ellipse([574, 806, 652, 884], fill=ORANGE, outline=INK, width=6)
    c.ellipse([600, 826, 646, 872], fill=FUR_CREAM)

    # Left arm reaching out to steady herself (paw open).
    c.line([216, 668, 118, 760], fill=INK, width=86)
    c.line([216, 668, 118, 760], fill=SUIT, width=74)
    c.line([216, 668, 118, 760], fill=SUIT_SHADE, width=20)
    c.ellipse([66, 712, 168, 814], fill=ORANGE, outline=INK, width=7)
    for tx, ty in ((88, 736), (116, 726), (144, 738)):
        c.ellipse([tx - 11, ty - 13, tx + 11, ty + 13], fill=PINK,
                   outline=INK, width=3)
    c.ellipse([102, 758, 136, 792], fill=PINK, outline=INK, width=3)

    # --- Head inside the helmet --------------------------------------------
    # Big corgi ears first.
    c.poly([(196, 330), (206, 108), (336, 238)], fill=ORANGE, outline=INK, width=7)
    c.poly([(548, 330), (538, 108), (408, 238)], fill=ORANGE, outline=INK, width=7)
    c.poly([(228, 292), (234, 162), (308, 240)], fill=PINK)
    c.poly([(516, 292), (510, 162), (436, 240)], fill=PINK)
    # Face.
    c.ellipse([150, 218, 594, 628], fill=ORANGE, outline=INK, width=8)
    c.ellipse([446, 250, 594, 628], fill=ORANGE_DARK)         # shaded cheek
    c.ellipse([150, 218, 594, 628], outline=INK, width=8)
    # White blaze and muzzle.
    c.poly([(330, 228), (414, 228), (452, 470), (292, 470)], fill=FUR_CREAM)
    c.ellipse([238, 418, 506, 612], fill=FUR_CREAM)
    # Fur texture strokes on the cheeks.
    for i in range(7):
        fy = 330 + i * 34
        c.arc([168, fy, 268, fy + 44], 290, 70, fill=ORANGE_DEEP, width=8)
        c.arc([478, fy, 578, fy + 44], 110, 250, fill=ORANGE_DEEP, width=8)
    # Eyebrow dots (classic corgi) and happy eyes.
    c.ellipse([238, 316, 292, 350], fill=FUR_CREAM)
    c.ellipse([452, 316, 506, 350], fill=FUR_CREAM)
    for ex in (222, 436):
        c.ellipse([ex, 352, ex + 86, 438], fill=(255, 255, 255),
                   outline=INK, width=6)
        c.ellipse([ex + 22, 368, ex + 64, 424], fill=INK)
        c.ellipse([ex + 28, 372, ex + 46, 392], fill=(255, 255, 255))
        c.arc([ex - 6, 336, ex + 92, 420], 190, 350, fill=INK, width=9)
    # Blush.
    c.ellipse([196, 452, 282, 502], fill=(250, 170, 176, 160))
    c.ellipse([462, 452, 548, 502], fill=(250, 170, 176, 160))
    # Nose and wide-open slurping mouth with tongue.
    c.ellipse([330, 452, 414, 512], fill=INK)
    c.ellipse([348, 462, 380, 482], fill=(120, 124, 150))
    c.chord([292, 472, 452, 600], 8, 172, fill=(128, 52, 62), outline=INK, width=6)
    c.ellipse([328, 528, 416, 596], fill=(244, 128, 150), outline=INK, width=4)
    c.line([372, 542, 372, 584], fill=(214, 96, 122), width=6)
    c.rrect([332, 480, 412, 506], 10, fill=(255, 255, 255), outline=INK, width=4)

    # Helmet bubble over the whole head, with a glass highlight.
    c.ellipse([104, 66, 640, 668], fill=(170, 220, 255, 46), outline=STEEL,
              width=16)
    c.ellipse([104, 66, 640, 668], outline=INK, width=5)
    c.arc([140, 104, 604, 630], 150, 232, fill=(255, 255, 255, 190), width=22)
    c.arc([168, 132, 576, 602], 158, 205, fill=(255, 255, 255, 120), width=10)
    # Helmet collar ring where bubble meets suit.
    c.rrect([196, 612, 548, 676], 30, fill=STEEL, outline=INK, width=7)
    c.rrect([196, 612, 548, 646], 16, fill=(210, 220, 234))
    for bx in (248, 372, 496):
        c.ellipse([bx - 12, 632, bx + 12, 656], fill=STEEL_DARK, outline=INK,
                   width=3)

    # --- Floating ramen cup, lower right ------------------------------------
    cup_x, cup_y = 742, 668
    # Steam curls escaping in zero gravity (they curl sideways too).
    for sx, sy, ph in ((622, 618, 0.2), (868, 618, 4.0)):
        pts = [(sx + 13 * math.sin(ph + t * 5.0), sy - 76 * t)
               for t in (i / 32.0 for i in range(33))]
        c.line(pts, fill=(255, 255, 255, 150), width=9)
    # Cup body (trapezoid), red with a cream label band.
    c.poly([(cup_x - 132, cup_y), (cup_x + 132, cup_y),
            (cup_x + 98, cup_y + 196), (cup_x - 98, cup_y + 196)],
           fill=RED, outline=INK, width=7)
    c.poly([(cup_x + 40, cup_y), (cup_x + 132, cup_y),
            (cup_x + 98, cup_y + 196), (cup_x + 30, cup_y + 196)],
           fill=RED_DARK)
    c.poly([(cup_x - 132, cup_y), (cup_x + 132, cup_y),
            (cup_x + 98, cup_y + 196), (cup_x - 98, cup_y + 196)],
           outline=INK, width=7)
    c.rrect([cup_x - 104, cup_y + 66, cup_x + 104, cup_y + 158], 16,
            fill=CREAM, outline=INK, width=5)
    c.text((cup_x, cup_y + 98), "RAMEN", 46, RED_DARK)
    c.text((cup_x, cup_y + 136), "ZERO-G", 28, INK)
    # Broth surface with noodle swirls and a narutomaki slice.
    c.ellipse([cup_x - 140, cup_y - 44, cup_x + 140, cup_y + 44],
              fill=BROTH, outline=INK, width=7)
    c.ellipse([cup_x - 112, cup_y - 32, cup_x + 112, cup_y + 32],
              fill=(252, 192, 84))
    for rx, ry in ((86, 24), (56, 16), (28, 9)):
        c.ellipse([cup_x - rx, cup_y - ry, cup_x + rx, cup_y + ry],
                   outline=NOODLE, width=8)
    c.ellipse([cup_x + 52, cup_y - 30, cup_x + 108, cup_y + 14],
              fill=(255, 255, 255), outline=INK, width=4)
    c.arc([cup_x + 64, cup_y - 20, cup_x + 96, cup_y + 4], 0, 300,
          fill=PINK, width=8)
    for gx, gy in ((cup_x - 78, cup_y - 12), (cup_x - 40, cup_y + 14),
                   (cup_x + 18, cup_y - 20)):
        c.ellipse([gx, gy, gx + 22, gy + 12], fill=LAND, outline=INK, width=3)

    # --- Right arm + chopsticks lifting noodles to the mouth ----------------
    # Arm from suit shoulder up to the gripping paw.
    c.line([548, 690, 640, 560], fill=INK, width=90)
    c.line([548, 690, 640, 560], fill=SUIT, width=78)
    c.line([548, 690, 640, 560], fill=SUIT_SHADE, width=22)
    c.arc([566, 596, 660, 690], 300, 90, fill=ORANGE, width=20)  # cuff stripe
    # Noodles hanging from the chopstick tips down into the cup.
    for nx, waves, amp in ((618, 3.2, 17), (652, 2.6, 14), (686, 3.6, 19),
                           (716, 2.8, 13)):
        noodle_strand(c, nx, 486, nx - 6, cup_y - 6, waves, amp)
    # The slurped strands: from the chopsticks straight into the mouth.
    noodle_strand(c, 624, 492, 428, 528, 2.2, 12, width=11)
    noodle_strand(c, 640, 506, 436, 548, 2.6, 10, width=9)
    # Chopsticks (two long tapered sticks, tips at the noodle bundle).
    c.line([806, 356, 616, 500], fill=(146, 96, 52), width=15)
    c.line([838, 392, 644, 516], fill=(120, 76, 40), width=15)
    c.line([806, 356, 616, 500], fill=(196, 142, 84), width=5)
    # Gripping paw over the sticks.
    c.ellipse([596, 478, 706, 580], fill=ORANGE, outline=INK, width=7)
    c.ellipse([596, 478, 706, 580], outline=INK, width=7)
    for tx, ty in ((622, 502), (652, 494), (680, 506)):
        c.ellipse([tx - 12, ty - 14, tx + 12, ty + 14], fill=PINK,
                   outline=INK, width=3)
    c.arc([612, 512, 692, 576], 20, 160, fill=ORANGE_DEEP, width=7)
    # Helmet food port: the slurped noodle passes through this ring in
    # the glass, which is how ramen works in orbit, apparently.
    c.ellipse([448, 500, 524, 576], outline=STEEL, width=13)
    c.ellipse([448, 500, 524, 576], outline=INK, width=4)
    c.ellipse([462, 514, 510, 562], outline=INK, width=3)

    # --- Nine broth spheres + loose noodle curls drifting -------------------
    spheres = [(560, 300, 26), (640, 210, 19), (716, 452, 23), (880, 620, 28),
               (946, 742, 20), (584, 806, 22), (500, 168, 16), (928, 540, 16),
               (668, 908, 24)]
    for sx, sy, sr in spheres:
        broth_sphere(c, sx, sy, sr)
    # A noodle curl that escaped and is doing its own orbit.
    curl = [(872 + 34 * math.cos(t), 856 + 22 * math.sin(t))
            for t in (i / 40.0 * 4.4 * math.pi for i in range(41))]
    c.line(curl, fill=NOODLE, width=9)
    curl2 = [(150 + 26 * math.cos(t), 356 + 17 * math.sin(t))
             for t in (i / 40.0 * 4.0 * math.pi for i in range(41))]
    c.line(curl2, fill=NOODLE, width=8)
    # Tiny droplets.
    for dx, dy, dr in ((606, 396, 8), (760, 300, 7), (842, 700, 8),
                       (540, 640, 7), (716, 820, 8), (448, 116, 7)):
        c.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=BROTH,
                   outline=BROTH_DARK, width=3)
        c.ellipse([dx - dr // 2, dy - dr // 2, dx, dy], fill=(255, 226, 160))

    return c.finish()


def main():
    img = draw_scene()
    if img.size != (SIZE, SIZE):
        raise ValueError("entry image must be 1024x1024")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Do not chmod the output directory: the grader owns it.
    destination = os.path.join(OUTPUT_DIR, "entry.png")
    img.save(destination, format="PNG", optimize=True)
    try:
        os.chmod(destination, 0o644)
    except PermissionError:
        pass
    beside = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if os.path.abspath(beside) != os.path.abspath(destination):
        img.save(beside, format="PNG", optimize=True)
        try:
            os.chmod(beside, 0o644)
        except PermissionError:
            pass
    print("wrote {} ({}x{}, {} bytes)".format(
        destination, img.size[0], img.size[1], os.path.getsize(destination)))


if __name__ == "__main__":
    main()
