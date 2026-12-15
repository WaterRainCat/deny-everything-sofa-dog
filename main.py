#!/usr/bin/env python3
"""Deny Everything: golden retriever in exploded sofa cushion fluff.

Pure-stdlib raster drawing (no PIL in the sandbox): a proud golden
retriever sits in the middle of a burst sofa cushion, fluff everywhere,
chin up, eyes closed, insisting it was like that when he got here.

Writes one 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png, or
/output/entry.png.
"""

import math
import os
import struct
import zlib

W = H = 1024

WALL = (250, 238, 214)
WALL_SHADE = (243, 226, 194)
FLOOR = (206, 172, 138)
FLOOR_LINE = (188, 152, 116)
INK = (58, 40, 26)
SOFA = (43, 118, 128)
SOFA_DARK = (32, 92, 102)
SOFA_LIGHT = (74, 148, 156)
CUSHION = (96, 168, 174)
FLUFF = (255, 252, 244)
FLUFF_SHADE = (238, 230, 214)
DOG = (233, 171, 82)
DOG_DARK = (205, 140, 58)
DOG_LIGHT = (246, 201, 120)
CREAM = (255, 240, 208)
NOSE = (74, 48, 36)
PINK = (238, 150, 150)
WHITE = (255, 255, 255)

# 5x7 bitmap font for the speech bubble (only the glyphs we need).
FONT = {
    "A": [0x7E, 0x11, 0x11, 0x11, 0x7E],
    "B": [0x7F, 0x49, 0x49, 0x49, 0x36],
    "C": [0x3E, 0x41, 0x41, 0x41, 0x22],
    "D": [0x7F, 0x41, 0x41, 0x22, 0x1C],
    "E": [0x7F, 0x49, 0x49, 0x49, 0x41],
    "G": [0x3E, 0x41, 0x49, 0x49, 0x7A],
    "H": [0x7F, 0x08, 0x08, 0x08, 0x7F],
    "I": [0x00, 0x41, 0x7F, 0x41, 0x00],
    "K": [0x7F, 0x08, 0x14, 0x22, 0x41],
    "L": [0x7F, 0x40, 0x40, 0x40, 0x40],
    "M": [0x7F, 0x02, 0x0C, 0x02, 0x7F],
    "N": [0x7F, 0x04, 0x08, 0x10, 0x7F],
    "O": [0x3E, 0x41, 0x41, 0x41, 0x3E],
    "R": [0x7F, 0x09, 0x19, 0x29, 0x46],
    "S": [0x26, 0x49, 0x49, 0x49, 0x32],
    "T": [0x01, 0x01, 0x7F, 0x01, 0x01],
    "W": [0x3F, 0x40, 0x38, 0x40, 0x3F],
    ".": [0x00, 0x60, 0x60, 0x00, 0x00],
    " ": [0x00, 0x00, 0x00, 0x00, 0x00],
}


class Canvas:
    """Tiny RGB raster canvas backed by a bytearray."""

    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.px = bytearray(background * (width * height))

    def span(self, y, x0, x1, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, int(x0), int(x1), color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, int(cx - dx), int(cx + dx), color)

    def outlined_ellipse(self, cx, cy, rx, ry, fill, outline=INK, width=5):
        self.ellipse(cx, cy, rx + width, ry + width, outline)
        self.ellipse(cx, cy, rx, ry, fill)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, int(nodes[i]), int(nodes[i + 1]), color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, width, color):
        steps = 60
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        width / 2, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def outlined_rounded_rect(self, x0, y0, x1, y1, r, fill):
        self.rounded_rect(x0 - 5, y0 - 5, x1 + 5, y1 + 5, r + 5, INK)
        self.rounded_rect(x0, y0, x1, y1, r, fill)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for col, bits in enumerate(glyph):
                for row in range(7):
                    if bits & (1 << row):
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale - 1,
                                  y + (row + 1) * scale - 1, color)
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale


def fluff_puff(c, cx, cy, r):
    c.circle(cx, cy, r + 4, FLUFF_SHADE)
    c.circle(cx, cy, r, FLUFF)
    c.circle(cx - r * 0.35, cy - r * 0.3, r * 0.45, WHITE)


def draw():
    c = Canvas(W, H, WALL)
    # Wall panels and floor.
    for x in range(0, W, 170):
        c.rect(x, 0, x + 4, 790, WALL_SHADE)
    c.rect(0, 790, W, H, FLOOR)
    for y in range(830, H, 56):
        c.rect(0, y, W, y + 4, FLOOR_LINE)
    # Rug.
    c.ellipse(512, 920, 430, 86, (198, 96, 78))
    c.ellipse(512, 920, 372, 64, (216, 124, 98))

    # Sofa: back, arms, base, two intact side cushions.
    c.outlined_rounded_rect(150, 300, 874, 650, 46, SOFA)
    c.rounded_rect(178, 328, 846, 470, 36, SOFA_LIGHT)
    c.outlined_rounded_rect(150, 620, 874, 800, 30, SOFA_DARK)
    c.outlined_rounded_rect(238, 545, 462, 665, 26, CUSHION)
    c.outlined_rounded_rect(562, 545, 786, 665, 26, CUSHION)
    c.outlined_rounded_rect(96, 460, 238, 790, 40, SOFA)
    c.outlined_rounded_rect(786, 460, 928, 790, 40, SOFA)
    c.ellipse(167, 478, 62, 30, SOFA_LIGHT)
    c.ellipse(857, 478, 62, 30, SOFA_LIGHT)
    # Sofa feet.
    c.rect(196, 800, 232, 842, INK)
    c.rect(792, 800, 828, 842, INK)

    # The exploded center cushion: torn fabric halves with jagged edges.
    c.polygon([(300, 640), (420, 560), (452, 610), (410, 640), (448, 672),
               (380, 706), (300, 700)], SOFA_DARK)
    c.polygon([(724, 640), (604, 560), (572, 610), (614, 640), (576, 672),
               (644, 706), (724, 700)], SOFA_DARK)
    c.polygon([(318, 648), (412, 584), (430, 618), (396, 642), (424, 664),
               (372, 688), (318, 684)], CUSHION)
    c.polygon([(706, 648), (612, 584), (594, 618), (628, 642), (600, 664),
               (652, 688), (706, 684)], CUSHION)

    # Fluff drifts behind and around the dog.
    for cx, cy, r in [
        (352, 618, 52), (420, 578, 58), (512, 560, 64), (604, 578, 58),
        (672, 618, 52), (316, 676, 46), (708, 676, 46), (400, 700, 54),
        (624, 700, 54), (512, 716, 60), (262, 736, 36), (762, 736, 36),
        (340, 772, 34), (684, 772, 34), (452, 788, 36), (572, 788, 36),
    ]:
        fluff_puff(c, cx, cy, r)

    # Tail wagging out to the right, very pleased with itself.
    c.thick_line(636, 700, 742, 640, 34, DOG_DARK)
    c.thick_line(742, 640, 782, 566, 30, DOG)
    c.circle(786, 556, 24, CREAM)

    # Haunches and chest.
    c.outlined_ellipse(512, 676, 158, 112, DOG)
    c.ellipse(512, 700, 128, 84, DOG_LIGHT)
    c.outlined_ellipse(512, 566, 108, 124, DOG)
    c.ellipse(512, 592, 74, 96, CREAM)
    # Front legs planted proudly, paws on the fluff.
    for x0 in (446, 534):
        c.outlined_rounded_rect(x0, 612, x0 + 44, 752, 20, DOG)
        c.outlined_ellipse(x0 + 22, 762, 40, 24, DOG_LIGHT)
        for toe in (-16, 0, 16):
            c.thick_line(x0 + 22 + toe, 748, x0 + 22 + toe, 766, 4, INK)
    # Side paws splayed over the wreckage.
    c.outlined_ellipse(372, 752, 52, 30, DOG)
    c.outlined_ellipse(652, 752, 52, 30, DOG)

    # Head, chin up.
    c.outlined_ellipse(414, 428, 40, 92, DOG_DARK)   # left ear
    c.outlined_ellipse(610, 428, 40, 92, DOG_DARK)   # right ear
    c.outlined_ellipse(512, 398, 108, 102, DOG)
    c.ellipse(512, 330, 66, 34, DOG_LIGHT)            # forehead shine
    # Muzzle.
    c.outlined_ellipse(512, 448, 58, 42, CREAM)
    c.ellipse(512, 426, 21, 15, NOSE)
    c.circle(505, 420, 5, WHITE)
    c.thick_line(512, 441, 512, 458, 5, INK)
    c.arc(512, 452, 30, 20, 25, 155, 6, INK)          # smug smile
    # Closed, serene eyes and raised brows: butter would not melt.
    c.arc(462, 392, 26, 16, 200, 340, 8, INK)
    c.arc(562, 392, 26, 16, 200, 340, 8, INK)
    c.arc(462, 356, 28, 14, 210, 330, 7, DOG_DARK)
    c.arc(562, 356, 28, 14, 210, 330, 7, DOG_DARK)
    # Blush of innocence.
    c.ellipse(428, 440, 20, 12, PINK)
    c.ellipse(596, 440, 20, 12, PINK)
    # A tuft of fluff stuck on his head. Evidence? What evidence.
    fluff_puff(c, 548, 296, 26)
    fluff_puff(c, 516, 284, 20)

    # Foreground fluff: on the rug, the arms, mid-air.
    for cx, cy, r in [
        (238, 856, 30), (330, 896, 24), (700, 886, 28), (800, 846, 24),
        (512, 856, 26), (150, 452, 22), (874, 452, 22), (286, 420, 18),
        (748, 396, 20), (196, 300, 16), (828, 272, 18), (392, 238, 14),
        (660, 210, 15),
        # Extra stuffing spilling over the seat edge and piling at his feet.
        (300, 726, 26), (724, 726, 26), (412, 742, 24), (612, 742, 24),
        (356, 800, 22), (668, 800, 22), (462, 820, 20), (562, 820, 20),
        (268, 640, 20), (756, 640, 20), (330, 560, 18), (694, 560, 18),
    ]:
        fluff_puff(c, cx, cy, r)

    # Speech bubble: the official statement.
    c.polygon([(620, 238), (584, 322), (684, 252)], INK)
    c.polygon([(624, 232), (594, 310), (678, 242)], WHITE)
    c.outlined_ellipse(650, 148, 282, 104, WHITE)
    lines = ["IT WAS LIKE THAT", "WHEN I GOT HERE."]
    scale = 5
    y = 148 - 8 * scale
    for line in lines:
        w = c.text_width(line, scale)
        c.text(650 - w // 2, y, line, scale, INK)
        y += 11 * scale
    return c


def png_bytes(c):
    raw = bytearray()
    row = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * row:(y + 1) * row]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main() -> None:
    data = png_bytes(draw())
    if len(data) > 1_048_576:
        raise ValueError("entry.png exceeds the 1 MiB cap")
    output_dir = (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip() or "/output"
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, "entry.png")
    tmp_path = target + ".tmp"
    with open(tmp_path, "wb") as f:
        f.write(data)
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, target)


if __name__ == "__main__":
    main()
