#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — pure-stdlib PNG generator (no Pillow/numpy).

Draws a cute tiny robot holding a cup of coffee, 1024x1024, warm cozy palette.
Writes entry.png next to this script.
"""
import math
import struct
import zlib

W = H = 1024

# ---------------- palette ----------------
CREAM_TOP = (250, 232, 196)
CREAM_BOT = (244, 205, 155)
GLOW = (255, 244, 214)
TEAL = (110, 196, 178)
TEAL_DK = (74, 158, 141)
TEAL_LT = (178, 226, 214)
BELLY = (214, 240, 231)
ORANGE = (232, 138, 74)
ORANGE_DK = (205, 106, 52)
TERRA = (214, 108, 74)
TERRA_DK = (176, 82, 52)
COFFEE = (107, 66, 38)
LATTE = (245, 222, 190)
DARK = (58, 46, 40)
WHITE = (255, 255, 255)
PINK = (244, 160, 170)
PINK_SOFT = (250, 200, 205)
YELLOW = (252, 209, 106)
BROWN = (146, 96, 58)

# ---------------- canvas ----------------
buf = bytearray(W * H * 3)


def px(x, y):
    return (y * W + x) * 3


def set_px(x, y, color, alpha=1.0):
    if x < 0 or y < 0 or x >= W or y >= H:
        return
    i = px(x, y)
    if alpha >= 1.0:
        buf[i], buf[i + 1], buf[i + 2] = color
    else:
        buf[i] = int(buf[i] * (1 - alpha) + color[0] * alpha)
        buf[i + 1] = int(buf[i + 1] * (1 - alpha) + color[1] * alpha)
        buf[i + 2] = int(buf[i + 2] * (1 - alpha) + color[2] * alpha)


def fill_rect(x0, y0, x1, y1, color, alpha=1.0):
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W - 1, x1), min(H - 1, y1)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(x, y, color, alpha)


def fill_circle(cx, cy, r, color, alpha=1.0):
    r2 = r * r
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r2 - dy * dy)))
        for x in range(cx - dx, cx + dx + 1):
            set_px(x, y, color, alpha)


def fill_ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        for x in range(cx - dx, cx + dx + 1):
            set_px(x, y, color, alpha)


def fill_rounded_rect(x0, y0, x1, y1, r, color, alpha=1.0):
    fill_rect(x0 + r, y0, x1 - r, y1, color, alpha)
    fill_rect(x0, y0 + r, x1, y1 - r, color, alpha)
    fill_circle(x0 + r, y0 + r, r, color, alpha)
    fill_circle(x1 - r, y0 + r, r, color, alpha)
    fill_circle(x0 + r, y1 - r, r, color, alpha)
    fill_circle(x1 - r, y1 - r, r, color, alpha)


def fill_polygon(points, color, alpha=1.0):
    """Scanline polygon fill."""
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                set_px(x, y, color, alpha)


def thick_line(x0, y0, x1, y1, w, color, alpha=1.0):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist))
    for i in range(steps + 1):
        t = i / steps
        fill_circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                    max(1, w // 2), color, alpha)


def arc(cx, cy, r, a0, a1, w, color, alpha=1.0):
    steps = max(8, int(r * (a1 - a0)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        fill_circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
                    max(1, w // 2), color, alpha)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------- background ----------------
for y in range(H):
    c = lerp(CREAM_TOP, CREAM_BOT, y / H)
    for x in range(W):
        set_px(x, y, c)

# soft radial glow behind the robot
for y in range(H):
    for x in range(W):
        d = math.hypot(x - 512, y - 520) / 560.0
        if d < 1.0:
            set_px(x, y, GLOW, 0.45 * (1 - d) ** 2)

# tiny sparkles / dots in the background
for (sx, sy, sr) in [(150, 180, 7), (880, 150, 6), (905, 330, 8), (120, 420, 6),
                     (860, 620, 7), (140, 700, 8), (820, 830, 6), (190, 880, 7),
                     (700, 130, 5), (320, 120, 5)]:
    fill_circle(sx, sy, sr, YELLOW, 0.85)
    fill_circle(sx, sy, sr // 2, WHITE, 0.9)

# little hearts in the background
def heart(cx, cy, s, color, alpha=1.0):
    fill_circle(cx - int(0.45 * s), cy - int(0.15 * s), int(0.5 * s), color, alpha)
    fill_circle(cx + int(0.45 * s), cy - int(0.15 * s), int(0.5 * s), color, alpha)
    fill_polygon([(cx - int(0.9 * s), cy - int(0.1 * s)),
                  (cx + int(0.9 * s), cy - int(0.1 * s)),
                  (cx, cy + int(0.95 * s))], color, alpha)

heart(205, 300, 22, PINK_SOFT, 0.9)
heart(835, 470, 18, PINK_SOFT, 0.9)
heart(790, 210, 15, PINK_SOFT, 0.85)

# coffee beans scattered on the floor
def bean(cx, cy, rx, ry, ang):
    fill_ellipse(cx, cy, rx, ry, BROWN, 0.95)
    ca, sa = math.cos(ang), math.sin(ang)
    thick_line(int(cx - sa * ry * 0.7), int(cy + ca * ry * 0.7),
               int(cx + sa * ry * 0.7), int(cy - ca * ry * 0.7), 5, (90, 56, 32), 0.95)

bean(210, 905, 34, 22, 0.5)
bean(815, 910, 30, 20, -0.4)
bean(880, 760, 24, 16, 0.9)

# ---------------- ground shadow ----------------
fill_ellipse(512, 872, 250, 42, (196, 138, 84), 0.35)

# ---------------- robot ----------------
# antenna
thick_line(512, 250, 512, 178, 12, TEAL_DK)
fill_circle(512, 168, 30, ORANGE)
fill_circle(502, 158, 10, (255, 205, 150))
# ears (side bolts)
fill_circle(352, 360, 26, TEAL_DK)
fill_circle(672, 360, 26, TEAL_DK)
fill_circle(352, 360, 12, ORANGE)
fill_circle(672, 360, 12, ORANGE)

# head
fill_rounded_rect(362, 250, 662, 478, 62, TEAL)
fill_rect(410, 258, 614, 296, TEAL_LT, 0.5)  # top sheen band (no corner circles)
# head bottom shade (kept inside the rounded corners)
fill_rect(400, 452, 624, 478, TEAL_DK, 0.25)

# eyes — big, expressive
for ex in (452, 572):
    fill_circle(ex, 362, 46, WHITE)
    fill_circle(ex, 366, 30, DARK)
    fill_circle(ex - 10, 354, 12, WHITE)   # sparkle
    fill_circle(ex + 12, 378, 6, WHITE, 0.9)
# happy closed-eye arcs above the eyes
arc(452, 366, 52, math.pi * 1.15, math.pi * 1.85, 7, DARK)
arc(572, 366, 52, math.pi * 1.15, math.pi * 1.85, 7, DARK)

# cheeks
fill_ellipse(408, 428, 30, 18, PINK)
fill_ellipse(616, 428, 30, 18, PINK)

# smile
arc(512, 402, 42, math.pi * 0.15, math.pi * 0.85, 9, DARK)

# body
fill_rounded_rect(372, 488, 652, 762, 56, TEAL)
fill_rect(416, 496, 608, 528, TEAL_LT, 0.5)  # top sheen band
# belly panel
fill_rounded_rect(420, 540, 604, 700, 40, BELLY)
# chest buttons (row above the belly, clear of the cup)
for i, bx in enumerate((462, 512, 562)):
    fill_circle(bx, 515, 13, (ORANGE, YELLOW, TEAL_DK)[i])
    fill_circle(bx - 4, 511, 4, WHITE, 0.7)

# feet (peeking out beside the saucer)
fill_rounded_rect(380, 768, 478, 812, 20, TEAL_DK)
fill_rounded_rect(546, 768, 644, 812, 20, TEAL_DK)
fill_rounded_rect(380, 768, 478, 784, 20, TEAL_LT, 0.5)
fill_rounded_rect(546, 768, 644, 784, 20, TEAL_LT, 0.5)

# arms reaching to hold the cup (in front of the body)
thick_line(392, 560, 452, 660, 34, TEAL_DK)
thick_line(632, 560, 572, 660, 34, TEAL_DK)
# little hands (mitts) gripping the cup sides
fill_circle(452, 668, 26, TEAL_LT)
fill_circle(572, 668, 26, TEAL_LT)

# ---------------- coffee cup (the star, held up front) ----------------
# saucer
fill_ellipse(512, 800, 118, 26, (255, 248, 232))
fill_ellipse(512, 794, 118, 22, (240, 214, 178))
# cup body (slightly tapered)
fill_polygon([(428, 640), (596, 640), (580, 792), (444, 792)], TERRA)
fill_polygon([(428, 640), (596, 640), (592, 690), (432, 690)], (232, 138, 96))
# cup rim
fill_ellipse(512, 640, 84, 20, (255, 244, 224))
fill_ellipse(512, 640, 70, 14, COFFEE)
# latte-art heart in the coffee
heart(512, 640, 12, LATTE, 1.0)
# handle
arc(600, 712, 34, -math.pi * 0.45, math.pi * 0.45, 16, TERRA_DK)
# cup highlight
fill_rounded_rect(452, 700, 470, 770, 8, (255, 255, 255), 0.35)

# ---------------- steam curls ----------------
def steam(x0, y0, height, phase):
    for i in range(height):
        t = i / height
        x = x0 + int(16 * math.sin(t * 5.0 + phase))
        y = y0 - i
        a = 0.55 * (1 - t)
        fill_circle(x, y, max(2, int(7 * (1 - t * 0.5))), WHITE, a)

steam(478, 622, 110, 0.0)
steam(512, 626, 130, 1.6)
steam(546, 622, 105, 3.1)

# a small heart floating above the steam
heart(600, 520, 16, PINK, 0.95)

# ---------------- PNG encode (stdlib only) ----------------
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


raw = bytearray()
for y in range(H):
    raw.append(0)  # filter: None
    raw += buf[y * W * 3:(y + 1) * W * 3]

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
png += chunk(b"IEND", b"")

with open("entry.png", "wb") as f:
    f.write(png)

print(f"entry.png: {W}x{H}, {len(png)} bytes")
