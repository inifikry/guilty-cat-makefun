#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Draws one flat-cartoon PNG with the Python standard library only:
a dramatically guilty orange cat beside a knocked-over coffee mug,
insisting it has never seen that mug before. Rendered at 2x and
box-downsampled for smooth edges, then encoded as a PNG by hand.
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
DW = DH = 1024             # design size
W = DW * S
H = DH * S
buf = bytearray(W * H * 3)

# palette
INK = (58, 36, 28)
WALL = (250, 231, 199)
WALL2 = (244, 214, 172)
FLOOR = (196, 138, 90)
FLOOR_D = (172, 114, 70)
SHADOW = (168, 108, 66)
ORANGE = (245, 156, 58)
ORANGE_D = (214, 112, 32)
CREAM = (255, 243, 222)
PINK = (244, 140, 152)
PINK_D = (222, 96, 116)
WHITE = (255, 255, 255)
COFFEE = (101, 58, 30)
COFFEE_L = (140, 88, 48)
COFFEE_D = (74, 40, 20)
TEAL = (38, 150, 158)
TEAL_D = (24, 112, 122)
BLUE = (120, 200, 240)
RED = (214, 64, 64)
GOLD = (250, 196, 64)
GREY = (170, 160, 150)


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    n = x1 - x0 + 1
    buf[i:i + n * 3] = bytes(color) * n


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        span(y, int(x0 * S), int(x1 * S), color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    y0, y1 = int(cy - ry), int(cy + ry)
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, int(cx - dx), int(cx + dx), color)


def ellipse_o(cx, cy, rx, ry, color, ow=6):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, color)


def poly(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, int(xs[i]), int(xs[i + 1]), color)


def rot_ellipse_pts(cx, cy, rx, ry, deg, n=48):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def rot_ellipse(cx, cy, rx, ry, deg, color):
    poly(rot_ellipse_pts(cx, cy, rx, ry, deg), color)


def line(x1, y1, x2, y2, w, color):
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * w / 2, dx / length * w / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    ellipse(x1, y1, w / 2, w / 2, color)
    ellipse(x2, y2, w / 2, w / 2, color)


def line_o(x1, y1, x2, y2, w, color, ow=10):
    line(x1, y1, x2, y2, w + ow, INK)
    line(x1, y1, x2, y2, w, color)


def polyline(points, w, color):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        line(x1, y1, x2, y2, w, color)


def polyline_o(points, w, color, ow=10):
    polyline(points, w + ow, INK)
    polyline(points, w, color)


def arc_pts(cx, cy, rx, ry, a0, a1, n=28):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color)


def blob(cx, cy, rx, ry, wobbles, color):
    pts = []
    n = len(wobbles)
    for i in range(72):
        t = 2 * math.pi * i / 72
        k = wobbles[i * n // 72 % n]
        pts.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    poly(pts, color)


# ---- tiny 5x7 bitmap font (only what the caption needs, plus friends) ----
FONT = {
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'B': ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    'C': [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    'D': ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'I': [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    'K': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'M': ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    'N': ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'V': ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'W': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    'Y': ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    '!': ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    ' ': ["....."] * 7,
}


def text(s, cx, y, scale, color):
    adv = 6 * scale
    x = cx - adv * len(s) / 2
    for ch in s:
        glyph = FONT[ch]
        for row, linebits in enumerate(glyph):
            for col, bit in enumerate(linebits):
                if bit == '#':
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale,
                         color)
        x += adv


def paw_print(cx, cy, scale, color, rot=0):
    a = math.radians(rot)
    def place(dx, dy, rx, ry):
        px = cx + (dx * math.cos(a) - dy * math.sin(a)) * scale
        py = cy + (dx * math.sin(a) + dy * math.cos(a)) * scale
        rot_ellipse(px, py, rx * scale, ry * scale, rot, color)
    place(0, 6, 13, 10)
    place(-15, -6, 6, 8)
    place(0, -11, 6, 8)
    place(15, -6, 6, 8)


def sweat(cx, cy, r):
    poly([(cx, cy - r * 1.7), (cx + r, cy + r * 0.4), (cx - r, cy + r * 0.4)], INK)
    ellipse(cx, cy + r * 0.35, r + 3, r + 3, INK)
    poly([(cx, cy - r * 1.45), (cx + r * 0.78, cy + r * 0.35),
          (cx - r * 0.78, cy + r * 0.35)], BLUE)
    ellipse(cx, cy + r * 0.35, r * 0.8, r * 0.8, BLUE)
    ellipse(cx - r * 0.3, cy + r * 0.15, r * 0.22, r * 0.34, WHITE)


def draw():
    # ---- room ----
    rect(0, 0, DW, DH, WALL)
    rect(0, 800, DW, DH, FLOOR)
    rect(0, 792, DW, 806, FLOOR_D)
    for x in range(60, DW, 170):
        line(x, 806, x - 46, DH, 5, FLOOR_D)
    # crooked picture frame with a fish (chaos happened here)
    poly([(66, 84), (306, 52), (330, 208), (90, 240)], INK)
    poly([(84, 98), (292, 70), (312, 196), (104, 224)], (214, 236, 240))
    ellipse(198, 148, 62, 30, TEAL)
    poly([(252, 148), (292, 118), (292, 178)], TEAL)
    ellipse(168, 140, 7, 7, WHITE)
    ellipse(168, 140, 3.5, 3.5, INK)
    # wall dots / wallpaper
    for x in range(40, DW, 128):
        for y in range(300, 780, 128):
            if x < 700 or y > 420:
                ellipse(x + (64 if (y // 128) % 2 else 0), y, 5, 5, WALL2)

    # shadows
    ellipse(400, 936, 320, 42, SHADOW)
    ellipse(815, 912, 215, 34, SHADOW)

    # ---- coffee spill (under mug, reaching toward the cat) ----
    blob(768, 892, 252, 62,
         [1.0, 0.92, 1.08, 0.95, 1.12, 0.9, 1.05, 0.94, 1.1, 0.96, 1.02, 0.93],
         COFFEE)
    blob(740, 884, 180, 40,
         [1.0, 0.9, 1.1, 0.95, 1.06, 0.92, 1.08, 0.97], COFFEE_L)
    for cx, cy, r in ((512, 918, 13), (556, 946, 9), (972, 842, 12),
                      (928, 958, 10), (640, 962, 8), (488, 880, 7)):
        ellipse(cx, cy, r, r * 0.62, COFFEE)
    # paw prints IN the spill, leading from mug to cat: the evidence trail
    paw_print(812, 918, 1.2, (226, 190, 150), rot=-70)
    paw_print(700, 936, 1.2, (226, 190, 150), rot=-95)
    paw_print(660, 972, 1.0, COFFEE, rot=-80)

    # ---- tail: puffed stiff, zigzag of alarm (left side, kept low) ----
    tail = [(246, 866), (120, 838), (76, 726), (138, 636), (104, 552)]
    polyline_o(tail, 66, ORANGE, ow=12)
    for x, y, a in ((140, 790, -40), (96, 686, 24), (126, 596, -26)):
        line(x - 28, y, x + 28, y + a * 0.4, 16, ORANGE_D)
    # spiky puffed tip so it reads as a tail, not a raised arm
    poly([(104, 552), (62, 486), (102, 500), (104, 440), (132, 494),
          (168, 456), (152, 530), (182, 540), (140, 578)], INK)
    poly([(104, 548), (76, 500), (106, 510), (108, 468), (128, 506),
          (154, 482), (142, 532), (162, 540), (132, 564)], ORANGE_D)

    # ---- ears, flattened sideways in guilt (behind head) ----
    poly([(214, 268), (52, 330), (176, 442)], INK)
    poly([(208, 286), (82, 336), (182, 420)], ORANGE)
    poly([(196, 318), (118, 344), (186, 398)], PINK)
    poly([(556, 268), (722, 336), (596, 446)], INK)
    poly([(562, 286), (692, 340), (590, 424)], ORANGE)
    poly([(574, 318), (654, 346), (586, 400)], PINK)

    # ---- body ----
    ellipse_o(388, 724, 218, 238, ORANGE, ow=7)
    ellipse(388, 786, 132, 158, CREAM)
    # hind feet splayed
    ellipse_o(238, 930, 100, 44, ORANGE)
    ellipse_o(548, 930, 100, 44, ORANGE)
    for fx in (238, 548):
        for dx in (-38, 0, 38):
            line(fx + dx, 902, fx + dx, 928, 6, INK)
    paw_print(548, 922, 0.9, COFFEE)   # coffee on the foot, too

    # ---- raised guilty paw, frozen mid-air, dripping ----
    line_o(548, 668, 668, 536, 76, ORANGE, ow=12)
    ellipse_o(682, 508, 60, 68, ORANGE)
    ellipse(682, 526, 27, 21, PINK)                    # main pad
    for dx, dy in ((-38, -34), (-13, -48), (14, -48), (39, -32)):
        ellipse(682 + dx, 508 + dy, 12, 15, PINK)      # toe beans
    for x, y in ((616, 430), (756, 424), (782, 520)):  # tremble marks
        line(x, y, x + 22, y - 26, 8, INK)
    line(660, 566, 660, 612, 9, COFFEE)                # drip from paw
    ellipse(660, 626, 10, 14, COFFEE)

    # ---- other paw pressed to chest: "who, me?" ----
    line_o(252, 664, 338, 736, 72, ORANGE, ow=12)
    ellipse_o(352, 744, 58, 48, ORANGE)
    for dx in (-30, 0, 30):
        line(352 + dx, 712, 352 + dx, 736, 6, INK)
    # coffee splatter on the chest/belly: caught red-pawed
    for cx, cy, r in ((452, 700, 11), (486, 744, 8), (428, 762, 7),
                      (500, 692, 6), (462, 806, 9)):
        ellipse(cx, cy, r, r * 0.8, COFFEE)

    # ---- head ----
    ellipse_o(388, 382, 238, 208, ORANGE, ow=7)
    # forehead + cheek stripes
    for dx in (-72, 0, 72):
        line(388 + dx, 196, 388 + dx, 252, 17, ORANGE_D)
    for sx, sy, ex, ey in ((176, 420, 238, 436), (182, 472, 240, 476),
                            (600, 420, 538, 436), (594, 472, 536, 476)):
        line(sx, sy, ex, ey, 14, ORANGE_D)
    # muzzle
    ellipse(388, 482, 128, 84, CREAM)
    # worried raised brows (inner ends high)
    line(232, 272, 344, 238, 15, INK)
    line(544, 272, 432, 238, 15, INK)
    # huge eyes, pupils darted sideways toward the mug
    for ex in (296, 480):
        ellipse_o(ex, 362, 64, 76, WHITE)
        ellipse(ex + 30, 344, 27, 36, INK)
        ellipse(ex + 39, 330, 9, 12, WHITE)
    # nose + wavy guilty mouth
    poly([(358, 442), (418, 442), (388, 474)], INK)
    poly([(366, 448), (410, 448), (388, 468)], PINK_D)
    polyline([(388, 474), (388, 492)], 7, INK)
    mouth = [(330 + 12 * i, 508 + (11 if i % 2 else -4)) for i in range(11)]
    polyline(mouth, 8, INK)
    # drooping whiskers
    for sx, sy, ex, ey in ((292, 470, 168, 492), (296, 500, 182, 544),
                           (484, 470, 608, 492), (480, 500, 594, 544)):
        line(sx, sy, ex, ey, 6, INK)
    # sweat drops of panic
    sweat(138, 252, 21)
    sweat(650, 238, 17)
    # collar + bell
    polyline(arc_pts(388, 540, 168, 92, 25, 155), 26, RED)
    ellipse_o(388, 640, 26, 26, GOLD, ow=5)
    line(368, 648, 408, 648, 6, INK)

    # ---- knocked-over mug, mouth toward the cat ----
    # handle first (behind body): a clear loop sticking up off the mug
    polyline_o(arc_pts(884, 664, 72, 58, -175, 58), 28, TEAL, ow=10)
    # body: a tipped trapezoid
    mug = [(726, 724), (888, 648), (946, 788), (782, 866)]
    poly([(x, y) for x, y in mug], INK)
    cxm = sum(p[0] for p in mug) / 4
    cym = sum(p[1] for p in mug) / 4
    inner = [(cxm + (x - cxm) * 0.93, cym + (y - cym) * 0.93) for x, y in mug]
    poly(inner, TEAL)
    # cream stripe + paw decal on the mug
    line(796, 700, 852, 838, 34, CREAM)
    paw_print(864, 742, 1.25, WHITE, rot=24)
    # rim + the coffee still inside
    rot_ellipse(752, 794, 46, 84, -24, INK)
    rot_ellipse(752, 794, 38, 76, -24, TEAL_D)
    rot_ellipse(748, 798, 28, 62, -24, COFFEE_D)
    rot_ellipse(740, 776, 12, 30, -24, COFFEE_L)
    # coffee pouring out of the rim into the puddle
    polyline([(726, 852), (700, 884), (688, 904)], 20, COFFEE)
    ellipse(714, 902, 11, 8, COFFEE)
    # (no steam: the drip, spill and paw prints already say "fresh")

    # ---- speech bubble: the dramatic denial ----
    poly([(596, 168), (672, 168), (566, 292)], INK)
    poly([(606, 160), (660, 160), (578, 276)], WHITE)
    rounded_rect(496, 30, 996, 182, 44, INK)
    rounded_rect(504, 38, 988, 174, 38, WHITE)
    text("I HAVE NEVER SEEN", 746, 62, 4.6, INK)
    text("THAT MUG BEFORE.", 746, 112, 4.6, INK)


def encode_png(pixels, w, h):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def downsample():
    out = bytearray(DW * DH * 3)
    for y in range(DH):
        r0 = (2 * y) * W * 3
        r1 = r0 + W * 3
        o = y * DW * 3
        for x in range(DW):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) >> 2
    return out


def main():
    draw()
    png = encode_png(downsample(), DW, DH)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
