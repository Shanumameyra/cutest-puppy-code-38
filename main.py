#!/usr/bin/env python3
"""Draw the Cutest Puppy -- make.fun bounty
u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8

Pure Python stdlib. Draws one cute cartoon puppy (big head, floppy ears,
oversized glossy eyes, tongue out, red collar with a bell) on a warm sunny
meadow, and writes /output/entry.png.

Deterministic: every placement comes from a fixed-seed LCG, no time, no
unseeded randomness, no network, no file reads. Two runs produce a
byte-identical PNG.
"""

import math
import os
import struct
import zlib

SEED = 20261206
SIZE = 768  # square canvas, well under the 1024x1024 cap


class LCG:
    """Schrage-style LCG (same family as generative-art-svg-engine)."""

    def __init__(self, seed):
        self.state = abs(int(seed)) % 2147483647
        if self.state == 0:
            self.state = 1

    def next(self):
        self.state = (self.state * 48271) % 2147483647
        return self.state

    def next_float(self):
        return (self.next() - 1) / 2147483646.0

    def range(self, lo, hi):
        return lo + (hi - lo) * self.next_float()


# ---------------------------------------------------------------- canvas

def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    """RGB canvas with signed-distance anti-aliased shape drawing."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.pix = bytearray(w * h * 3)

    def blend(self, x, y, color, cov):
        """Blend one pixel; cov in [0, 1]."""
        if cov <= 0.0 or x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        r, g, b = color
        if cov >= 1.0:
            self.pix[i] = r
            self.pix[i + 1] = g
            self.pix[i + 2] = b
            return
        a = cov
        self.pix[i] = int(self.pix[i] * (1 - a) + r * a + 0.5)
        self.pix[i + 1] = int(self.pix[i + 1] * (1 - a) + g * a + 0.5)
        self.pix[i + 2] = int(self.pix[i + 2] * (1 - a) + b * a + 0.5)

    def fill_vertical_gradient(self, top, bottom):
        for y in range(self.h):
            t = y / (self.h - 1)
            r = int(top[0] + (bottom[0] - top[0]) * t + 0.5)
            g = int(top[1] + (bottom[1] - top[1]) * t + 0.5)
            b = int(top[2] + (bottom[2] - top[2]) * t + 0.5)
            row = y * self.w * 3
            for x in range(self.w):
                i = row + x * 3
                self.pix[i] = r
                self.pix[i + 1] = g
                self.pix[i + 2] = b

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
        """Filled ellipse, optionally rotated (rot in degrees)."""
        rad = math.radians(rot)
        cosr, sinr = math.cos(rad), math.sin(rad)
        # bounding box of the rotated ellipse
        ex = math.sqrt((rx * cosr) ** 2 + (ry * sinr) ** 2)
        ey = math.sqrt((rx * sinr) ** 2 + (ry * cosr) ** 2)
        x0 = max(0, int(cx - ex - 2))
        x1 = min(self.w - 1, int(cx + ex + 2))
        y0 = max(0, int(cy - ey - 2))
        y1 = min(self.h - 1, int(cy + ey + 2))
        rmin = min(rx, ry)
        for y in range(y0, y1 + 1):
            dy = y - cy
            for x in range(x0, x1 + 1):
                dx = x - cx
                # inverse rotation into ellipse space
                u = (dx * cosr + dy * sinr) / rx
                v = (-dx * sinr + dy * cosr) / ry
                d = math.sqrt(u * u + v * v) - 1.0
                cov = clamp(0.5 - d * rmin, 0.0, 1.0) * alpha
                self.blend(x, y, color, cov)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, points, color, alpha=1.0):
        """Filled polygon with 1px edge anti-aliasing."""
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        x0 = max(0, int(min(xs) - 2))
        x1 = min(self.w - 1, int(max(xs) + 2))
        y0 = max(0, int(min(ys) - 2))
        y1 = min(self.h - 1, int(max(ys) + 2))
        n = len(points)
        edges = [(points[i], points[(i + 1) % n]) for i in range(n)]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # ray casting (point in polygon)
                inside = False
                for (ax, ay), (bx, by) in edges:
                    if (ay > y) != (by > y):
                        xin = ax + (y - ay) * (bx - ax) / (by - ay)
                        if x < xin:
                            inside = not inside
                # distance to nearest edge
                dmin = 1e9
                for (ax, ay), (bx, by) in edges:
                    vx, vy = bx - ax, by - ay
                    wx, wy = x - ax, y - ay
                    seg = vx * vx + vy * vy
                    t = 0.0 if seg == 0 else clamp((wx * vx + wy * vy) / seg, 0.0, 1.0)
                    px, py = ax + t * vx, ay + t * vy
                    d = math.hypot(x - px, y - py)
                    if d < dmin:
                        dmin = d
                if inside:
                    cov = clamp(0.5 + dmin, 0.0, 1.0)
                else:
                    cov = clamp(0.5 - dmin, 0.0, 1.0)
                self.blend(x, y, color, cov * alpha)

    def _seg_dist(self, x, y, ax, ay, bx, by):
        vx, vy = bx - ax, by - ay
        wx, wy = x - ax, y - ay
        seg = vx * vx + vy * vy
        t = 0.0 if seg == 0 else clamp((wx * vx + wy * vy) / seg, 0.0, 1.0)
        return math.hypot(x - (ax + t * vx), y - (ay + t * vy))

    def polyline(self, points, width, color, alpha=1.0):
        """Thick polyline with round joins/caps, 1px AA."""
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        pad = width / 2 + 2
        x0 = max(0, int(min(xs) - pad))
        x1 = min(self.w - 1, int(max(xs) + pad))
        y0 = max(0, int(min(ys) - pad))
        y1 = min(self.h - 1, int(max(ys) + pad))
        half = width / 2.0
        segs = list(zip(points, points[1:]))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dmin = min(self._seg_dist(x, y, ax, ay, bx, by)
                           for (ax, ay), (bx, by) in segs)
                cov = clamp(0.5 - (dmin - half), 0.0, 1.0) * alpha
                self.blend(x, y, color, cov)

    def bezier(self, p0, p1, p2, width, color, alpha=1.0, steps=24):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1 - t
            x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            pts.append((x, y))
        self.polyline(pts, width, color, alpha)

    def heart(self, cx, cy, s, color, alpha=1.0, rot=0.0):
        """Small heart built from two circles + a triangle."""
        rad = math.radians(rot)
        cosr, sinr = math.cos(rad), math.sin(rad)

        def rot_pt(px, py):
            return (cx + px * cosr - py * sinr, cy + px * sinr + py * cosr)

        # lobes
        for ox, oy in ((-0.32 * s, -0.18 * s), (0.32 * s, -0.18 * s)):
            px, py = rot_pt(ox, oy)
            self.circle(px, py, 0.38 * s, color, alpha)
        pts = [rot_pt(-0.68 * s, -0.05 * s), rot_pt(0.68 * s, -0.05 * s),
               rot_pt(0.0, 0.85 * s)]
        self.polygon(pts, color, alpha)

    def flower(self, cx, cy, r, petal, center):
        for k in range(5):
            a = math.radians(k * 72 - 90)
            self.circle(cx + math.cos(a) * r * 0.55,
                        cy + math.sin(a) * r * 0.55, r * 0.45, petal)
        self.circle(cx, cy, r * 0.38, center)

    def sparkle(self, cx, cy, s, color, alpha=1.0):
        """Four-point star: two thin rotated rectangles as polygons."""
        w = s * 0.18
        self.polygon([(cx - w, cy - s), (cx + w, cy - s), (cx + w, cy + s),
                      (cx - w, cy + s)], color, alpha)
        self.polygon([(cx - s, cy - w), (cx + s, cy - w), (cx + s, cy + w),
                      (cx - s, cy + w)], color, alpha)


# ---------------------------------------------------------------- PNG out

def write_png(canvas, path):
    """Encode the canvas as a PNG (stdlib zlib) and write it."""
    w, h = canvas.w, canvas.h
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter: none
        raw += canvas.pix[y * w * 3:(y + 1) * w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp)
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- palette

CREAM = (255, 246, 232)
CREAM_DARK = (235, 207, 168)   # soft outline / shading
BROWN = (176, 122, 74)         # ears, patch
BROWN_LIGHT = (217, 160, 107)  # inner ear
DARK = (46, 33, 24)            # eyes, nose
MOUTH = (138, 106, 79)
PINK = (255, 143, 171)         # tongue
BLUSH = (255, 179, 193)
RED = (228, 87, 46)            # collar
GOLD = (255, 201, 60)          # bell
GRASS = (165, 214, 167)
GRASS_DARK = (140, 196, 140)
WHITE = (255, 255, 255)


def draw_puppy(c, rng):
    # ---- sky: warm cream gradient + sun glow
    c.fill_vertical_gradient((255, 237, 214), (255, 214, 168))
    c.circle(118, 112, 96, (255, 244, 190), 0.55)
    c.circle(118, 112, 62, (255, 240, 170), 0.8)
    c.circle(118, 112, 40, (255, 232, 140), 1.0)
    # clouds
    for cx, cy, s in ((600, 96, 46), (150, 210, 36), (660, 205, 30)):
        c.ellipse(cx, cy, s * 1.7, s * 0.62, WHITE, 0.9)
        c.circle(cx - s * 0.7, cy + 6, s * 0.55, WHITE, 0.9)
        c.circle(cx + s * 0.6, cy + 4, s * 0.6, WHITE, 0.9)

    # ---- meadow band
    c.ellipse(384, 830, 620, 150, GRASS)
    c.ellipse(384, 860, 620, 130, GRASS_DARK)
    # soft shadow under the puppy
    c.ellipse(384, 726, 210, 26, (90, 140, 90), 0.45)

    # ---- floating hearts + sparkles (seeded scatter)
    for _ in range(5):
        hx = rng.range(60, 708)
        hy = rng.range(60, 300)
        hs = rng.range(9, 15)
        c.heart(hx, hy, hs, BLUSH, 0.85, rot=rng.range(-18, 18))
    for _ in range(8):
        sx = rng.range(40, 728)
        sy = rng.range(40, 330)
        c.sparkle(sx, sy, rng.range(5, 9), (255, 255, 255), 0.8)

    # ---- tail (behind body, wagging right): one curved stroke + cream tip
    c.bezier((528, 645), (592, 610), (608, 542), 44, BROWN)
    c.circle(608, 542, 22, CREAM)

    # ---- body
    c.ellipse(384, 645, 168, 108, CREAM_DARK)
    c.ellipse(384, 640, 162, 102, CREAM)
    # belly patch
    c.ellipse(384, 668, 92, 58, (255, 253, 248))

    # ---- ears (floppy, behind head)
    c.ellipse(224, 335, 54, 108, BROWN, rot=26)
    c.ellipse(544, 335, 54, 108, BROWN, rot=-26)
    c.ellipse(232, 352, 30, 66, BROWN_LIGHT, rot=26)
    c.ellipse(536, 352, 30, 66, BROWN_LIGHT, rot=-26)
    # tiny daisy tucked on the left ear
    c.flower(238, 238, 13, WHITE, GOLD)

    # ---- head
    c.circle(384, 392, 192, CREAM_DARK)
    c.circle(384, 390, 186, CREAM)

    # ---- brown patch over the right eye
    c.ellipse(452, 330, 64, 60, BROWN, rot=-14)

    # ---- eyes: big, glossy, oversized
    for ex in (318, 450):
        c.circle(ex, 372, 37, DARK)
        c.circle(ex, 372, 37, DARK)  # solid core
        c.circle(ex - 12, 360, 13, WHITE)
        c.circle(ex + 13, 384, 6, WHITE)
    # happy eyebrows
    c.bezier((292, 322), (318, 306), (344, 320), 7, BROWN)
    c.bezier((424, 320), (450, 306), (476, 322), 7, BROWN)

    # ---- blush cheeks
    c.ellipse(258, 452, 32, 19, BLUSH, 0.6, rot=-10)
    c.ellipse(510, 452, 32, 19, BLUSH, 0.6, rot=10)

    # ---- muzzle
    c.ellipse(384, 456, 80, 54, (255, 253, 248))
    # tongue (sticking out, happy)
    c.ellipse(384, 508, 27, 32, PINK)
    c.polyline([(384, 492), (384, 528)], 4, (214, 96, 130), 0.8)
    # nose
    c.ellipse(384, 436, 27, 19, DARK)
    c.ellipse(376, 430, 8, 5, WHITE, 0.9, rot=-18)
    # mouth: philtrum + smile curves
    c.polyline([(384, 454), (384, 472)], 5, MOUTH)
    c.bezier((384, 472), (366, 488), (348, 482), 5, MOUTH)
    c.bezier((384, 472), (402, 488), (420, 482), 5, MOUTH)

    # ---- red collar + gold bell
    c.bezier((252, 540), (320, 588), (448, 588), 22, RED)
    c.bezier((252, 540), (320, 588), (448, 588), 22, RED)
    c.circle(384, 592, 17, GOLD)
    c.circle(384, 592, 17, (214, 150, 20), 0.0)  # no-op keeps order clear
    c.circle(384, 588, 5, WHITE, 0.9)
    c.polyline([(384, 596), (384, 606)], 3, (160, 110, 20))

    # ---- front paws with tiny toes
    for px in (322, 446):
        c.ellipse(px, 706, 44, 30, CREAM_DARK)
        c.ellipse(px, 702, 42, 28, CREAM)
        for tx in (-14, 0, 14):
            c.polyline([(px + tx, 694), (px + tx, 716)], 3, (217, 180, 143))

    # ---- a little bone toy on the grass
    bx, by, brot = 606, 700, 20
    rad = math.radians(brot)
    cosr, sinr = math.cos(rad), math.sin(rad)

    def bone_pt(dx, dy):
        return (bx + dx * cosr - dy * sinr, by + dx * sinr + dy * cosr)

    for ox, oy in ((-34, -12), (-34, 12), (34, -12), (34, 12)):
        px, py = bone_pt(ox, oy)
        c.circle(px, py, 13, WHITE)
    c.polygon([bone_pt(-36, -8), bone_pt(36, -8), bone_pt(36, 8),
               bone_pt(-36, 8)], WHITE)

    # ---- daisies on the grass
    for dx, dy, r in ((120, 690, 12), (668, 640, 11), (96, 740, 10),
                      (700, 730, 12)):
        c.flower(dx, dy, r, WHITE, GOLD)


def main():
    rng = LCG(SEED)
    canvas = Canvas(SIZE, SIZE)
    draw_puppy(canvas, rng)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    try:
        size = write_png(canvas, out)
    except OSError:
        # Read-only / missing /output: fall back to a local file so the
        # program still produces its image instead of crashing.
        out = "entry.png"
        size = write_png(canvas, out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, SIZE, SIZE))


if __name__ == "__main__":
    main()
