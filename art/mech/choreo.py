import json, os

E = []


def ev(t, a, **k):
    E.append(dict(t=round(t, 3), a=a, **k))
    return E[-1]


def key(t, down=(), up=()):
    return ev(t, "key", down=list(down), up=list(up))


def sw(i, dt=0):
    return dict(a="swing", i=i, dt=dt)


def k(dt, down=(), up=()):
    return dict(a="key", dt=dt, down=list(down), up=list(up))


def fk(dt, down=(), up=(), press=()):
    return dict(a="fkey", dt=dt, down=list(down), up=list(up), press=list(press))


key(-1.0, ["right"])
ev(0.6, "mob", name="doublechin", dx=190, img="dcw")
ev(0.6, "mob", name="doublechin_b", dx=212, img="dcp")
ev(0.7, "swing", i=0, near="doublechin", d=40)
ev(3.0, "pick", name="cornell", dx=160, y=-26)
ev(5.4, "mob", name="meramu", dx=200, img="pg", hp=5)
ev(5.5, "swing", i=1, near="meramu", d=40, then=[sw(4, 0.6)])
ev(8.2, "pick", name="research", dx=160, y=-24)
ev(10.4, "pick", name="hackathon", dx=160, y=-24)
key(12.6, up=["right"])

B = 2.3
ev(B + 11.2, "foe", dx=118, h=150)
ev(B + 11.3, "fhp", floor=1, k=3.2)
ev(B + 12.7, "fkey", down=["left"], press=["dash"])
ev(B + 12.8, "fswing", i=0, near="foe", d=46, then=[sw(6, 0.0), dict(a="clash", dt=0.1), fk(0.0, up=["left"])])
ev(B + 14.0, "key", down=["right"], then=[k(0.02, down=["dash"]), k(0.18, up=["dash", "right"])])
ev(B + 14.05, "swing", i=3, near="foe", d=40, then=[k(0.4, down=["right"]), k(0.55, up=["right"]), sw(5, 0.62), k(1.0, down=["right"]), k(1.2, up=["right"]), sw(7, 1.3)])
ev(B + 16.6, "fkey", down=["right"], press=["dash"], then=[fk(0.2, up=["right"])])
ev(B + 17.2, "fmode", mode="red")
ev(B + 17.7, "fkey", down=["left"])
ev(B + 17.75, "fswing", i=8, hurt=True, near="foe", d=78, then=[fk(0.05, up=["left"])])
ev(B + 19.2, "key", down=["right"], then=[k(0.02, down=["dash"]), k(0.18, up=["dash", "right"])])
ev(B + 19.25, "swing", i=9, near="foe", d=42, then=[sw(2, 0.85)])
ev(B + 20.6, "fswing", i=3)
ev(B + 20.55, "key", down=["left"], then=[k(0.02, down=["dash"]), k(0.16, up=["dash", "left"])])
ev(B + 21.0, "fhp", floor=0, k=3.2)
ev(B + 21.3, "face", v=1)
ev(B + 21.5, "charge", dur=1.15)
ev(B + 22.65, "pass", dur=0.34, v=560)
key(B + 27.4, ["right"])

NAMES = ["KESA-GIRI", "GYAKU-KESA", "YOKO-ICHIMONJI", "KARATAKE-WARI", "TSUKI", "KIRIAGE", "JUMONJI", "KAITEN", "IAI-NUKI", "TSUBAME-GAESHI"]
TX = [[f"mv{i}", n, "#ffc45c", 1.0] for i, n in enumerate(NAMES)]
TX += [[f"fmv{i}", n, "#d8ecff", 1.0] for i, n in enumerate(NAMES)]
TX += [[f"rmv{i}", n, "#ff8a96", 1.0] for i, n in enumerate(NAMES)]
TX += [
    ["joshua", "JOSHUA", "#ffffff", 0.95],
    ["alora", "ALORA", "#ffffff", 0.95],
    ["doublechin", "DOUBLECHIN", "#ffd0e0", 0.95],
    ["cornell", "CORNELL CS", "#ffb4a8", 0.95],
    ["meramu", "MERAMU", "#bcd4ff", 1.25],
    ["research", "RESEARCH AWARD", "#b8f0c8", 0.95],
    ["hackathon", "HACKATHON 1ST", "#ffe08a", 0.95],
    ["iai", "IAI-NUKI", "#ffc45c", 1.5],
    ["warning", "WARNING", "#ff5a6a", 1.5],
    ["boss", "BOSS  ALORA", "#ffffff", 0.95],
    ["parry", "PARRY!", "#ffffff", 0.95],
    ["clear", "STAGE CLEAR", "#ffdf9a", 1.45],
    ["tamed", "ALORA TAMED", "#d8ecff", 1.0],
]

json.dump(dict(T=32, fps=24, slow=[[-9, 0.75], [B + 11.6, 0.62], [B + 21.2, 0.72]], events=E, texts=TX), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "choreo.json"), "w"), indent=0)
