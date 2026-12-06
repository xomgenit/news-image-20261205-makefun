#!/usr/bin/env python3
"""The World in One Day - Saturday 5 December 2026.

Deterministic PIL broadsheet: 36 verified stories from one day, drawn as a
1024x1024 newspaper front page. No randomness, no clock reads - the same
bytes come out on every run. Facts and dates: see SOURCES.md.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette -------------------------------------------------------------
NAVY = (16, 32, 64)
NAVY2 = (24, 48, 92)
GOLD = (212, 168, 67)
RED = (178, 34, 34)
INK = (24, 24, 28)
GREY = (96, 100, 108)
PAPER = (250, 247, 240)
RULE = (190, 184, 172)
WHITE = (255, 255, 255)

REGION_COLORS = {
    "EUROPE": (38, 84, 160),
    "MIDDLE EAST": (196, 118, 36),
    "AMERICAS": (44, 128, 84),
    "ASIA-PACIFIC": (150, 48, 88),
    "AFRICA": (120, 92, 30),
    "OCEANIA": (36, 130, 150),
    "WORLD": (96, 84, 150),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, max_w):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, s, fnt, max_w, max_lines):
    """Wrap, then trim the last allowed line with an ellipsis if needed."""
    lines = wrap(draw, s, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    while last and text_w(draw, last + "…", fnt) > max_w:
        last = last[:-1]
    lines[-1] = last.rstrip() + "…"
    return lines


def grad_sky(draw, box, top, bottom):
    """Vertical gradient fill inside box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = (int(v) for v in box)
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / span
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(x0, y), (x1, y)], fill=col)


def frame(draw, box, fill=None, outline=RULE, width=1):
    draw.rectangle(box, fill=fill, outline=outline, width=width)


# --- scene painters ------------------------------------------------------
# Each paints one specific story: gradient sky, ground, >=3 elements, one
# accent colour. box = (x0, y0, x1, y1) of the panel.

def scene_ukraine(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (10, 16, 44), (52, 40, 66))
    gy = y0 + int(h * 0.78)
    draw.rectangle([x0, gy, x1, y1], fill=(30, 30, 38))
    # apartment blocks with lit windows
    for i, (bx, bw, bh) in enumerate([(0.06, 0.20, 0.52), (0.32, 0.16, 0.40), (0.62, 0.22, 0.58), (0.86, 0.12, 0.34)]):
        px, pw = x0 + int(w * bx), int(w * bw)
        top = gy - int(h * bh)
        draw.rectangle([px, top, px + pw, gy], fill=(38, 42, 58))
        for r in range(3):
            for c in range(3):
                if (r * 3 + c + i) % 3 == 0:
                    wx = px + 4 + c * (pw // 3)
                    wy = top + 5 + r * (int(h * bh) // 3)
                    draw.rectangle([wx, wy, wx + 4, wy + 5], fill=(250, 200, 90))
    # missile trails arcing down
    for (sx, ex, ey) in [(0.15, 0.45, 0.72), (0.55, 0.80, 0.66), (0.85, 0.60, 0.70)]:
        pts = []
        for t in range(21):
            u = t / 20.0
            px = x0 + int(w * (sx + (ex - sx) * u))
            py = y0 + int(h * (0.05 + (ey - 0.05) * u * u))
            pts.append((px, py))
        draw.line(pts, fill=(255, 150, 60), width=2)
        draw.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3], fill=(255, 210, 90))
    # searchlight beams from the ground (narrow, soft)
    for fx in (0.25, 0.70):
        gx = x0 + int(w * fx)
        draw.polygon([(gx, gy), (gx - int(w * 0.07), y0 + 4), (gx + int(w * 0.02), y0 + 4)], fill=(150, 168, 210))


def scene_reko_diq(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (238, 196, 140), (250, 228, 180))
    gy = y0 + int(h * 0.62)
    # rocky ridge behind the pit
    draw.polygon([(x0, gy), (x0 + int(w * 0.25), gy - int(h * 0.30)), (x0 + int(w * 0.5), gy - int(h * 0.18)),
                  (x0 + int(w * 0.78), gy - int(h * 0.36)), (x1, gy - int(h * 0.12)), (x1, gy)], fill=(188, 152, 108))
    draw.rectangle([x0, gy, x1, y1], fill=(206, 164, 104))
    # terraced open-pit mine
    for i in range(4):
        inset = int(w * 0.05 * i)
        yy = gy + int(h * 0.07 * i)
        draw.rectangle([x0 + inset, yy, x1 - inset, yy + int(h * 0.07)], fill=(180 - i * 16, 140 - i * 12, 84))
    # headframe tower (chunky)
    tx = x0 + int(w * 0.64)
    draw.line([(tx, gy), (tx + int(w * 0.08), gy - int(h * 0.42))], fill=(80, 62, 44), width=5)
    draw.line([(tx + int(w * 0.16), gy), (tx + int(w * 0.08), gy - int(h * 0.42))], fill=(80, 62, 44), width=5)
    draw.line([(tx - 4, gy - int(h * 0.42)), (tx + int(w * 0.20), gy - int(h * 0.42))], fill=(80, 62, 44), width=5)
    draw.line([(tx + int(w * 0.02), gy - int(h * 0.20)), (tx + int(w * 0.14), gy - int(h * 0.20))], fill=(80, 62, 44), width=3)
    # haul trucks (bigger)
    for fx in (0.14, 0.38):
        px = x0 + int(w * fx)
        py = gy + int(h * 0.08)
        draw.rectangle([px, py, px + int(w * 0.18), py + int(h * 0.12)], fill=(64, 64, 72))
        draw.rectangle([px + int(w * 0.14), py - int(h * 0.07), px + int(w * 0.20), py + int(h * 0.03)], fill=(92, 92, 102))
        for wx in (px + 5, px + int(w * 0.14)):
            draw.ellipse([wx, py + int(h * 0.11), wx + 8, py + int(h * 0.11) + 8], fill=(28, 28, 32))
    # dust plume
    for i in range(5):
        dx = x0 + int(w * (0.30 + 0.04 * i))
        dy = gy - int(h * (0.10 + 0.05 * i))
        draw.ellipse([dx, dy, dx + 16 - i, dy + 10], fill=(226, 196, 150))


def scene_fort_hood(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (250, 206, 150), (252, 236, 200))
    gy = y0 + int(h * 0.76)
    draw.rectangle([x0, gy, x1, y1], fill=(150, 140, 108))
    # flagpole with US flag
    px = x0 + int(w * 0.30)
    draw.line([(px, gy), (px, y0 + int(h * 0.08))], fill=(70, 70, 76), width=3)
    fw, fh = int(w * 0.34), int(h * 0.20)
    fy = y0 + int(h * 0.09)
    for i in range(7):
        col = (180, 40, 50) if i % 2 == 0 else WHITE
        draw.rectangle([px, fy + i * fh // 7, px + fw, fy + (i + 1) * fh // 7], fill=col)
    draw.rectangle([px, fy, px + fw // 2, fy + fh // 2], fill=(40, 50, 120))
    # low barracks block
    bx = x0 + int(w * 0.62)
    draw.rectangle([bx, gy - int(h * 0.22), bx + int(w * 0.30), gy], fill=(168, 150, 118))
    draw.polygon([(bx - 4, gy - int(h * 0.22)), (bx + int(w * 0.15), gy - int(h * 0.32)), (bx + int(w * 0.30) + 4, gy - int(h * 0.22))], fill=(110, 88, 62))
    # row of small figures (the squad, abstract)
    for i in range(7):
        fx = x0 + int(w * 0.10) + i * int(w * 0.045)
        fy2 = gy + int(h * 0.06)
        draw.ellipse([fx, fy2, fx + 5, fy2 + 5], fill=(52, 56, 66))
        draw.rectangle([fx + 1, fy2 + 5, fx + 4, fy2 + int(h * 0.13)], fill=(52, 56, 66))


def scene_tianwen(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (6, 8, 26), (16, 22, 52))
    # stars (fixed positions, deterministic)
    for i in range(26):
        sx = x0 + (i * 37) % w
        sy = y0 + (i * 23) % int(h * 0.7)
        draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 228, 255))
    # asteroid rock
    ax, ay = x0 + int(w * 0.62), y0 + int(h * 0.30)
    aw, ah = int(w * 0.30), int(h * 0.34)
    draw.ellipse([ax, ay, ax + aw, ay + ah], fill=(150, 138, 122))
    for (cx, cy, cr) in [(0.15, 0.3, 0.10), (0.5, 0.55, 0.14), (0.7, 0.25, 0.08)]:
        draw.ellipse([ax + int(aw * cx), ay + int(ah * cy), ax + int(aw * (cx + cr)), ay + int(ah * (cy + cr))], fill=(118, 106, 92))
    # probe body + solar panels + arm
    px, py = x0 + int(w * 0.22), y0 + int(h * 0.38)
    draw.rectangle([px, py, px + int(w * 0.14), py + int(h * 0.16)], fill=(200, 204, 214))
    draw.rectangle([px - int(w * 0.16), py + int(h * 0.03), px - 2, py + int(h * 0.13)], fill=(40, 70, 160))
    draw.rectangle([px + int(w * 0.14) + 2, py + int(h * 0.03), px + int(w * 0.30), py + int(h * 0.13)], fill=(40, 70, 160))
    draw.line([(px + int(w * 0.14), py + int(h * 0.12)), (ax + int(aw * 0.1), ay + int(ah * 0.6))], fill=(230, 230, 238), width=3)
    # small Earth in the corner
    ex, ey = x0 + int(w * 0.08), y0 + int(h * 0.74)
    draw.ellipse([ex, ey, ex + int(w * 0.14), ey + int(w * 0.14)], fill=(60, 110, 200))
    draw.ellipse([ex + 3, ey + 4, ex + int(w * 0.08), ey + int(w * 0.08)], fill=(80, 160, 90))


def scene_mi6(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (200, 214, 230), (238, 242, 246))
    gy = y0 + int(h * 0.72)
    # stepped HQ-like block with green glass
    bx = x0 + int(w * 0.30)
    bw = int(w * 0.42)
    draw.rectangle([bx, gy - int(h * 0.30), bx + bw, gy], fill=(214, 206, 190))
    draw.rectangle([bx + int(bw * 0.15), gy - int(h * 0.48), bx + int(bw * 0.85), gy - int(h * 0.30)], fill=(220, 212, 196))
    draw.rectangle([bx + int(bw * 0.32), gy - int(h * 0.62), bx + int(bw * 0.68), gy - int(h * 0.48)], fill=(226, 218, 202))
    for r in range(3):
        for c in range(5):
            wx = bx + 5 + c * (bw // 5)
            wy = gy - int(h * 0.26) + r * int(h * 0.08)
            draw.rectangle([wx, wy, wx + 5, wy + 6], fill=(70, 130, 110))
    # river in front
    draw.rectangle([x0, gy, x1, y1], fill=(90, 130, 170))
    for i in range(4):
        yy = gy + int(h * 0.06) + i * int(h * 0.055)
        draw.line([(x0 + int(w * 0.05), yy), (x0 + int(w * (0.3 + 0.12 * i)), yy)], fill=(170, 200, 230), width=2)
    # bridge to the right
    draw.rectangle([x0 + int(w * 0.78), gy - int(h * 0.06), x1, gy - int(h * 0.02)], fill=(140, 140, 148))
    draw.line([(x0 + int(w * 0.82), gy), (x0 + int(w * 0.82), gy - int(h * 0.16))], fill=(120, 120, 128), width=3)
    # speech bubble with warning triangle
    sx, sy = x0 + int(w * 0.06), y0 + int(h * 0.10)
    draw.rounded_rectangle([sx, sy, sx + int(w * 0.20), sy + int(h * 0.22)], radius=5, fill=WHITE, outline=GREY)
    draw.polygon([(sx + int(w * 0.05), sy + int(h * 0.22)), (sx + int(w * 0.10), sy + int(h * 0.22)), (sx + int(w * 0.08), sy + int(h * 0.30))], fill=WHITE)
    draw.polygon([(sx + int(w * 0.10), sy + int(h * 0.05)), (sx + int(w * 0.16), sy + int(h * 0.17)), (sx + int(w * 0.04), sy + int(h * 0.17))], fill=(240, 180, 40), outline=(150, 110, 20))


def scene_gambia(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (252, 226, 170), (250, 240, 210))
    gy = y0 + int(h * 0.66)
    draw.rectangle([x0, gy, x1, y1], fill=(214, 182, 128))
    # seven voting drums
    drum_cols = [(200, 60, 60), (240, 160, 40), (60, 140, 70), (50, 90, 180), (150, 70, 170), (40, 160, 160), (220, 120, 150)]
    dw = int(w * 0.11)
    for i, col in enumerate(drum_cols):
        dx = x0 + int(w * 0.06) + i * int(w * 0.13)
        draw.rectangle([dx, gy - int(h * 0.20), dx + dw, gy + int(h * 0.10)], fill=col)
        draw.ellipse([dx, gy - int(h * 0.24), dx + dw, gy - int(h * 0.16)], fill=(238, 232, 220), outline=col)
        draw.line([(dx + dw // 3, gy - int(h * 0.20)), (dx + 2 * dw // 3, gy - int(h * 0.20))], fill=(60, 60, 64), width=2)
    # voter dropping a marble
    vx = x0 + int(w * 0.30)
    vy = gy - int(h * 0.52)
    draw.ellipse([vx, vy, vx + 7, vy + 7], fill=(90, 60, 40))
    draw.rectangle([vx + 2, vy + 7, vx + 6, vy + int(h * 0.20)], fill=(70, 90, 160))
    draw.line([(vx + 5, vy + int(h * 0.12)), (vx + int(w * 0.12), vy + int(h * 0.20))], fill=(90, 60, 40), width=2)
    draw.ellipse([vx + int(w * 0.13), vy + int(h * 0.21), vx + int(w * 0.13) + 5, vy + int(h * 0.21) + 5], fill=(220, 220, 228))
    # queue of voters behind
    for i in range(3):
        qx = x0 + int(w * 0.62) + i * int(w * 0.11)
        qy = gy - int(h * 0.40)
        draw.ellipse([qx, qy, qx + 6, qy + 6], fill=(90, 60, 40))
        draw.rectangle([qx + 1, qy + 6, qx + 5, qy + int(h * 0.16)], fill=[(180, 80, 60), (60, 140, 120), (200, 170, 60)][i])


def scene_nigeria(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (240, 200, 150), (248, 226, 188))
    gy = y0 + int(h * 0.68)
    draw.rectangle([x0, gy, x1, y1], fill=(150, 128, 84))
    # village houses, one burning
    for i, fx in enumerate((0.08, 0.34, 0.60, 0.82)):
        hx = x0 + int(w * fx)
        hw = int(w * 0.16)
        draw.rectangle([hx, gy - int(h * 0.18), hx + hw, gy], fill=(226, 204, 166))
        draw.polygon([(hx - 3, gy - int(h * 0.18)), (hx + hw // 2, gy - int(h * 0.30)), (hx + hw + 3, gy - int(h * 0.18))], fill=(120, 84, 48))
        draw.rectangle([hx + hw // 2 - 3, gy - int(h * 0.10), hx + hw // 2 + 3, gy], fill=(90, 64, 40))
        if i == 1:
            for j in range(3):
                fx2 = hx + 4 + j * (hw // 3)
                draw.polygon([(fx2, gy - int(h * 0.28)), (fx2 + 5, gy - int(h * (0.42 + 0.04 * j))), (fx2 + 10, gy - int(h * 0.28))], fill=(240, 120, 40))
            for j in range(3):
                sx = hx + int(hw * 0.3) + j * 6
                sy = gy - int(h * (0.48 + 0.09 * j))
                draw.ellipse([sx, sy, sx + 14, sy + 9], fill=(110, 104, 100))
    # acacia-like tree
    tx = x0 + int(w * 0.24)
    draw.line([(tx, gy), (tx, gy - int(h * 0.26))], fill=(100, 74, 44), width=3)
    draw.ellipse([tx - int(w * 0.10), gy - int(h * 0.40), tx + int(w * 0.10), gy - int(h * 0.24)], fill=(96, 140, 70))


def scene_hormuz(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (250, 200, 140), (252, 232, 196))
    sy = y0 + int(h * 0.55)
    draw.rectangle([x0, sy, x1, y1], fill=(60, 110, 160))
    for i in range(3):
        yy = sy + int(h * 0.10) + i * int(h * 0.10)
        draw.line([(x0 + int(w * 0.05), yy), (x0 + int(w * (0.35 + 0.15 * i)), yy)], fill=(150, 190, 225), width=2)
    # rocky headland on the right (the strait)
    draw.polygon([(x0 + int(w * 0.80), sy), (x0 + int(w * 0.88), sy - int(h * 0.34)), (x1, sy - int(h * 0.20)), (x1, sy)], fill=(150, 120, 92))
    # tanker hull + superstructure + tanks
    tx = x0 + int(w * 0.10)
    tw = int(w * 0.58)
    ty = sy - int(h * 0.10)
    draw.polygon([(tx, ty), (tx + tw, ty), (tx + tw - int(w * 0.05), ty + int(h * 0.14)), (tx + int(w * 0.04), ty + int(h * 0.14))], fill=(52, 56, 66))
    draw.rectangle([tx + int(w * 0.06), ty - int(h * 0.10), tx + int(w * 0.20), ty], fill=(210, 212, 218))
    for i in range(3):
        cx = tx + int(w * 0.28) + i * int(w * 0.12)
        draw.rectangle([cx, ty - int(h * 0.06), cx + int(w * 0.09), ty], fill=(120, 126, 138))
    # fire and smoke amidships
    fx = tx + int(w * 0.36)
    for j in range(3):
        draw.polygon([(fx + j * 7, ty - int(h * 0.06)), (fx + 4 + j * 7, ty - int(h * (0.20 + 0.05 * j))), (fx + 9 + j * 7, ty - int(h * 0.06))], fill=(244, 120, 40))
    for j in range(3):
        sx = fx + j * 6
        syy = ty - int(h * (0.30 + 0.10 * j))
        draw.ellipse([sx, syy, sx + 16, syy + 10], fill=(96, 92, 92))


def scene_water_cannon(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (190, 216, 238), (236, 244, 250))
    sy = y0 + int(h * 0.60)
    draw.rectangle([x0, sy, x1, y1], fill=(70, 130, 180))
    for i in range(3):
        yy = sy + int(h * 0.10) + i * int(h * 0.10)
        draw.line([(x0 + int(w * 0.04), yy), (x0 + int(w * (0.3 + 0.18 * i)), yy)], fill=(160, 200, 235), width=2)
    # research ship (left)
    lx = x0 + int(w * 0.06)
    draw.polygon([(lx, sy - int(h * 0.10)), (lx + int(w * 0.34), sy - int(h * 0.10)), (lx + int(w * 0.30), sy + int(h * 0.06)), (lx + int(w * 0.04), sy + int(h * 0.06))], fill=(240, 240, 242))
    draw.rectangle([lx + int(w * 0.08), sy - int(h * 0.22), lx + int(w * 0.20), sy - int(h * 0.10)], fill=(200, 204, 212))
    draw.line([(lx + int(w * 0.14), sy - int(h * 0.22)), (lx + int(w * 0.14), sy - int(h * 0.34))], fill=(90, 96, 108), width=2)
    # coast guard cutter (right) with red stripe
    rx = x0 + int(w * 0.62)
    draw.polygon([(rx, sy - int(h * 0.10)), (rx + int(w * 0.32), sy - int(h * 0.10)), (rx + int(w * 0.28), sy + int(h * 0.06)), (rx + int(w * 0.04), sy + int(h * 0.06))], fill=(236, 238, 240))
    draw.rectangle([rx, sy - int(h * 0.05), rx + int(w * 0.32), sy - int(h * 0.02)], fill=(200, 60, 60))
    draw.rectangle([rx + int(w * 0.10), sy - int(h * 0.24), rx + int(w * 0.22), sy - int(h * 0.10)], fill=(200, 204, 212))
    # water arc from cutter to research ship
    pts = []
    for t in range(21):
        u = t / 20.0
        px = rx + int(w * 0.10) - int(w * 0.44 * u)
        py = sy - int(h * 0.22) - int(h * 0.18 * 4 * u * (1 - u)) + int(h * 0.10 * u)
        pts.append((px, py))
    draw.line(pts, fill=(120, 190, 240), width=3)
    for (px, py) in pts[::4]:
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(170, 215, 250))


def scene_tunnel(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (30, 34, 44), (58, 60, 70))
    gy = y0 + int(h * 0.78)
    draw.rectangle([x0, gy, x1, y1], fill=(40, 40, 46))
    # tunnel arch
    tx, tw = x0 + int(w * 0.14), int(w * 0.72)
    draw.rectangle([tx, y0 + int(h * 0.16), tx + tw, gy], fill=(96, 96, 104))
    draw.pieslice([tx, y0 + int(h * 0.02), tx + tw, y0 + int(h * 0.30)], 180, 360, fill=(96, 96, 104))
    draw.rectangle([tx + int(w * 0.06), y0 + int(h * 0.24), tx + tw - int(w * 0.06), gy], fill=(16, 16, 20))
    draw.pieslice([tx + int(w * 0.06), y0 + int(h * 0.10), tx + tw - int(w * 0.06), y0 + int(h * 0.38)], 180, 360, fill=(16, 16, 20))
    # road markings
    for i in range(4):
        mx = tx + int(w * 0.12) + i * int(w * 0.14)
        draw.rectangle([mx, gy - int(h * 0.05), mx + int(w * 0.07), gy - int(h * 0.02)], fill=(240, 220, 120))
    # truck silhouette + bus behind
    bx = x0 + int(w * 0.30)
    draw.rectangle([bx, gy - int(h * 0.24), bx + int(w * 0.20), gy - int(h * 0.04)], fill=(180, 90, 60))
    draw.rectangle([bx + int(w * 0.20), gy - int(h * 0.18), bx + int(w * 0.26), gy - int(h * 0.04)], fill=(150, 70, 48))
    for wx in (bx + 5, bx + int(w * 0.20)):
        draw.ellipse([wx, gy - int(h * 0.06), wx + 7, gy + 1], fill=(20, 20, 24))
    ux = x0 + int(w * 0.62)
    draw.rectangle([ux, gy - int(h * 0.22), ux + int(w * 0.20), gy - int(h * 0.04)], fill=(90, 110, 150))
    for i in range(4):
        draw.rectangle([ux + 4 + i * int(w * 0.045), gy - int(h * 0.19), ux + 4 + i * int(w * 0.045) + 6, gy - int(h * 0.13)], fill=(200, 220, 240))
    # smoke pouring from the mouth
    for j in range(4):
        sx = tx + int(w * (0.10 + 0.05 * j))
        sy2 = y0 + int(h * (0.06 + 0.05 * j))
        draw.ellipse([sx, sy2, sx + 18, sy2 + 11], fill=(120, 118, 120))
    # tunnel lights
    for i in range(3):
        lx2 = tx + int(w * 0.16) + i * int(w * 0.20)
        draw.ellipse([lx2, y0 + int(h * 0.28), lx2 + 5, y0 + int(h * 0.28) + 5], fill=(255, 230, 150))


def scene_nz_recount(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (226, 236, 244), (246, 248, 250))
    gy = y0 + int(h * 0.80)
    draw.rectangle([x0, gy, x1, y1], fill=(200, 188, 168))
    # ballot box with slot
    bx = x0 + int(w * 0.34)
    bw = int(w * 0.34)
    draw.rectangle([bx, gy - int(h * 0.34), bx + bw, gy], fill=(60, 70, 96))
    draw.rectangle([bx + int(bw * 0.2), gy - int(h * 0.38), bx + int(bw * 0.8), gy - int(h * 0.34)], fill=(40, 46, 66))
    # ballot paper going in, with tick
    px = bx + int(bw * 0.30)
    draw.rectangle([px, gy - int(h * 0.58), px + int(bw * 0.40), gy - int(h * 0.36)], fill=WHITE, outline=GREY)
    draw.line([(px + 4, gy - int(h * 0.47)), (px + int(bw * 0.18), gy - int(h * 0.42)), (px + int(bw * 0.34), gy - int(h * 0.54))], fill=(40, 150, 70), width=3)
    # counted stacks either side
    for fx in (0.10, 0.78):
        sx = x0 + int(w * fx)
        for i in range(4):
            draw.rectangle([sx, gy - int(h * 0.05) - i * 4, sx + int(w * 0.14), gy - i * 4], fill=WHITE, outline=(170, 170, 178))
    # magnifier over a paper
    mx, my = x0 + int(w * 0.16), y0 + int(h * 0.20)
    draw.ellipse([mx, my, mx + int(w * 0.16), my + int(w * 0.16)], outline=(70, 76, 92), width=3)
    draw.line([(mx + int(w * 0.13), my + int(w * 0.13)), (mx + int(w * 0.22), my + int(w * 0.22))], fill=(70, 76, 92), width=4)


def scene_machado(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (214, 230, 244), (244, 248, 250))
    gy = y0 + int(h * 0.66)
    draw.rectangle([x0, gy, x1, y1], fill=(120, 120, 126))
    for i in range(4):
        mx = x0 + int(w * 0.06) + i * int(w * 0.24)
        draw.rectangle([mx, gy + int(h * 0.14), mx + int(w * 0.12), gy + int(h * 0.17)], fill=(240, 240, 244))
    # distant hills + shrine tower
    draw.polygon([(x0, gy), (x0 + int(w * 0.3), gy - int(h * 0.26)), (x0 + int(w * 0.55), gy)], fill=(120, 160, 110))
    tx = x0 + int(w * 0.82)
    draw.rectangle([tx, gy - int(h * 0.34), tx + int(w * 0.08), gy], fill=(232, 224, 206))
    draw.polygon([(tx - 2, gy - int(h * 0.34)), (tx + int(w * 0.04), gy - int(h * 0.46)), (tx + int(w * 0.08) + 2, gy - int(h * 0.34))], fill=(150, 80, 60))
    # two convoy SUVs
    for fx in (0.16, 0.46):
        cx = x0 + int(w * fx)
        cy = gy - int(h * 0.06)
        draw.rectangle([cx, cy - int(h * 0.14), cx + int(w * 0.24), cy], fill=(44, 48, 58))
        draw.rectangle([cx + int(w * 0.04), cy - int(h * 0.22), cx + int(w * 0.19), cy - int(h * 0.14)], fill=(60, 66, 80))
        for wx in (cx + 5, cx + int(w * 0.18)):
            draw.ellipse([wx, cy - 4, wx + 8, cy + 4], fill=(22, 22, 26))
    # thrown stones as dots arcing toward the convoy
    for (sx, sy2) in [(0.30, 0.30), (0.42, 0.22), (0.55, 0.32), (0.66, 0.24)]:
        draw.ellipse([x0 + int(w * sx), y0 + int(h * sy2), x0 + int(w * sx) + 5, y0 + int(h * sy2) + 5], fill=(110, 100, 90))


def scene_bitcoin(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (24, 26, 40), (44, 40, 62))
    # grid lines
    for i in range(1, 5):
        yy = y0 + int(h * i / 5)
        draw.line([(x0 + 4, yy), (x1 - 4, yy)], fill=(70, 72, 92), width=1)
    # falling price line
    pts = [(0.04, 0.24), (0.20, 0.30), (0.34, 0.22), (0.48, 0.44), (0.60, 0.62), (0.72, 0.74), (0.84, 0.66), (0.96, 0.70)]
    line = [(x0 + int(w * a), y0 + int(h * b)) for a, b in pts]
    draw.line(line, fill=(250, 170, 60), width=3)
    for (px, py) in line[::2]:
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 205, 110))
    # down arrow
    ax, ay = x0 + int(w * 0.78), y0 + int(h * 0.16)
    draw.line([(ax, ay), (ax + int(w * 0.10), ay + int(h * 0.22))], fill=(235, 80, 70), width=4)
    draw.polygon([(ax + int(w * 0.10), ay + int(h * 0.22)), (ax + int(w * 0.05), ay + int(h * 0.20)), (ax + int(w * 0.11), ay + int(h * 0.14))], fill=(235, 80, 70))
    # coin with B
    cx, cy = x0 + int(w * 0.10), y0 + int(h * 0.62)
    cr = int(w * 0.11)
    draw.ellipse([cx, cy, cx + 2 * cr, cy + 2 * cr], fill=(247, 180, 50), outline=(190, 130, 20), width=2)
    bf = font(SANS_B, max(10, cr))
    tw = text_w(draw, "B", bf)
    draw.text((cx + cr - tw / 2, cy + cr - cr * 0.62), "B", font=bf, fill=(120, 80, 10))


def scene_houthi(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (252, 216, 170), (250, 238, 206))
    gy = y0 + int(h * 0.80)
    draw.rectangle([x0, gy, x1, y1], fill=(206, 182, 140))
    # pyramid tower with sphere (Al Faisaliah silhouette)
    tx = x0 + int(w * 0.40)
    draw.polygon([(tx, gy), (tx + int(w * 0.11), gy - int(h * 0.58)), (tx + int(w * 0.22), gy)], fill=(120, 140, 170))
    draw.ellipse([tx + int(w * 0.07), gy - int(h * 0.40), tx + int(w * 0.15), gy - int(h * 0.40) + int(w * 0.08)], fill=(230, 190, 90))
    # neighbouring blocks
    for fx, fh in ((0.10, 0.30), (0.70, 0.38), (0.84, 0.24)):
        bx = x0 + int(w * fx)
        draw.rectangle([bx, gy - int(h * fh), bx + int(w * 0.12), gy], fill=(170, 160, 150))
        for r in range(3):
            draw.rectangle([bx + 4, gy - int(h * fh) + 5 + r * int(h * 0.08), bx + 9, gy - int(h * fh) + 10 + r * int(h * 0.08)], fill=(240, 230, 180))
    # missile arc overhead + interception flash
    pts = []
    for t in range(21):
        u = t / 20.0
        pts.append((x0 + int(w * (0.06 + 0.7 * u)), y0 + int(h * (0.30 - 0.22 * 4 * u * (1 - u)))))
    draw.line(pts, fill=(200, 80, 60), width=2)
    ex, ey = pts[-1]
    for ang in range(6):
        import math
        dx = int(9 * math.cos(ang * 1.047))
        dy = int(9 * math.sin(ang * 1.047))
        draw.line([(ex, ey), (ex + dx, ey + dy)], fill=(250, 180, 60), width=2)


def scene_gaza(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    grad_sky(draw, box, (150, 162, 178), (196, 202, 210))
    gy = y0 + int(h * 0.70)
    draw.rectangle([x0, gy, x1, y1], fill=(120, 118, 112))
    # rain streaks
    for i in range(14):
        rx = x0 + (i * 29) % w
        ry = y0 + (i * 17) % int(h * 0.45)
        draw.line([(rx, ry), (rx - 4, ry + 12)], fill=(210, 222, 235), width=2)
    # tents
    for fx in (0.06, 0.32, 0.58, 0.80):
        tx = x0 + int(w * fx)
        tw = int(w * 0.20)
        draw.polygon([(tx, gy), (tx + tw // 2, gy - int(h * 0.26)), (tx + tw, gy)], fill=(226, 222, 210), outline=(150, 146, 136))
        draw.polygon([(tx + tw // 2 - 5, gy), (tx + tw // 2, gy - int(h * 0.14)), (tx + tw // 2 + 5, gy)], fill=(90, 92, 98))
    # flood puddles in front
    for fx in (0.12, 0.44, 0.72):
        px = x0 + int(w * fx)
        draw.ellipse([px, gy + int(h * 0.10), px + int(w * 0.22), gy + int(h * 0.20)], fill=(96, 128, 160))
    # grey cloud band
    for i in range(4):
        cx = x0 + int(w * (0.05 + 0.24 * i))
        draw.ellipse([cx, y0 + int(h * 0.04), cx + int(w * 0.26), y0 + int(h * 0.18)], fill=(128, 136, 148))


SCENES = {
    "ukraine": scene_ukraine,
    "reko": scene_reko_diq,
    "forthood": scene_fort_hood,
    "tianwen": scene_tianwen,
    "mi6": scene_mi6,
    "gambia": scene_gambia,
    "nigeria": scene_nigeria,
    "hormuz": scene_hormuz,
    "water": scene_water_cannon,
    "tunnel": scene_tunnel,
    "nz": scene_nz_recount,
    "machado": scene_machado,
    "bitcoin": scene_bitcoin,
    "houthi": scene_houthi,
    "gaza": scene_gaza,
}

# Rough continent outlines in a 100x50 equirectangular-ish grid, drawn as
# filled polygons; pins are placed by story number.
CONTINENTS = [
    # North America
    [(4, 12), (12, 8), (22, 7), (27, 11), (26, 17), (22, 20), (20, 24), (16, 26), (12, 23), (7, 20), (4, 16)],
    # South America
    [(21, 27), (26, 26), (29, 30), (28, 36), (25, 42), (23, 40), (21, 33)],
    # Europe
    [(46, 10), (52, 8), (56, 11), (54, 15), (50, 16), (47, 14)],
    # Africa
    [(46, 19), (54, 18), (58, 23), (57, 31), (53, 37), (49, 34), (46, 27)],
    # Asia
    [(57, 9), (70, 7), (82, 9), (88, 14), (84, 20), (78, 24), (74, 28), (70, 24), (64, 22), (58, 17)],
    # SE Asia / Indonesia
    [(76, 29), (82, 29), (86, 32), (82, 35), (77, 33)],
    # Australia
    [(80, 37), (88, 36), (90, 40), (85, 43), (80, 41)],
    # New Zealand
    [(93, 43), (95, 44), (94, 47), (92, 46)],
]


def draw_map(draw, box, pins):
    """pins: list of (number, gx, gy) in the 100x50 grid."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle(box, fill=(196, 218, 236), outline=RULE)
    for poly in CONTINENTS:
        pts = [(x0 + int(w * gx / 100.0), y0 + int(h * gy / 50.0)) for gx, gy in poly]
        draw.polygon(pts, fill=(168, 190, 150), outline=(120, 146, 104))
    pf = font(SANS_B, 11)
    for num, gx, gy in pins:
        px = x0 + int(w * gx / 100.0)
        py = y0 + int(h * gy / 50.0)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=WHITE, width=1)
        s = str(num)
        tw = text_w(draw, s, pf)
        draw.text((px - tw / 2, py - 6), s, font=pf, fill=WHITE)


# --- story data ----------------------------------------------------------
# (kicker, location, headline, summary, source, certainty, scene, pin)
LEADS = [
    ("WAR IN UKRAINE", "KYIV, UKRAINE",
     "Russian barrage kills 12 across Ukraine",
     "25 cruise missiles shot down, 123 drones mostly neutralised; Kaniv dam targeted.",
     "Reuters", "REPORTED", "ukraine", (54, 12)),
    ("MINE SIEGE", "REKO DIQ, PAKISTAN",
     "Gunmen storm copper mine, 8 staff killed",
     "Two dozen taken hostage; 7 attackers and a soldier dead; 1,300+ evacuated.",
     "AP", "REPORTED", "reko", (69, 17)),
    ("FIRST IN 65 YEARS", "FORT HOOD, TEXAS",
     "US Army executes Fort Hood shooter",
     "Firing squad at 19:17 GMT — first US military execution since 1961.",
     "Reuters", "CONFIRMED", "forthood", (15, 18)),
]

SECONDARIES = [
    ("SPACE", "KAMO'OALEWA ASTEROID",
     "China samples a near-Earth asteroid",
     "Sample due back April 2027.",
     "CNSA", "CONFIRMED", "tianwen", (80, 15)),
    ("ESPIONAGE", "DOHA, QATAR",
     "MI6 chief warns of AI peril",
     "1.6m Russian casualties; 0.3% taken.",
     "Reuters", "REPORTED", "mi6", (62, 18)),
    ("ELECTION", "BANJUL, GAMBIA",
     "Gambia votes by marble",
     "Polls closed 17:00 GMT; results Sun.",
     "Reuters", "PENDING", "gambia", (45, 24)),
    ("VIOLENCE", "PLATEAU STATE, NIGERIA",
     "At least 30 killed in village attacks",
     "Houses burned in Barkin Ladi.",
     "Reuters", "REPORTED", "nigeria", (50, 26)),
    ("STRAIT OF HORMUZ", "OFF FUJAIRAH, UAE",
     "Five tankers burn, Iran says",
     "One hit 04:56 GMT; crew safe.",
     "TBS / UKMTO", "CLAIM", "hormuz", (66, 23)),
    ("SOUTH CHINA SEA", "SCARBOROUGH SHOAL",
     "China fires water cannon at Philippine ship",
     "'Dangerous and coercive' — Manila.",
     "Reuters", "REPORTED", "water", (84, 24)),
    ("DISASTER", "FUJIAN, CHINA",
     "Tunnel fire kills 26",
     "Bus trapped in 2.4km tunnel.",
     "Xinhua", "REPORTED", "tunnel", (82, 18)),
    ("ELECTION", "WAIRARAPA, NEW ZEALAND",
     "Recount confirms Labour win",
     "McAnulty 19,863; coalition short.",
     "Reuters", "CONFIRMED", "nz", (93, 45)),
    ("POLITICS", "LARA, VENEZUELA",
     "Machado convoy pelted with stones",
     "No injuries; convoy continues.",
     "Reuters", "REPORTED", "machado", (24, 29)),
    ("MARKETS", "GLOBAL",
     "Bitcoin plunges below $42,000",
     "$3.79bn liquidated in 24h.",
     "Reuters", "REPORTED", "bitcoin", (47, 6)),
    ("YEMEN WAR", "RIYADH, SAUDI ARABIA",
     "Houthis threaten Riyadh towers",
     "Coalition strikes back; depot hit.",
     "AFP / CDS", "REPORTED", "houthi", (58, 25)),
    ("HUMANITARIAN", "GAZA STRIP",
     "Storm floods 12 displacement camps",
     "4,000+ hit as rain soaks tents.",
     "Anadolu", "REPORTED", "gaza", (54, 19)),
]

ALSO_ON = [
    ("Belgium budget talks called for Monday", "EUROPE"),
    ("Greece takes tax portal offline after hack", "EUROPE"),
    ("AfD seeks first state premier, vote Tuesday", "EUROPE"),
    ("Kremlin: Europeans must clarify talks stance", "EUROPE"),
    ("Bali forum closes, $194bn pipeline interest", "ASIA-PACIFIC"),
    ("CIA chief reveals secret Havana warning", "AMERICAS"),
    ("Iran claims F-16 loss was friendly fire", "MIDDLE EAST"),
    ("Tornado threat, North Texas to Arkansas", "AMERICAS"),
    ("Mangione lawyers ask for 25 years max", "AMERICAS"),
    ("Wake Forest 34-31 Miami, ACC champions", "AMERICAS"),
    ("OpenAI, Anthropic speed quantum safeguards", "WORLD"),
    ("Spanberger accuses Mullin of lying", "AMERICAS"),
    ("WHO warns against Nauru HIV test order", "OCEANIA"),
    ("Cuba's turtles lose their sea patrols", "AMERICAS"),
    ("Araghchi: Iran stronger, open to US deal", "MIDDLE EAST"),
    ("D.C. opts into scholarship tax credit", "AMERICAS"),
    ("D.C. proposes new construction codes", "AMERICAS"),
    ("$23M tennis center opens in Ward 8", "AMERICAS"),
    ("'Sunrise on the Reaping' tops box office", "WORLD"),
    ("US appeals block on Memorial Circle arch", "AMERICAS"),
    ("Free Metrobus for Alexandria students", "AMERICAS"),
]

NUMBERS = [
    ("12", "killed in Ukraine barrage"),
    ("25", "cruise missiles shot down"),
    ("65", "years since last US execution"),
    ("26", "dead in Fujian tunnel fire"),
    ("$41,400", "Bitcoin's Saturday low"),
    ("1.6m", "Russian casualties, MI6 says"),
]

TIMELINE = [
    ("04:56", "Tanker hit"),
    ("13:04", "Kremlin clarity"),
    ("17:00", "Gambia polls close"),
    ("17:25", "Water cannon"),
    ("18:17", "Saudi response"),
    ("19:17", "Execution"),
]

REGION_COUNTS = [
    ("EUROPE", 6), ("MIDDLE EAST", 5), ("AMERICAS", 13),
    ("ASIA-PACIFIC", 5), ("AFRICA", 2), ("OCEANIA", 2), ("WORLD", 3),
]


def cert_color(cert):
    return {
        "REPORTED": (44, 110, 60),
        "CLAIM": (196, 118, 36),
        "CONFIRMED": (38, 84, 160),
        "PENDING": (120, 92, 30),
        "FORECAST": (110, 80, 160),
    }[cert]


def draw_lead_card(draw, box, story, number):
    x0, y0, x1, y1 = (int(v) for v in box)
    kicker, loc, head, summ, src, cert, scene, _pin = story
    frame(draw, box, fill=WHITE)
    # scene panel
    ph = 104
    SCENES[scene](draw, (x0 + 2, y0 + 2, x1 - 2, y0 + 2 + ph))
    # number badge
    draw.ellipse([x0 + 6, y0 + 6, x0 + 26, y0 + 26], fill=RED, outline=WHITE, width=1)
    nf = font(SANS_B, 13)
    s = str(number)
    draw.text((x0 + 16 - text_w(draw, s, nf) / 2, y0 + 9), s, font=nf, fill=WHITE)
    y = y0 + 2 + ph + 5
    kf = font(SANS_B, 11)
    draw.text((x0 + 8, y), kicker, font=kf, fill=RED)
    draw.text((x0 + 8 + text_w(draw, kicker, kf) + 6, y), "· " + loc, font=kf, fill=GREY)
    y += 16
    hf = font(SANS_B, 21)
    for line in fit_lines(draw, head, hf, x1 - x0 - 16, 2):
        draw.text((x0 + 8, y), line, font=hf, fill=INK)
        y += 24
    sf = font(SANS, 12)
    for line in fit_lines(draw, summ, sf, x1 - x0 - 16, 2):
        draw.text((x0 + 8, y), line, font=sf, fill=(52, 54, 60))
        y += 15
    y += 2
    cf = font(SANS_B, 10)
    draw.text((x0 + 8, y), src.upper(), font=cf, fill=GREY)
    cw = text_w(draw, cert, cf) + 8
    draw.rounded_rectangle([x1 - 8 - cw, y - 1, x1 - 8, y + 13], radius=3, fill=cert_color(cert))
    draw.text((x1 - 8 - cw + 4, y), cert, font=cf, fill=WHITE)


def draw_secondary_card(draw, box, story, number):
    x0, y0, x1, y1 = (int(v) for v in box)
    kicker, loc, head, summ, src, cert, scene, _pin = story
    frame(draw, box, fill=WHITE)
    tw = 100
    SCENES[scene](draw, (x0 + 2, y0 + 2, x0 + 2 + tw, y1 - 2))
    draw.ellipse([x0 + 5, y0 + 5, x0 + 21, y0 + 21], fill=RED, outline=WHITE, width=1)
    nf = font(SANS_B, 11)
    s = str(number)
    draw.text((x0 + 13 - text_w(draw, s, nf) / 2, y0 + 7), s, font=nf, fill=WHITE)
    tx = x0 + 2 + tw + 7
    maxw = x1 - tx - 6
    y = y0 + 4
    kf = font(SANS_B, 9)
    draw.text((tx, y), kicker, font=kf, fill=RED)
    y += 12
    hf = font(SANS_B, 14)
    for line in fit_lines(draw, head, hf, maxw, 2):
        draw.text((tx, y), line, font=hf, fill=INK)
        y += 16
    sf = font(SANS, 10)
    for line in fit_lines(draw, summ, sf, maxw, 1):
        draw.text((tx, y), line, font=sf, fill=(52, 54, 60))
        y += 12
    cf = font(SANS_B, 8)
    draw.text((tx, y + 1), src.upper() + " · " + cert, font=cf, fill=cert_color(cert))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16  # page margin

    # 1. top bar
    d.rectangle([0, 0, W, 28], fill=NAVY)
    tf = font(SANS_B, 15)
    d.text((M, 6), "THE WORLD IN ONE DAY", font=tf, fill=GOLD)
    right = "36 STORIES · 7 REGIONS · EVERY ONE DATED SATURDAY"
    d.text((W - M - text_w(d, right, tf), 6), right, font=tf, fill=WHITE)

    # 2. masthead
    mf = font(SERIF_B, 56)
    date_s = "Saturday 5 December 2026"
    d.text(((W - text_w(d, date_s, mf)) / 2, 32), date_s, font=mf, fill=INK)
    kf = font(SERIF_B, 15)
    kicker = "Russian barrage kills 12 in Ukraine · Mine siege leaves 8 dead in Pakistan · First US military execution in 65 years"
    while text_w(d, kicker, kf) > W - 2 * M:
        kicker = kicker[:-1]
    d.text(((W - text_w(d, kicker, kf)) / 2, 96), kicker, font=kf, fill=RED)

    # 3. numbers strip
    y = 118
    d.line([(M, y), (W - M, y)], fill=INK, width=2)
    nf = font(SANS_B, 30)
    lf = font(SANS, 11)
    colw = (W - 2 * M) / 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + colw * i + colw / 2
        d.text((cx - text_w(d, num, nf) / 2, y + 4), num, font=nf, fill=RED)
        lines = fit_lines(d, label, lf, colw - 8, 2)
        ly = y + 40
        for line in lines:
            d.text((cx - text_w(d, line, lf) / 2, ly), line, font=lf, fill=GREY)
            ly += 13
        if i:
            d.line([(M + colw * i, y + 6), (M + colw * i, y + 56)], fill=RULE, width=1)
    y += 64
    d.line([(M, y), (W - M, y)], fill=INK, width=1)

    # 4. region bar
    y += 5
    total = sum(c for _, c in REGION_COUNTS)
    rx = M
    rf = font(SANS_B, 10)
    short = {"ASIA-PACIFIC": "ASIA-PAC", "MIDDLE EAST": "MID EAST", "AFRICA": "AFR", "OCEANIA": "OCE"}
    for name, count in REGION_COUNTS:
        segw = (W - 2 * M) * count / total
        d.rectangle([rx, y, rx + segw, y + 20], fill=REGION_COLORS[name])
        label = f"{short.get(name, name)} {count}"
        d.text((rx + segw / 2 - text_w(d, label, rf) / 2, y + 5), label, font=rf, fill=WHITE)
        rx += segw
    y += 26

    # 5. UTC timeline (auto-shrinks to fit one line)
    tl_f = font(SANS_B, 11)
    d.text((M, y + 2), "SATURDAY IN UTC:", font=tl_f, fill=NAVY2)
    start_x = M + text_w(d, "SATURDAY IN UTC:  ", tl_f)
    segs = [f"{tm} {what}" + ("  ·  " if i < len(TIMELINE) - 1 else "")
            for i, (tm, what) in enumerate(TIMELINE)]
    size = 11
    body_f = font(SANS, size)
    while size > 8 and start_x + sum(text_w(d, s, body_f) for s in segs) > W - M:
        size -= 1
        body_f = font(SANS, size)
    tx = start_x
    for seg in segs:
        d.text((tx, y + 2), seg, font=body_f, fill=INK)
        tx += text_w(d, seg, body_f)
    y += 24

    # 6. lead row
    gap = 10
    cardw = (W - 2 * M - 2 * gap) / 3
    lead_h = 232
    for i, story in enumerate(LEADS):
        cx0 = M + i * (cardw + gap)
        draw_lead_card(d, (cx0, y, cx0 + cardw, y + lead_h), story, i + 1)
    y += lead_h + 8

    # 7. secondary grid 3x4
    grid_h = 304
    rowh = grid_h / 4
    for i, story in enumerate(SECONDARIES):
        r, c = divmod(i, 3)
        cx0 = M + c * (cardw + gap)
        cy0 = y + r * (rowh + 4)
        draw_secondary_card(d, (cx0, cy0, cx0 + cardw, cy0 + rowh), story, i + 4)
    y += grid_h + 16 + 6

    # 8. map + also-on
    band_h = 152
    map_w = 424
    d.text((M, y - 2), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=NAVY2)
    pins = [(i + 1, s[7][0], s[7][1]) for i, s in enumerate(LEADS)]
    pins += [(i + 4, s[7][0], s[7][1]) for i, s in enumerate(SECONDARIES)]
    draw_map(d, (M, y + 14, M + map_w, y + band_h), pins)
    ax0 = M + map_w + 14
    d.text((ax0, y - 2), f"ALSO ON SATURDAY — {len(ALSO_ON)} MORE STORIES", font=font(SANS_B, 11), fill=NAVY2)
    af = font(SANS, 10)
    colw2 = (W - M - ax0) / 2
    rows = (len(ALSO_ON) + 1) // 2
    rh = (band_h - 16) / rows
    for i, (title, region) in enumerate(ALSO_ON):
        c, r = divmod(i, rows)
        lx = ax0 + c * colw2
        ly = y + 14 + r * rh
        num_s = f"{i + 16}."
        d.ellipse([lx, ly + 2, lx + 7, ly + 9], fill=REGION_COLORS[region])
        d.text((lx + 10, ly), num_s, font=font(SANS_B, 10), fill=RED)
        d.text((lx + 10 + text_w(d, num_s + " ", af), ly),
               fit_lines(d, title, af, colw2 - 34, 1)[0], font=af, fill=INK)
    y += band_h + 6

    # 9. date-check footer (one line)
    d.line([(M, y), (W - M, y)], fill=INK, width=1)
    dc = ("DATE CHECK — left out as other days' news: Mercosur clash (Fri) · Maya tombs (Dec 3) · "
          "Eutelsat launch (set Dec 6) · Sarov blast (Dec 3) · Bolton sentence (Fri) · US jobs (Fri)")
    dcf = font(SANS_B, 11)
    while text_w(d, dc, dcf) > W - 2 * M:
        dc = dc[:-1]
    d.text((M, y + 4), dc, font=dcf, fill=(120, 40, 40))
    y += 22

    # 10. sources line + legend
    src = "Sources: Reuters · AP · CNSA/EarthSky · NOAA · UKMTO · WHO · Virginia Times · Candid Dragon — full list in SOURCES.md"
    d.text((M, y), src, font=font(SANS, 10), fill=GREY)
    leg = "REPORTED wire-carried · CLAIM one side's account · CONFIRMED official record · PENDING result to come · FORECAST still to happen"
    d.text((M, y + 13), leg, font=font(SANS, 10), fill=GREY)

    # 11. bottom bar
    d.rectangle([0, H - 20, W, H], fill=NAVY)
    bf = font(SANS_B, 11)
    bs = "THE WORLD IN ONE DAY · SATURDAY 5 DECEMBER 2026 · ONE PAGE"
    d.text(((W - text_w(d, bs, bf)) / 2, H - 16), bs, font=bf, fill=GOLD)

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}, {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    render()


