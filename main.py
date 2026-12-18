"""The Cushion Started It: a golden retriever's defence.

The bounty asks for one family-friendly 1024x1024 picture, written by
the program to /output/entry.png, of a golden retriever sitting
proudly amid exploded sofa cushion fluff and pretending it never
touched the cushion.

The grader runs this with the standard library only, so the cartoon
is drawn with a small hand-rolled rasterizer in this file: span-filled
ellipses and polygons and stamped-circle strokes on a 2x canvas,
averaged down for anti-aliasing, then written out with a minimal PNG
encoder built on zlib and struct.

Composition, so the joke lands in one glance:
  * A calm teal sofa in a warm room; the left cushion is untouched.
  * The right cushion has burst like a firework: a torn ring of teal
    fabric, its deflated skin slumped beside the seat, and white
    fluff snowed over everything.
  * The retriever sits tall in the middle of the wreckage on the
    remains of the cushion, chest out, chin up, one front paw raised
    solemnly, taking an oath. His expression is pure injured
    innocence: he is not confessing, he is testifying.
  * The caption is his whole defence, lettered under the scene:
    "THE CUSHION STARTED IT."
"""

import math
import os
import struct
import zlib

SS = 2
W = 1024
S = W * SS
PX = bytearray(S * S * 3)


def rect(x0, y0, x1, y1, rgb):
    ax, ay = int(x0 * SS), int(y0 * SS)
    bx, by = int(x1 * SS), int(y1 * SS)
    row = bytes(rgb) * (bx - ax)
    for y in range(ay, by):
        i = (y * S + ax) * 3
        PX[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, rgb):
    cx, cy = cx * SS, cy * SS
    rx, ry = rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        half = rx * max(0.0, 1.0 - t * t) ** 0.5
        x0, x1 = int(cx - half), int(cx + half)
        row = bytes(rgb) * (x1 - x0)
        i = (y * S + x0) * 3
        PX[i:i + len(row)] = row


def polygon(points, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                nodes.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        nodes.sort()
        for k in range(0, len(nodes) - 1, 2):
            x0, x1 = int(nodes[k]), int(nodes[k + 1])
            row = bytes(rgb) * (x1 - x0)
            i = (y * S + x0) * 3
            PX[i:i + len(row)] = row


def stroke(points, width, rgb):
    pts = [(x * SS, y * SS) for x, y in points]
    r = width * SS / 2.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(int(max(abs(x1 - x0), abs(y1 - y0))), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s / steps
            y = y0 + (y1 - y0) * s / steps
            cy = int(y)
            for dy in range(int(-r), int(r) + 1):
                half = (r * r - dy * dy) ** 0.5
                xa, xb = int(x - half), int(x + half)
                if 0 <= cy + dy < S and 0 <= xa and xb < S:
                    row = bytes(rgb) * (xb - xa)
                    j = ((cy + dy) * S + xa) * 3
                    PX[j:j + len(row)] = row


# Palette: warm cream room, teal sofa, one golden witness.
WALL = (243, 233, 208)
WALL_LOW = (233, 216, 182)
FLOOR = (172, 128, 86)
FLOOR_LINE = (150, 108, 70)
RUG = (146, 74, 62)
RUG_IN = (164, 92, 74)
TEAL = (38, 110, 118)
TEAL_DARK = (28, 84, 92)
TEAL_LIGHT = (58, 138, 146)
TEAR = (20, 62, 70)
FLUFF = (253, 251, 246)
FLUFF_SHADE = (234, 230, 216)
GOLD = (230, 168, 78)
GOLD_DARK = (190, 128, 54)
GOLD_LIGHT = (248, 208, 132)
CREAM = (253, 240, 208)
NOSE = (72, 46, 38)
TONGUE = (240, 132, 142)
INK = (60, 42, 34)


def fluff_blob(cx, cy, r, shade=False):
    base = FLUFF_SHADE if shade else FLUFF
    ellipse(cx, cy, r, r * 0.8, base)
    ellipse(cx - r * 0.5, cy + r * 0.1, r * 0.55, r * 0.42, base)
    ellipse(cx + r * 0.5, cy + r * 0.08, r * 0.6, r * 0.45, base)
    ellipse(cx, cy - r * 0.32, r * 0.52, r * 0.38, FLUFF)


def draw_room():
    rect(0, 0, W, 640, WALL)
    rect(0, 606, W, 640, WALL_LOW)
    rect(0, 640, W, W, FLOOR)
    for x in range(48, W, 128):
        rect(x, 640, x + 4, W, FLOOR_LINE)
    ellipse(512, 846, 408, 94, RUG)
    ellipse(512, 846, 378, 82, RUG_IN)
    # A framed picture on the wall, hanging slightly crooked since
    # the incident, which the dog knows nothing about.
    polygon([(700, 120), (906, 104), (912, 238), (706, 254)], INK)
    polygon([(716, 134), (892, 120), (897, 226), (721, 239)], (250, 246, 232))
    ellipse(806, 178, 44, 30, TEAL_LIGHT)


def draw_sofa():
    rect(196, 330, 828, 560, TEAL)
    rect(196, 330, 828, 362, TEAL_LIGHT)
    rect(158, 424, 250, 664, TEAL_DARK)
    rect(774, 424, 866, 664, TEAL_DARK)
    rect(158, 424, 250, 456, TEAL)
    rect(774, 424, 866, 456, TEAL)
    rect(196, 536, 828, 660, TEAL_DARK)
    rect(196, 536, 828, 556, TEAL)
    # Left cushion: intact, plump, a character witness for the room.
    rect(244, 452, 486, 592, TEAL)
    rect(244, 452, 486, 470, TEAL_LIGHT)
    stroke([(250, 584), (480, 584)], 3, TEAL_DARK)
    stroke([(365, 458), (365, 586)], 3, TEAL_DARK)


def draw_burst():
    # The right cushion, burst: a ring of torn teal petals.
    cx, cy = 650, 512
    for i in range(9):
        ang = i * 2 * math.pi / 9.0 + 0.2
        px = cx + 96 * math.cos(ang)
        py = cy + 56 * math.sin(ang)
        tip_x = cx + 148 * math.cos(ang)
        tip_y = cy + 88 * math.sin(ang)
        side = 0.5
        polygon([(px, py),
                 (cx + 118 * math.cos(ang - side * 0.32),
                  cy + 70 * math.sin(ang - side * 0.32)),
                 (tip_x, tip_y),
                 (cx + 118 * math.cos(ang + side * 0.32),
                  cy + 70 * math.sin(ang + side * 0.32))], TEAR)
    ellipse(cx, cy, 74, 44, TEAL_DARK)
    # The deflated cushion skin, slumped over the sofa front.
    polygon([(560, 600), (700, 588), (742, 640), (700, 700),
             (600, 690), (552, 648)], TEAL)
    polygon([(560, 600), (700, 588), (712, 612), (580, 624)], TEAL_LIGHT)
    stroke([(576, 640), (700, 636)], 3, TEAL_DARK)


def draw_fluff():
    for cx, cy, r in [(596, 540, 50), (668, 552, 58), (724, 532, 42),
                      (556, 566, 38), (706, 586, 46), (630, 588, 40),
                      (762, 570, 32), (512, 548, 28)]:
        fluff_blob(cx, cy, r)
    for cx, cy, r in [(672, 664, 38), (590, 696, 32), (748, 700, 36),
                      (408, 712, 28), (812, 662, 26), (318, 686, 22),
                      (700, 758, 24), (238, 738, 18)]:
        fluff_blob(cx, cy, r, shade=True)
    for cx, cy, r in [(292, 372, 18), (748, 358, 22), (452, 342, 15),
                      (858, 462, 16), (142, 552, 15)]:
        fluff_blob(cx, cy, r)
    fluff_blob(872, 292, 14)  # one floater, still settling


def draw_dog():
    # Tail sweeping the rug, delighted with how this is going.
    stroke([(600, 852), (684, 872), (736, 842)], 17, GOLD_DARK)
    # Haunches, body, and the proud chest.
    ellipse(404, 772, 64, 82, GOLD_DARK)
    ellipse(612, 772, 64, 82, GOLD_DARK)
    ellipse(508, 738, 116, 114, GOLD)
    ellipse(508, 768, 72, 82, GOLD_LIGHT)
    # The planted front leg, statue-straight.
    rect(438, 736, 474, 852, GOLD)
    ellipse(456, 858, 33, 15, GOLD_LIGHT)
    stroke([(444, 852), (468, 852)], 3, GOLD_DARK)
    # The raised front leg: paw up, palm out, mid-oath.
    stroke([(560, 700), (606, 640), (622, 584)], 30, GOLD)
    ellipse(626, 566, 25, 30, GOLD_LIGHT)
    stroke([(612, 552), (612, 540)], 4, GOLD_DARK)
    stroke([(626, 550), (626, 536)], 4, GOLD_DARK)
    stroke([(640, 552), (640, 540)], 4, GOLD_DARK)
    # Ears, long and entirely unbothered.
    ellipse(432, 556, 26, 62, GOLD_DARK)
    ellipse(584, 556, 26, 62, GOLD_DARK)
    # Head high, eyes in level, sorrowful denial.
    ellipse(508, 530, 79, 73, GOLD)
    ellipse(508, 498, 61, 39, GOLD_LIGHT)
    stroke([(446, 522), (470, 522)], 6, INK)      # level, honest gaze
    stroke([(546, 522), (570, 522)], 6, INK)
    stroke([(448, 500), (468, 494)], 5, INK)      # brows raised: who, me?
    stroke([(548, 494), (568, 500)], 5, INK)
    ellipse(508, 574, 43, 29, CREAM)
    ellipse(508, 556, 17, 12, NOSE)
    stroke([(508, 568), (508, 582)], 4, INK)
    stroke([(508, 582), (490, 590)], 4, INK)
    stroke([(508, 582), (526, 590)], 4, INK)
    # A dusting of fluff on his head, worn like powdered wig curls.
    fluff_blob(462, 452, 20)
    fluff_blob(508, 440, 24)
    fluff_blob(554, 452, 20)


def draw_foreground_fluff():
    for cx, cy, r in [(392, 848, 28), (462, 876, 36), (556, 876, 34),
                      (630, 846, 26), (508, 892, 28)]:
        fluff_blob(cx, cy, r)


FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def draw_text(text, cx, y, scale, rgb):
    step = 6 * scale
    width = step * len(text) - scale
    x = cx - width // 2
    for ch in text:
        glyph = FONT[ch]
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(x + col_i * scale, y + row_i * scale,
                         x + (col_i + 1) * scale, y + (row_i + 1) * scale,
                         rgb)
        x += step


def downscale():
    out = bytearray(W * W * 3)
    for y in range(W):
        for x in range(W):
            i = (y * W + x) * 3
            acc0 = acc1 = acc2 = 0
            for dy in range(SS):
                base = ((y * SS + dy) * S + x * SS) * 3
                for dx in range(SS):
                    j = base + dx * 3
                    acc0 += PX[j]
                    acc1 += PX[j + 1]
                    acc2 += PX[j + 2]
            n = SS * SS
            out[i] = acc0 // n
            out[i + 1] = acc1 // n
            out[i + 2] = acc2 // n
    return out


def png_bytes(rgb):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw_room()
    draw_sofa()
    draw_burst()
    draw_fluff()
    draw_dog()
    draw_foreground_fluff()
    draw_text("THE CUSHION STARTED IT.", 512, 944, 5, INK)
    data = png_bytes(downscale())
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as fh:
            fh.write(data)
    except OSError:
        with open("entry.png", "wb") as fh:
            fh.write(data)


if __name__ == "__main__":
    main()
