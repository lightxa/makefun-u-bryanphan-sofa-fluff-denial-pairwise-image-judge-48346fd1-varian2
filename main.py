#!/usr/bin/env python3
"""The Innocent Wig: a golden retriever sits in the crater of an exploded
sofa cushion wearing the stuffing as a judge's wig, halo tilted, one paw
sworn over its heart. Deterministic pure-stdlib cartoon, 1024x1024 PNG
written to /output/entry.png (./entry.png fallback). No text.
"""
import math, os, struct, zlib

S = 2                      # supersampling
N = 1024 * S

INK    = (43, 32, 38)
CREAM  = (255, 243, 214)
PEACH  = (255, 214, 165)
RAY    = (255, 226, 183)
TEAL   = (18, 110, 116)
TEAL_D = (11, 76, 84)
TEAL_L = (35, 143, 148)
CORAL  = (232, 84, 72)
CORAL_D= (183, 52, 52)
RUG    = (122, 44, 66)
GOLD   = (232, 158, 62)
GOLD_D = (190, 112, 38)
GOLD_L = (250, 196, 106)
MUZZLE = (255, 228, 178)
WHITE  = (255, 253, 248)
FLUFF_S= (214, 222, 235)
PINK   = (244, 141, 146)
HALO   = (255, 196, 40)


class Canvas:
    def __init__(self):
        self.px = bytearray(N * N * 3)

    def span(self, y, x0, x1, c):
        if 0 <= y < N:
            x0, x1 = max(0, int(x0)), min(N - 1, int(x1))
            if x1 >= x0:
                i = (y * N + x0) * 3
                self.px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, c):
        for yy in range(int(y * S), int((y + h) * S)):
            self.span(yy, x * S, (x + w) * S - 1, c)

    def ell(self, cx, cy, rx, ry, c):
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = (yy / S - cy) / ry
            if abs(t) <= 1:
                dx = rx * math.sqrt(1 - t * t)
                self.span(yy, (cx - dx) * S, (cx + dx) * S, c)

    def circ(self, cx, cy, r, c):
        self.ell(cx, cy, r, r, c)

    def rrect(self, x, y, w, h, r, c):
        for yy in range(int(y * S), int((y + h) * S)):
            py = yy / S
            inset = 0.0
            if py < y + r:
                inset = r - math.sqrt(max(0.0, r * r - (y + r - py) ** 2))
            elif py > y + h - r:
                inset = r - math.sqrt(max(0.0, r * r - (py - (y + h - r)) ** 2))
            self.span(yy, (x + inset) * S, (x + w - inset) * S - 1, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
            py, xs = yy / S, []
            for i in range(len(pts)):
                x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, xs[i] * S, xs[i + 1] * S, c)

    def stroke(self, pts, w, c):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / (w * 0.3)))
            for i in range(steps + 1):
                t = i / steps
                self.circ(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)

    def arc(self, cx, cy, rx, ry, a0, a1, w, c):
        pts = [(cx + rx * math.cos(math.radians(a)),
                cy + ry * math.sin(math.radians(a)))
               for a in [a0 + (a1 - a0) * i / 40 for i in range(41)]]
        self.stroke(pts, w, c)

    def oell(self, cx, cy, rx, ry, fill, ow=6):
        self.ell(cx, cy, rx + ow, ry + ow, INK)
        self.ell(cx, cy, rx, ry, fill)

    def orrect(self, x, y, w, h, r, fill, ow=6):
        self.rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, INK)
        self.rrect(x, y, w, h, r, fill)

    def opoly(self, pts, fill, ow=6):
        self.poly(pts, fill)
        self.stroke(pts + [pts[0]], ow * 1.5, INK)

    def save(self, path):
        out = bytearray(1024 * 1024 * 3)
        for y in range(1024):
            for x in range(1024):
                acc = [0, 0, 0]
                for dy in range(S):
                    base = ((y * S + dy) * N + x * S) * 3
                    for dx in range(S):
                        j = base + dx * 3
                        acc[0] += self.px[j]; acc[1] += self.px[j + 1]; acc[2] += self.px[j + 2]
                k = (y * 1024 + x) * 3
                out[k:k + 3] = bytes(v // (S * S) for v in acc)
        raw = b"".join(b"\x00" + bytes(out[y * 3072:(y + 1) * 3072]) for y in range(1024))
        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
        png = (b"\x89PNG\r\n\x1a\n" +
               chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
               chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)


cv = Canvas()


def puff(cx, cy, r):
    for dx, dy, k in [(-0.75, 0.25, 0.62), (0.75, 0.25, 0.62), (0, 0.38, 0.8)]:
        cv.circ(cx + dx * r, cy + dy * r + 7, r * k, FLUFF_S)
    for dx, dy, k in [(-0.78, 0.18, 0.6), (0.78, 0.18, 0.6), (-0.38, -0.3, 0.68),
                      (0.38, -0.3, 0.68), (0, 0.05, 0.85), (0, -0.52, 0.58)]:
        cv.circ(cx + dx * r, cy + dy * r, r * k, WHITE)
    cv.arc(cx - r * 0.3, cy, r * 0.28, r * 0.2, 200, 340, 4, FLUFF_S)
    cv.arc(cx + r * 0.35, cy + r * 0.15, r * 0.24, r * 0.17, 200, 340, 4, FLUFF_S)


def sparkle(cx, cy, r):
    cv.poly([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
             (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
             (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
             (cx - r * 0.22, cy - r * 0.22)], HALO)


def backdrop():
    cv.rect(0, 0, 1024, 1024, PEACH)
    for i in range(16):  # sunburst rays behind the throne of denial
        if i % 2:
            continue
        a0, a1 = math.radians(i * 22.5), math.radians(i * 22.5 + 11)
        cv.poly([(512, 450),
                 (512 + 900 * math.cos(a0), 450 + 900 * math.sin(a0)),
                 (512 + 900 * math.cos(a1), 450 + 900 * math.sin(a1))], RAY)
    cv.rect(0, 848, 1024, 176, TEAL_D)
    cv.oell(512, 918, 478, 104, RUG, 6)
    cv.ell(512, 918, 398, 76, (140, 58, 80))


def sofa():
    cv.orrect(96, 352, 832, 430, 78, TEAL, 7)                 # back
    cv.rrect(126, 382, 330, 300, 52, TEAL_L)                  # side cushions
    cv.rrect(568, 382, 330, 300, 52, TEAL_L)
    for x in (210, 300, 390, 640, 730, 820):                  # buttons
        for y in (452, 552):
            cv.circ(x, y, 10, TEAL_D)
    cv.ell(512, 712, 300, 92, (8, 48, 54))                    # exploded crater
    cv.opoly([(212, 700), (360, 640), (420, 742), (300, 800), (196, 776)], CORAL, 6)
    cv.opoly([(812, 700), (664, 640), (604, 742), (724, 800), (828, 776)], CORAL, 6)
    cv.poly([(250, 716), (350, 680), (392, 736), (300, 772)], CORAL_D)
    cv.poly([(774, 716), (674, 680), (632, 736), (724, 772)], CORAL_D)
    cv.orrect(52, 540, 158, 292, 62, TEAL, 7)                 # arms
    cv.orrect(814, 540, 158, 292, 62, TEAL, 7)
    cv.rrect(76, 566, 110, 96, 44, TEAL_L)
    cv.rrect(838, 566, 110, 96, 44, TEAL_L)
    puff(238, 648, 74); puff(786, 648, 74)                    # burst at seams
    puff(150, 470, 44); puff(880, 452, 50); puff(512, 330, 40)


def dog():
    cv.stroke([(640, 820), (760, 850), (812, 790)], 62, INK)  # tail
    cv.stroke([(640, 820), (760, 850), (812, 790)], 46, GOLD_D)
    puff(824, 776, 40)                                        # fluff stuck to tail
    cv.oell(372, 806, 112, 96, GOLD, 6)                       # haunches
    cv.oell(652, 806, 112, 96, GOLD, 6)
    cv.oell(512, 668, 178, 216, GOLD, 7)                      # body
    cv.ell(512, 700, 108, 162, MUZZLE)                        # chest
    cv.orrect(408, 706, 64, 186, 30, GOLD_L, 6)               # straight front leg
    cv.oell(440, 902, 52, 30, GOLD_L, 6)
    cv.stroke([(440, 886), (440, 912)], 5, INK)
    cv.stroke([(466, 886), (466, 912)], 5, INK)
    # other paw sworn over the heart
    cv.stroke([(606, 700), (664, 796), (574, 724)], 66, INK)
    cv.stroke([(606, 700), (664, 796), (574, 724)], 50, GOLD)
    cv.oell(562, 718, 46, 34, GOLD_L, 6)
    cv.stroke([(548, 702), (548, 726)], 5, INK)
    cv.stroke([(574, 702), (574, 726)], 5, INK)
    # ears, then head
    cv.opoly([(398, 286), (306, 330), (312, 528), (392, 576), (438, 430)], GOLD_D, 6)
    cv.opoly([(626, 286), (718, 330), (712, 528), (632, 576), (586, 430)], GOLD_D, 6)
    cv.oell(512, 382, 168, 154, GOLD, 7)
    cv.ell(408, 452, 34, 20, PINK); cv.ell(616, 452, 34, 20, PINK)
    cv.oell(512, 462, 98, 70, MUZZLE, 5)                      # muzzle
    cv.oell(512, 430, 40, 28, INK, 3)                         # nose
    cv.ell(498, 420, 13, 8, (120, 110, 118))
    cv.arc(528, 462, 46, 34, 18, 150, 8, INK)                 # smug smirk
    cv.arc(442, 388, 40, 28, 185, 355, 11, INK)               # closed innocent eyes
    cv.arc(582, 388, 40, 28, 185, 355, 11, INK)
    cv.arc(442, 338, 42, 24, 205, 335, 9, GOLD_D)             # raised brows
    cv.arc(582, 338, 42, 24, 205, 335, 9, GOLD_D)
    puff(560, 402, 20)                                        # one incriminating tuft


def wig_and_halo():
    curls = [(392, 300, 42), (446, 262, 48), (512, 244, 54), (578, 262, 48),
             (632, 300, 42), (372, 356, 36), (652, 356, 36), (420, 308, 40),
             (604, 308, 40), (480, 282, 44), (546, 282, 44)]
    for x, y, r in curls:
        cv.circ(x, y, r + 5, INK)
    for x, y, r in curls:
        cv.circ(x, y, r, WHITE)
        cv.arc(x, y, r * 0.52, r * 0.52, 40, 300, 5, FLUFF_S)
    pts = []                                                  # tilted halo
    for i in range(49):
        a = 2 * math.pi * i / 48
        ex, ey = 104 * math.cos(a), 27 * math.sin(a)
        t = math.radians(-13)
        pts.append((512 + ex * math.cos(t) - ey * math.sin(t),
                    148 + ex * math.sin(t) + ey * math.cos(t)))
    cv.stroke(pts, 25, INK)
    cv.stroke(pts, 16, HALO)


def foreground():
    for x, y, r in [(120, 140, 46), (902, 128, 54), (176, 300, 34), (862, 292, 38),
                    (96, 716, 42), (934, 700, 46), (300, 150, 30), (736, 176, 30)]:
        puff(x, y, r)
    sparkle(248, 210, 30); sparkle(786, 238, 36); sparkle(150, 560, 24)
    puff(196, 892, 104); puff(828, 892, 104)                  # fluff sea
    puff(348, 936, 88); puff(676, 936, 88); puff(512, 958, 82)
    cv.opoly([(128, 820), (208, 786), (226, 856), (150, 880)], CORAL, 5)   # scraps
    cv.opoly([(896, 820), (816, 786), (798, 856), (874, 880)], CORAL, 5)
    for x, y in [(286, 896), (742, 896), (452, 950), (580, 946)]:          # paw prints
        cv.ell(x, y, 17, 12, FLUFF_S)
        for dx in (-20, 0, 20):
            cv.circ(x + dx, y - 18, 7, FLUFF_S)


def main():
    backdrop(); sofa(); dog(); wig_and_halo(); foreground()
    path = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    cv.save(path)
    print("wrote", path)


if __name__ == "__main__":
    main()
