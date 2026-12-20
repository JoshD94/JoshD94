import hashlib
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.config/agent-setup/skills/pixel-art/tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import px
import draw as D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
VW, VH, GY = 220, 72, 62
FPS = 24
T = 20.0
N = int(T * FPS)
DT = 1 / FPS
SCALE = 4
O = D.OUTLINE
AM = ["#2a1a10", "#6a3e18", "#c4782e", "#ffb54c", "#ffdf9a", "#fff6e0"]
S = 0.7


def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    return 1 - (1 - clamp(t, 0, 1)) ** 3


def smooth(t):
    t = clamp(t, 0, 1)
    return t * t * (3 - 2 * t)


SWINGS = {
    "KESA-GIRI": dict(kind="arc", dur=0.2, a0=-1.6, a1=1.15, r=27, lunge=210, w=9),
    "GYAKU-KESA": dict(kind="arc", dur=0.2, a0=1.3, a1=-1.4, r=27, lunge=190, w=9),
    "YOKO-ICHIMONJI": dict(kind="arc", dur=0.17, a0=-0.75, a1=0.75, r=34, lunge=260, flat=0.55, w=7),
    "KARATAKE-WARI": dict(kind="arc", dur=0.25, a0=-2.5, a1=1.0, r=30, lunge=130, heavy=True, hop=-150, shake=4, w=15),
    "TSUKI": dict(kind="thrust", dur=0.16, r=46, lunge=340, w=5),
    "KIRIAGE": dict(kind="arc", dur=0.22, a0=1.7, a1=-1.9, r=29, lunge=100, hop=-230, hopAt=0.3, w=10),
    "JUMONJI": dict(kind="cross", dur=0.3, r=28, lunge=150, w=8, flat1=0.36),
    "KAITEN": dict(kind="spin", dur=0.32, a0=-0.4, a1=6.0, r=31, lunge=70, hop=-150, w=8),
    "IAI-NUKI": dict(kind="iai", dur=0.16, r=84, lunge=0, w=4),
    "TSUBAME-GAESHI": dict(kind="double", dur=0.3, a1=-1.05, r=28, lunge=170, w=8),
}

DEF = dict(lean=0, dx=0, dy=0, sy=1, sx=1, fx=4.5, fu=0, bx=-5, bu=0, gh=0, rot=0)


def K(t, **o):
    d = dict(DEF)
    d.update(o)
    return (t, d)


def END(**o):
    d = dict(lean=0.1, dx=1.5, dy=1.2, fx=7, bx=-6)
    d.update(o)
    return d


KEYS = {
    "KESA-GIRI": lambda d: [K(0, lean=-0.26, dx=-1.5, dy=1.5, sy=0.92, fx=5.5, fu=1.5, bx=-5), K(d * 0.35, lean=0.36, dx=3, dy=2.5, sy=1.06, fx=10, bx=-8.5, gh=1), K(d, lean=0.46, dx=4, dy=3.6, sy=0.94, fx=10.5, bx=-9, gh=0.4), K(d + 0.2, **END())],
    "GYAKU-KESA": lambda d: [K(0, lean=0.32, dy=4.5, sy=0.86, fx=7, bx=-6), K(d * 0.35, lean=-0.2, dx=3, dy=-0.5, sy=1.12, fx=9, bx=-6, bu=1, gh=1), K(d, lean=-0.28, dx=3.5, dy=0, sy=1.04, fx=9, bx=-6.5, bu=1.5, gh=0.4), K(d + 0.2, **END(lean=-0.04))],
    "YOKO-ICHIMONJI": lambda d: [K(0, lean=-0.06, dx=-2, dy=2.5, sx=0.7, fx=7, bx=-7), K(d * 0.3, lean=0.24, dx=5, dy=4, sx=1.14, fx=12.5, bx=-10, gh=1), K(d, lean=0.3, dx=6, dy=4.6, sx=1.04, fx=12.5, bx=-10.5, gh=0.5), K(d + 0.2, **END(dx=2, dy=1.5, fx=8, bx=-7))],
    "KARATAKE-WARI": lambda d: [K(0, lean=-0.4, dx=-1, dy=-1, sy=1.14, fx=5, fu=3, bx=-4, bu=1.5), K(d * 0.45, lean=0.48, dx=3, dy=3, sy=0.9, fx=9, fu=1, bx=-7, gh=1), K(d, lean=0.58, dx=4, dy=5.5, sy=0.82, fx=10.5, bx=-9.5, gh=0.6), K(d + 0.2, **END(lean=0.16, dy=1.8))],
    "TSUKI": lambda d: [K(0, lean=-0.24, dx=-3.5, dy=1.5, sx=0.84, fx=6, bx=-6), K(d * 0.3, lean=0.38, dx=7, dy=3.5, sx=1.18, fx=13.5, bx=-11, gh=1), K(d, lean=0.42, dx=7.5, dy=4, sx=1.08, fx=13.5, bx=-11.5, gh=0.5), K(d + 0.2, **END(dx=2.5, dy=1.5, fx=8, bx=-7))],
    "KIRIAGE": lambda d: [K(0, lean=0.34, dy=5, sy=0.84, fx=7, bx=-6), K(d * 0.35, lean=-0.3, dx=2, dy=-1, sy=1.16, fx=6, fu=7, bx=-2, gh=1), K(d, lean=-0.22, dx=2, dy=-1, sy=1.05, fx=5, fu=8, bx=-3, bu=4, rot=-0.9, gh=0.6), K(d + 0.2, fx=5, fu=4, bx=-4, bu=3, rot=-6.283, gh=0.4)],
    "JUMONJI": lambda d: [K(0, lean=-0.26, dy=1, sy=0.94, fx=6, bx=-5), K(d * 0.2, lean=0.36, dx=2.5, dy=3, sy=1.05, fx=9, bx=-7.5, gh=1), K(d * 0.5, lean=0.06, dx=2, dy=2.5, sx=0.72, fx=9, bx=-7.5), K(d * 0.68, lean=0.26, dx=5, dy=3.6, sx=1.14, fx=11.5, bx=-9, gh=1), K(d, lean=0.3, dx=5.5, dy=4, sx=1.03, fx=11.5, bx=-9.5, gh=0.4), K(d + 0.2, **END(dx=2, dy=1.5))],
    "KAITEN": lambda d: [K(0, lean=0.12, dy=2.5, sy=0.9, fx=6, bx=-6), K(d * 0.12, dy=-1, sy=1.1, sx=1, fx=5, fu=5, bx=-4, bu=4, gh=1), K(d * 0.55, lean=0.06, dy=-1, sy=1.04, sx=-1, fx=5, fu=6, bx=-4, bu=5, gh=1), K(d, lean=0.1, dy=0, sx=1, fx=6, fu=4, bx=-5, bu=3, gh=0.6), K(d + 0.2, **END(dx=0, lean=0.05))],
    "IAI-NUKI": lambda d: [K(0, lean=0.26, dy=4, sx=1.06, sy=0.9, fx=11, bx=-10, gh=1), K(d * 0.92, lean=0.34, dy=4.6, sx=1.12, sy=0.88, fx=12, bx=-11, gh=1), K(d + 0.05, lean=0.12, dx=2, dy=3, sx=1.02, sy=0.96, fx=10.5, bx=-9), K(d + 0.2, lean=0.02, dy=1, fx=6.5, bx=-5.5)],
    "TSUBAME-GAESHI": lambda d: [K(0, lean=-0.26, dx=-1, dy=1, sy=0.93, fx=6, bx=-5), K(d * 0.3, lean=0.42, dx=3, dy=3.5, sy=1.03, fx=10, bx=-8, gh=1), K(d * 0.5, lean=0.46, dx=3.5, dy=4.2, sy=0.9, fx=10, bx=-8.5), K(d * 0.78, lean=-0.24, dx=4.5, dy=0, sy=1.12, fx=11, bx=-8, bu=1, gh=1), K(d, lean=-0.3, dx=5, sy=1.04, fx=11, bx=-8.5, gh=0.5), K(d + 0.2, **END(lean=-0.05, dx=2))],
}

REST = 2.1


def seg(defn, k):
    kind = defn["kind"]
    if kind in ("thrust", "iai"):
        return 0.0, (defn["r"] if kind == "iai" else 10 + (defn["r"] - 10) * math.sin(min(1, k) * math.pi * 0.5)), 0
    if kind == "cross":
        h = 0 if k < 0.5 else 1
        kk = min(1, (k - 0.5) * 2) if h else k * 2
        return (-lerp(1.2, -1.2, ease(kk)) if h else lerp(-1.2, 1.2, ease(kk))), defn["r"], h
    if kind == "double":
        h = 0 if k < 0.5 else 1
        kk = min(1, (k - 0.5) * 2) if h else k * 2
        return (lerp(1.2, defn["a1"], ease(kk)) if h else lerp(-1.5, 1.2, ease(kk))), defn["r"], h
    return lerp(defn["a0"], defn["a1"], ease(k)), defn["r"], 0


def rk(k):
    hold = 0.12
    return (k / hold) * 0.04 if k < hold else 0.04 + (0.96 * (k - hold)) / (1 - hold)


def flat_of(defn, h):
    if defn.get("flat1") and h:
        return defn["flat1"]
    return defn.get("flat", 1)


def vis_a(a, f):
    return a if f == 1 else math.atan2(math.sin(a) * f, math.cos(a))


def swing_state(name, t):
    defn = SWINGS[name]
    d = defn["dur"]
    ks = KEYS[name](d)
    i = 0
    while i < len(ks) - 2 and t > ks[i + 1][0]:
        i += 1
    t0, A = ks[i]
    t1, B = ks[i + 1]
    u = ease(clamp((t - t0) / ((t1 - t0) or 1), 0, 1))
    pose = {k: lerp(A[k], B[k], u) for k in A}
    pose["gh"] = 0 if defn["kind"] == "iai" else (1 if pose["gh"] > 0.88 else 0)
    k = t / d
    if defn["kind"] == "iai":
        ba = 2.35 if k <= 1 else lerp(2.35, 0.95, ease((t - d) / 0.06))
        return pose, ba, None
    if k <= 1:
        a, r, h = seg(defn, rk(min(k, 0.999)))
        return pose, vis_a(a, flat_of(defn, h)), (a, r, h)
    a, r, h = seg(defn, rk(0.999))
    last = vis_a(a, flat_of(defn, h))
    to = REST
    da = abs(math.atan2(math.sin(to - last), math.cos(to - last)))
    bo = clamp(0.1 + da * 0.03, 0.12, 0.18)
    ub = smooth((t - d) / bo)
    diff = math.atan2(math.sin(to - last), math.cos(to - last))
    return pose, last + diff * ub, None


def pmask(cv, m):
    return px._px_mask(m, cv.h, cv.w)


def ik(hip, foot, l1, l2, bend=1):
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    d = clamp(math.hypot(dx, dy), 0.5, l1 + l2 - 0.05)
    a = math.atan2(dy, dx)
    c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    k = a - bend * math.acos(c)
    knee = (hip[0] + math.cos(k) * l1, hip[1] + math.sin(k) * l1)
    end = (hip[0] + math.cos(a) * d, hip[1] + math.sin(a) * d)
    return knee, end


HW, HH, HX, HG = 64, 60, 30, 54


def hero_pose(P):
    cv = px.Canvas(HW, HH, 4)
    sc = px.Scene(cv, light=px.light_vec(-0.6, -0.7, 0.8), ambient=0.3)
    for k, v in dict(skin=D.SKIN, hair=D.HAIR, batik=D.BATIK, pants=D.PANTS, shoe=D.SHOE, steel=D.STEEL, gold=D.GOLD, sheath=["#2b1d18", "#4a3226", "#6a4a36"]).items():
        sc.material(k, v)
    lean = P["lean"]
    cl, sl = math.cos(lean), math.sin(lean)
    R = lambda x, y: (x * cl - y * sl, x * sl + y * cl)
    hip = (HX + P["dx"] * S, HG - 11 + P["dy"] * S * 0.8)
    add = lambda a, b: (a[0] + b[0], a[1] + b[1])
    sh = add(hip, R(0.6, -6.6))
    hc = add(hip, R(1.8, -13.2))
    tc = add(hip, R(0.4, -3.4))
    for side, fxk, fuk, tone in ((-1, "bx", "bu", 0), (1, "fx", "fu", 1)):
        foot = (hip[0] + P[fxk] * S, HG - 1.6 - P[fuk] * S)
        knee, end = ik((hip[0] + side * 0.8, hip[1] + 0.5), foot, 5.9, 5.9, bend=-1)
        sc.add(cv.stroke([(hip[0] + side * 0.8, hip[1] + 0.5), knee, end], 3.2), "pants", tone=tone)
        sc.add(cv.ellipse(end[0] + 1.3, min(end[1] + 0.3, HG - 1.4), 2.5, 1.4), "shoe", tone=tone)
    ba_ = P.get("barm", 0.6)
    bsh = add(sh, (-1.6, 0.8))
    sc.add(cv.stroke([bsh, (bsh[0] + math.sin(ba_) * 5.5, bsh[1] + math.cos(ba_) * 5.5)], 2.6), "batik", tone=0)
    torso, th = px.blob(cv, [(tc[0], tc[1] - 1, 5.0, 5.4)])
    torso = torso & ~cv.below(hip[1] + 1.6)
    sc.add(torso, "batik", height=th, contrast=0.8)
    sc.add(cv.rrect(hip[0] - 4.6, hip[1] - 1.4, hip[0] + 4.6, hip[1] + 2, 1.5), "pants", tone=1)
    hx, hy = hc
    head, hh = px.blob(cv, [(hx, hy, 5.0, 5.2)])
    sc.add(head, "skin", height=hh)
    sc.add(cv.ellipse(hx - 1.5, hy + 0.8, 1.2, 1.6), "skin", tone=1)
    hair, hrh = px.blob(cv, [(hx - 0.6, hy - 3.7, 5.4, 2.7), (hx - 3.6, hy - 1.2, 2.2, 3.0), (hx + 2.2, hy - 4.2, 3.4, 1.9)])
    fringe = cv.poly([(hx - 0.5, hy - 6.2), (hx + 4.4, hy - 6.4), (hx + 6.4, hy - 4.2), (hx + 5.6, hy - 2.6), (hx + 3.6, hy - 4.0), (hx + 1.6, hy - 3.4), (hx - 0.5, hy - 3.4)])
    sc.add(hair | fringe, "hair", height=hrh)
    ba = P["ba"]
    if P.get("sheath"):
        hand = (hip[0] + 3.2, hip[1] - 1.2)
        d = (math.cos(2.75), math.sin(2.75))
        sc.add(cv.stroke([hand, (hand[0] + d[0] * 15, hand[1] + d[1] * 15)], 2.4), "sheath", tone=1)
        sc.add(cv.stroke([(hand[0] + 0.6, hand[1] - 1.8), (hand[0] - 0.6, hand[1] + 1.8)], 1.7), "gold", tone=1)
        sc.add(cv.stroke([sh, hand], 2.6), "batik", tone=2)
        sc.add(cv.circle(hand[0], hand[1], 1.3), "skin", tone=2)
    else:
        d = (math.cos(ba), math.sin(ba))
        hand = (sh[0] + 0.8 + d[0] * 5.0, sh[1] + 0.8 + d[1] * 5.0)
        base = (hand[0] + d[0] * 1.6, hand[1] + d[1] * 1.6)
        tip = (hand[0] + d[0] * 15.5, hand[1] + d[1] * 15.5)
        sc.add(cv.stroke([base, tip], 2.3), "steel", tone=2)
        sc.add(cv.stroke([(base[0] + d[0], base[1] + d[1]), tip], 0.9), "steel", tone=3)
        gx, gy = -d[1] * 2.5, d[0] * 2.5
        sc.add(cv.stroke([(base[0] - gx, base[1] - gy), (base[0] + gx, base[1] + gy)], 1.7), "gold", tone=1)
        sc.add(cv.stroke([(sh[0] + 0.8, sh[1] + 0.8), hand], 2.6), "batik", tone=2)
        sc.add(cv.circle(hand[0], hand[1], 1.3), "skin", tone=2)
    p = sc.render()
    ex, ey = int(round(hx + 2)), int(round(hy - 0.4))
    for x in range(ex - 1, ex + 3):
        p.put(x, ey - 1, O)
        p.put(x, ey + 2, O)
    for y in (ey, ey + 1):
        p.put(ex - 1, y, O)
        p.put(ex + 2, y, O)
        for x in range(ex, ex + 2):
            p.put(x, y, D.LENS)
    p.put(ex, ey, D.GLINT)
    for x in range(int(round(hx - 1.5)), ex - 1):
        p.put(x, ey, O)
    p.put(ex + 1, ey + 4, D.SKIN[0])
    p.put(ex + 2, ey + 4, D.SKIN[0])
    tx, ty = int(round(tc[0] - 1)), int(round(tc[1] - 2))
    for ddx, ddy in [(0, 0), (3, 2), (-2, 3), (1, 5)]:
        if p.get(tx + ddx, ty + ddy) is not None:
            p.put(tx + ddx, ty + ddy, D.CREAM)
    p = px.finish(p, O, keep_colors=[O, D.GLINT, D.CREAM, D.SKIN[0], D.LENS])
    a = p.rgba[..., 3] > 0
    holes = (~a[1:-1, 1:-1]) & a[1:-1, :-2] & a[1:-1, 2:] & a[:-2, 1:-1] & a[2:, 1:-1]
    ys, xs = np.nonzero(holes)
    for y, x in zip(ys, xs):
        p.put(x + 1, y + 1, D.PANTS[0])
    warm = set(D.HAIR + D.PANTS + D.BATIK + D.SHOE)
    for y in range(p.h):
        row = np.nonzero(p.rgba[y, :, 3])[0]
        if len(row) > 2 and p.get(row[0] + 1, y) in warm:
            p.put(row[0] + 1, y, D.RIM)
    rot = P.get("rot", 0)
    if abs(math.atan2(math.sin(rot), math.cos(rot))) > 0.05:
        p = rotsprite(p, rot, (hip[0], hip[1] - 5))
    if P.get("sx", 1) < 0:
        q = px.Pix(p.w, p.h)
        q.rgba = p.rgba[:, ::-1].copy()
        q.rgba = np.roll(q.rgba, 2 * HX - (p.w - 1), axis=1) if 2 * HX - (p.w - 1) else q.rgba
        p = q
    return p


def rotsprite(p, ang, c):
    k = 8
    im = Image.fromarray(p.rgba).resize((p.w * k, p.h * k), Image.NEAREST)
    im = im.rotate(-math.degrees(ang), resample=Image.NEAREST, center=(c[0] * k, c[1] * k))
    small = im.resize((p.w, p.h), Image.NEAREST)
    q = px.Pix(p.w, p.h)
    arr = np.array(small)
    arr[..., 3] = np.where(arr[..., 3] > 127, 255, 0)
    q.rgba = arr
    return q


def run_pose(ph):
    ph = round(ph / (2 * math.pi) * 8) / 8 * 2 * math.pi
    s = math.sin(ph)
    c = math.cos(ph)
    return dict(DEF, lean=0.18, dx=0.5, dy=-abs(math.sin(ph)) * 1.2 + 0.6, fx=1.5 + 7.5 * c, fu=max(0, 5 * s), bx=1.5 - 7.5 * c, bu=max(0, -5 * s), barm=0.9 * c, ba=REST)


def idle_pose(t):
    return dict(DEF, lean=0.08, dy=1.2 + 0.6 * round(math.sin(t * 4)), fx=6, bx=-6, barm=0.4, ba=REST)


def band_mask(cv, O_, A, R, W, f, aim=0):
    pts_out, pts_in = [], []
    for a, r, w in zip(A, R, W):
        q = at_(O_, a, r, f, aim)
        pts_out.append(q)
        pts_in.append(at_(O_, a, max(2, r - w), f, aim))
    return cv.poly(pts_out + pts_in[::-1])


def at_(O_, a, r, f=1, aim=0):
    if f == 1:
        return (O_[0] + math.cos(a) * r, O_[1] + math.sin(a) * r)
    c = math.cos(a - aim) * r
    s = math.sin(a - aim) * r * f
    return (O_[0] + math.cos(aim) * c - math.sin(aim) * s, O_[1] + math.sin(aim) * c + math.cos(aim) * s)


TW, TH = 120, 90


def trail_sprite(name, t):
    defn = SWINGS[name]
    d = defn["dur"]
    kN = t / d
    if defn["kind"] == "iai":
        return None
    fade = 1 if kN <= 1 else clamp(1 - (kN - 1) * d / 0.18, 0, 1)
    if fade <= 0.05:
        return None
    cv = px.Canvas(TW, TH, 4)
    O_ = (TW / 2, TH / 2)
    p = px.Pix(TW, TH)
    if defn["kind"] == "thrust":
        rr = seg(defn, min(kN, 1))[1] * S * 0.9
        L = rr + 9
        for w, l0, l1, col in [(4.5 * fade, 0, L + 5, AM[2]), (2.6 * fade, 3, L + 2, AM[3]), (1.1 * fade, 6, L + 1, AM[4]), (0.5, 8, L, AM[5])]:
            pts = []
            for i in range(17):
                u = i / 16
                pts.append((O_[0] + lerp(l0, l1, u), O_[1] - w * math.sin(math.pi * u ** 0.62)))
            for i in range(16, -1, -1):
                u = i / 16
                pts.append((O_[0] + lerp(l0, l1, u), O_[1] + w * math.sin(math.pi * u ** 0.62)))
            if w > 0.3:
                p.set_mask(pmask(cv, cv.poly(pts)), col)
        return p
    k1 = min(kN, 1)
    passes = [(0, k1)]
    if defn["kind"] in ("cross", "double"):
        passes = [(0, min(k1, 0.5))] + ([(0.5, k1)] if k1 > 0.5 else [])
    W0 = defn["w"] * S * (1.15 if defn.get("heavy") else 1)
    any_ = False
    for k0, kk1 in passes:
        if kk1 - k0 < 0.02:
            continue
        a0, _, h0 = seg(defn, rk(k0 + 0.001))
        a1, _, _ = seg(defn, rk(kk1 * 0.999))
        n = int(clamp(abs(a1 - a0) / 0.09, 12, 72))
        A, R, W, E = [], [], [], []
        f = flat_of(defn, h0)
        for j in range(n + 1):
            u = j / n
            a, r, _ = seg(defn, rk(lerp(k0 + 0.001, kk1 * 0.999, u)))
            sh = math.sin(math.pi * u ** 1.6)
            A.append(a)
            R.append(r * S * 1.0 + 2)
            W.append((W0 * sh + 0.4) * fade)
            E.append(sh * fade)
        layers = [
            ([r + 2.4 for r in R], [w * 1.5 + 2 * e for w, e in zip(W, E)], AM[2]),
            ([r + 0.7 for r in R], W, AM[3]),
            ([r + 0.3 for r in R], [w * 0.42 for w in W], AM[4]),
            ([r + 1.3 for r in R], [max(0.6, e * 1.1) for e in E], AM[5]),
        ]
        for RR, WW, col in layers:
            m = pmask(cv, band_mask(cv, O_, A, RR, WW, f))
            if m.any():
                p.set_mask(m, col)
                any_ = True
    return p if any_ else None


def tint(p, col, keep_outline=False):
    q = px.Pix(p.w, p.h)
    q.rgba = p.rgba.copy()
    r, g, b = px.hex2rgb(col)
    m = q.rgba[..., 3] > 0
    q.rgba[m, 0], q.rgba[m, 1], q.rgba[m, 2] = r, g, b
    return q


def text_sprite(s, col, scale=1, shadow=O):
    w = (len(s) * 4 - 1) * scale + 2
    h = 5 * scale + 2
    p = px.Pix(w, h)
    px.text(p, 1, 1, s, shadow, scale=scale)
    for dx, dy in ((0, 1), (1, 0), (1, 1), (-1, 0), (0, -1)):
        q = px.Pix(w, h)
        px.text(q, 1 + dx, 1 + dy, s, shadow, scale=scale)
        m = q.rgba[..., 3] > 0
        p.rgba[m] = q.rgba[m]
    q = px.Pix(w, h)
    px.text(q, 1, 1, s, col, scale=scale)
    m = q.rgba[..., 3] > 0
    p.rgba[m] = q.rgba[m]
    return p


BOSS_PALE = ["#6f7891", "#a7b0c4", "#d4dae6", "#f3f6fa"]
BW, BH, BCUT_T, BCUT_B, BOFF = 58, 26, 19, 6, 17


def bwave(x):
    return 1.6 * np.sin(np.asarray(x) * math.pi / 10) + (np.asarray(x) - BW / 2) * 0.08


def boss_slab(top, eyes=None, flash=False):
    cv = px.Canvas(BW, BH, 8)
    sc = px.Scene(cv, light=px.light_vec(-0.6, -0.7, 0.8), ambient=0.4)
    sc.material("m", BOSS_PALE)
    body = cv.rrect(1, 1, BW - 1, BH - 1, 8)
    m = body & ((cv.Y < BCUT_T - bwave(cv.X)) if top else (cv.Y > BCUT_B - bwave(cv.X)))
    sc.add(m, "m", height=px.dome(m, profile="soft"))
    p = sc.render()
    keep = [O, "#ffffff"]
    if top and eyes:
        for ex in (15, 36):
            for x in range(ex - 1, ex + 8):
                for y in (8, 9, 10, 11):
                    p.put(x, y, O)
            for x in range(ex, ex + 7):
                p.put(x, 9, eyes)
                p.put(x, 10, eyes)
            p.put(ex + 1, 9, "#ffffff")
        keep.append(eyes)
    if not top:
        for x, y, c in [(12, 15, "#1f7a45"), (13, 15, "#1f7a45"), (12, 16, "#1f7a45"), (13, 16, "#1f7a45"), (24, 18, "#e2675c"), (25, 18, "#e2675c"), (24, 19, "#e2675c"), (25, 19, "#e2675c"), (38, 14, "#f0c24f"), (39, 14, "#f0c24f"), (38, 15, "#f0c24f"), (39, 15, "#f0c24f"), (46, 19, "#5a7fb5"), (47, 19, "#5a7fb5")]:
            p.put(x, y, c)
        keep += ["#1f7a45", "#e2675c", "#f0c24f", "#5a7fb5"]
    p = px.finish(p, O, keep_colors=keep)
    if flash:
        a = p.rgba[..., 3] > 0
        edge = a & ~(np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1))
        p.rgba[a, :3] = px.hex2rgb(AM[5])
        p.rgba[edge, :3] = px.hex2rgb(O)
    return p


def cell_sprite(col, reflected=False):
    p = px.Pix(5, 5)
    for y in range(5):
        for x in range(5):
            p.put(x, y, O if x in (0, 4) or y in (0, 4) else (AM[4] if reflected else col))
    p.put(1, 1, "#ffffff")
    return p


def star_sprite(n):
    p = px.Pix(17, 17)
    L = [8, 6, 3][n]
    for k in range(-L, L + 1):
        c = AM[5] if abs(k) < L - 2 else AM[4]
        p.put(8 + k, 8, c)
        if abs(k) <= L * 0.6:
            p.put(8, 8 + k, c)
    for d in range(1, max(2, L // 2)):
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            p.put(8 + sx * d, 8 + sy * d, AM[3])
    return p


def shock_sprite(f):
    w = 10 + f * 3
    p = px.Pix(w, 8)
    h = [5, 7, 6, 4, 2][min(f, 4)]
    for x in range(w):
        hh = int(h * math.sin(math.pi * (x + 0.5) / w))
        for y in range(8 - hh, 8):
            p.put(x, y, AM[3] if y > 8 - hh + 1 else AM[4])
    return px.outline(p, O, outside=False)


class Sprites:
    def __init__(self):
        self.defs = {}
        self.cache = {}

    def add(self, p, key=None):
        if key is not None and key in self.cache:
            return self.cache[key]
        a = p.rgba[..., 3] > 0
        if not a.any():
            sid = None
        else:
            ys, xs = np.nonzero(a)
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            crop = p.rgba[y0:y1, x0:x1]
            h = hashlib.md5(crop.tobytes() + bytes([crop.shape[0], crop.shape[1] % 256])).hexdigest()[:8]
            sid = ("s" + h, int(x0), int(y0))
            if sid[0] not in self.defs:
                self.defs[sid[0]] = runs(crop)
        if key is not None:
            self.cache[key] = sid
        return sid


def runs(rgba):
    out = {}
    h, w = rgba.shape[:2]
    for y in range(h):
        x = 0
        row = rgba[y]
        while x < w:
            if row[x, 3] == 0:
                x += 1
                continue
            c = tuple(row[x, :3])
            x1 = x
            while x1 + 1 < w and row[x1 + 1, 3] and tuple(row[x1 + 1, :3]) == c:
                x1 += 1
            out.setdefault("#%02x%02x%02x" % c, []).append((x, y, x1 - x + 1))
            x = x1 + 1
    return out


SP = Sprites()


def put(items, sid, x, y, op=None):
    if sid is None:
        return
    items.append(("u", sid[0], int(round(x)) + sid[1], int(round(y)) + sid[2], op))


def rect(items, x, y, w, h, col, op=None):
    items.append(("r", int(round(x)), int(round(y)), w, h, col, op))


def pkey(P):
    return tuple(sorted((k, round(v, 2) if isinstance(v, float) else v) for k, v in P.items()))


HERO_PIX = {}


def hero_pix(P):
    key = pkey(P)
    if key not in HERO_PIX:
        HERO_PIX[key] = hero_pose(P)
    return key, HERO_PIX[key]


def hero_sprite(P):
    key, p = hero_pix(P)
    return SP.add(p, key)


def ghost_of(P):
    key, p = hero_pix(P)
    return SP.add(tint(p, AM[3]), ("g",) + key)


def build_static():
    sky = px.Pix(VW, VH)
    bands = ["#1a1d3d", "#222650", "#2d2d5e", "#3e3570", "#57407c", "#7a4c84", "#a65e83", "#cf7b7c", "#ea9f80"]
    edges = [0, 12, 21, 29, 36, 41, 46, 50, 54, VH]
    for i in range(len(edges) - 1):
        sky.rgba[edges[i]:edges[i + 1], :, :3] = px.hex2rgb(bands[i])
        sky.rgba[edges[i]:edges[i + 1], :, 3] = 255
    def shift(layer, w):
        q = px.Pix(w, VH)
        q.rgba[12:12 + 60] = layer.rgba[:60]
        return q
    far = shift(D.far_layer(440, 60), 440)
    mid = shift(D.mid_layer(330, 60), 330)
    gr = D.ground(16, 60)
    gstrip = px.Pix(240, VH)
    for x in range(0, 240, 16):
        gstrip.rgba[12:72, x:x + 16] = gr.rgba[:60, :16]
    return sky, far, mid, gstrip


class Timeline:
    def __init__(self):
        self.ev = []

    def at(self, t, fn):
        self.ev.append((t, fn))


def scroll_pos(t):
    v = 40.0
    if t < 7.0:
        return v * t
    if t < 8.0:
        u = t - 7.0
        return v * 7.0 + v * (u - u * u / 2)
    return v * 7.0 + v * 0.5


def speed(t):
    if t < 7.0:
        return 40.0
    if t < 8.0:
        return 40.0 * (1 - (t - 7.0))
    return 0.0


def main():
    os.makedirs(OUT, exist_ok=True)
    sky, far, mid, gstrip = build_static()
    s_sky = SP.add(sky)
    s_far = SP.add(far)
    s_mid = SP.add(mid)
    s_gr = SP.add(gstrip)
    peng = [SP.add(D.penguin(i)) for i in range(4)]
    dc = [SP.add(D.blob_dc(i)) for i in range(2)]
    dcl, dcr = SP.add(D.blob_dc(0, "l")), SP.add(D.blob_dc(0, "r"))
    dcf = SP.add(D.flash(D.blob_dc(0)))
    mon = [SP.add(D.sheet_monster(i)) for i in range(2)]
    monf = SP.add(D.flash(D.sheet_monster(0)))
    flag = [SP.add(D.flag(i)) for i in range(2)]
    card = [SP.add(D.meramu_card(i)) for i in range(2)]
    heart = SP.add(D.heart())
    alora = SP.add(D.alora_mark())
    spark = [SP.add(D.sparkle(i)) for i in range(2)]
    stars = [SP.add(star_sprite(i)) for i in range(3)]
    shock = [SP.add(shock_sprite(i)) for i in range(5)]
    cells = {c: SP.add(cell_sprite(c)) for c in ("#5bb07a", "#e2675c", "#f0c24f")}
    cellr = SP.add(cell_sprite("#000000", True))
    btop = {e: SP.add(boss_slab(True, e)) for e in ("#2fc4ef", "#ff3b4a")}
    bbot = SP.add(boss_slab(False))
    btopf = SP.add(boss_slab(True, "#ffffff", flash=True))
    bbotf = SP.add(boss_slab(False, flash=True))
    heart_hud = SP.add(D.heart())
    txt = {}

    def T_(s, col, scale=1):
        k = (s, col, scale)
        if k not in txt:
            txt[k] = SP.add(text_sprite(s, col, scale))
        return txt[k]

    swings = [
        (1.42, "KESA-GIRI"),
        (2.72, "GYAKU-KESA"),
        (4.75, "YOKO-ICHIMONJI"),
        (5.2, "TSUKI"),
        (9.62, "JUMONJI"),
        (10.4, "KARATAKE-WARI"),
        (10.86, "KIRIAGE"),
        (11.36, "KAITEN"),
        (13.08, "TSUBAME-GAESHI"),
        (14.06, "YOKO-ICHIMONJI"),
        (14.42, "TSUKI"),
        (15.62, "IAI-NUKI"),
    ]
    HIT = {}
    for st, nm in swings:
        d = SWINGS[nm]["dur"]
        if SWINGS[nm]["kind"] in ("cross", "double"):
            HIT[nm + str(st)] = [st + d * 0.3, st + d * 0.8]
        elif nm == "KAITEN":
            HIT[nm + str(st)] = [st + d * 0.3, st + d * 0.55, st + d * 0.8]
        else:
            HIT[nm + str(st)] = [st + d * 0.45]

    hero_x = {}
    x = 44.0
    v = 0.0
    y = 0.0
    vy = 0.0
    prev_hops = set()
    frames = []
    ghosts = []
    boss_hp_hits = [(10.05, 0.07), (10.12, 0.07), (10.19, 0.06)]
    for st, nm in swings[4:]:
        for h in HIT[nm + str(st)]:
            boss_hp_hits.append((h, {"JUMONJI": 0.0, "KARATAKE-WARI": 0.12, "KIRIAGE": 0.1, "KAITEN": 0.035, "TSUBAME-GAESHI": 0.06, "YOKO-ICHIMONJI": 0.04, "TSUKI": 0.08, "IAI-NUKI": 0.0}[nm]))
    freeze_until = -1
    for fi in range(N):
        t = fi * DT
        items = []
        shake = (0, 0)
        cur = None
        for st, nm in swings:
            if st <= t < st + SWINGS[nm]["dur"] + 0.2:
                cur = (st, nm)
        scr = scroll_pos(t)
        put(items, s_far, -(scr * 0.25 % 440), 0)
        put(items, s_far, -(scr * 0.25 % 440) + 440, 0)
        put(items, s_mid, -(scr * 0.5 % 330), 0)
        put(items, s_mid, -(scr * 0.5 % 330) + 330, 0)
        put(items, s_gr, -(scr % 16), 0)

        if t < 8.0:
            tx = 44
        elif t < 10.15:
            tx = 44 if t < 10.0 else 112
        else:
            tx = None
        if 9.95 <= t < 10.15:
            x = lerp(44, 112, smooth((t - 9.95) / 0.2))
            v = 0
        elif 12.02 <= t < 12.3:
            x = lerp(112, 64, smooth((t - 12.02) / 0.28))
            v = 0
        elif 12.78 <= t < 13.0:
            x = lerp(64, 112, smooth((t - 12.78) / 0.22))
            v = 0
        elif 14.7 <= t < 15.0:
            x = lerp(x, 92, 0.35)
            v = 0
        elif 15.62 <= t < 15.78:
            x = lerp(92, 196, ease((t - 15.62) / 0.13))
        elif t < 8.0:
            x = 44
        else:
            if cur and t - cur[0] < 0.05 and cur[1] != "IAI-NUKI" and t >= 8:
                v = SWINGS[cur[1]]["lunge"] * S * 0.25
            x += v * DT
            v *= math.exp(-DT * 12)
            if t >= 8 and t < 15.6:
                x = clamp(x, 40, 124)
        if t >= 17.6:
            x = lerp(196, 214, smooth((t - 17.6) / 1.2))
        for st, nm in swings:
            hop = SWINGS[nm].get("hop")
            if hop:
                ht = st + SWINGS[nm]["dur"] * SWINGS[nm].get("hopAt", 0)
                if ht <= t and (st, nm) not in prev_hops:
                    prev_hops.add((st, nm))
                    vy = hop * S
        if 12.42 <= t and "jump" not in prev_hops:
            prev_hops.add("jump")
            vy = -150 * S
        vy += 1300 * S * DT
        y = min(0.0, y + vy * DT)
        if y >= 0:
            vy = 0
        if t < 0.05:
            y, vy = 0.0, 0.0

        if cur:
            st, nm = cur
            P, ba, sg = swing_state(nm, t - st)
            P = dict(P)
            P["ba"] = ba
            P["barm"] = 0.9 - P["lean"]
            if nm == "IAI-NUKI" and t - st < 0.0:
                P["sheath"] = True
        elif 15.0 <= t < 15.62:
            P = dict(DEF, lean=0.26, dy=4, fx=11, bx=-10, sheath=True, ba=2.35, barm=0.2)
        elif t < 8.0 or 17.6 <= t:
            P = run_pose(t * 2 * math.pi / 0.42)
        else:
            P = idle_pose(t)
        if y < -2 and not cur:
            P = dict(P, fu=4, bu=2, fx=5, bx=-4)
        hs = hero_sprite(P)
        hx0 = x - HX
        hy0 = GY - HG + y
        if cur and P.get("gh"):
            ghosts.append((t, P, hx0, hy0))
        for gt, gP, gx, gy in ghosts:
            age = t - gt
            if 0.04 < age < 0.13:
                put(items, ghost_of(gP), gx, gy, 0.45 if age < 0.09 else 0.22)
        ghosts[:] = [g for g in ghosts if t - g[0] < 0.14]
        if 15.62 <= t < 15.78:
            for k in range(1, 4):
                put(items, ghost_of(dict(DEF, lean=0.3, dy=4.4, fx=11.5, bx=-10.5, ba=2.35, barm=0.2)), lerp(92, 196, ease((t - 15.62 - k * 0.03) / 0.13)) - HX, hy0, 0.5 - k * 0.12)

        if t < 8.0:
            pf = peng[int(t * FPS / 3) % 4]
        else:
            pf = peng[1]
        py = 0
        if 6.2 <= t < 6.56:
            py = -int(7 * math.sin(math.pi * (t - 6.2) / 0.36))
        if 17.0 <= t < 17.4 or 17.5 <= t < 17.9:
            tt = (t - 17.0) % 0.5
            py = -int(5 * math.sin(math.pi * tt / 0.4))
        put(items, pf, 12, GY - 15 + py)

        def wx(world_x):
            return world_x - scr

        def enemy_events():
            e1 = 44 + 14 + 40 * 1.5
            if t < 1.5:
                put(items, dc[int(t * 3) % 2], wx(e1), GY - 16)
            elif t < 1.56:
                put(items, dcf, wx(e1), GY - 16)
            elif t < 2.1:
                u = (t - 1.56) / 0.54
                put(items, dcl, wx(e1) - 8 * u, GY - 16 - 6 * u + 10 * u * u)
                put(items, dcr, wx(e1) + 8 * u, GY - 16 - 6 * u + 10 * u * u)
                put(items, heart, wx(e1) + 5, GY - 24 - 12 * u)
            e2 = 44 + 14 + 40 * 2.8
            if t < 2.8:
                put(items, mon[int(t * 4) % 2], wx(e2), GY - 23)
            elif t < 2.86:
                put(items, monf, wx(e2), GY - 23)
            elif t < 3.3:
                u = (t - 2.86) / 0.44
                for i in range(6):
                    a = i / 6 * 6.283
                    rect(items, wx(e2) + 10 + math.cos(a) * 14 * u, GY - 14 + math.sin(a) * 10 * u - 4 * u + 12 * u * u, 2, 2, "#fbfcfe")
            fx_ = 44 - 2 + 40 * 3.9
            put(items, flag[int(t * 2.5) % 2], wx(fx_), GY - 26)
            if 3.9 <= t < 4.9:
                put(items, T_("APPDEV", "#ff9a9a"), wx(fx_) - 4, GY - 36 - 8 * (t - 3.9))
            e3 = 44 + 14 + 40 * 4.84
            e4 = 44 + 18 + 40 * 5.3
            if t < 4.82:
                put(items, dc[int(t * 3) % 2], wx(e3), GY - 16)
            elif t < 4.88:
                put(items, dcf, wx(e3), GY - 16)
            elif t < 5.4:
                u = (t - 4.88) / 0.52
                put(items, dcl, wx(e3) - 8 * u, GY - 16 - 6 * u + 10 * u * u)
                put(items, dcr, wx(e3) + 8 * u, GY - 16 - 6 * u + 10 * u * u)
                put(items, heart, wx(e3) + 5, GY - 24 - 12 * u)
            hopy = -abs(math.sin(t * 5)) * 10
            if t < 5.27:
                put(items, dc[1], wx(e4), GY - 16 + hopy)
            elif t < 5.33:
                put(items, dcf, wx(e4), GY - 16 + hopy)
            elif t < 5.85:
                u = (t - 5.33) / 0.52
                put(items, dcl, wx(e4) - 6 * u, GY - 16 + hopy - 4 * u + 12 * u * u)
                put(items, dcr, wx(e4) + 10 * u, GY - 16 + hopy - 4 * u + 12 * u * u)
                put(items, heart, wx(e4) + 5, GY - 26 - 12 * u)
            if 1.62 <= t < 2.4:
                put(items, T_("DOUBLECHIN", "#ffd3e0"), wx(e1) - 10, GY - 28 - 8 * (t - 1.5))
            cx_ = 44 - 7 + 40 * 6.2
            if t < 6.2:
                put(items, card[int(t * 2) % 2], wx(cx_), GY - 26 + (2 if int(t * 1.6) % 2 else 0))
            elif t < 7.0:
                u = (t - 6.2) / 0.8
                if u < 0.5:
                    put(items, card[0], wx(cx_) + 4 * u, GY - 26 - 24 * u)
                put(items, T_("MERAMU +1", "#9fb6ff"), wx(cx_) - 8, GY - 34 - 8 * u)
            if 2.8 <= t < 3.6:
                put(items, T_("SPREADSHEET", "#b8f0c8"), wx(e2) - 10, GY - 34 - 8 * (t - 2.8))

        if t < 8.0:
            enemy_events()

        bx_ = 150
        hp = 1.0
        for ht, dmg in boss_hp_hits:
            if t >= ht:
                hp -= dmg
        if t >= 15.9:
            hp = max(0, hp - clamp((t - 15.9) / 0.5, 0, 1) * hp)
        hp = max(0, hp)
        phase2 = t >= 13.45
        eye = "#ff3b4a" if phase2 else "#2fc4ef"
        if 7.6 <= t < 16.0:
            if t < 8.5:
                by = lerp(-50, 18, smooth((t - 7.6) / 0.9))
            else:
                by = 18 + round(1.5 * math.sin(t * 3))
            gap = 1
            if 8.5 <= t < 9.2 or 13.45 <= t < 14.0:
                gap = 4 + int(2 * math.sin(t * 30))
            if 11.85 <= t < 12.35:
                u = (t - 11.85) / 0.5
                by = 18 - 12 * smooth(u * 1.6) if u < 0.6 else lerp(6, 20, (u - 0.6) / 0.4)
            if 12.35 <= t < 12.7:
                by = lerp(20, 18, (t - 12.35) / 0.35)
            hitflash = any(ht <= t < ht + 0.07 for ht, dmg in boss_hp_hits)
            if 15.78 <= t < 16.0:
                hitflash = True
            rx = bx_ + (3 if hitflash else 0)
            if gap > 2 or phase2:
                rect(items, rx + 6, by + 12, BW - 12, gap + 10, eye)
                rect(items, rx + 10, by + 14, BW - 20, gap + 6, "#ffffff", 0.5)
            if hitflash:
                put(items, bbotf, rx, by + BOFF + gap)
                put(items, btopf, rx, by)
            else:
                put(items, bbot, rx, by + BOFF + gap)
                put(items, btop[eye], rx, by)
            if 8.5 <= t < 8.7 or 12.35 <= t < 12.55:
                shake = (int(3 * math.sin(t * 90)), int(2 * math.cos(t * 70)))
            if 12.35 <= t < 13.0:
                k = int((t - 12.35) / 0.65 * 5)
                put(items, shock[min(k, 4)], bx_ - 6 - (t - 12.35) * 120, GY - 8)
                put(items, shock[min(k, 4)], bx_ + BW - 6 + (t - 12.35) * 120, GY - 8)
        if 16.0 <= t < 17.2:
            u = (t - 16.0) / 1.2
            by = 18
            put(items, btop["#ff3b4a"], bx_ + 10 * u * u * 3, by - 30 * u * u)
            put(items, bbot, bx_ - 6 * u * u * 3, by + BOFF + 30 * u * u)
            for i in range(10):
                a = i / 10 * 6.283 + 0.3
                r = 6 + 40 * u
                rect(items, bx_ + 29 + math.cos(a) * r, by + 16 + math.sin(a) * r * 0.7 + 20 * u * u, 2, 2, AM[4] if i % 2 else "#ffffff")
            if u < 0.5:
                put(items, stars[int(u * 6) % 3], bx_ + 21, by + 10)
        if 16.9 <= t:
            u = clamp((t - 16.9) / 0.6, 0, 1)
            put(items, alora, bx_ + 20, 30 - 10 * smooth(u) + (math.sin(t * 3) if u >= 1 else 0))
            if t < 17.2:
                put(items, spark[0 if t < 17.05 else 1], bx_ + 22, 22)
        if 17.1 <= t < 19.4:
            put(items, T_("STAGE CLEAR", AM[4], 2), 26, 24)
            put(items, T_("ALORA TAMED", "#f6f8fb"), 47, 38)

        cells_out = []
        if 9.3 <= t < 10.25:
            for i, (c, oy) in enumerate((("#5bb07a", 30), ("#e2675c", 42), ("#f0c24f", 52))):
                t0 = 9.3 + i * 0.08
                if t < t0:
                    continue
                hitT = 9.66 + i * 0.05
                if t < hitT:
                    u = (t - t0) / (hitT - t0)
                    cells_out.append((cells[c], lerp(bx_ - 4, 62, u), lerp(34, oy - 4, u)))
                else:
                    u = (t - hitT) / (10.05 + i * 0.07 - hitT)
                    if u < 1:
                        cells_out.append((cellr, lerp(62, bx_ + 18, u), lerp(oy - 4, 32, u)))
        if 14.0 <= t < 14.5:
            for i in range(8):
                a = math.pi * (0.55 + i * 0.13)
                u = (t - 14.0) / 0.5
                cx2, cy2 = bx_ + 24 + math.cos(a) * 70 * u, 32 + math.sin(a) * 50 * u
                if cy2 < GY - 3 and not (14.1 <= t and cx2 < x + 22 and abs(cy2 - (GY - 18)) < 14):
                    cells_out.append((list(cells.values())[i % 3], cx2, cy2))
        for sid, cx2, cy2 in cells_out:
            put(items, sid, cx2, cy2)

        if cur and SWINGS[cur[1]]["kind"] != "iai":
            st, nm = cur
            tr = trail_sprite(nm, t - st)
            if tr is not None:
                key = ("tr", nm, round(t - st, 3))
                sid = SP.add(tr, key)
                Ox = x - 4 + P["dx"] * S
                Oy = GY - 18 + y + P["dy"] * S * 0.6
                put(items, sid, Ox - TW / 2, Oy - TH / 2)
        if 15.75 <= t < 16.4:
            u = (t - 15.75) / 0.65
            w_ = 196 - 92
            rect(items, 92, GY - 15, w_, 1, AM[5], 1 - u)
            rect(items, 92, GY - 16, w_, 3, AM[3], 0.6 * (1 - u))
        put(items, hs, hx0, hy0)
        latest = None
        for st, nm in swings:
            if st <= t < st + 0.75:
                latest = (st, nm)
        for st, nm in swings:
            for h in HIT[nm + str(st)]:
                if h <= t < h + 0.12 and nm != "JUMONJI" and (t >= 8 or True):
                    tx_ = x + 20 if t < 8 else bx_ + 4
                    ty_ = GY - 18 + y if t < 8 else 30 + (h * 37 % 14)
                    put(items, stars[min(2, int((t - h) / 0.04))], tx_ - 8, ty_ - 8)
                    for i in range(6):
                        a = -0.9 + i * 0.36 + (h * 13 % 1)
                        r = 3 + (t - h) * 160
                        rect(items, tx_ + math.cos(a) * r, ty_ + math.sin(a) * r * 0.8 + (t - h) ** 2 * 300, 1, 1, AM[4] if i % 2 else AM[5])
            if latest == (st, nm):
                u = (t - st) / 0.75
                tw = len(nm) * 4 + 1
                rect(items, VW / 2 - tw / 2 - 3, 13, tw + 6, 9, "#0b0a14", 0.6)
                put(items, T_(nm, AM[4]), VW / 2 - tw / 2 - 1 + (0 if u > 0.08 else -int((0.08 - u) * 120)), 14)
            for h in HIT[nm + str(st)]:
                if h <= t < h + 0.1 and t >= 8:
                    shake = (int((2 + (2 if SWINGS[nm].get("heavy") else 0)) * math.sin(t * 97)), int(1.5 * math.cos(t * 83)))
        if 6.8 <= t < 7.9 and int((t - 6.8) * 6) % 2 == 0:
            rect(items, 0, 22, VW, 15, "#7a1c20", 0.75)
            put(items, T_("WARNING", "#ffd0d0", 2), VW / 2 - 14, 25)
        if 15.0 <= t < 15.62:
            rect(items, 0, 0, VW, VH, "#0b0a14", 0.35 * smooth((t - 15.0) / 0.3))
            if 15.3 <= t < 15.5:
                put(items, spark[1], x - 4, GY - 22)
        if 15.75 <= t < 15.95:
            rect(items, 0, 0, VW, VH, "#ffffff", 0.75 * (1 - (t - 15.75) / 0.2))
        put(items, T_("JOSHUA", "#f6f8fb"), 3, 3)
        for i in range(3):
            put(items, heart_hud, 30 + i * 10, 2)
        if 8.6 <= t < 17.0:
            fill = clamp((t - 8.6) / 0.6, 0, 1) * hp
            put(items, T_("ALORA", "#ff9a9a" if phase2 else "#f6f8fb"), VW - 76, 3)
            rect(items, VW - 54, 3, 51, 7, O)
            rect(items, VW - 53, 4, 49, 5, "#3a1f2a")
            if fill > 0:
                rect(items, VW - 53, 4, max(1, int(49 * fill)), 5, "#ff5a5a" if phase2 else AM[3])
                rect(items, VW - 53, 4, max(1, int(49 * fill)), 1, "#ffd0a0" if not phase2 else "#ffb0b0")
        if t < 0.35:
            rect(items, 0, 0, VW, VH, "#0b0a14", 1 - t / 0.35)
        if t > T - 0.6:
            rect(items, 0, 0, VW, VH, "#0b0a14", (t - (T - 0.6)) / 0.6)
        frames.append((items, shake))

    write_svg(frames, s_sky)
    print("frames", len(frames), "sprites", len(SP.defs))


def write_svg(frames, s_sky):
    defs = []
    for sid, rr in SP.defs.items():
        body = "".join(f'<path fill="{c}" d="{"".join(f"M{x} {y}h{w}v1h-{w}z" for x, y, w in r)}"/>' for c, r in rr.items())
        defs.append(f'<g id="{sid}">{body}</g>')
    fr = []
    for k, (items, (sx, sy)) in enumerate(frames):
        parts = []
        for it in items:
            if it[0] == "u":
                _, sid, x, y, op = it
                o = f' opacity="{op:.2f}"' if op is not None else ""
                parts.append(f'<use href="#{sid}" x="{x}" y="{y}"{o}/>')
            else:
                _, x, y, w, h, col, op = it
                o = f' opacity="{op:.2f}"' if op is not None else ""
                parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"{o}/>')
        delay = ((N - k) % N) * DT
        tr = f' transform="translate({sx} {sy})"' if sx or sy else ""
        fr.append(f'<g class="f" style="animation-delay:-{delay:.4f}s"{tr}>{"".join(parts)}</g>')
    css = f".f{{visibility:hidden;animation:fv {T}s step-end infinite}}@keyframes fv{{0%{{visibility:visible}}{100 / N:.5f}%{{visibility:hidden}}}}@media (prefers-reduced-motion:reduce){{.f{{animation-play-state:paused}}}}"
    sky_id, sx0, sy0 = s_sky
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW * SCALE}" height="{VH * SCALE}" shape-rendering="crispEdges" role="img" aria-labelledby="gt gd">'
           f'<title id="gt">Joshua Dirga, the game</title>'
           f'<desc id="gd">A looping pixel-art action game. Joshua runs through Ithaca at dusk with the meramu penguin, cutting down doublechin blobs and a spreadsheet monster with Undertow sword forms, passes a Cornell AppDev flag, grabs a meramu card, then fights the Alora boss with ten named sword techniques and finishes it with IAI-NUKI.</desc>'
           f'<defs><style>{css}</style><clipPath id="scr"><rect width="{VW}" height="{VH}" rx="3"/></clipPath>{"".join(defs)}</defs>'
           f'<g clip-path="url(#scr)"><use href="#{sky_id}" x="{sx0}" y="{sy0}"/>{"".join(fr)}</g></svg>\n')
    with open(os.path.join(ROOT, "game.svg"), "w") as fh:
        fh.write(svg)
    print("bytes", len(svg))


if __name__ == "__main__":
    main()
