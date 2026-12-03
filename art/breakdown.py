"""Break each scene into standalone assets under breakdown/:

  breakdown/<scene>/background.gif   looping road scene without vehicle or guide items
  breakdown/<scene>/vehicle.gif      the vehicle with its bob / sway, transparent
  breakdown/<scene>/guide<N>_<name>.gif  each guide item animated, with its name label
  breakdown/<scene>/bgm.mp3          seamless background music loop (synthesized)

The scene data and road renderer mirror index.html.
Usage: python art/breakdown.py path/to/Jua-Regular.ttf   (needs pillow, numpy, ffmpeg)
"""
import math, os, shutil, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "breakdown")
FONT = sys.argv[1] if len(sys.argv) > 1 else "Jua-Regular.ttf"
INK = (43, 33, 24)

W, H, HY = 480, 270, 122
DMIN, DMAX, SPAN = 0.7, 24, 1000
K = SPAN / (DMAX - DMIN)
SC = 2.2
FPS = 12

SCENES = [
    dict(id="s1", dir="s1_oxcart", accent="#f2c14e", loopSec=16,
         vehicle=dict(img="v_oxcart", bob=1.2, bobHz=1.6, sway=0),
         ground=["#7fbf4f", "#72b046"], road=["#c9a26b", "#c09860"], rumble=["#a67c45", "#dcbb84"], lanes=[], roadW=120,
         filler=[["f_tree", 1, 1.6, 2.6], ["f_house", 1, 2.2, 3.2], ["i_rice_a", .8, 1.1, 2.4], ["f_tree", .9, 1.5, 3]],
         guide=[dict(name="백로", frames=["i_egret_a", "i_egret_b"], fps=4, fly=22),
                dict(name="참새", frames=["i_sparrow_a", "i_sparrow_b"], fps=5),
                dict(name="벼", frames=["i_rice_a", "i_rice_b"], fps=1.2),
                dict(name="허수아비", frames=["i_scarecrow_a", "i_scarecrow_b"], fps=1)]),
    dict(id="s2", dir="s2_motorbike", accent="#ff8c42", loopSec=9,
         vehicle=dict(img="v_motorbike", bob=1, bobHz=3, sway=46, swayHz=.45),
         ground=["#a9a49a", "#9f9a90"], road=["#4a4e57", "#464a53"], rumble=["#d8d3ca", "#8a857c"], lanes=[-.5, 0, .5], roadW=210,
         filler=[["f_shop_a", 1, 1.55, 2], ["f_shop_b", 1, 1.55, 2], ["f_shop_c", 1, 1.55, 2], ["f_streettree", 1, 1.18, 1.3]],
         cars=[["f_car_red", -.75], ["f_car_white", .25], ["f_car_blue", .75], ["f_car_gray", -.25], ["f_car_white", -.75], ["f_car_red", .75]],
         guide=[dict(name="신호등", frames=["i_light_r", "i_light_r", "i_light_g", "i_light_g", "i_light_y"], fps=.9),
                dict(name="택시", frames=["i_taxi_a", "i_taxi_b"], fps=2),
                dict(name="시내버스", frames=["i_bus_a", "i_bus_b"], fps=1.5),
                dict(name="비둘기", frames=["i_pigeon_a", "i_pigeon_b"], fps=2.5)]),
    dict(id="s3", dir="s3_safari", accent="#e8a33d", loopSec=12,
         vehicle=dict(img="v_jeep", bob=2, bobHz=2.4, sway=0),
         ground=["#d9a84e", "#cf9e45"], road=["#c08a4a", "#b88244"], rumble=["#a87638", "#e0b85a"], lanes=[], roadW=115,
         filler=[["f_acacia", 1, 1.8, 3.4], ["f_bush", 1, 1.2, 2.6], ["f_rock", 1, 1.2, 2.2], ["f_acacia", .8, 2, 4]],
         guide=[dict(name="기린", frames=["i_giraffe_a", "i_giraffe_b"], fps=1.2),
                dict(name="코끼리", frames=["i_elephant_a", "i_elephant_b"], fps=.8),
                dict(name="얼룩말", frames=["i_zebra_a", "i_zebra_b"], fps=1),
                dict(name="사자", frames=["i_lion_a", "i_lion_b"], fps=.7)]),
    dict(id="s4", dir="s4_tesla", accent="#5ce1ff", loopSec=10,
         vehicle=dict(img="v_ev", bob=.5, bobHz=1, sway=0),
         ground=["#3a3d52", "#35384c"], road=["#2b2d3a", "#282a36"], rumble=["#c9c9d9", "#5a5f7a"], lanes=[-.5, 0, .5], roadW=200,
         filler=[["f_tower_a", 1, 1.7, 2.6], ["f_tower_b", 1, 1.7, 2.6], ["f_tower_c", 1, 1.7, 2.6], ["f_planter", 1, 1.15, 1.25]],
         guide=[dict(name="초고층 빌딩", frames=["i_tower_a", "i_tower_b"], fps=1),
                dict(name="대형 전광판", frames=["i_billboard_a", "i_billboard_b"], fps=.8),
                dict(name="전기차 충전소", frames=["i_charger_a", "i_charger_b"], fps=1.5),
                dict(name="가로등", frames=["i_lamp_a", "i_lamp_b"], fps=2)]),
]
BG_LAYERS = {  # (file, scroll, repeat) from assets/bg/plans.js
    "s1": [("sky", 0, False), ("clouds", .1, True), ("far", .2, True), ("mid", .4, True)],
    "s2": [("sky", 0, False), ("clouds", .1, True), ("far", .2, True)],
    "s3": [("sky", 0, False), ("clouds", .1, True), ("far", .2, True), ("mid", .4, True)],
    "s4": [("sky", 0, False), ("far", .2, True)],
}

_cache = {}
def sprite(name):
    if name not in _cache:
        _cache[name] = Image.open(os.path.join(ROOT, "assets/sprites", name + ".png")).convert("RGBA")
    return _cache[name]

def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


# ---------------------------------------------------------------- background (index.html draw() minus vehicle & guides)
def build_world(s, idx):
    seed = 97 + idx * 13
    def r():
        nonlocal seed
        seed = (seed * 16807) % 2147483647
        return seed / 2147483647
    world, N = [], 26
    for i in range(N):
        f = s["filler"][int(r() * len(s["filler"]))]
        side = 1 if i % 2 else -1
        world.append(dict(img=f[0], z=(i + r() * .6) / N * SPAN, lat=side * (f[2] + r() * (f[3] - f[2])), scale=f[1] * (.85 + r() * .3)))
    cars = s.get("cars", [])
    for i, c in enumerate(cars):
        world.append(dict(img=c[0], z=(i + .5) / len(cars) * SPAN, lat=c[1], scale=1, car=True))
    return world

def render_bg(s, world, camZ):
    curve = 34 * math.sin(camZ / SPAN * math.pi * 2)
    cx_at = lambda p: W / 2 + curve * (1 - p) * (1 - p)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for name, scroll, repeat in BG_LAYERS[s["id"]]:
        layer = Image.open(os.path.join(ROOT, "assets/bg", s["id"], name + ".png")).convert("RGBA")
        if not repeat:
            img.alpha_composite(layer); continue
        # the page also drifts with camZ; here only the curve term is kept so the GIF loops seamlessly
        off = round(-(curve * 3) * scroll * 10)
        lw = layer.width
        x = (off % lw + lw) % lw - lw
        while x < W:
            img.alpha_composite(layer, (x, 0)); x += lw
    d = ImageDraw.Draw(img)
    for y in range(HY, H):
        p = (y - HY + 1) / (H - HY)
        wz = camZ + (1 / p) * K
        band = int(wz // 38) & 1
        d.rectangle([0, y, W - 1, y], fill=s["ground"][band])
        cx, hw = cx_at(p), s["roadW"] * p
        rw = max(1, hw * .09)
        x0 = round(cx - hw - rw); d.rectangle([x0, y, x0 + math.ceil(hw * 2 + rw * 2) - 1, y], fill=s["rumble"][band])
        x0 = round(cx - hw); d.rectangle([x0, y, x0 + math.ceil(hw * 2) - 1, y], fill=s["road"][band])
        if s["lanes"] and int(wz // 26) & 1:
            lw = max(1, hw * .018)
            for f in s["lanes"]:
                x0 = round(cx + f * hw - lw / 2); d.rectangle([x0, y, x0 + math.ceil(lw) - 1, y], fill="#e9e9f0" if s["id"] == "s4" else "#f2f2f2")
    # horizon haze
    haze = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(haze)
    hc = (120, 80, 160, .25) if s["id"] == "s4" else (255, 255, 255, .22)
    for y in range(HY - 6, HY + 16):
        f = (y - (HY - 6)) / 22
        a = hc[3] * (f / .4 if f < .4 else (1 - f) / .6)
        hd.line([0, y, W, y], fill=hc[:3] + (round(a * 255),))
    img.alpha_composite(haze)

    items = []
    for o in world:
        moveZ = camZ * .5 if o.get("car") else camZ  # page uses .55; .5 makes the GIF loop after 2 laps
        rel = ((o["z"] - moveZ) % SPAN + SPAN) % SPAN
        dd = DMIN + rel / SPAN * (DMAX - DMIN)
        p = 1 / dd
        if p > .045:
            items.append((dd, p, cx_at(p) + o["lat"] * s["roadW"] * p, HY + p * (H - HY), min(p * SC * o["scale"], 4), o))
    items.sort(key=lambda it: -it[0])
    for dd, p, x, y, sc, o in items:
        spr = sprite(o["img"])
        w, h = spr.width * sc, spr.height * sc
        ix, iy = round(x - w / 2), round(y - h)
        if ix > W or ix + w < 0 or iy > H or round(w) < 1 or round(h) < 1: continue
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([x - w * .42, y - max(1, h * .05), x + w * .42, y + max(1, h * .05)], fill=(0, 0, 0, 46))
        img.alpha_composite(sh)
        img.alpha_composite(spr.resize((round(w), round(h)), Image.NEAREST), (ix, iy))
    return img.convert("RGB")

def frames_to_gif(frames, path, fps, scale=2, transparent=False):
    tmp = tempfile.mkdtemp()
    try:
        for i, f in enumerate(frames):
            f.save(os.path.join(tmp, f"{i:04d}.png"))
        pal = "palettegen=stats_mode=full:reserve_transparent=1" if transparent else "palettegen=stats_mode=full:reserve_transparent=0"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", os.path.join(tmp, "%04d.png"),
                        "-vf", f"scale=iw*{scale}:ih*{scale}:flags=neighbor,split[a][b];[a]{pal}[p];[b][p]paletteuse=dither=none:alpha_threshold=128",
                        "-loop", "0", path], check=True)
    finally:
        shutil.rmtree(tmp)


# ---------------------------------------------------------------- vehicle & guide items (transparent)
def vehicle_frames(v, k=3):
    spr = sprite(v["img"]); spr = spr.resize((spr.width * k, spr.height * k), Image.NEAREST)
    base = 1 / v["swayHz"] if v["sway"] else 1 / v["bobHz"]  # loop length = slowest motion
    n = round(base * FPS)
    bob_cycles = max(1, round(v["bobHz"] * base))
    pad = (12 if v["sway"] else 4) * k
    size = (spr.width + pad * 2, spr.height + pad * 2)
    frames = []
    for i in range(n):
        ph = i / n
        bob = round(math.sin(ph * bob_cycles * math.pi * 2) * v["bob"] * k)
        f = Image.new("RGBA", size, (0, 0, 0, 0))
        s = spr
        dx = 0
        if v["sway"]:
            s = spr.rotate(-math.degrees(math.cos(ph * math.pi * 2) * .08), resample=Image.NEAREST, expand=True)
            dx = round(math.sin(ph * math.pi * 2) * 6 * k)
        f.alpha_composite(s, ((size[0] - s.width) // 2 + dx, size[1] - pad - s.height + bob + (s.height - spr.height) // 2))
        frames.append(f)
    return frames

def label(text, accent, font):
    tw = font.getbbox(text)[2]
    pill = Image.new("RGBA", (tw + 28, 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle([0, 0, pill.width - 1, 43], radius=21, fill=rgb(accent) + (255,), outline=INK + (255,), width=3)
    d.text((pill.width // 2, 23), text, font=font, fill=INK, anchor="mm")
    return pill

def guide_frames(g, accent, font):
    sprs = [sprite(n) for n in g["frames"]]
    sw, sh = max(s.width for s in sprs), max(s.height for s in sprs)
    k = max(1, min(4, 300 // sh))  # whole-pixel scale, max ~300px tall
    lab = label(g["name"], accent, font)
    lift_max = 10 if g.get("fly") else 0
    cw = max(sw * k, lab.width) + 16
    ch = lift_max * k + sh * k + 10 + lab.height + 8
    if g.get("fly"):  # flapping + gentle up/down hover, 3 s loop
        n, order = FPS * 3, []
        for i in range(n):
            t = i / FPS
            order.append((int(t * g["fps"]) % len(sprs), round((1 + math.sin(t / 3 * math.pi * 2)) / 2 * lift_max * k)))
        durations = None
    else:
        order = [(i, 0) for i in range(len(sprs))]
        durations = round(1000 / g["fps"])
    frames = []
    for fi, lift in order:
        s = sprs[fi].resize((sprs[fi].width * k, sprs[fi].height * k), Image.NEAREST)
        f = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        f.alpha_composite(s, ((cw - s.width) // 2, lift_max * k + sh * k - s.height - lift))
        f.alpha_composite(lab, ((cw - lab.width) // 2, ch - lab.height - 8))
        frames.append(f)
    return frames, durations

def save_transparent_gif(frames, path, duration):
    # binary alpha + one shared palette so every frame keeps the same colors
    sheet = Image.new("RGBA", (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames):
        sheet.paste(f, (0, i * f.height))
    pal = sheet.convert("RGB").quantize(255, method=Image.Quantize.MEDIANCUT)
    out = []
    for f in frames:
        q = f.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE)
        q.putpalette(pal.getpalette()[:765] + [0, 0, 0])
        a = np.array(f.getchannel("A"))
        px = np.array(q); px[a < 128] = 255
        q = Image.fromarray(px, "P"); q.putpalette(pal.getpalette()[:765] + [0, 0, 0])
        out.append(q)
    out[0].save(path, save_all=True, append_images=out[1:], duration=duration, loop=0, disposal=2, transparency=255, optimize=False)


# ---------------------------------------------------------------- background music
SR = 44100
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tvec(dur): return np.arange(int(dur * SR)) / SR

def tone(m, dur, kind="sine", decay=3.0, attack=.005, harm=8, detune=0.0, vib=0.0):
    t = tvec(dur); f = hz(m) * (1 + detune)
    ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5 * t) if vib else 0)
    if kind == "sine": y = np.sin(ph)
    elif kind == "tri": y = sum((-1) ** k * np.sin((2 * k + 1) * ph) / (2 * k + 1) ** 2 for k in range(harm)) * 8 / np.pi ** 2
    elif kind == "square": y = sum(np.sin((2 * k + 1) * ph) / (2 * k + 1) for k in range(harm)) * 4 / np.pi
    elif kind == "pulse":  # 25% duty
        y = sum(np.sin(np.pi * n * .25) * np.cos(n * ph) / n for n in range(1, harm * 2)) * 2 / np.pi
    elif kind == "saw": y = sum(np.sin(n * ph) / n for n in range(1, harm + 1)) * 2 / np.pi
    elif kind == "pluck": y = np.sin(ph) + .5 * np.sin(2 * ph) * np.exp(-t * 8) + .25 * np.sin(3 * ph) * np.exp(-t * 14)
    elif kind == "marimba": y = np.sin(ph) + .35 * np.sin(4 * ph) * np.exp(-t * 18) + .15 * np.sin(10 * ph) * np.exp(-t * 40)
    env = np.minimum(1, t / attack) * np.exp(-t * decay)
    rel = np.minimum(1, (dur - t) / .02)
    return y * env * rel

def noise(dur, decay, hp=True):
    t = tvec(dur); y = np.random.default_rng(int(dur * 1e6) % 999).uniform(-1, 1, len(t))
    if hp: y = np.diff(y, prepend=0)
    return y * np.exp(-t * decay)

def kick(dur=.35, f0=120, f1=45):
    t = tvec(dur); f = f1 + (f0 - f1) * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

class Track:
    def __init__(self, bpm, bars):
        self.b = 60 / bpm; self.len = bars * 4 * self.b
        self.buf = np.zeros(int((self.len + 4) * SR))
    def add(self, beat, sig, vol=1.0):
        i = int(beat * self.b * SR); self.buf[i:i + len(sig)] += sig * vol
    def melody(self, notes, start, vol, **kw):
        beat = start
        for m, d in notes:
            if m is not None: self.add(beat, tone(m, d * self.b + .3, **kw), vol)
            beat += d
    def render(self, path, delay_beats=0, delay_fb=0):
        y = self.buf
        if delay_beats:
            d = int(delay_beats * self.b * SR); out = y.copy()
            for k in range(1, 4):
                out[d * k:] += y[:-d * k] * delay_fb ** k
            y = out
        n = int(self.len * SR)
        loop = y[:n].copy(); tail = y[n:]
        loop[:len(tail)] += tail[:n]  # wrap the tail so the loop is seamless
        loop = np.tanh(loop / np.max(np.abs(loop)) * 1.4) * .89
        wav = path[:-4] + ".wav"
        with wave.open(wav, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((loop * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-b:a", "128k", path], check=True)
        os.remove(wav)

def P(s):  # "67:1 69:.5 -:1" -> [(67, 1), (69, .5), (None, 1)]
    return [(None if m == "-" else int(m), float(d)) for m, d in (x.split(":") for x in s.split())]

def bgm_s1(path):  # 시골길: G major pentatonic, plucked strings + hoof clip-clop
    T = Track(84, 16)
    mel = P("74:1 76:.5 74:.5 71:1 69:1  67:1.5 69:.5 71:2  74:1 76:.5 79:.5 76:1 74:1  71:3 -:1 "
            "76:1 74:.5 71:.5 69:1 67:1  69:1.5 71:.5 74:2  71:1 69:.5 67:.5 69:1 71:1  67:3 -:1")
    roots = [43, 48, 43, 40, 48, 50, 48, 43]
    chords = {43: [55, 59, 62], 48: [55, 60, 64], 40: [55, 59, 64], 50: [54, 57, 62]}
    for rep in range(2):
        T.melody(mel, rep * 32, .5, kind="pluck", decay=2.2)
        if rep: T.melody([(m + 12 if m else m, d) for m, d in mel], 32, .12, kind="sine", decay=1.5)
        for bar, r in enumerate(roots):
            b0 = rep * 32 + bar * 4
            T.add(b0, tone(r, 4 * T.b, "tri", decay=.4, attack=.08), .35)
            for k, beat in enumerate([1, 2.5, 3]):
                for m in chords[r]: T.add(b0 + beat, tone(m, .6, "pluck", decay=5), .09)
            for beat in range(4):  # clip-clop
                T.add(b0 + beat, tone(84 if beat % 2 else 79, .06, "sine", decay=60), .25)
                T.add(b0 + beat + .5, noise(.05, 80), .05)
    T.render(path)

def bgm_s2(path):  # 도심: C minor funk, square bass + pulse lead + drum kit
    T = Track(132, 16)
    a = "72:.5 75:.5 77:.5 79:1 75:.5 77:.5 -:.5  79:.5 82:.5 79:.5 77:.5 75:1 72:1  75:.5 77:.5 79:.5 80:1 79:.5 77:.5 75:.5  77:1.5 79:.5 82:1 -:1 "
    mel = P(a + "72:.5 75:.5 77:.5 79:1 75:.5 77:.5 -:.5  79:.5 82:.5 79:.5 77:.5 75:1 72:1  75:.5 77:.5 79:.5 80:1 79:.5 77:.5 75:.5  75:.5 77:.5 75:.5 72:2.5")
    roots = [36, 36, 32, 34] * 2
    for rep in range(2):
        T.melody(mel, rep * 32, .22, kind="pulse", decay=1.2, harm=10)
        if rep: T.melody([(m - 12 if m else m, d) for m, d in mel], 32, .12, kind="square", decay=1.5, harm=6)
        for bar, r in enumerate(roots):
            b0 = rep * 32 + bar * 4
            for k, off in enumerate([0, 12, 0, 10, 0, 12, 7, 10]):
                T.add(b0 + k * .5, tone(r + off, .2, "square", decay=8, harm=6), .3)
            for beat in (0, 2, 2.5): T.add(b0 + beat, kick(), .8)
            for beat in (1, 3): T.add(b0 + beat, noise(.2, 18), .35)
            for k in range(8 if rep == 0 else 16):
                st = .5 if rep == 0 else .25
                T.add(b0 + k * st, noise(.04, 120), .12 if k % 2 == 0 else .07)
    T.render(path)

def bgm_s3(path):  # 대초원: F major marimba + djembe + shaker
    T = Track(108, 16)
    mel = P("72:.5 74:.5 72:.5 69:.5 65:1 67:1  69:1.5 72:.5 74:1 72:1  77:.5 74:.5 72:.5 69:.5 72:1 69:1  67:3 -:1 "
            "72:.5 74:.5 77:.5 74:.5 72:1 69:1  74:1.5 72:.5 69:1 67:1  69:.5 72:.5 69:.5 67:.5 65:1 67:1  65:3 -:1")
    roots = [41, 46, 41, 48, 41, 46, 48, 41]
    tri = {41: [65, 69, 72], 46: [65, 70, 74], 48: [64, 67, 72]}
    for rep in range(2):
        T.melody(mel, rep * 32, .45, kind="marimba", decay=3.5)
        if rep: T.melody([(m + 12 if m else m, d) for m, d in mel], 32 + .75, .1, kind="marimba", decay=4)
        for bar, r in enumerate(roots):
            b0 = rep * 32 + bar * 4
            T.add(b0, tone(r, 1.2, "tri", decay=2.5), .5); T.add(b0 + 2, tone(r + 7, 1, "tri", decay=3), .35)
            for beat in (0, 1.5, 2.5, 3.5):
                for m in tri[r]: T.add(b0 + beat, tone(m - 12, .4, "marimba", decay=7), .07)
            for beat in (0, 1.5, 2.5): T.add(b0 + beat, kick(.3, 160, 85), .5)
            for beat in (1, 3, 3.5): T.add(b0 + beat, noise(.08, 45) * .6 + tone(62, .08, "sine", decay=40) * .4, .35)
            for k in range(16): T.add(b0 + k * .25, noise(.05, 60), .05 if k % 2 else .08)
    T.render(path)

def bgm_s4(path):  # 밤의 도시: A minor synthwave, pads + arp + delayed lead
    T = Track(100, 16)
    prog = [([57, 60, 64], 45), ([53, 57, 60], 41), ([55, 60, 64], 48), ([55, 59, 62], 43)] * 4
    lead = P("76:2 74:1 72:1  72:2 69:2  67:2 72:1 76:1  74:4  76:2 79:1 76:1  77:2 76:1 72:1  72:2 71:1 72:1  69:4")
    T.melody(lead, 32, .22, kind="tri", decay=.8, attack=.02, vib=.15)
    for bar, (ch, r) in enumerate(prog):
        b0 = bar * 4
        for m in ch:
            for dt in (-.004, .004): T.add(b0, tone(m, 4 * T.b + .2, "saw", decay=.25, attack=.35, harm=6, detune=dt), .06)
        arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
        for k in range(16): T.add(b0 + k * .25, tone(arp[k % 4], .18, "tri", decay=14), .1 if bar >= 2 else .05)
        for k in range(8): T.add(b0 + k * .5, tone(r - 12, .3, "saw", decay=6, harm=4), .3)
        for beat in range(4): T.add(b0 + beat, kick(.3, 110, 42), .55)
        for beat in (1, 3): T.add(b0 + beat, noise(.25, 14), .22)
        for k in range(8): T.add(b0 + k * .5 + .25, noise(.03, 150), .05)
    T.render(path, delay_beats=.75, delay_fb=.3)


# ---------------------------------------------------------------- main
def main():
    font = ImageFont.truetype(FONT, 28)
    bgm = [bgm_s1, bgm_s2, bgm_s3, bgm_s4]
    for idx, s in enumerate(SCENES):
        d = os.path.join(OUT, s["dir"]); os.makedirs(d, exist_ok=True)
        world = build_world(s, idx)
        laps = 2 if s.get("cars") else 1
        n = round(s["loopSec"] * FPS * laps)
        bg = [render_bg(s, world, i / n * SPAN * laps) for i in range(n)]
        frames_to_gif(bg, os.path.join(d, "background.gif"), FPS)
        vf = vehicle_frames(s["vehicle"])
        save_transparent_gif(vf, os.path.join(d, "vehicle.gif"), round(1000 / FPS))
        for gi, g in enumerate(s["guide"], 1):
            gf, dur = guide_frames(g, s["accent"], font)
            save_transparent_gif(gf, os.path.join(d, f"guide{gi}_{g['name'].replace(' ', '')}.gif"), dur or round(1000 / FPS))
        bgm[idx](os.path.join(d, "bgm.mp3"))
        print("done", s["dir"])

if __name__ == "__main__":
    main()
