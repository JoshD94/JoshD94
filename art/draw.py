import json
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.config/agent-setup/skills/pixel-art/tools"))
import numpy as np
import px

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
OUTLINE = "#151223"

SKIN = ["#7a4a3a", "#b97a57", "#d09468", "#e2b07f"]
HAIR = ["#1a1726", "#2a2638", "#3b3650", "#524c6a"]
BATIK = ["#6e2f17", "#a5512a", "#cf7a3c", "#eaa95d"]
PANTS = ["#353a55", "#4a5070", "#626a8c"]
SHOE = ["#2a2a40", "#44445e", "#5e5f78"]
STEEL = ["#6b7384", "#a3abb9", "#d9dee6", "#e8f4ff"]
GOLD = ["#8a5a1c", "#d9a441"]
SMEAR = ["#9fd8ff", "#ffffff"]
RIM = "#f0a070"
LENS = "#9fd0e8"
CREAM = "#f3dfae"
GLINT = "#e9eef5"


def pmask(cv, m):
    return px._px_mask(m, cv.h, cv.w)


def limb(hx, hy, ang, length, bend=0.4):
    a = math.radians(ang)
    kx, ky = hx + math.sin(a) * length * 0.5, hy + math.cos(a) * length * 0.5
    b = a * bend
    fx, fy = kx + math.sin(b) * length * 0.5, ky + math.cos(b) * length * 0.5
    return [(hx, hy), (kx, ky), (fx, fy)]


def hero(pose, W=48, H=34, ox=8):
    cv = px.Canvas(W, H, 4)
    sc = px.Scene(cv, light=px.light_vec(-0.6, -0.7, 0.8), ambient=0.3)
    for k, v in dict(skin=SKIN, hair=HAIR, batik=BATIK, pants=PANTS, shoe=SHOE, steel=STEEL, gold=GOLD, smear=SMEAR).items():
        sc.material(k, v)
    bob = pose.get("bob", 0)
    lean = pose.get("lean", 1.5)
    hipx, hipy = ox + 14, 22 + bob
    shx, shy = ox + 14 + lean, 14.5 + bob
    hx, hy = ox + 15.5 + lean, 8 + bob

    for side, ang in zip((-1, 1), pose["legs"]):
        pts = limb(hipx + side * 1.2, hipy, ang, 11, bend=-0.3)
        sc.add(cv.stroke(pts, 3.2), "pants", tone=0 if side < 0 else 1)
        fx, fy = pts[-1]
        fy = min(fy, H - 2.2)
        sm = cv.ellipse(fx + 1.4, fy + 0.4, 2.6, 1.5)
        sc.add(sm, "shoe", tone=0 if side < 0 else 1)

    ba = math.radians(pose["back_arm"])
    bpts = [(shx - 1.5, shy + 1), (shx - 1.5 + math.sin(ba) * 6, shy + 1 + math.cos(ba) * 6)]
    sc.add(cv.stroke(bpts, 2.6), "batik", tone=0)

    torso, th = px.blob(cv, [(ox + 14 + lean * 0.5, 18 + bob, 5.2, 5.6)])
    torso = torso & ~cv.below(hipy + 1.5)
    sc.add(torso, "batik", height=th, contrast=0.8)
    hips = cv.rrect(ox + 9.2, hipy - 1.5, ox + 18.8, hipy + 2, 1.5)
    sc.add(hips, "pants", tone=1)

    head, hh = px.blob(cv, [(hx, hy, 5.0, 5.2)])
    sc.add(head, "skin", height=hh)
    ear = cv.ellipse(hx - 1.5, hy + 0.8, 1.2, 1.6)
    sc.add(ear, "skin", tone=1)
    hair, hrh = px.blob(cv, [(hx - 0.6, hy - 3.7, 5.4, 2.7), (hx - 3.6, hy - 1.2, 2.2, 3.0), (hx + 2.2, hy - 4.2, 3.4, 1.9)])
    fringe = cv.poly([(hx - 0.5, hy - 6.2), (hx + 4.4, hy - 6.4), (hx + 6.4, hy - 4.2), (hx + 5.6, hy - 2.6), (hx + 3.6, hy - 4.0), (hx + 1.6, hy - 3.4), (hx - 0.5, hy - 3.4)])
    sc.add(hair | fringe, "hair", height=hrh)

    sw = pose["sword"]
    fa = math.radians(pose["arm"])
    hand = (shx + 1 + math.sin(fa) * 6.2, shy + 1 + math.cos(fa) * 6.2)
    smears = None
    if pose.get("smear"):
        cx, cy, R, a0, a1, wd = pose["smear"]
        ang = np.arctan2(cv.Y - cy, cv.X - cx)
        rr = np.hypot(cv.X - cx, cv.Y - cy)
        lo, hi = math.radians(a0), math.radians(a1)
        t = np.clip((ang - lo) / (hi - lo), 0, 1)
        band = (ang >= lo) & (ang <= hi) & (rr <= R) & (rr >= R - wd * (0.35 + 0.65 * t))
        lead = band & (t > 0.72)
        smears = (pmask(cv, band), pmask(cv, lead))
    s = math.radians(sw)
    tip = (hand[0] + math.sin(s) * 14, hand[1] - math.cos(s) * 14)
    base = (hand[0] + math.sin(s) * 2, hand[1] - math.cos(s) * 2)
    blade = cv.stroke([base, tip], 2.2)
    sc.add(blade, "steel", tone=2)
    edge = cv.stroke([base, tip], 0.9)
    sc.add(edge, "steel", tone=3)
    gx, gy = math.cos(s) * 2.4, math.sin(s) * 2.4
    guard = cv.stroke([(base[0] - gx, base[1] - gy), (base[0] + gx, base[1] + gy)], 1.7)
    sc.add(guard, "gold", tone=1)
    sc.add(cv.stroke([(shx + 1, shy + 1), hand], 2.6), "batik", tone=2)
    sc.add(cv.circle(hand[0], hand[1], 1.3), "skin", tone=2)

    p = sc.render()
    ex, ey = int(round(hx + 1)), int(round(hy - 0.4))
    ex += 1
    for x in range(ex - 1, ex + 3):
        p.put(x, ey - 1, OUTLINE)
        p.put(x, ey + 2, OUTLINE)
    for y in (ey, ey + 1):
        p.put(ex - 1, y, OUTLINE)
        p.put(ex + 2, y, OUTLINE)
        for x in range(ex, ex + 2):
            p.put(x, y, LENS)
    p.put(ex, ey, GLINT)
    p.put(ex + 3, ey + 1, SKIN[2])
    for x in range(int(round(hx - 1.5)), ex - 1):
        p.put(x, ey, OUTLINE)
    p.put(ex + 1, ey + 4, SKIN[0])
    p.put(ex + 2, ey + 4, SKIN[0])
    tx, ty = int(round(ox + 13 + lean * 0.5)), int(round(17 + bob))
    for dx, dy in [(0, 0), (3, 2), (-2, 3), (1, 5)]:
        if p.get(tx + dx, ty + dy) is not None:
            p.put(tx + dx, ty + dy, CREAM)
    p = px.finish(p, OUTLINE, keep_colors=[OUTLINE, GLINT, CREAM, SKIN[0], LENS] + SMEAR)
    for _ in range(2):
        for y in range(1, p.h - 1):
            for x in range(1, p.w - 1):
                if p.get(x, y) is None:
                    nb = [p.get(x - 1, y), p.get(x + 1, y), p.get(x, y - 1), p.get(x, y + 1)]
                    if all(c is not None for c in nb):
                        p.put(x, y, PANTS[0])
    warm = set(HAIR + PANTS + BATIK + SHOE)
    for y in range(p.h):
        xs = [x for x in range(p.w) if p.get(x, y) is not None]
        if len(xs) > 2 and p.get(xs[0] + 1, y) in warm:
            p.put(xs[0] + 1, y, RIM)
    if smears:
        band, lead = smears
        for y in range(p.h):
            for x in range(p.w):
                if band[y, x] and p.get(x, y) in (None, OUTLINE):
                    p.put(x, y, SMEAR[1] if lead[y, x] else SMEAR[0])
    return p


RUN = [
    dict(bob=0, legs=(-52, 46), back_arm=40, arm=30, sword=52),
    dict(bob=-1, legs=(-26, 30), back_arm=20, arm=36, sword=50),
    dict(bob=-1, legs=(8, -6), back_arm=-8, arm=42, sword=48),
    dict(bob=0, legs=(46, -52), back_arm=-40, arm=46, sword=46),
    dict(bob=-1, legs=(30, -26), back_arm=-20, arm=42, sword=48),
    dict(bob=-1, legs=(-6, 8), back_arm=8, arm=36, sword=50),
]
SLASH = [
    dict(bob=0, legs=(-30, 26), back_arm=30, arm=200, sword=-30, lean=0.5),
    dict(bob=1, legs=(-40, 38), back_arm=40, arm=110, sword=92, lean=3, smear=(27, 16, 15, -95, 40, 4.2)),
    dict(bob=1, legs=(-40, 38), back_arm=40, arm=70, sword=140, lean=3, smear=(27, 16, 15, -10, 75, 2.2)),
    dict(bob=0, legs=(-20, 20), back_arm=20, arm=30, sword=170, lean=2),
]


def penguin(f):
    W, H = 16, 16
    cv = px.Canvas(W, H, 4)
    sc = px.Scene(cv, light=px.light_vec(-0.6, -0.7, 0.8), ambient=0.3)
    navy = ["#151b38", "#233060", "#34478a", "#4b63b0"]
    belly = ["#d9cfae", "#f6eecf"]
    orange = ["#c8642a", "#f29a4a"]
    sc.material("navy", navy)
    sc.material("belly", belly)
    sc.material("orange", orange)
    tilt = [-0.8, 0, 0.8, 0][f]
    bob = [0, -1, 0, -1][f]
    feet = [(-1.5, 0.5), (0, 0), (1.5, -0.5), (0, 0)][f]
    for side, d in zip((-1, 1), feet):
        sc.add(cv.ellipse(8 + side * 2.4 + d + 0.8, 14.6, 1.8, 0.9), "orange", tone=1 if side > 0 else 0)
    body, bh = px.blob(cv, [(8 + tilt * 0.5, 9.5 + bob, 5.0, 5.4)])
    sc.add(body, "navy", height=bh)
    bl, blh = px.blob(cv, [(9.2 + tilt * 0.5, 10.6 + bob, 3.2, 3.8)])
    sc.add(bl, "belly", height=blh)
    wing = cv.ellipse(5.2 + tilt * 0.5, 10 + bob, 1.3, 3.0, rot=-0.35 + tilt * 0.2)
    sc.add(wing, "navy", tone=0)
    beak = cv.poly([(11.5 + tilt * 0.5, 7.2 + bob), (14.6 + tilt * 0.5, 8.2 + bob), (11.5 + tilt * 0.5, 9.2 + bob)])
    sc.add(beak, "orange", tone=1)
    p = sc.render()
    ex, ey = int(round(10 + tilt * 0.5)), int(round(6 + bob))
    p.put(ex, ey, "#f6f8fb")
    p.put(ex + 1, ey, "#f6f8fb")
    p.put(ex, ey + 1, "#f6f8fb")
    p.put(ex + 1, ey + 1, OUTLINE)
    return px.finish(p, OUTLINE, keep_colors=[OUTLINE, "#f6f8fb"])


def blob_dc(f, part=None):
    W, H = 18, 16
    cv = px.Canvas(W, H, 4)
    sc = px.Scene(cv, light=px.light_vec(-0.6, -0.7, 0.8), ambient=0.35)
    dark = ["#0b0b10", "#16151f", "#22212e", "#2f2d3d"]
    sc.material("dark", dark)
    sq = [0, 1][f]
    x0, x1 = 2 - sq, 16 + sq
    y0 = 3 + sq * 1.5
    m = cv.rrect(x0, y0, x1, 15.4, 4)
    if part == "l":
        m = m & cv.left_of(9)
    if part == "r":
        m = m & ~cv.left_of(9)
    sc.add(m, "dark", height=px.dome(m, profile="soft"))
    p = sc.render()
    cy = int(round(8.5 + sq * 0.8))
    for cx, col in ((6, "#f6f8fb"), (11, "#ffd3e0")):
        if part == "l" and cx > 9:
            continue
        if part == "r" and cx < 9:
            continue
        for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (-1, 1), (2, 0), (2, 1), (0, -1), (1, -1), (0, 2), (1, 2)]:
            p.put(cx + dx, cy + dy, col)
    p = px.finish(p, OUTLINE, keep_colors=[OUTLINE, "#f6f8fb", "#ffd3e0"])
    for y in range(p.h // 2 + 1):
        xs = [x for x in range(p.w) if p.get(x, y) is not None]
        if len(xs) > 3:
            p.put(xs[0] + 1, y, "#9a94c0")
    top = min(y for y in range(p.h) if any(p.get(x, y) is not None for x in range(p.w)))
    for x in range(p.w):
        if p.get(x, top + 1) not in (None, OUTLINE) and x < p.w * 0.6:
            p.put(x, top + 1, "#9a94c0")
    return p


def heart():
    p = px.Pix(9, 8)
    rows = ["011000110", "111101111", "111111111", "111111111", "011111110", "001111100", "000111000", "000010000"]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "1":
                p.put(x, y, "#ff6f9c")
    for x, y in [(1, 1), (2, 1), (1, 2)]:
        p.put(x, y, "#ffc2d6")
    for x, y in [(6, 4), (5, 5), (7, 3), (4, 6)]:
        p.put(x, y, "#d9406f")
    return px.finish(p, OUTLINE, keep_colors=["#ffc2d6", "#d9406f", "#ff6f9c"])


def sheet_monster(f):
    W, H = 22, 24
    cv = px.Canvas(W, H, 4)
    sc = px.Scene(cv, light=px.light_vec(-0.6, -0.7, 0.8), ambient=0.4)
    paper = ["#8e9ab0", "#c3cbd8", "#e3e8ef", "#fbfcfe"]
    sc.material("paper", paper)
    sc.material("legs", PANTS)
    flap = [0, 1][f]
    for side, d in zip((-1, 1), [(-0.6, 0.6), (0.6, -0.6)][f]):
        sc.add(cv.stroke([(11 + side * 3, 18), (11 + side * 3 + d, 22.6)], 1.8), "legs", tone=1)
    back = cv.poly([(4, 3 - flap), (18, 1.5 - flap), (19.5, 17), (5, 18.5)])
    sc.add(back, "paper", tone=1)
    mid = cv.poly([(3, 4.5), (17.5, 4), (18, 18.5), (3.5, 19)])
    sc.add(mid, "paper", tone=2)
    front = cv.poly([(2.5, 6.5 + flap * 0.5), (17, 5.5), (17.5, 19.5), (2.5, 20)])
    sc.add(front, "paper", tone=3)
    p = sc.render()
    fm = pmask(cv, front)
    for y in (12, 15, 18):
        for x in range(3, 18):
            if fm[y, x]:
                p.put(x, y, "#5a7fb5")
    for x in (6, 9, 12, 15):
        for y in range(7, 20):
            if fm[y, x]:
                p.put(x, y, "#5a7fb5")
    for y in (6, 7):
        for x in range(3, 18):
            if fm[y, x] or fm[min(y + 1, H - 1), x]:
                p.put(x, y, "#1f7a45")
    for (x, y, c) in [(3, 13, "#e2675c"), (13, 16, "#5bb07a"), (10, 19, "#f0c24f"), (16, 10, "#e2675c")]:
        for dx in (0, 1):
            for dy in (0, 1):
                p.put(x + dx, y + dy, c)
    for x, y, c in [(18, 11, "#f0c24f"), (19, 11, "#f0c24f"), (1, 16, "#5bb07a"), (1, 17, "#5bb07a")]:
        p.put(x, y, c)
    for x, y in [(5, 8), (6, 8), (6, 9), (7, 9), (8, 10), (14, 8), (13, 8), (13, 9), (12, 9), (11, 10)]:
        p.put(x, y, OUTLINE)
    for x, y in [(7, 11), (8, 11), (11, 11), (12, 11)]:
        p.put(x, y, "#d9406f")
    for x in range(7, 13):
        p.put(x, 14, OUTLINE)
        p.put(x, 15, "#c23a3a" if 8 <= x <= 11 else OUTLINE)
    for x in range(8, 12):
        p.put(x, 16, OUTLINE)
    return px.finish(p, OUTLINE, keep_colors=[OUTLINE, "#5a7fb5", "#e2675c", "#5bb07a", "#f0c24f", "#d9406f", "#c23a3a", "#1f7a45"])


def alora_mark():
    W, H = 18, 18
    cv = px.Canvas(W, H, 8)
    wave = 0.9 * np.sin(cv.X * math.pi / 4) + (cv.X - 9) * 0.14
    top = cv.rrect(2, 2, 16, 11, 3) & (cv.Y < 8.6 - wave)
    bot = cv.rrect(2, 7, 16, 16, 3) & (cv.Y > 10.6 - wave)
    p = px.Pix(W, H)
    p.set_mask(pmask(cv, top | bot), "#e9eef5")
    p.set_mask(pmask(cv, (top | bot) & cv.above(5.5)), "#ffffff")
    p.set_mask(pmask(cv, bot & cv.below(14)), "#c3cbd8")
    return px.outline(p, OUTLINE, outside=True)


def sparkle(f):
    p = px.Pix(15, 15)
    r = [7, 5][f]
    for k in range(-r, r + 1):
        p.put(7 + k, 7, "#ffffff" if abs(k) < r - 1 else "#fff3b0")
        p.put(7, 7 + k, "#ffffff" if abs(k) < r - 1 else "#fff3b0")
    for d in (2, 3):
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            if d <= r - 3:
                p.put(7 + sx * d, 7 + sy * d, "#fff3b0")
    return p


def flash(sp):
    q = sp.copy()
    for y in range(q.h):
        for x in range(q.w):
            c = q.get(x, y)
            if c is not None and c != OUTLINE:
                q.put(x, y, "#ffffff")
    return q


def flag(f):
    W, H = 18, 26
    p = px.Pix(W, H)
    for y in range(1, 26):
        p.put(2, y, "#a3abb9")
        p.put(3, y, "#6b7384")
    p.put(2, 0, "#f0c24f")
    p.put(3, 0, "#f0c24f")
    red = ["#7a1c20", "#b23a44", "#d85a5e"]
    for x in range(4, 17):
        wave = int(round(math.sin((x - 4) / 12 * math.pi * 1.4 + f * math.pi) * 1.2 * (x - 4) / 12))
        for y in range(2 + wave, 12 + wave):
            c = red[2] if y < 4 + wave else red[1] if x < 14 else red[0]
            p.put(x, y, c)
    icon = ["0010", "0111", "1111", "1101", "1111", "1011"]
    for y, r in enumerate(icon):
        for x, c in enumerate(r):
            if c == "1":
                xx = 8 + x
                wave = int(round(math.sin((xx - 4) / 12 * math.pi * 1.4 + f * math.pi) * 1.2 * (xx - 4) / 12))
                p.put(xx, 4 + y + wave, "#f6f8fb")
    for x in range(1, 5):
        p.put(x, 25, "#3c3b52")
    return px.finish(p, OUTLINE, keep_colors=["#f6f8fb", "#f0c24f", "#a3abb9", "#6b7384"] + red)


def meramu_card(f):
    W, H = 16, 12
    p = px.Pix(W, H)
    blue = ["#2c49c8", "#3f66e8", "#6f8ff2"]
    gold = "#f0c24f"
    for y in range(0, 12):
        for x in range(0, 16):
            edge = x in (0, 15) or y in (0, 11)
            p.put(x, y, gold if edge else blue[2] if y < 3 else blue[1])
    for x in range(1, 15):
        p.put(x, 10, blue[0])
    face = {}
    for y in range(3, 10):
        for x in range(5, 11):
            if (x - 7.5) ** 2 / 9 + (y - 6) ** 2 / 12 <= 1:
                face[(x, y)] = "#233060"
    for y in range(5, 10):
        for x in range(6, 10):
            if (x - 7.5) ** 2 / 3.5 + (y - 7.2) ** 2 / 5 <= 1:
                face[(x, y)] = "#f6eecf"
    face[(6, 5)] = "#151223"
    face[(9, 5)] = "#151223"
    face[(7, 6)] = "#f29a4a"
    face[(8, 6)] = "#f29a4a"
    for (x, y), c in face.items():
        p.put(x, y, c)
    if f:
        p.put(13, 2, "#ffffff")
        p.put(12, 1, "#fff3b0")
    return px.outline(p, OUTLINE, outside=False)


def sky(W, H):
    bands = ["#1a1d3d", "#222650", "#2d2d5e", "#3e3570", "#57407c", "#7a4c84", "#a65e83", "#cf7b7c", "#ea9f80"]
    p = px.Pix(W, H)
    edges = [0, 9, 16, 22, 27, 31, 35, 39, 43, 60]
    for i in range(len(edges) - 1):
        for y in range(edges[i], edges[i + 1]):
            for x in range(W):
                p.put(x, y, bands[min(i, len(bands) - 1)])
    return p


def far_layer(W, H):
    p = px.Pix(W, H)
    c0, c1, c2 = "#241d45", "#463a74", "#54447e"
    for x in range(W):
        h = 40 + 3 * math.sin(x / W * 2 * math.pi * 2) + 2 * math.sin(x / W * 2 * math.pi * 5 + 1)
        for y in range(int(h), H):
            p.put(x, y, c1)
        p.put(x, int(h), c2)
    tx = 150
    for x in range(tx, tx + 8):
        for y in range(16, 42):
            p.put(x, y, c0)
    for x in range(tx + 1, tx + 7):
        for y in range(12, 16):
            p.put(x, y, c0)
    for i, y in enumerate(range(4, 12)):
        half = (i + 1) * 3 // 8 + 0
        for x in range(tx + 4 - half - 1, tx + 4 + half + 1):
            p.put(x, y, c0)
    p.put(tx + 3, 3, c0)
    p.put(tx + 4, 3, c0)
    for x, y in [(tx + 3, 18), (tx + 4, 18), (tx + 3, 19), (tx + 4, 19)]:
        p.put(x, y, "#ffd27a")
    for x, y in [(tx + 2, 26), (tx + 5, 26), (tx + 2, 31), (tx + 5, 31)]:
        p.put(x, y, "#c99a5a")
    for bx, bw, bh in [(tx - 22, 18, 8), (tx + 10, 22, 6)]:
        for x in range(bx, bx + bw):
            for y in range(42 - bh, 42):
                p.put(x, y, c0)
        for x in range(bx + 2, bx + bw - 2, 4):
            p.put(x, 42 - bh + 3, "#c99a5a")
    return p


def mid_layer(W, H, seed=3):
    rng = np.random.default_rng(seed)
    p = px.Pix(W, H)
    t0, t1, t2 = "#1f2a3e", "#26344a", "#30415a"
    trunk = "#1a1f2e"
    x = 4
    while x < W - 4:
        r = int(rng.integers(5, 9))
        cy = 46 - r
        for yy in range(cy - r, cy + r + 1):
            for xx in range(x - r, x + r + 1):
                if (xx - x) ** 2 + ((yy - cy) * 1.15) ** 2 <= r * r:
                    c = t2 if (xx - x) + (yy - cy) < -r * 0.6 else t1 if (xx - x) + (yy - cy) < r * 0.4 else t0
                    p.put(xx % W, yy, c)
        for yy in range(cy + r - 1, 51):
            p.put(x % W, yy, trunk)
        x += int(rng.integers(14, 26))
    return p


def ground(W, H):
    p = px.Pix(W, H)
    g = ["#2f5a3c", "#3f7548", "#5d9a5a", "#86bd6c"]
    d = ["#3a2a22", "#4d372a", "#5f4532"]
    for x in range(W):
        for y in range(50, H):
            p.put(x, y, d[1])
        for y in range(50, 53):
            p.put(x, y, g[1])
        p.put(x, 50, g[2])
        if x % 4 == 1:
            p.put(x, 49, g[2])
        if x % 8 == 3:
            p.put(x, 49, g[3])
            p.put(x, 48, g[2])
        if x % 16 in (5, 6):
            p.put(x, 53, g[0])
        if x % 16 in (10, 11):
            p.put(x, 56, d[2])
            p.put(x, 57, d[0])
        if x % 16 == 2:
            p.put(x, 58, d[2])
    return p


def runs(p):
    out = {}
    for y in range(p.h):
        x = 0
        while x < p.w:
            c = p.get(x, y)
            if c is None:
                x += 1
                continue
            x1 = x
            while x1 + 1 < p.w and p.get(x1 + 1, y) == c:
                x1 += 1
            out.setdefault(c, []).append([x, y, x1 - x + 1])
            x = x1 + 1
    return out


def export(name, frames, data):
    data[name] = dict(w=frames[0].w, h=frames[0].h, frames=[runs(f) for f in frames])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    run = [hero(p) for p in RUN]
    slash = [hero(p) for p in SLASH]
    peng = [penguin(i) for i in range(4)]
    dc = [blob_dc(0), blob_dc(1)]
    dch = [blob_dc(0, "l"), blob_dc(0, "r")]
    mon = [sheet_monster(0), sheet_monster(1)]
    fl = [flag(0), flag(1)]
    card = [meramu_card(0), meramu_card(1)]
    sprites = dict(run=run, slash=slash, penguin=peng, dc=dc, dchalf=dch, heart=[heart()], monster=mon, alora=[alora_mark()], flag=fl, card=card, sparkle=[sparkle(0), sparkle(1)], dcflash=[flash(dc[0])], monflash=[flash(mon[0])])
    px.sheet([(f"{k}{i}", f) for k, v in sprites.items() for i, f in enumerate(v)], os.path.join(OUT, "sheet.png"), scale=6, cols=8)
    px.gif(run, os.path.join(OUT, "run.gif"), ms=100, scale=6)
    W = 220
    layers = dict(sky=[sky(W, 60)], far=[far_layer(440, 60)], mid=[mid_layer(330, 60)], ground=[ground(16, 60)])
    data = {}
    for k, v in {**sprites, **layers}.items():
        export(k, v, data)
    data["font"] = px.FONT3x5
    with open(os.path.join(ROOT, "assets", "game.json"), "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    scene = px.parallax([layers["sky"][0], layers["far"][0], layers["mid"][0]], W, 60, 0, [0, 0, 0])
    gr = px.Pix(W, 60)
    for x in range(0, W, 16):
        gr.paste(layers["ground"][0], x, 0)
    scene = px.over(scene, gr)
    scene.paste(peng[0], 10, 35)
    scene.paste(run[0], 24, 17)
    scene.paste(dc[0], 110, 35)
    scene.paste(fl[0], 140, 25)
    scene.paste(mon[0], 170, 27)
    scene.paste(card[0], 196, 30)
    scene.save(os.path.join(OUT, "scene.png"), 4)
    print("ok")
