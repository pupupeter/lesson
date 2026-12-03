"""Generate every code-art SVG for the site (codeart2d portable/pixel profile).

Each sprite is written to art/svg/<name>.svg, then rendered by
agent-sprite-forge/skills/codeart2d/scripts/svg_render.py --crisp (see build.sh).
No image model is used: all art is drawn from code.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent / "svg"
OUT.mkdir(exist_ok=True)


class S:
    def __init__(self, w, h):
        self.w, self.h, self.el = w, h, []

    def r(self, x, y, w, h, c):
        self.el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'); return self

    def c(self, cx, cy, r, c):
        self.el.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>'); return self

    def e(self, cx, cy, rx, ry, c):
        self.el.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{c}"/>'); return self

    def p(self, pts, c):
        s = " ".join(f"{x},{y}" for x, y in pts)
        self.el.append(f'<polygon points="{s}" fill="{c}"/>'); return self

    def g(self, transform, fn):
        self.el.append(f'<g transform="{transform}">'); fn(self); self.el.append('</g>'); return self

    def save(self, name):
        body = "\n  ".join(self.el)
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" shape-rendering="crispEdges">\n  {body}\n</svg>\n',
            encoding="utf-8")


# ------------------------------------------------------------------ vehicles (rear view)

def oxcart():
    s = S(112, 90)
    # ox ahead of the cart: rump, tail, horns
    s.r(34, 2, 10, 4, "#f3ead2").r(68, 2, 10, 4, "#f3ead2")
    s.r(38, 6, 36, 28, "#9c6a3c").r(38, 6, 36, 3, "#b07c4a")
    s.r(42, 30, 6, 12, "#7a4f2b").r(64, 30, 6, 12, "#7a4f2b")
    s.r(55, 10, 3, 18, "#7a4f2b").r(54, 26, 5, 5, "#2b1d12")
    # hay load
    s.r(16, 24, 80, 22, "#e8c55a").r(16, 30, 80, 1, "#c9a13a").r(16, 37, 80, 1, "#c9a13a")
    s.r(22, 20, 24, 6, "#f0d270").r(66, 20, 24, 6, "#f0d270")
    # farmer seen from behind
    s.r(48, 14, 16, 16, "#3d6fb6").r(48, 14, 16, 3, "#2f5a96")
    s.c(56, 10, 5, "#3a2a1a")
    s.p([(43, 9), (69, 9), (56, 0)], "#e9d38a").r(43, 8, 26, 2, "#c9a13a")
    # cart box
    s.r(12, 44, 88, 26, "#b5793f").r(12, 44, 88, 3, "#8b5a2b")
    for y in (51, 57, 63):
        s.r(12, y, 88, 1, "#8b5a2b")
    s.r(12, 40, 4, 30, "#8b5a2b").r(96, 40, 4, 30, "#8b5a2b")
    # axle and edge-on wheels
    s.r(8, 68, 96, 4, "#4a2f1a")
    s.r(1, 48, 11, 42, "#4a2f1a").r(3, 50, 3, 38, "#8b5a2b")
    s.r(100, 48, 11, 42, "#4a2f1a").r(106, 50, 3, 38, "#8b5a2b")
    s.save("v_oxcart")


def motorbike():
    s = S(56, 84)
    s.r(0, 18, 5, 4, "#555c66").r(51, 18, 5, 4, "#555c66")
    s.r(2, 21, 2, 6, "#555c66").r(52, 21, 2, 6, "#555c66")
    s.r(12, 18, 32, 10, "#1f7a8c")
    s.r(4, 26, 10, 6, "#1f7a8c").r(42, 26, 10, 6, "#1f7a8c")
    s.r(1, 29, 6, 5, "#222222").r(49, 29, 6, 5, "#222222")
    s.c(28, 10, 9, "#f2c14e").r(26, 1, 4, 18, "#e0a92f")
    # delivery box
    s.r(11, 22, 34, 28, "#ff8c42").r(11, 20, 34, 4, "#e06b25").r(11, 33, 34, 3, "#ffffff")
    s.r(25, 40, 6, 4, "#e06b25")
    # legs, boots
    s.r(7, 50, 8, 14, "#2f3b55").r(41, 50, 8, 14, "#2f3b55")
    s.r(6, 62, 9, 4, "#222222").r(41, 62, 9, 4, "#222222")
    # tail section and wheel
    s.r(19, 50, 18, 9, "#d6303a").r(23, 52, 10, 3, "#ff3b3b").r(23, 56, 10, 4, "#f0f0f0")
    s.r(37, 57, 7, 4, "#9aa3ad")
    s.r(24, 60, 8, 24, "#1c1c24").r(26, 62, 2, 20, "#3a3a46")
    s.save("v_motorbike")


def jeep():
    s = S(120, 96)
    s.r(8, 4, 104, 6, "#6b5d33").r(8, 9, 104, 2, "#4f4423")
    s.r(12, 10, 4, 32, "#4a4a3a").r(104, 10, 4, 32, "#4a4a3a")
    # passengers
    s.r(26, 31, 20, 11, "#5a8f5a").r(50, 30, 20, 12, "#d9734e").r(74, 31, 20, 11, "#e7d9b0")
    s.c(36, 25, 7, "#8d5524").r(27, 17, 18, 4, "#e9d38a").r(31, 13, 10, 5, "#e9d38a")
    s.c(60, 23, 7, "#4a3020")
    s.r(52, 15, 4, 6, "#222222").r(64, 15, 4, 6, "#222222")  # binoculars raised
    s.c(84, 25, 7, "#3a2a1a").r(75, 17, 18, 4, "#c9a13a").r(79, 13, 10, 5, "#c9a13a")
    # body
    s.r(6, 40, 108, 34, "#c8a75c").r(6, 40, 108, 4, "#8f7436").r(6, 64, 108, 10, "#8f7436")
    s.r(10, 46, 8, 10, "#e63946").r(102, 46, 8, 10, "#e63946")
    s.c(60, 55, 14, "#222222").c(60, 55, 7, "#666666").c(60, 55, 3, "#222222")
    s.r(2, 72, 116, 6, "#4a4a3a").r(52, 73, 16, 5, "#f0f0f0")
    s.r(10, 76, 18, 20, "#1e1e1e").r(92, 76, 18, 20, "#1e1e1e")
    s.r(13, 78, 3, 16, "#3a3a3a").r(95, 78, 3, 16, "#3a3a3a")
    s.save("v_jeep")


def ev():
    s = S(124, 60)
    s.p([(30, 4), (94, 4), (108, 22), (16, 22)], "#e9eef3")
    s.p([(34, 7), (90, 7), (102, 21), (22, 21)], "#26384d")
    s.r(40, 10, 22, 2, "#3f5876").r(36, 14, 10, 2, "#3f5876")
    s.p([(8, 22), (116, 22), (122, 34), (122, 46), (2, 46), (2, 34)], "#e9eef3")
    s.r(2, 42, 120, 4, "#b8c2cc")
    s.r(12, 29, 100, 2, "#e63946").r(6, 26, 18, 7, "#ff4d5e").r(100, 26, 18, 7, "#ff4d5e")
    s.r(50, 35, 24, 5, "#f0f0f0")
    s.r(20, 46, 84, 4, "#2a2f38")
    s.r(8, 46, 16, 14, "#15181d").r(100, 46, 16, 14, "#15181d")
    s.save("v_ev")


# ------------------------------------------------------------------ scene 1: countryside

def egret(f):
    s = S(48, 40)
    s.e(24, 22, 12, 7, "#ffffff").r(14, 24, 20, 1, "#d0d8e0")
    s.r(31, 8, 3, 14, "#ffffff").r(30, 5, 8, 4, "#ffffff").r(38, 6, 8, 2, "#f2c14e")
    s.r(34, 6, 1, 1, "#1a1a1a")
    s.r(20, 29, 2, 11, "#1a1a1a").r(26, 29, 2, 11, "#1a1a1a")
    if f == "a":
        s.p([(14, 20), (30, 18), (8, 2)], "#eef2f6").p([(14, 20), (22, 19), (10, 8)], "#ffffff")
    else:
        s.p([(14, 22), (30, 22), (10, 34)], "#e6ebf0")
    s.save(f"i_egret_{f}")


def sparrow(f):
    s = S(24, 22)
    dy = 0 if f == "a" else -3
    def body(t):
        t.e(12, 13, 7, 5, "#8b5a2b").e(13, 15, 5, 3, "#e6d3b3").r(8, 11, 6, 1, "#5a3d2b")
        t.c(18, 9, 4, "#6b4423").r(18, 10, 2, 2, "#f0e6d0").r(22, 9, 2, 2, "#3a2a1a")
        t.r(19, 8, 1, 1, "#000000").p([(6, 11), (0, 8), (1, 13)], "#5a3d2b")
    s.g(f"translate(0 {dy})", body)
    if f == "a":
        s.r(11, 18, 1, 4, "#3a2a1a").r(14, 18, 1, 4, "#3a2a1a")
    else:
        s.r(11, 15, 1, 3, "#3a2a1a").r(14, 15, 1, 3, "#3a2a1a")
    s.save(f"i_sparrow_{f}")


def rice(f):
    s = S(40, 48)
    dx = 3 if f == "a" else -3
    s.p([(4, 48), (10, 30), (12, 48)], "#5f8f2f").p([(28, 48), (32, 28), (36, 48)], "#5f8f2f")
    for i in range(6):
        x = 8 + i * 4
        s.p([(x, 48), (x + 2, 48), (x + 2 + dx, 16), (x + dx, 16)], "#6f9e35")
        s.r(x + dx + (1 if dx > 0 else -2), 9, 3, 9, "#e3b94a")
        s.r(x + dx + (2 if dx > 0 else -2), 11, 1, 1, "#c99a2e").r(x + dx + (2 if dx > 0 else -2), 15, 1, 1, "#c99a2e")
    s.save(f"i_rice_{f}")


def scarecrow(f):
    s = S(44, 66)
    def body(t):
        t.r(21, 20, 3, 46, "#6b4423").r(4, 24, 36, 3, "#6b4423")
        t.p([(12, 22), (32, 22), (30, 46), (14, 46)], "#c0392b").r(16, 30, 5, 5, "#2a9d8f").r(24, 37, 4, 4, "#f2c14e")
        t.r(4, 22, 10, 6, "#c0392b").r(30, 22, 10, 6, "#c0392b")
        t.r(0, 22, 5, 6, "#e8c55a").r(39, 22, 5, 6, "#e8c55a")
        t.c(22, 15, 7, "#e8c55a").r(19, 13, 2, 2, "#3a2a1a").r(24, 13, 2, 2, "#3a2a1a").r(19, 18, 7, 1, "#3a2a1a")
        t.r(12, 8, 21, 3, "#8b5a2b").r(16, 1, 13, 8, "#8b5a2b").r(16, 6, 13, 2, "#c0392b")
    s.g("rotate(0 22 66)" if f == "a" else "rotate(6 22 66)", body)
    s.save(f"i_scarecrow_{f}")


def tree_green():
    s = S(48, 64)
    s.r(21, 36, 6, 28, "#6b4423")
    s.c(24, 26, 18, "#3f8f3f").c(13, 32, 10, "#3f8f3f").c(35, 32, 10, "#3f8f3f").c(18, 19, 7, "#5fae4f")
    s.save("f_tree")


def farmhouse():
    s = S(72, 56)
    s.r(6, 24, 60, 32, "#f2e8cf").p([(0, 27), (36, 4), (72, 27)], "#c0392b").r(0, 25, 72, 3, "#9e2d22")
    s.r(30, 36, 12, 20, "#6b4423").r(12, 32, 10, 8, "#3d5a80").r(50, 32, 10, 8, "#3d5a80")
    s.save("f_house")


# ------------------------------------------------------------------ scene 2: traffic

def traffic_light(f):
    s = S(24, 80)
    s.r(10, 34, 4, 46, "#3a3f4a").r(4, 0, 16, 36, "#2a2d34").r(4, 0, 16, 2, "#454a55")
    cols = {"r": ("#ff3b3b", "#5a4a20", "#1f4a2a"), "y": ("#5a2a2a", "#ffc93b", "#1f4a2a"),
            "g": ("#5a2a2a", "#5a4a20", "#3bff6b")}[f]
    s.c(12, 7, 4, cols[0]).c(12, 18, 4, cols[1]).c(12, 29, 4, cols[2])
    s.save(f"i_light_{f}")


def car_rear(name, body, dark, roof_sign=None, blink=False):
    s = S(64, 46)
    if roof_sign:
        s.r(25, 0, 14, 5, roof_sign)
    s.r(14, 5, 36, 12, body).r(17, 7, 30, 9, "#3d5a80").r(19, 8, 10, 2, "#5a7aa0")
    s.r(4, 16, 56, 20, body).r(4, 16, 56, 2, dark)
    s.r(6, 20, 9, 5, "#e63946").r(49, 20, 9, 5, "#e63946")
    if blink:
        s.r(6, 26, 7, 3, "#ffb020")
    s.r(26, 27, 12, 5, "#f0f0f0").r(2, 34, 60, 4, "#4a4a4a")
    s.r(6, 38, 10, 8, "#1c1c1c").r(48, 38, 10, 8, "#1c1c1c")
    s.save(name)


def bus(f):
    s = S(80, 86)
    s.r(2, 4, 76, 72, "#2a9d8f").r(2, 4, 76, 3, "#23867a").r(2, 50, 76, 6, "#ffffff")
    s.r(18, 8, 44, 7, "#1a1a1a")
    for i in range(10):
        s.r(21 + i * 4, 10 + (i % 2) * 2, 2, 2, "#ffb020")
    s.r(10, 18, 60, 26, "#3d5a80").r(14, 21, 18, 3, "#5a7aa0")
    tl = "#e63946" if f == "a" else "#ff8080"
    s.r(4, 58, 8, 10, tl).r(68, 58, 8, 10, tl)
    s.r(30, 60, 20, 6, "#f0f0f0").r(0, 72, 80, 6, "#444444")
    s.r(4, 76, 12, 10, "#1c1c1c").r(64, 76, 12, 10, "#1c1c1c")
    s.save(f"i_bus_{f}")


def pigeon(f):
    s = S(30, 24)
    s.e(14, 14, 9, 6, "#8d99ae").e(12, 14, 6, 3, "#7a869c").r(9, 14, 6, 1, "#3a3f4a").r(2, 12, 5, 4, "#6c7a91")
    s.r(12, 19, 1, 5, "#e05a5a").r(16, 19, 1, 5, "#e05a5a")
    def head(t):
        t.c(21, 9, 4, "#6c7a91").r(19, 11, 4, 2, "#5fae8f").c(22, 6, 3, "#8d99ae")
        t.r(25, 6, 2, 1, "#e0a96d").r(23, 5, 1, 1, "#ff6b00")
    s.g("rotate(0 19 12)" if f == "a" else "rotate(55 19 13)", head)
    s.save(f"i_pigeon_{f}")


def shop(name, wall, sign_a, sign_b, awning):
    s = S(72, 110)
    s.r(4, 6, 64, 104, wall).r(4, 6, 64, 3, "#00000a")
    for row in range(4):
        for col in range(3):
            s.r(10 + col * 20, 14 + row * 18, 12, 10, "#3d5a80" if (row + col) % 3 else "#ffe8a0")
            s.r(8 + col * 20, 25 + row * 18, 16, 2, "#9aa3ad")
    s.r(60, 12, 8, 54, sign_a)
    for k in range(5):
        s.r(62, 16 + k * 10, 4, 5, "#ffffff")
    s.r(6, 84, 60, 8, awning)
    for k in range(6):
        s.r(6 + k * 10, 84, 5, 8, "#ffffff")
    s.r(10, 94, 52, 16, "#2a2d34").r(14, 96, 20, 12, "#ffe8a0").r(40, 96, 18, 14, "#4a3a2a")
    s.r(10, 72, 30, 9, sign_b).r(13, 75, 4, 3, "#ffffff").r(20, 75, 4, 3, "#ffffff").r(27, 75, 4, 3, "#ffffff")
    s.save(name)


def street_tree():
    s = S(40, 72)
    s.r(18, 40, 4, 32, "#5a4030").r(12, 68, 16, 4, "#7a7a7a")
    s.c(20, 26, 15, "#2f7a3a").c(12, 32, 8, "#2f7a3a").c(28, 32, 8, "#2f7a3a").c(16, 20, 6, "#4f9a4a")
    s.save("f_streettree")


# ------------------------------------------------------------------ scene 3: savanna

def giraffe(f):
    s = S(52, 100)
    Y, D = "#e8b04a", "#8b5a2b"
    for x in (8, 14, 28, 34):
        s.r(x, 66, 3, 34, "#d9a441")
    s.r(6, 50, 34, 18, Y).r(4, 52, 2, 12, "#5a3d2b")
    for (x, y) in ((10, 54), (18, 58), (26, 53), (33, 59), (14, 62)):
        s.r(x, y, 4, 3, D)
    hy = 0 if f == "a" else 4
    s.p([(32, 54), (40, 54), (44, 14 + hy), (37, 14 + hy)], Y)
    for (x, y) in ((37, 44), (39, 34), (40, 24)):
        s.r(x, y + hy // 2, 3, 3, D)
    s.r(36, 8 + hy, 16, 8, Y).r(46, 12 + hy, 6, 4, "#d9a441")
    s.r(38, 3 + hy, 2, 5, "#5a3d2b").r(43, 3 + hy, 2, 5, "#5a3d2b").r(44, 10 + hy, 2, 2, "#1a1a1a")
    s.r(34, 12 + hy, 3, 2, Y)
    s.save(f"i_giraffe_{f}")


def elephant(f):
    s = S(76, 60)
    G, Dk = "#8e8e96", "#74747c"
    s.e(30, 30, 24, 16, G)
    for x in (12, 22, 36, 46):
        s.r(x, 40, 9, 20, Dk if x in (22, 46) else G)
    s.r(4, 28, 3, 14, Dk)
    s.c(56, 28, 12, G).p([(46, 18), (56, 20), (54, 42), (44, 38)], Dk)
    s.r(60, 24, 2, 2, "#1a1a1a")
    if f == "a":
        s.r(62, 32, 6, 22, G).r(64, 52, 6, 3, G).r(60, 34, 8, 2, "#f3ead2")
    else:
        s.p([(62, 32), (68, 30), (74, 8), (69, 6)], G).r(68, 2, 6, 6, G).r(60, 34, 8, 2, "#f3ead2")
    s.save(f"i_elephant_{f}")


def zebra(f):
    s = S(52, 44)
    W, B = "#f4f4f4", "#1a1a1a"
    for x in (8, 13, 30, 35):
        s.r(x, 28, 3, 16, W).r(x, 34, 3, 2, B).r(x, 41, 3, 3, B)
    s.r(6, 16, 32, 14, W)
    for x in range(9, 38, 5):
        s.r(x, 16, 2, 12, B)
    hy = 0 if f == "a" else 14
    s.p([(32, 18), (38, 18), (42, 6 + hy), (36, 6 + hy)], W).r(35, 6 + hy, 2, 12, B)
    s.r(38, 2 + hy, 12, 7, W).r(46, 5 + hy, 4, 4, "#333333").r(41, 4 + hy, 1, 1, B)
    s.r(37, 0 + hy, 2, 3, W)
    if f == "a":
        s.r(3, 18, 3, 12, W).r(2, 28, 4, 4, B)
    else:
        s.p([(6, 18), (0, 10), (2, 8)], W).r(0, 6, 4, 4, B)
    s.save(f"i_zebra_{f}")


def lion(f):
    s = S(60, 42)
    s.r(10, 22, 36, 14, "#d9a441").r(10, 22, 36, 3, "#e8b04a")
    s.r(12, 34, 10, 6, "#d9a441").r(38, 34, 14, 6, "#e8b04a")
    if f == "a":
        s.r(0, 28, 12, 3, "#d9a441").c(2, 28, 3, "#8b5a2b")
    else:
        s.p([(10, 26), (2, 8), (5, 7), (12, 24)], "#d9a441").c(3, 6, 3, "#8b5a2b")
    s.c(46, 18, 14, "#8b5a2b").c(47, 19, 9, "#e8b04a")
    s.r(44, 15, 2, 2, "#1a1a1a").r(50, 15, 2, 2, "#1a1a1a").r(46, 20, 4, 2, "#3a2a1a")
    if f == "b":
        s.r(45, 23, 6, 4, "#7a1f1f")
    s.save(f"i_lion_{f}")


def acacia():
    s = S(96, 72)
    s.p([(44, 72), (50, 72), (52, 30), (46, 30)], "#5a3d2b").p([(48, 40), (30, 22), (34, 20), (50, 36)], "#5a3d2b")
    s.p([(49, 38), (68, 22), (64, 20), (48, 32)], "#5a3d2b")
    s.e(48, 18, 46, 9, "#56702e").e(46, 14, 34, 6, "#6b8a3a").e(24, 21, 14, 4, "#4a6127")
    s.save("f_acacia")


def bush():
    s = S(34, 20)
    s.e(17, 13, 16, 7, "#7a8a3a").e(11, 10, 8, 5, "#8f9f45").e(24, 11, 7, 4, "#8f9f45")
    s.save("f_bush")


def rock():
    s = S(30, 16)
    s.p([(0, 16), (6, 4), (18, 0), (28, 6), (30, 16)], "#9a8a78").p([(6, 6), (18, 2), (20, 8), (8, 10)], "#b5a592")
    s.save("f_rock")


# ------------------------------------------------------------------ scene 4: city at night

def skyscraper(f):
    s = S(64, 210)
    s.r(31, 0, 2, 20, "#8a8fa8").r(30, 0, 4, 3, "#ff4d4d" if f == "a" else "#5a2a2a")
    s.p([(20, 20), (44, 20), (52, 40), (12, 40)], "#3a4a7a")
    s.r(8, 40, 48, 170, "#2a3560").r(8, 40, 4, 170, "#3a4a7a")
    for row in range(16):
        for col in range(5):
            lit = (row * 7 + col * 3 + (1 if f == "b" else 0)) % 4 != 0
            s.r(14 + col * 9, 46 + row * 10, 6, 6, "#ffd66b" if lit else "#1b2240")
    s.save(f"i_tower_{f}")


def billboard(f):
    s = S(76, 70)
    s.r(34, 46, 8, 24, "#3a3f55").r(2, 2, 72, 46, "#1a1d2a")
    if f == "a":
        cols = ["#ff4fa3", "#ff7ab8", "#ffa6cf", "#9b5cff", "#5ce1ff", "#2fa8ff"]
        for i, c in enumerate(cols):
            s.r(6 + i * 11, 6, 11, 38, c)
        s.c(38, 25, 10, "#ffffff").c(38, 25, 6, "#ffd84d")
    else:
        s.r(6, 6, 64, 38, "#1d2b53")
        for i in range(8):
            s.r(6 + i * 8, 30 - (i % 4) * 5, 8, 14 + (i % 4) * 5, "#5ce1ff" if i % 2 else "#ff4fa3")
        s.c(56, 14, 5, "#ffd84d")
    s.save(f"i_billboard_{f}")


def charger(f):
    s = S(30, 56)
    s.r(6, 6, 18, 42, "#e9eef3").r(6, 6, 18, 3, "#b8c2cc").r(9, 12, 12, 10, "#26384d")
    bolt = "#5ef08a" if f == "a" else "#c8ffd8"
    s.p([(16, 13), (11, 18), (15, 18), (13, 22), (19, 16), (15, 16)], bolt)
    lvl = 3 if f == "a" else 6
    s.r(9, 26, 12, 3, "#2a2f38").r(9, 26, 2 * lvl, 3, "#5ef08a")
    s.r(24, 26, 6, 3, "#1a1a1a").r(27, 28, 3, 16, "#1a1a1a").r(25, 42, 5, 4, "#2a2f38")
    s.r(3, 48, 24, 8, "#8a8f9c")
    s.save(f"i_charger_{f}")


def streetlamp(f):
    s = S(44, 100)
    s.r(18, 10, 4, 90, "#3a3f55").r(14, 94, 12, 6, "#2a2d3a").r(18, 8, 20, 3, "#3a3f55")
    s.r(30, 10, 12, 5, "#5a5f7a").r(31, 15, 10, 2, "#fff1b0" if f == "a" else "#ffd84d")
    if f == "b":
        s.r(29, 17, 14, 1, "#fff1b0")
    s.save(f"i_lamp_{f}")


def city_tower(name, body, lit, w=56, h=170):
    s = S(w, h)
    s.r(0, 0, w, h, body).r(0, 0, w, 3, "#4a5a8a")
    for row in range((h - 10) // 9):
        for col in range((w - 8) // 8):
            on = (row * 5 + col * 3 + len(name)) % 3 == 0
            s.r(5 + col * 8, 8 + row * 9, 4, 5, lit if on else "#14182e")
    s.save(name)


def planter():
    s = S(32, 30)
    s.r(4, 20, 24, 10, "#5a5f7a").c(16, 14, 10, "#2f6a4a").c(10, 16, 6, "#3f8a5a")
    s.save("f_planter")


# ------------------------------------------------------------------ backdrop image layers

def skyline(name, w, h, base, color, win, seed, tall=(30, 90), gap=(0, 6)):
    import random
    rnd = random.Random(seed)
    s = S(w, h)
    x = 0
    while x < w:
        bw = rnd.randint(18, 40)
        bw = min(bw, w - x)
        bh = rnd.randint(*tall)
        s.r(x, base - bh, bw, bh + (h - base), color)
        for wy in range(base - bh + 5, base - 4, 7):
            for wx in range(x + 3, x + bw - 3, 6):
                if rnd.random() < 0.28:
                    s.r(wx, wy, 2, 3, win)
        x += bw + rnd.randint(*gap)
    s.save(name)


if __name__ == "__main__":
    oxcart(); motorbike(); jeep(); ev()
    for f in "ab":
        egret(f); sparrow(f); rice(f); scarecrow(f)
        bus(f); pigeon(f)
        giraffe(f); elephant(f); zebra(f); lion(f)
        skyscraper(f); billboard(f); charger(f); streetlamp(f)
    for f in "ryg":
        traffic_light(f)
    tree_green(); farmhouse()
    car_rear("i_taxi_a", "#f4c430", "#d4a420", roof_sign="#ffffff")
    car_rear("i_taxi_b", "#f4c430", "#d4a420", roof_sign="#ffffff", blink=True)
    car_rear("f_car_red", "#d63a3a", "#a82a2a")
    car_rear("f_car_blue", "#3a6fd6", "#2a52a8")
    car_rear("f_car_white", "#e9eef3", "#b8c2cc")
    car_rear("f_car_gray", "#7a808c", "#5a606c")
    shop("f_shop_a", "#d9c7a7", "#e63946", "#2a9d8f", "#e63946")
    shop("f_shop_b", "#a7b8c9", "#2a9d8f", "#f4a261", "#3d5a80")
    shop("f_shop_c", "#e8d2c0", "#f4a261", "#e63946", "#2a9d8f")
    street_tree()
    acacia(); bush(); rock()
    city_tower("f_tower_a", "#1f2748", "#ffd66b")
    city_tower("f_tower_b", "#262f58", "#9be7ff", w=48, h=190)
    city_tower("f_tower_c", "#1a2140", "#ffb86b", w=64, h=150)
    planter()
    skyline("bg_city_far", 480, 270, 124, "#9aa9b8", "#b8c4cf", 3, tall=(20, 60))
    skyline("bg_night_far", 480, 270, 124, "#262b5a", "#4b5193", 5, tall=(40, 100), gap=(0, 3))
    print("svgs:", len(list(OUT.glob("*.svg"))))
