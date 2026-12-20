import base64
import io
import json
import math
import os

import numpy as np
from PIL import Image

import sprites as SPR

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VW, VH, GY = 440, 144, 124
FPS, T = 24, 32
N = FPS * T
DT = T / N
SCALE = 2
VIEW = VW / 2


def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, u):
    return a + (b - a) * u


def ease(u):
    u = clamp(u, 0, 1)
    return u * u * (3 - 2 * u)


def b64png(arr, colors=64):
    im = Image.fromarray(arr, "RGBA")
    if colors:
        im = im.quantize(colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return base64.b64encode(b.getvalue()).decode()


def pix_arr(p):
    a = np.zeros((p.h, p.w, 4), np.uint8)
    for y in range(p.h):
        for x in range(p.w):
            c = p.get(x, y)
            if c:
                a[y, x] = (*SPR.px.hex2rgb(c), 255)
    return a


class Defs:
    def __init__(self):
        self.out = []
        self.size = {}

    def image(self, key, arr=None, b64=None, w=None, h=None, colors=64):
        if arr is not None:
            h, w = arr.shape[:2]
            b64 = b64png(arr, colors)
        self.size[key] = (w, h)
        self.out.append(f'<image id="{key}" class="px" width="{w}" height="{h}" href="data:image/png;base64,{b64}"/>')


def camera(F, t_foe, t_end, t_sever=None):
    cam = []
    c = F[0]["hx"] - 70
    for k in range(N):
        t = k * DT
        f = F[k]
        if t_sever is not None and "fx" in f and t_sever + 0.6 <= t < t_end:
            tgt = f["fx"] * 0.62 + f["hx"] * 0.38 - VIEW / 2
            rate = 2.2
        elif "fx" in f and t >= t_foe + 0.4 and (t_end is None or t < t_end):
            lo, hi = max(f["hx"], f["fx"]) - VIEW + 40, min(f["hx"], f["fx"]) - 40
            tgt = clamp((f["hx"] + f["fx"]) / 2 - VIEW / 2, min(lo, hi), max(lo, hi))
            rate = 3.5
        elif t_end is not None and t >= t_end:
            tgt = max(c, f["hx"] - 90)
            rate = 2.5
        else:
            tgt = f["hx"] - 70
            rate = 6
        c += (tgt - c) * (1 - math.exp(-rate * DT))
        cam.append(c)
    return cam


def main():
    D = json.load(open(os.path.join(HERE, "mech", "frames.json")))
    F, LOG, PICKS = D["frames"], D["log"], D["picks"]
    S, L = SPR.build()
    defs = Defs()
    for k, v in S.items():
        defs.image(k, pix_arr(v), colors=0)
    defs.image("sky", L["sky"], colors=48)
    defs.image("far", L["far"], colors=32)
    defs.image("mid", L["mid"], colors=24)
    defs.image("ground", L["ground"], colors=24)
    for k, v in D["texts"].items():
        defs.image("t_" + k, b64=v["png"], w=v["w"], h=v["h"])
    for j, im in enumerate(D["images"]):
        defs.image(f"a{j}", b64=im["png"], w=im["w"], h=im["h"])

    ev = lambda name: [l for l in LOG if l["ev"] == name]
    first = lambda name: next((l["t"] for l in LOG if l["ev"] == name), None)
    t_foe, t_p2, t_hurt = first("foe"), first("phase2"), first("herohit")
    t_charge, t_pass, t_sever, t_thud = first("charge"), first("pass"), first("sever"), first("thud")
    clash, hero_sw, foe_sw, deaths, foe_hits = ev("clash"), ev("swing"), ev("foeswing"), ev("mobdie"), ev("foehit")
    cam = camera(F, t_foe, t_thud + 2.3, t_sever)

    shake = [(l["t"], 3) for l in clash] + [(l["t"], 2) for l in foe_hits if l["t"] < t_charge] + ([(t_hurt, 3)] if t_hurt else [])
    shake += [(t_sever, 7), (t_thud, 6)] + [(l["t"], 2) for l in ev("armland") if l["n"] == 1]
    hits = sorted([l["t"] for l in LOG if l["ev"] in ("mobhit", "foehit", "clash")])
    lane = []
    sws = [l for l in hero_sw if not l.get("fin")]
    for j, l in enumerate(sws):
        nxt = sws[j + 1]["t"] if j + 1 < len(sws) else 1e9
        h = next((x for x in hits if l["t"] <= x < min(l["t"] + 0.5, nxt)), None)
        if h is not None:
            lane.append((h, "mv", l["i"]))
    for l in foe_sw:
        h = next((x for x in [l2["t"] for l2 in clash] + ([t_hurt] if t_hurt else []) if l["t"] <= x < l["t"] + 0.6), None)
        if h is not None:
            lane.append((h - 0.02, "rmv" if t_p2 and l["t"] >= t_p2 else "fmv", l["i"]))
    lane.sort()
    lb_in, lb_out = t_charge - 0.25, t_thud + 0.7

    def zoom(k, t):
        f = F[k]
        if t < t_charge or "fx" not in f or t >= t_sever + 1.9:
            return 1.0, 0, 0
        zh = (f["hx"] + 8, f["hb"] - 15)
        mid = ((f["hx"] + f["fx"]) / 2, (f["hy"] + f["fb"] - 16) / 2)
        if t < t_pass:
            return 1 + 0.6 * ease((t - t_charge) / 0.6), *zh
        u = ease((t - t_pass) / 0.12)
        fo = (lerp(zh[0], mid[0], u), lerp(zh[1], mid[1], u))
        if t < t_sever + 0.9:
            return lerp(1.6, 1.3, u), *fo
        return lerp(1.3, 1.0, ease((t - t_sever - 0.9) / 1.0)), *fo
    land = next((k * DT for k in range(1, N) if "fb" in F[k] and "fb" in F[k - 1] and F[k - 1]["fb"] < -0.5 <= F[k]["fb"]), None)
    if land:
        shake.append((land, 4))

    frames = []
    for k in range(N):
        t = k * DT
        f = F[k]
        cx = cam[k]
        sx = sy = 0
        for te, amp in shake:
            d = t - te
            if 0 <= d < 0.25:
                a = amp * (1 - d / 0.25)
                sx += round(a * math.sin(d * 90))
                sy += round(a * 0.6 * math.cos(d * 70))
        bg = [("use", "sky", 0, 0)]
        fw = defs.size["far"][0]
        bg.append(("use", "far", -round(clamp(cx * 0.12 * SCALE - 40, 0, fw - VW)), 0))
        mw = defs.size["mid"][0]
        mo = round(cx * 0.4 * SCALE) % mw
        bg += [("use", "mid", -mo, 0), ("use", "mid", mw - mo, 0)]
        go = round(cx * SCALE) % 880
        bg += [("use", "ground", -go, GY - 4), ("use", "ground", 880 - go, GY - 4)]

        world, hud, over, labels = [], [], [], []

        def S_(key, wx, wy, te):
            w, h = defs.size["t_" + key]
            ce = cam[min(N - 1, int(te / DT))]
            labels.append(("use", "t_" + key, round((wx - ce) * SCALE - w / 2), round(GY + wy * SCALE - h / 2)))

        def W(key, wx, wy, anchor="c"):
            w, h = defs.size[key]
            X = (wx - cx) * SCALE - w / 2
            Y = GY + wy * SCALE - (h / 2 if anchor == "c" else h)
            world.append(("use", key, round(X), round(Y)))

        for q in PICKS:
            got, name = q["got"], q["name"]
            bob = math.sin(t * 3.2 + q["x"]) * 1.5
            if got is None or t < got:
                sw_ = 7 - round(bob)
                world.append(("rect", round((q["x"] - cx) * SCALE - sw_), GY - 1, sw_ * 2, 2, "#0b0a1a", 0.45))
                key = f"medal{int(t * 8) % 4}" if name == "cornell" else f"paper{int(t * 3) % 2}" if name == "research" else f"trophy{int(t * 3) % 2}"
                W(key, q["x"], q["y"] + bob)
                if int(t * 6 + q["x"]) % 5 == 0:
                    W("spark2", q["x"] + 8, q["y"] - 8 + bob)
            elif t - got < 0.45:
                d = t - got
                W(f"spark{min(2, int(d / 0.15))}", q["x"], q["y"] - 12 * d)
            if got is not None and 0 <= t - got < 1.5:
                S_(name, q["x"] + 30, -34 - 6 * ease((t - got) / 0.4), got)

        for l in deaths:
            d = t - l["t"]
            if 0 <= d < 0.9:
                for j in range(2):
                    W("heart", l["x"] + (j * 2 - 1) * (6 + 16 * d), -18 - 46 * d + 50 * d * d)
            if not l["name"].endswith("_b") and 0 <= d < 1.7:
                S_(l["name"], l["x"] + 24, -38 - 6 * ease(d / 0.4), l["t"])

        if f["i"] is not None:
            world.append(("use", f"a{f['i']}", round((f["x"] - cx) * SCALE), round(GY + f["y"] * SCALE)))
        world += labels

        for l in clash:
            d = t - l["t"]
            if 0 <= d < 0.8:
                W("t_parry", l["x"], -30 - 6 * ease(d / 0.3))

        if t_foe - 0.45 <= t < t_foe + 0.65 and int((t - t_foe + 0.45) * 5) % 2 == 0:
            hud.append(("rect", 0, 24, VW, 30, "#ff2a3a", 0.2))
            w, h = defs.size["t_warning"]
            hud.append(("use", "t_warning", (VW - w) // 2, 39 - h // 2))
        if t_foe + 0.7 <= t < t_foe + 1.75:
            d = t - t_foe - 0.7
            w, h = defs.size["t_boss"]
            x0 = (VW - w) / 2
            x = lerp(VW, x0, ease(d / 0.2)) if d < 0.2 else lerp(x0, -w, ease((d - 0.85) / 0.2)) if d > 0.85 else x0
            hud.append(("rect", 0, 26, VW, 22, "#07080c", 0.6))
            hud.append(("use", "t_boss", round(x), 37 - h // 2))

        lb = 18 * (ease((t - lb_in) / 0.4) if t < lb_out else 1 - ease((t - lb_out) / 0.4))
        cine = lb_in <= t < lb_out + 0.4
        cur = None
        for e in lane:
            if e[0] <= t < e[0] + 1.4:
                cur = e
        if cur and not cine:
            key = f"t_{cur[1]}{cur[2]}"
            d = t - cur[0]
            w, h = defs.size[key]
            hud.append(("use", key, (VW - w) // 2, round(24 - 4 + 4 * ease(d / 0.1))))

        jw, jh = defs.size["t_joshua"]
        if cine:
            hud = []
        else:
            hud.append(("use", "t_joshua", 6, 6))
        hearts = 3 - (1 if t_hurt is not None and t >= t_hurt else 0)
        for j in range(3):
            key = "heart" if j < hearts else "heart0"
            if t_hurt is not None and j == 2 and 0 <= t - t_hurt < 0.6 and int((t - t_hurt) * 12) % 2 == 0:
                key = "heart"
            if not cine:
                hud.append(("use", key, 12 + jw + j * 16, 5))
        if t_foe + 0.9 <= t < lb_in:
            hp = f.get("fhp", 0) / 100
            fill = ease((t - t_foe - 0.9) / 0.6)
            aw, ah = defs.size["t_alora"]
            bw = 140
            bx0 = VW - 8 - bw
            hud.append(("use", "t_alora", bx0 - aw - 6, 6))
            hud.append(("rect", bx0 - 2, 7, bw + 4, 13, "#07080c", 1))
            hud.append(("rect", bx0, 9, bw, 9, "#2a2032", 1))
            col = "#ff3b4a" if t_p2 and t >= t_p2 else "#e9eef7"
            fw_ = round(bw * hp * fill)
            if fw_ > 0:
                hud.append(("rect", bx0, 9, fw_, 9, col, 1))
                hud.append(("rect", bx0, 9, fw_, 2, "#ffffff", 0.6))
        if lb > 0:
            hud.append(("rect", 0, 0, VW, round(lb), "#05040c", 1))
            hud.append(("rect", 0, VH - round(lb), VW, round(lb), "#05040c", 1))
        if 0 <= t - t_sever < 2.2:
            d = t - t_sever
            w, h = defs.size["t_iai"]
            hud.append(("use", "t_iai", (VW - w) // 2, round(lerp(-h, 4, ease(d / 0.15)))))
        if t_thud + 0.7 <= t < t_thud + 3.9:
            d = t - t_thud - 0.7
            w, h = defs.size["t_clear"]
            y = round(lerp(-h, 26, ease(d / 0.35)))
            hud.append(("use", "t_clear", (VW - w) // 2, y))
            if d > 0.4:
                w2, h2 = defs.size["t_tamed"]
                hud.append(("use", "t_tamed", (VW - w2) // 2, 26 + h + 3))
        if t_charge <= t < t_pass + 0.1:
            over.append(("#05040c", 0.4 * ease((t - t_charge) / 0.5) * (1 - ease((t - t_pass) / 0.1))))
        if 0 <= t - t_sever < 0.4:
            over.append(("#ffffff", 0.85 * (1 - (t - t_sever) / 0.4)))
        if t_hurt is not None and 0 <= t - t_hurt < 0.18:
            over.append(("#ff2a3a", 0.14))
        fade = 1 - t / 0.35 if t < 0.35 else (t - (T - 0.5)) / 0.5 if t > T - 0.5 else 0
        z, zx, zy = zoom(k, t)
        frames.append(dict(bg=bg, world=world, hud=hud, over=over, fade=fade, shake=(sx, sy), zoom=(z, (zx - cx) * SCALE, GY + zy * SCALE)))
    write_svg(defs, frames)


def write_svg(defs, frames):
    pct = 100 / N
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW * 2}" height="{VH * 2}" role="img" aria-labelledby="gt gd" shape-rendering="crispEdges">',
        "<title id=\"gt\">Joshua's mech vs ALORA</title>",
        "<desc id=\"gd\">A looping pixel-art action game. Joshua's Undertow mech runs through Ithaca at dusk under McGraw Tower, cuts down the doublechin blobs and the meramu penguin, grabs a Cornell medal, a research award and a hackathon trophy, then duels ALORA, an obsidian rival mech, with Undertow sword forms and ends it with an IAI-NUKI pass that severs its sword arm.</desc>",
        f"<style>.px{{image-rendering:crisp-edges;image-rendering:pixelated}}.f{{visibility:hidden;animation:fv {T}s step-end infinite}}@keyframes fv{{0%{{visibility:visible}}{pct:.5f}%{{visibility:hidden}}}}@media (prefers-reduced-motion:reduce){{.f{{animation:none}}#f{int(N * 0.47)}{{visibility:visible}}}}</style>",
        "<defs>" + "".join(defs.out) + "</defs>",
        '<rect width="100%" height="100%" fill="#141433"/>',
    ]

    def item(it):
        if it[0] == "use":
            _, key, x, y = it
            return f'<use href="#{key}" x="{x}" y="{y}"/>' if (x or y) else f'<use href="#{key}"/>'
        _, x, y, w, h, col, a = it
        op = f' opacity="{a:.2f}"' if a < 1 else ""
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"{op}/>'

    for k, fr in enumerate(frames):
        d = ((N - k) % N) * DT
        sx, sy = fr["shake"]
        z, fx, fy = fr["zoom"]
        g = [f'<g id="f{k}" class="f" style="animation-delay:-{d:.4f}s">']
        if z > 1.001:
            u = clamp((z - 1) / 0.25, 0, 1)
            tx = clamp(lerp(fx, VW / 2, u) - z * fx, VW * (1 - z), 0)
            ty = clamp(lerp(GY, clamp(121 + (z - 1.3) / 0.3 * 19, 121, 140), u) - z * GY, VH * (1 - z), 0)
            g.append(f'<g transform="translate({tx:.1f} {ty:.1f}) scale({z:.3f})">')
        g.append("".join(item(i) for i in fr["bg"]))
        tr = f' transform="translate({sx} {sy})"' if (sx or sy) else ""
        g.append(f"<g{tr}>" + "".join(item(i) for i in fr["world"]) + "</g>")
        if z > 1.001:
            g.append("</g>")
        for col, a in fr["over"]:
            g.append(f'<rect width="{VW}" height="{VH}" fill="{col}" opacity="{a:.2f}"/>')
        g.append("".join(item(i) for i in fr["hud"]))
        if fr["fade"] > 0:
            g.append(f'<rect width="{VW}" height="{VH}" fill="#0b0a1a" opacity="{fr["fade"]:.2f}"/>')
        g.append("</g>")
        out.append("".join(g))
    out.append("</svg>")
    s = "".join(out)
    open(os.path.join(ROOT, "game.svg"), "w").write(s)
    print("game.svg", len(s), "bytes")


if __name__ == "__main__":
    main()
