import json
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.config/agent-setup/skills/pixel-art/tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hashlib
import numpy as np
import px
import draw as D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VW, VH, GY = 220, 72, 62
FPS = 24
T = 20.0
N = int(T * FPS)
DT = 1 / FPS
SCALE = 4
O = D.OUTLINE
AM = ["#2a1a10", "#6a3e18", "#c4782e", "#ffb54c", "#ffdf9a", "#fff6e0"]
NAMES = ["KESA-GIRI", "GYAKU-KESA", "YOKO-ICHIMONJI", "KARATAKE-WARI", "TSUKI", "KIRIAGE", "JUMONJI", "KAITEN", "IAI-NUKI", "TSUBAME-GAESHI"]
DUR = [0.2, 0.2, 0.17, 0.25, 0.16, 0.22, 0.3, 0.32, 0.16, 0.3]
HEAVY = {3, 5, 7, 8}


def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    return 1 - (1 - clamp(t, 0, 1)) ** 3


def smooth(t):
    t = clamp(t, 0, 1)
    return t * t * (3 - 2 * t)


def hit_times(i, st):
    d = DUR[i]
    if i in (6, 9):
        return [st + d * 0.3, st + d * 0.8]
    if i == 7:
        return [st + d * 0.3, st + d * 0.55, st + d * 0.8]
    if i == 8:
        return [st + d + 0.02]
    return [st + d * 0.45]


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


def load_mech():
    data = json.load(open(os.path.join(HERE, "mech", "frames.json")))
    ev = json.load(open(os.path.join(HERE, "mech", "choreo.json")))
    swings = sorted((e["t"], e["swing"]) for e in ev if "swing" in e)
    return data, swings


def follow(cur, target, rate):
    return cur + (target - cur) * (1 - math.exp(-DT * rate))


def main():
    data, swings = load_mech()
    MF = data["frames"]
    mx = [f["x"] for f in MF]
    mi = lambda t: mx[clamp(int(round(t * FPS)), 0, N - 1)]
    sky, far, mid, gstrip = build_static()
    s_sky = SP.add(sky)
    s_far, s_mid, s_gr = SP.add(far), SP.add(mid), SP.add(gstrip)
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
    cells = [SP.add(cell_sprite(c)) for c in ("#5bb07a", "#e2675c", "#f0c24f")]
    cellr = SP.add(cell_sprite("#000000", True))
    btop = {e: SP.add(boss_slab(True, e)) for e in ("#2fc4ef", "#ff3b4a")}
    bbot = SP.add(boss_slab(False))
    btopf = SP.add(boss_slab(True, "#ffffff", flash=True))
    bbotf = SP.add(boss_slab(False, flash=True))
    txt = {}

    def T_(s, col, scale=1):
        k = (s, col, scale)
        if k not in txt:
            txt[k] = SP.add(text_sprite(s, col, scale))
        return txt[k]

    run_sw = [(st, i) for st, i in swings if st < 7]
    boss_sw = [(st, i) for st, i in swings if st >= 8 and i != 6]
    e_hits = [hit_times(i, st)[0] for st, i in run_sw]
    enemies = []
    for k, (h, (st, i)) in enumerate(zip(e_hits, run_sw)):
        kind = "mon" if k == 1 else "dc"
        reach = {0: 12, 1: 12, 2: 14, 4: 20}.get(i, 12)
        enemies.append(dict(kind=kind, x=mi(h) + reach, hit=h, hop=k == 3, label=("DOUBLECHIN" if k == 0 else "SPREADSHEET" if k == 1 else None)))
    flag_x = mi(3.9) + 6
    card_x = mi(6.2) - 2
    boss_hits = []
    for st, i in boss_sw:
        for h in hit_times(i, st):
            boss_hits.append((h, i))
    dmg = {3: 0.13, 5: 0.1, 7: 0.035, 9: 0.06, 2: 0.05, 4: 0.09, 8: 0.0}
    gap = 26
    boss_l = []
    bl = mi(10.5) + gap + 4
    for k in range(N):
        t = k * DT
        if t >= 8.0 and t < 15.5:
            bl = max(bl, mx[k] + gap)
        boss_l.append(bl)
    bsm = []
    cur = boss_l[0]
    for k in range(N):
        cur = follow(cur, boss_l[k], 30)
        bsm.append(cur)

    frames = []
    cam = mx[0] - 50
    pen = 18.0
    for k in range(N):
        t = k * DT
        f = MF[k]
        items = []
        shake = (0, 0)
        if t < 7.3:
            cam = follow(cam, mx[k] - 50, 9)
        elif t >= 15.6:
            cam = follow(cam, bsm[k] - 70, 4)
        else:
            bR = bsm[k] + BW
            tgt = clamp(mx[k] - 60, bR - 214, mx[k] - 24) if t >= 7.6 else mx[k] - 60
            cam = follow(cam, tgt, 10)
        c = int(round(cam))
        put(items, s_far, -(c * 0.25 % 440), 0)
        put(items, s_far, -(c * 0.25 % 440) + 440, 0)
        put(items, s_mid, -(c * 0.5 % 330), 0)
        put(items, s_mid, -(c * 0.5 % 330) + 330, 0)
        put(items, s_gr, -(c % 16), 0)
        msx = mx[k] - c

        moving = abs(mx[k] - mx[max(0, k - 1)]) > 0.5
        pen = follow(pen, clamp(msx - 32, 4, 46), 5)
        pf = peng[(k // 3) % 4] if moving or t < 7.5 else peng[1]
        py = 0
        if 6.2 <= t < 6.56:
            py = -int(7 * math.sin(math.pi * (t - 6.2) / 0.36))
        if 16.9 <= t < 17.8:
            py = -int(5 * abs(math.sin(math.pi * (t - 16.9) / 0.45)))
        put(items, pf, pen, GY - 15 + py)

        if t < 8.0:
            for e in enemies:
                ex = e["x"] - c
                if ex > VW + 4 or ex < -30:
                    continue
                hy = -abs(math.sin(t * 5)) * 8 if e["hop"] and t < e["hit"] else 0
                if e["kind"] == "mon":
                    if t < e["hit"]:
                        put(items, mon[int(t * 4) % 2], ex, GY - 23)
                    elif t < e["hit"] + 0.06:
                        put(items, monf, ex, GY - 23)
                    elif t < e["hit"] + 0.5:
                        u = (t - e["hit"] - 0.06) / 0.44
                        for j in range(6):
                            a = j / 6 * 6.283
                            rect(items, ex + 10 + math.cos(a) * 14 * u, GY - 14 + math.sin(a) * 10 * u - 4 * u + 12 * u * u, 2, 2, "#fbfcfe")
                else:
                    if t < e["hit"]:
                        put(items, dc[int(t * 3) % 2], ex, GY - 16 + hy)
                    elif t < e["hit"] + 0.06:
                        put(items, dcf, ex, GY - 16)
                    elif t < e["hit"] + 0.6:
                        u = (t - e["hit"] - 0.06) / 0.54
                        put(items, dcl, ex - 8 * u, GY - 16 - 6 * u + 10 * u * u)
                        put(items, dcr, ex + 8 * u, GY - 16 - 6 * u + 10 * u * u)
                        put(items, heart, ex + 5, GY - 24 - 12 * u)
                if e["label"] and e["hit"] + 0.08 <= t < e["hit"] + 0.9:
                    put(items, T_(e["label"], "#ffd3e0" if e["kind"] == "dc" else "#b8f0c8"), ex - 12, GY - 42 - 10 * (t - e["hit"]))
            fx_ = flag_x - c
            if -20 < fx_ < VW + 4:
                put(items, flag[int(t * 2.5) % 2], fx_, GY - 26)
            if 3.9 <= t < 4.8:
                put(items, T_("APPDEV", "#ff9a9a"), fx_ - 4, GY - 44 - 8 * (t - 3.9))
            cx_ = card_x - c
            if t < 6.2 and cx_ < VW + 4:
                put(items, card[int(t * 2) % 2], cx_, GY - 24 + (2 if int(t * 1.6) % 2 else 0))
            elif 6.2 <= t < 7.0:
                u = (t - 6.2) / 0.8
                if u < 0.4:
                    put(items, card[0], lerp(cx_, pen + 2, u / 0.4), GY - 24 - 14 * math.sin(math.pi * u / 0.4))
                put(items, T_("MERAMU +1", "#9fb6ff"), cx_ - 6, GY - 44 - 8 * u)

        bx_ = int(round(bsm[k] - c))
        hp = 1.0
        for ht, i in boss_hits:
            if t >= ht:
                hp -= dmg[i]
        if t >= 15.9:
            hp = max(0, hp * (1 - clamp((t - 15.9) / 0.4, 0, 1)))
        hp = max(0, hp)
        phase2 = t >= 13.45
        eye = "#ff3b4a" if phase2 else "#2fc4ef"
        by = 18
        if 7.6 <= t < 16.0:
            if t < 8.5:
                by = lerp(-50, 18, smooth((t - 7.6) / 0.9))
            else:
                by = 18 + round(1.5 * math.sin(t * 3))
            gp = 1
            if 8.5 <= t < 9.2 or 13.45 <= t < 14.0:
                gp = 4 + int(2 * math.sin(t * 30))
            if 9.25 <= t < 9.5 or 13.95 <= t < 14.1:
                gp = 6
            if 11.85 <= t < 12.35:
                u = (t - 11.85) / 0.5
                by = 18 - 12 * smooth(u * 1.6) if u < 0.6 else lerp(6, 20, (u - 0.6) / 0.4)
            if 12.35 <= t < 12.7:
                by = lerp(20, 18, (t - 12.35) / 0.35)
            hitflash = any(ht <= t < ht + 0.07 for ht, i in boss_hits) or 15.66 <= t < 16.0
            rx = bx_ + (2 if hitflash else 0)
            if gp > 2 or phase2:
                rect(items, rx + 6, by + 12, BW - 12, gp + 10, eye)
                rect(items, rx + 10, by + 14, BW - 20, gp + 6, "#ffffff", 0.5)
            put(items, bbot, rx, by + BOFF + gp)
            put(items, btop[eye], rx, by)
            if hitflash:
                put(items, bbotf, rx, by + BOFF + gp, 0.6)
                put(items, btopf, rx, by, 0.6)
            if 8.5 <= t < 8.7 or 12.35 <= t < 12.55:
                shake = (int(3 * math.sin(t * 90)), int(2 * math.cos(t * 70)))
            if 12.35 <= t < 13.0:
                s_ = min(int((t - 12.35) / 0.65 * 5), 4)
                put(items, shock[s_], bx_ - 8 - (t - 12.35) * 130, GY - 8)
                put(items, shock[s_], bx_ + BW - 4 + (t - 12.35) * 130, GY - 8)
        if 16.0 <= t < 17.2:
            u = (t - 16.0) / 1.2
            put(items, btop["#ff3b4a"], bx_ + 30 * u * u, by - 30 * u * u)
            put(items, bbot, bx_ - 18 * u * u, by + BOFF + 30 * u * u)
            for j in range(10):
                a = j / 10 * 6.283 + 0.3
                r = 6 + 40 * u
                rect(items, bx_ + 29 + math.cos(a) * r, by + 16 + math.sin(a) * r * 0.7 + 20 * u * u, 2, 2, AM[4] if j % 2 else "#ffffff")
            if u < 0.5:
                put(items, stars[int(u * 6) % 3], bx_ + 21, by + 10)
        if t >= 16.9:
            u = clamp((t - 16.9) / 0.6, 0, 1)
            put(items, alora, bx_ + 4, 46 - 10 * smooth(u) + (round(math.sin(t * 3)) if u >= 1 else 0))
            if t < 17.2:
                put(items, spark[0 if t < 17.05 else 1], bx_ + 6, 38)

        mfront = msx + 10
        cells_out = []
        if 9.3 <= t < 10.25:
            for j, oy in enumerate((44, 50, 56)):
                t0 = 9.3 + j * 0.08
                if t < t0:
                    continue
                hitT = 9.68 + j * 0.06
                if t < hitT:
                    u = (t - t0) / (hitT - t0)
                    cells_out.append((cells[j], lerp(bx_ - 4, mfront, u), lerp(34, oy - 4, u)))
                else:
                    u = (t - hitT) / 0.35
                    if u < 1:
                        cells_out.append((cellr, lerp(mfront, bx_ + 20, u), lerp(oy - 4, 28, u) - 10 * math.sin(math.pi * u)))
        if 14.0 <= t < 14.6:
            for j in range(7):
                a = math.pi * (0.62 + j * 0.13)
                u = (t - 14.0) / 0.6
                cx2, cy2 = bx_ + 26 + math.cos(a) * 80 * u, 32 + math.sin(a) * 46 * u
                if cy2 < GY - 3 and not (t >= 14.1 and cx2 < mfront + 6):
                    cells_out.append((cells[j % 3], cx2, cy2))
        for sid, cx2, cy2 in cells_out:
            put(items, sid, cx2, cy2)

        if f is not None:
            items.append(("m", f["i"], f["ox"] - c, GY + f["oy"]))

        latest = None
        for st, i in swings:
            if st <= t < st + 0.75:
                latest = (st, i)
        if latest:
            st, i = latest
            nm = NAMES[i]
            u = (t - st) / 0.75
            tw = len(nm) * 4 + 1
            rect(items, VW / 2 - tw / 2 - 3, 13, tw + 6, 9, "#0b0a14", 0.6)
            put(items, T_(nm, AM[4]), VW / 2 - tw / 2 - 1 + (0 if u > 0.08 else -int((0.08 - u) * 120)), 14)
        for st, i in swings:
            for h in hit_times(i, st):
                if not (h <= t < h + 0.12):
                    continue
                if st < 7:
                    e = next((e for e in enemies if abs(e["hit"] - h) < 0.01), None)
                    tx_, ty_ = (e["x"] - c + 9, GY - 10) if e else (mfront + 6, GY - 10)
                elif i == 6:
                    tx_, ty_ = mfront + 4, GY - 14
                else:
                    tx_, ty_ = bx_ + 6, by + 14 + (h * 37 % 10)
                put(items, stars[min(2, int((t - h) / 0.04))], tx_ - 8, ty_ - 8)
                for j in range(6):
                    a = -0.9 + j * 0.36 + (h * 13 % 1)
                    r = 3 + (t - h) * 160
                    rect(items, tx_ + math.cos(a) * r, ty_ + math.sin(a) * r * 0.8 + (t - h) ** 2 * 300, 1, 1, AM[4] if j % 2 else AM[5])
                if st >= 8 and h < t + 0.1:
                    amp = 3 if i in HEAVY else 2
                    shake = (int(amp * math.sin(t * 97)), int(1.5 * math.cos(t * 83)))
        if 6.8 <= t < 7.9 and int((t - 6.8) * 6) % 2 == 0:
            rect(items, 0, 22, VW, 15, "#7a1c20", 0.75)
            put(items, T_("WARNING", "#ffd0d0", 2), VW / 2 - 28, 25)
        if 15.05 <= t < 15.6:
            rect(items, 0, 0, VW, VH, "#0b0a14", 0.35 * smooth((t - 15.05) / 0.3))
        if 15.62 <= t < 15.85:
            rect(items, 0, 0, VW, VH, "#ffffff", 0.7 * (1 - (t - 15.62) / 0.23))
        if 17.1 <= t < 19.4:
            put(items, T_("STAGE CLEAR", AM[4], 2), VW / 2 - 44, 12)
            put(items, T_("ALORA TAMED", "#f6f8fb"), VW / 2 - 23, 27)
        put(items, T_("JOSHUA", "#f6f8fb"), 3, 3)
        for j in range(3):
            put(items, heart, 30 + j * 10, 2)
        if 8.6 <= t < 17.0:
            fill = clamp((t - 8.6) / 0.6, 0, 1) * hp
            put(items, T_("ALORA", "#ff9a9a" if phase2 else "#f6f8fb"), VW - 76, 3)
            rect(items, VW - 54, 3, 51, 7, O)
            rect(items, VW - 53, 4, 49, 5, "#3a1f2a")
            if fill > 0:
                rect(items, VW - 53, 4, max(1, int(49 * fill)), 5, "#ff5a5a" if phase2 else AM[3])
                rect(items, VW - 53, 4, max(1, int(49 * fill)), 1, "#ffb0b0" if phase2 else "#ffd0a0")
        if t < 0.3:
            rect(items, 0, 0, VW, VH, "#0b0a14", 1 - t / 0.3)
        if t > T - 0.5:
            rect(items, 0, 0, VW, VH, "#0b0a14", (t - (T - 0.5)) / 0.5)
        frames.append((items, shake))
    write_svg(frames, s_sky, data["images"])
    print("frames", len(frames), "sprites", len(SP.defs), "mech images", len(data["images"]))


def write_svg(frames, s_sky, images):
    defs = []
    for sid, rr in SP.defs.items():
        body = "".join(f'<path fill="{c}" d="{"".join(f"M{x} {y}h{w}v1h-{w}z" for x, y, w in r)}"/>' for c, r in rr.items())
        defs.append(f'<g id="{sid}">{body}</g>')
    for j, im in enumerate(images):
        defs.append(f'<image id="m{j}" class="px" width="{im["w"] / 2:g}" height="{im["h"] / 2:g}" href="data:image/png;base64,{im["png"]}"/>')
    fr = []
    for k, (items, (sx, sy)) in enumerate(frames):
        parts = []
        for it in items:
            if it[0] == "u":
                _, sid, x, y, op = it
                o = f' opacity="{op:.2f}"' if op is not None else ""
                parts.append(f'<use href="#{sid}" x="{x}" y="{y}"{o}/>')
            elif it[0] == "m":
                _, j, x, y = it
                parts.append(f'<use href="#m{j}" x="{x:g}" y="{y:g}"/>')
            else:
                _, x, y, w, h, col, op = it
                o = f' opacity="{op:.2f}"' if op is not None else ""
                parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"{o}/>')
        delay = ((N - k) % N) * DT
        tr = f' transform="translate({sx} {sy})"' if sx or sy else ""
        fr.append(f'<g class="f" style="animation-delay:-{delay:.4f}s"{tr}>{"".join(parts)}</g>')
    css = f".px{{image-rendering:crisp-edges;image-rendering:pixelated}}.f{{visibility:hidden;animation:fv {T}s step-end infinite}}@keyframes fv{{0%{{visibility:visible}}{100 / N:.5f}%{{visibility:hidden}}}}@media (prefers-reduced-motion:reduce){{.f{{animation-play-state:paused}}}}"
    sky_id, sx0, sy0 = s_sky
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW * SCALE}" height="{VH * SCALE}" shape-rendering="crispEdges" role="img" aria-labelledby="gt gd">'
           f'<title id="gt">Joshua Dirga, the game</title>'
           f'<desc id="gd">A looping pixel-art action game. The Undertow mech runs through Ithaca at dusk with the meramu penguin, cutting down doublechin blobs and a spreadsheet monster with Undertow sword forms, passes a Cornell AppDev flag, grabs a meramu card, then fights the Alora boss with named sword techniques and finishes it with IAI-NUKI.</desc>'
           f'<defs><style>{css}</style><clipPath id="scr"><rect width="{VW}" height="{VH}" rx="3"/></clipPath>{"".join(defs)}</defs>'
           f'<g clip-path="url(#scr)"><use href="#{sky_id}" x="{sx0}" y="{sy0}"/>{"".join(fr)}</g></svg>\n')
    with open(os.path.join(ROOT, "game.svg"), "w") as fh:
        fh.write(svg)
    print("bytes", len(svg))


if __name__ == "__main__":
    main()
