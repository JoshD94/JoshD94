import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.config/agent-setup/skills/pixel-art/tools"))
import numpy as np
import px

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
MOB = os.path.join(HERE, "mech", "sprites")
OUTLINE = "#151223"
LIGHT = px.light_vec(-0.6, -0.7, 0.8)


def pm(cv, m):
    return px._px_mask(m, cv.h, cv.w)


def blob(kind):
    W, H = 34, 30
    cv = px.Canvas(W, H, 4)
    sc = px.Scene(cv, light=LIGHT, ambient=0.3)
    ramp = ["#9aa3c4", "#c9d0e6", "#eef1fa", "#ffffff"] if kind == "w" else ["#b4466f", "#e07a9c", "#f7a8c2", "#ffd6e4"]
    sc.material("body", ramp)
    sc.material("chin", ramp)
    m, h = px.blob(cv, [(17, 15, 14.5, 12.5), (17, 22.5, 11, 6.2)])
    sc.add(m, "body", height=h, gloss=0.25)
    ch, chh = px.blob(cv, [(17, 23.6, 8.2, 4.2)])
    sc.add(ch, "chin", height=chh, bias=0.1)
    p = sc.render()
    eye = "#1b1530"
    for ex in (12, 21):
        for dx in range(2):
            for dy in range(3):
                p.put(ex + dx, 12 + dy, eye)
        p.put(ex, 12, "#ffffff")
    blush = "#ff7fa6" if kind == "w" else "#ff5f8f"
    for bx in (9, 24):
        p.put(bx, 16, blush)
        p.put(bx + 1, 16, blush)
    p.line([(15, 18), (16, 19), (18, 19), (19, 18)], "#5a2a40")
    p.curve([(11, 22), (17, 24.5), (23, 22)], ramp[0])
    p.curve([(12, 26), (17, 28), (22, 26)], ramp[0])
    p.put(9, 7, "#ffffff")
    p.put(10, 6, "#ffffff")
    p.put(10, 7, "#ffffff")
    return px.finish(p, OUTLINE, keep_colors=[OUTLINE, eye, "#ffffff", blush])


def medal(f):
    W, H = 28, 28
    sx = [1.0, 0.62, 0.18, 0.62][f]
    cv = px.Canvas(W, H, 4)
    sc = px.Scene(cv, light=LIGHT, ambient=0.3)
    sc.material("gold", ["#7a4a12", "#c08a2a", "#f0c050", "#fff0a8"])
    sc.material("red", ["#5e0f12", "#9e1b20", "#c8262c", "#e85050"])
    rim = cv.ellipse(14, 14, 12.5 * sx, 12.5)
    sc.add(rim, "gold", height=px.dome(rim, "round", 1.0), gloss=0.6)
    face = cv.ellipse(14, 14, 9.6 * sx, 9.6)
    sc.add(face, "red", height=px.dome(face, "soft", 0.6))
    p = sc.render()
    if sx > 0.5:
        tw, red = "#fff6e8", "#9e1b20"
        cx = 14
        rows = [(5, 0), (6, 0), (7, 1), (8, 1), (9, 2), (10, 2), (11, 2), (12, 2), (13, 2), (14, 1), (15, 1), (16, 1), (17, 1), (18, 1), (19, 3), (20, 4)]
        for y, hw in rows:
            hw = max(0, int(round(hw * sx)))
            for x in range(cx - hw, cx + hw + 1):
                p.put(x, y, tw)
        p.put(cx, 11, red)
        p.put(cx, 16, red)
        p.put(cx, 17, red)
    return px.finish(p, OUTLINE, keep_colors=[OUTLINE, "#fff6e8", "#fff0a8"])


def flask(f):
    W, H = 26, 32
    cv = px.Canvas(W, H, 4)
    sc = px.Scene(cv, light=LIGHT, ambient=0.35)
    sc.material("glass", ["#4a5a8a", "#8ea4d8", "#cfe0ff", "#ffffff"])
    sc.material("brew", ["#2f7a6a", "#3fbf9a", "#7ff0c4", "#d8fff0"])
    sc.material("cork", ["#5a3a1c", "#9a6634", "#c99456"])
    bulb = cv.circle(13, 21, 9.5) | cv.rect(10, 6, 16, 14)
    sc.add(bulb, "glass", height=px.dome(bulb, "soft", 0.8), gloss=0.5, bias=-0.15)
    wave = 0.9 * math.sin(f * math.pi)
    brew = cv.circle(13, 21, 8.2) & (cv.Y > 18 + wave * np.sin(cv.X * 0.6))
    sc.add(brew, "brew", height=px.dome(brew, "soft", 0.8), gloss=0.3)
    cork = cv.rrect(9.5, 2.5, 16.5, 7, 1.2)
    sc.add(cork, "cork", height=px.dome(cork, "flat", 0.6))
    p = sc.render()
    p.put(8, 16, "#ffffff")
    p.put(8, 17, "#ffffff")
    p.put(9, 15, "#ffffff")
    bub = [(11, 24), (15, 22), (13, 26)] if f == 0 else [(12, 22), (16, 25), (11, 26)]
    for bx, by in bub:
        p.put(bx, by, "#d8fff0")
    return px.finish(p, OUTLINE, keep_colors=[OUTLINE, "#ffffff", "#d8fff0"])


def heart(full):
    W, H = 15, 13
    cv = px.Canvas(W, H, 4)
    sc = px.Scene(cv, light=LIGHT, ambient=0.35)
    sc.material("h", ["#8e1a3a", "#e0365e", "#ff6f8e", "#ffc2d0"] if full else ["#2a2440", "#3a3456", "#4a4468", "#5a5478"])
    m = cv.circle(4.5, 4.8, 3.8) | cv.circle(10.5, 4.8, 3.8) | cv.poly([(1, 6), (14, 6), (7.5, 12.4)])
    sc.add(m, "h", height=px.dome(m, "round", 1.0), gloss=0.4 if full else 0)
    p = sc.render()
    if full:
        p.put(3, 3, "#ffffff")
        p.put(4, 3, "#ffffff")
        p.put(3, 4, "#ffffff")
    return px.finish(p, OUTLINE, keep_colors=[OUTLINE, "#ffffff"])


def sparkle(f):
    p = px.Pix(19, 19)
    r = [8, 6, 4][f]
    for k in range(-r, r + 1):
        c = "#ffffff" if abs(k) < r - 2 else "#fff3b0"
        p.put(9 + k, 9, c)
        p.put(9, 9 + k, c)
        if abs(k) < r // 2:
            p.put(9 + k, 8, "#fff3b0")
            p.put(9 + k, 10, "#fff3b0")
            p.put(8, 9 + k, "#fff3b0")
            p.put(10, 9 + k, "#fff3b0")
    p.put(9, 9, "#ffffff")
    return p


def hexa(h, a=255):
    r, g, b = px.hex2rgb(h)
    return np.array([r, g, b, a], np.uint8)


def lerpc(a, b, u):
    a, b = np.array(px.hex2rgb(a), float), np.array(px.hex2rgb(b), float)
    return (a + (b - a) * u).astype(np.uint8)


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def sky(W=440, H=144):
    stops = [(0, "#141433"), (40, "#2a2556"), (70, "#4d356e"), (92, "#8a4a7c"), (108, "#cf6c78"), (118, "#f0965e"), (126, "#ffc879")]
    a = np.zeros((H, W, 4), np.uint8)
    a[..., 3] = 255
    for y in range(H):
        for i in range(len(stops) - 1):
            y0, c0 = stops[i]
            y1, c1 = stops[i + 1]
            if y0 <= y < y1 or (i == len(stops) - 2 and y >= y1):
                u = min(1.0, (y - y0) / (y1 - y0))
                for x in range(W):
                    uu = u + (BAYER[y % 4, x % 4] - 0.5) * 0.5
                    q = 0 if uu < 0.33 else (1 if uu > 0.66 else 0.5)
                    a[y, x, :3] = lerpc(c0, c1, q)
                break
    rng = np.random.default_rng(7)
    for _ in range(70):
        x, y = rng.integers(0, W), rng.integers(0, 64)
        b = rng.random()
        a[y, x, :3] = (255, 255, 255) if b > 0.85 else (190, 190, 230) if b > 0.4 else (130, 125, 180)
        if b > 0.95 and 1 <= x < W - 1 and 1 <= y:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a[y + dy, x + dx, :3] = (150, 150, 200)
    mx, my, mr = 352, 30, 11
    for y in range(my - mr - 3, my + mr + 4):
        for x in range(mx - mr - 3, mx + mr + 4):
            d = math.hypot(x - mx, y - my)
            if d <= mr:
                inner = math.hypot(x - mx - 4, y - my + 3) < mr - 1
                a[y, x, :3] = (250, 236, 200) if not inner else (255, 248, 226)
                if (x - mx) * 0.7 + (y - my) > 6 and d > mr - 3:
                    a[y, x, :3] = (224, 196, 170)
            elif d <= mr + 2 and (x + y) % 2 == 0:
                a[y, x, :3] = (a[y, x, :3] * 0.6 + np.array([255, 230, 190]) * 0.4).astype(np.uint8)
    for (cx, cy, w) in ((90, 52, 70), (250, 76, 90), (400, 58, 50)):
        for x in range(cx - w // 2, cx + w // 2):
            if 0 <= x < W:
                t = abs(x - cx) / (w / 2)
                th = int(3 * (1 - t * t)) + 1
                for y in range(cy, cy + th):
                    a[y, x, :3] = (a[y, x, :3] * 0.55 + np.array([240, 160, 150]) * 0.45).astype(np.uint8)
                a[cy + th, x, :3] = (a[cy + th, x, :3] * 0.7 + np.array([90, 60, 110]) * 0.3).astype(np.uint8)
    return a


def paint(a, mask, col):
    a[mask] = hexa(col)


def far(W=900, H=144):
    a = np.zeros((H, W, 4), np.uint8)
    X, Y = np.meshgrid(np.arange(W), np.arange(H))
    hill = 96 - 10 * np.sin(X / 70.0) - 6 * np.sin(X / 23.0 + 1) - 4 * np.sin(X / 9.0 + 2)
    paint(a, Y >= hill, "#3b2b5c")
    paint(a, (Y >= hill) & (Y < hill + 2), "#57407a")
    lake = (Y >= 104) & (Y < 116)
    paint(a, lake, "#5d4a8a")
    paint(a, (Y >= 104) & (Y < 107), "#6f5a9a")
    rng = np.random.default_rng(21)
    for _ in range(46):
        x, y, w = int(rng.integers(0, W - 8)), int(rng.integers(105, 115)), int(rng.integers(2, 7))
        a[y, x:x + w] = hexa("#e9a07e" if y < 109 else "#8f78c0")
    paint(a, (Y >= 116), "#2c2148")
    ridge = 114 - 5 * np.sin(X / 40.0 + 0.5) - 3 * np.sin(X / 13.0)
    paint(a, (Y >= ridge), "#2c2148")
    paint(a, (Y >= ridge) & (Y < ridge + 1), "#46356e")
    base = 104
    sil, lit, win, warm = "#241a3e", "#3a2c5c", "#ffd27a", "#f0a070"

    def box(x0, x1, y0, y1, c=sil):
        a[max(0, y0):y1, max(0, x0):min(W, x1)] = hexa(c)

    def roof(x0, x1, y0, h, c=sil):
        for i in range(h):
            k = (x1 - x0) * i / (2 * h)
            box(int(x0 + k), int(math.ceil(x1 - k)), y0 - i - 1, y0 - i, c)

    def windows(x0, x1, y0, y1, dx=4, dy=5, seed=0):
        rng = np.random.default_rng(seed)
        for y in range(y0, y1, dy):
            for x in range(x0, x1, dx):
                if rng.random() < 0.55:
                    box(x, x + 1, y, y + 2, win if rng.random() < 0.7 else warm)

    T = 520
    box(T - 46, T - 8, 78, base)
    roof(T - 48, T - 6, 78, 8)
    for i in range(5):
        box(T - 42 + i * 7, T - 40 + i * 7, 82, 88, win)
        box(T - 42 + i * 7, T - 40 + i * 7, 92, 98, warm)
        a[81, T - 42 + i * 7: T - 40 + i * 7] = hexa(win)
    box(T - 4, T + 12, 30, base)
    box(T - 4, T - 2, 30, base, lit)
    box(T - 6, T + 14, 52, 54, lit)
    box(T - 6, T + 14, 30, 32, lit)
    for i in range(3):
        box(T - 1 + i * 4, T + 1 + i * 4, 58, 64, warm)
        box(T - 1 + i * 4, T + 1 + i * 4, 70, 76, win)
    box(T - 2, T + 10, 20, 30)
    box(T - 2, T + 0, 20, 30, lit)
    for i in range(3):
        box(T + 1 + i * 3, T + 2 + i * 3, 22, 28, "#120c22")
    roof(T - 3, T + 11, 20, 10)
    box(T + 3, T + 5, 4, 11)
    a[3, T + 4] = hexa(win)
    cx, cy = T + 4, 40
    for y in range(cy - 5, cy + 6):
        for x in range(cx - 5, cx + 6):
            d = math.hypot(x - cx, y - cy)
            if d <= 5.2:
                a[y, x] = hexa("#fff1c8" if d < 4.3 else "#c08a3a")
    for (x, y) in ((cx, cy - 1), (cx, cy - 2), (cx, cy - 3), (cx + 1, cy), (cx + 2, cy)):
        a[y, x] = hexa("#3a2a3a")
    for y in range(cy - 10, cy + 11):
        for x in range(cx - 10, cx + 11):
            d = math.hypot(x - cx, y - cy)
            if 5.6 < d < 10 and a[y, x, 3] and (x + y) % 2 == 0 and tuple(a[y, x, :3]) == tuple(px.hex2rgb(sil)):
                a[y, x] = hexa(lit)
    box(T + 16, T + 60, 86, base)
    roof(T + 15, T + 61, 86, 6)
    windows(T + 18, T + 58, 89, 102, 5, 6, 3)
    box(T + 62, T + 74, 70, base)
    roof(T + 61, T + 75, 70, 7)
    windows(T + 64, T + 73, 74, 102, 4, 6, 4)
    for (x0, w, h, s) in ((120, 30, 16, 5), (160, 22, 12, 6), (300, 34, 14, 7), (650, 40, 18, 8), (720, 26, 12, 9), (800, 36, 15, 10)):
        box(x0, x0 + w, base - h, base)
        roof(x0 - 1, x0 + w + 1, base - h, 4)
        windows(x0 + 2, x0 + w - 2, base - h + 3, base - 2, 4, 5, s)
    rng = np.random.default_rng(3)
    for x0 in range(0, W, 9):
        h = int(rng.integers(3, 8))
        for i in range(h):
            k = (h - i) * 0.6
            box(int(x0 - k), int(x0 + k + 1), base - i, base - i + 1, "#2b2049")
    return a


def mid(W=880, H=144):
    a = np.zeros((H, W, 4), np.uint8)
    rng = np.random.default_rng(11)
    dark, mid_, lit, rim = "#1d2a3a", "#26384a", "#33495c", "#c07a6a"
    X, Y = np.meshgrid(np.arange(W), np.arange(H))
    bank = 118 - 3 * np.sin(X / 31.0) - 2 * np.sin(X / 11.0)
    paint(a, Y >= bank, dark)
    xs = list(range(10, W, 46))
    for x0 in xs:
        x = x0 + int(rng.integers(-10, 10))
        kind = rng.random()
        if kind < 0.45:
            h = int(rng.integers(34, 52))
            top = 124 - h
            for i in range(h):
                w = int((i / h) * 11) + 1 - (i % 6 == 5)
                yy = top + i
                for xx in range(x - w, x + w + 1):
                    xw = xx % W
                    a[yy, xw] = hexa(dark if xx > x else mid_)
                    if xx == x - w and i % 6 < 3:
                        a[yy, xw] = hexa(lit)
        else:
            r = int(rng.integers(12, 17))
            cy = 124 - r - int(rng.integers(8, 16))
            for k in range(5):
                bx, by, br = x + int(rng.integers(-r // 2, r // 2 + 1)), cy + int(rng.integers(-r // 3, r // 3 + 1)), r * float(rng.uniform(0.55, 0.8))
                m = (X - bx) ** 2 + (Y - by) ** 2 < br * br
                xs_ = np.where(m)
                for yy, xx in zip(*xs_):
                    sh = ((xx - bx) + (yy - by)) / br
                    a[yy, xx % W] = hexa(lit if sh < -0.75 else mid_ if sh < 0.2 else dark)
            for yy in range(cy + r - 4, 124):
                a[yy, x % W] = hexa("#16202c")
                a[yy, (x + 1) % W] = hexa("#16202c")
    for x in range(60, W, 220):
        for yy in range(92, 124):
            a[yy, x] = hexa("#141a26")
        a[90:93, x - 2:x + 3] = hexa("#141a26")
        a[91, x - 1:x + 2] = hexa("#ffe3a0")
        for yy in range(86, 98):
            for xx in range(x - 8, x + 9):
                d = math.hypot(xx - x, (yy - 91) * 1.3)
                if 2 < d < 8 and (xx + yy) % 2 == 0 and a[yy, xx, 3] == 0:
                    a[yy, xx] = hexa("#ffd890", 110 if d < 5 else 60)
    return a


def ground(W=944, H=20):
    a = np.zeros((H, W, 4), np.uint8)
    a[...] = hexa("#3a2a2e")
    rng = np.random.default_rng(5)
    a[0:3] = hexa("#4f8a4a")
    a[0] = hexa("#7cc26a")
    a[3:5] = hexa("#355e3a")
    for x in range(W):
        if rng.random() < 0.35:
            a[0, x] = hexa("#9ad884")
        if x % 16 in (3, 11):
            a[5:7, x] = hexa("#2a1f26")
    for _ in range(W // 6):
        x, y = int(rng.integers(0, W - 3)), int(rng.integers(7, H - 2))
        a[y, x:x + 3] = hexa("#4c3a3e")
        a[y + 1, x:x + 3] = hexa("#2a1f24")
    for y in range(12, H):
        for x in range(W):
            if (x + y * 3) % 7 == 0:
                a[y, x] = hexa("#2e2226")
    tufts = np.zeros((4, W, 4), np.uint8)
    for x in range(2, W - 2, 7):
        if rng.random() < 0.6:
            h = int(rng.integers(1, 4))
            for i in range(h):
                tufts[3 - i, x] = hexa("#7cc26a" if i < h - 1 else "#9ad884")
            if rng.random() < 0.5:
                tufts[3, x - 1] = hexa("#7cc26a")
                tufts[3, x + 1] = hexa("#7cc26a")
    return np.concatenate([tufts, a], 0)


def build():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(MOB, exist_ok=True)
    blob("w").save(os.path.join(MOB, "dcw.png"))
    blob("p").save(os.path.join(MOB, "dcp.png"))
    for f in os.listdir(MOB):
        if f not in ("dcw.png", "dcp.png"):
            os.remove(os.path.join(MOB, f))
    S = {}
    for f in range(4):
        S[f"medal{f}"] = medal(f)
    for f in range(2):
        S[f"flask{f}"] = flask(f)
    S["heart"] = heart(True)
    S["heart0"] = heart(False)
    for f in range(3):
        S[f"spark{f}"] = sparkle(f)
    L = dict(sky=sky(), far=far(), mid=mid(), ground=ground())
    return S, L


if __name__ == "__main__":
    S, L = build()
    px.sheet([(k, v) for k, v in S.items()] + [("dcw", px.Pix.from_png(os.path.join(MOB, "dcw.png"))), ("dcp", px.Pix.from_png(os.path.join(MOB, "dcp.png")))], os.path.join(OUT, "sprites.png"), scale=6, cols=7)
    from PIL import Image
    sk = Image.fromarray(L["sky"], "RGBA")
    for k, x in (("far", 0), ("mid", 0)):
        sk.alpha_composite(Image.fromarray(L[k][:, x:x + 440], "RGBA"))
    sk.alpha_composite(Image.fromarray(L["ground"][:, :440], "RGBA"), (0, 120))
    sk.resize((880, 288), Image.NEAREST).save(os.path.join(OUT, "bg.png"))
    far_full = Image.fromarray(L["far"], "RGBA")
    bgf = Image.new("RGBA", far_full.size, (20, 20, 50, 255))
    bgf.alpha_composite(far_full)
    bgf.save(os.path.join(OUT, "far.png"))
    print("ok")
