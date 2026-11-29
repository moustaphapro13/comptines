"""Moteur des quiz « Ding & Dang » : liste de manches -> chronologie -> images (cairo) + son -> mp4.
Formats : long (1920x1080) et short (1080x1920)."""
import math, random, subprocess
import numpy as np
import cairo, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
from serie import draw as D
from . import art as A
from .voice import say, SR

FPS = 25
INK = A.INK
GOOD = A.hx("#3CB371")


def ease(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def back(u):          # rebond (ease-out back)
    u = min(1, max(0, u)); s = 1.9
    return max(0.001, 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2)


THEMES = {
    "farm": dict(sky=("#8FD3FF", "#DDF3FF"), hills=["#7CCB5E", "#5DB04A"], accent="#2E9E4F", deco="farm", mood="play"),
    "wild": dict(sky=("#FFC46B", "#FFE9B8"), hills=["#E8C06A", "#D9A84E"], accent="#D9772B", deco="wild", mood="play"),
    "sea": dict(sky=("#2F8FD8", "#8FDCF5"), hills=["#E8D8A0", "#D9C27E"], accent="#1F6FB8", deco="sea", mood="magic"),
    "road": dict(sky=("#9AD8FF", "#E4F6FF"), hills=["#8ACB6A", "#7A7F8C"], accent="#3D8BEB", deco="road", mood="play"),
    "xmas": dict(sky=("#1E2A5A", "#4A5FA8"), hills=["#F4F8FF", "#DDE8F8"], accent="#E8402A", deco="xmas", mood="magic"),
    "party": dict(sky=("#B58CFF", "#FFC2E2"), hills=["#FF9DC8", "#E87FB5"], accent="#8E5CC2", deco="party", mood="play"),
    "garden": dict(sky=("#A8E6FF", "#F2FCFF"), hills=["#9BDB6E", "#7CC453"], accent="#E86FA8", deco="garden", mood="cozy"),
}


# ------------------------------------------------------------------ mise en page
class Layout:
    def __init__(self, mode):
        self.mode = mode
        if mode == "long":
            self.W, self.H = 1920, 1080
            self.board = (340, 190, 1240, 710)
            self.banner_y = 112; self.banner_fs = 64; self.banner_w = 1300
            self.hosts = {"ding": (170, 1040, 330, 1), "dang": (1750, 1040, 330, -1)}
            self.timer = (1780, 112, 72)
            self.counter = (90, 70)
            self.ground = 930
        else:
            self.W, self.H = 1080, 1920
            self.board = (50, 400, 980, 980)
            self.banner_y = 300; self.banner_fs = 68; self.banner_w = 1000
            self.hosts = {"ding": (230, 1800, 330, 1), "dang": (850, 1800, 330, -1)}
            self.timer = (540, 1500, 80)
            self.counter = (70, 180)
            self.ground = 1560

    def cards(self, n):
        bx, by, bw, bh = self.board
        if self.mode == "long":
            gap = 30
            cw = min(400, (bw - 70 - gap * (n - 1)) / n)
            y = by + bh * 0.43
            x0 = bx + bw / 2 - (n * cw + (n - 1) * gap) / 2 + cw / 2
            return [(x0 + i * (cw + gap), y, cw) for i in range(n)]
        cw = 410
        if n == 2:
            return [(bx + bw / 2, by + bh * 0.25, cw), (bx + bw / 2, by + bh * 0.68, cw)]
        if n == 3:
            return [(bx + bw * 0.27, by + bh * 0.27, cw), (bx + bw * 0.73, by + bh * 0.27, cw), (bx + bw / 2, by + bh * 0.68, cw)]
        return [(bx + bw * (0.27 if i % 2 == 0 else 0.73), by + bh * (0.27 if i < 2 else 0.69), cw) for i in range(n)]

    def word_y(self):
        bx, by, bw, bh = self.board
        return by + bh * 0.88 if self.mode == "long" else by + bh + 85


# ------------------------------------------------------------------ dessin utilitaire
def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()


def text(c, s, x, y, size, col, outline=INK, ow=10, align=0.5, maxw=None):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    e = c.text_extents(s)
    if maxw and e.x_advance > maxw:
        size *= maxw / e.x_advance; c.set_font_size(size); e = c.text_extents(s)
    c.new_path(); c.move_to(x - e.x_advance * align, y + size * 0.35); c.text_path(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if ow:
        c.set_source_rgb(*outline[:3]); c.set_line_width(ow); c.stroke_preserve()
    c.set_source_rgba(*(col if len(col) == 4 else tuple(col) + (1,))); c.fill()
    return e.x_advance


def item(c, o, x, y, s, sil=0.0, alpha=1.0):
    """o = dict(key, col, shape). sil = 1 -> ombre pleine."""
    if alpha <= 0.01:
        return
    if sil <= 0.001 and alpha >= 0.999:
        A.draw(c, o["key"], x, y, s, o.get("col"), o.get("shape")); return
    c.push_group(); A.draw(c, o["key"], x, y, s, o.get("col"), o.get("shape")); pat = c.pop_group()
    if sil < 0.999:
        c.set_source(pat); c.paint_with_alpha(alpha * (1 - sil))
    if sil > 0.001:
        c.push_group(); c.set_source_rgb(0.2, 0.18, 0.32); c.mask(pat); c.pop_group_to_source(); c.paint_with_alpha(alpha * sil)


# ------------------------------------------------------------------ décors
def background(theme, L):
    T = THEMES[theme]; W, H = L.W, L.H
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, L.ground)
    g.add_color_stop_rgb(0, *A.hx(T["sky"][0])[:3]); g.add_color_stop_rgb(1, *A.hx(T["sky"][1])[:3])
    c.set_source(g); c.paint()
    rnd = random.Random(7)
    if theme == "xmas":
        for _ in range(140):
            x, y = rnd.random() * W, rnd.random() * L.ground * 0.8
            c.arc(x, y, 1 + rnd.random() * 2.2, 0, 2 * math.pi); c.set_source_rgba(1, 1, 0.9, 0.5 + rnd.random() * 0.5); c.fill()
        A.draw(c, "moon", W * 0.88, H * 0.12 if L.mode == "long" else 170, 170)
    elif theme == "party":
        for _ in range(90):
            x, y = rnd.random() * W, rnd.random() * L.ground
            col = A.hx(rnd.choice(["#FFFFFF", "#FFD93B", "#7FE0FF", "#FF6FA8"]), 0.45)
            c.save(); c.translate(x, y); c.rotate(rnd.random() * 6); c.rectangle(-7, -3, 14, 6); c.set_source_rgba(*col); c.fill(); c.restore()
    elif theme == "sea":
        for k in range(9):
            x = W * (k + 0.5) / 9
            c.move_to(x - 60, 0); c.line_to(x + 40, 0); c.line_to(x + 160, L.ground); c.line_to(x + 20, L.ground); c.close_path()
            c.set_source_rgba(1, 1, 1, 0.06); c.fill()
    elif theme != "sea":
        if L.mode == "long":
            for (x, y, sz) in [(150, 300, 190), (1770, 330, 170), (1450, 60, 120), (480, 70, 110)]:
                for (dx, dy, r) in [(-0.3, 0.05, 0.22), (0.0, -0.08, 0.3), (0.3, 0.05, 0.24)]:
                    c.arc(x + dx * sz, y + dy * sz, r * sz, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.75); c.fill()
        else:
            A.draw(c, "sun", W * 0.85, 160, 200)
    # collines
    for k, col in enumerate(T["hills"]):
        y0 = L.ground - 60 + k * 70
        c.move_to(0, H)
        for i in range(0, W + 41, 40):
            c.line_to(i, y0 + math.sin(i / W * 6.3 * (1.2 + k * 0.7) + k * 2) * (28 - k * 8))
        c.line_to(W, H); c.close_path(); c.set_source_rgba(*A.hx(col)); c.fill_preserve()
        c.set_source_rgba(*INK, 0.35); c.set_line_width(4); c.stroke()
    deco = T["deco"]
    sideL, sideR = (40, W - 40)
    if deco == "farm" and L.mode == "short":
        A.draw(c, "house", 120, L.ground - 100, 220)
    elif deco == "wild" and L.mode == "short":
        A.draw(c, "tree", W - 110, L.ground - 110, 240)
    elif deco == "road":
        c.rectangle(0, L.ground + 40, W, 90); c.set_source_rgb(0.33, 0.35, 0.4); c.fill()
        c.set_source_rgb(1, 1, 1)
        for i in range(0, W, 120):
            c.rectangle(i, L.ground + 80, 60, 10); c.fill()
    elif deco == "xmas" and L.mode == "short":
        A.draw(c, "xmastree", W - 100, L.ground - 100, 240)
    elif deco == "garden":
        for k in range(7):
            A.draw(c, "flower", rnd.random() * W, L.ground + 40 + rnd.random() * 60, 90, col=rnd.choice(["#FF6FA8", "#FFD93B", "#8E5CC2", "#E8402A"]))
    elif deco == "sea":
        for k in range(10):
            x = rnd.random() * W
            c.set_line_width(14); c.set_source_rgba(*A.hx("#3FA34D"))
            c.move_to(x, L.ground + 40)
            for j in range(5):
                c.curve_to(x - 20, L.ground - j * 50, x + 20, L.ground - j * 50 - 25, x, L.ground - (j + 1) * 50)
            c.stroke()
    # tableau
    bx, by, bw, bh = L.board
    rrect(c, bx + 10, by + 16, bw, bh, 46); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
    rrect(c, bx, by, bw, bh, 46); c.set_source_rgba(1, 1, 1, 0.94); c.fill_preserve()
    c.set_source_rgba(*A.hx(T["accent"])); c.set_line_width(10); c.stroke()
    rrect(c, bx + 16, by + 16, bw - 32, bh - 32, 34); c.set_source_rgba(*A.hx(T["accent"], 0.18)); c.set_line_width(4); c.stroke()
    return surf


# ------------------------------------------------------------------ chronologie
class Quiz:
    def __init__(self, spec, mode):
        self.spec, self.mode = spec, mode
        self.L = Layout(mode)
        self.theme = spec["theme"]
        self.lines, self.sfx, self.segs = [], [], []
        self.t = 0.0
        self.CD = 5.0 if mode == "long" else 4.0
        self.build()

    def line(self, who, txt, t0):
        a = say(who, txt)
        L = dict(who=who, text=txt, t0=t0, t1=t0 + len(a) / SR, audio=a)
        self.lines.append(L)
        return L["t1"]

    def build(self):
        sp = self.spec
        t = 0.3
        # ---- intro
        seg = dict(kind="intro", t0=0.0)
        for who, txt in sp["intro"]:
            t = self.line(who, txt, t) + 0.35
        seg["t1"] = t + 0.4; self.segs.append(seg); t = seg["t1"]
        self.sfx.append((0.1, "tada"))
        n_total = sum(len(lv["rounds"]) for lv in sp["levels"])
        k = 0
        for li, lv in enumerate(sp["levels"]):
            if lv.get("title"):
                seg = dict(kind="level", t0=t, title=lv["title"], sub=lv.get("sub", ""))
                self.sfx.append((t + 0.1, "fanfare"))
                t1 = self.line(lv.get("who", "dang"), lv["say"], t + 0.5) if lv.get("say") else t + 1.8
                seg["t1"] = max(t + 2.4, t1 + 0.6); self.segs.append(seg); t = seg["t1"]
            for r in lv["rounds"]:
                k += 1
                t = self.round(r, t, k, n_total)
        seg = dict(kind="outro", t0=t)
        self.sfx.append((t + 0.1, "tada"))
        t += 0.4
        for who, txt in sp["outro"]:
            t = self.line(who, txt, t) + 0.3
        seg["t1"] = t + 1.2; self.segs.append(seg)
        self.end = seg["t1"]

    def round(self, r, t, k, n):
        seg = dict(kind="round", r=r, t0=t, num=k, n=n)
        self.sfx.append((t, "whoosh"))
        qw = r.get("qwho", "ding")
        tq = t + 0.7
        t1 = self.line(qw, r["q"], tq)
        seg["tq"] = tq
        cd0 = t1 + 0.35
        seg["cd0"], seg["cd1"] = cd0, cd0 + self.CD
        for s in range(int(self.CD)):
            self.sfx.append((cd0 + s, "tick"))
        rev = cd0 + self.CD
        seg["rev"] = rev
        self.sfx.append((rev, "reveal"))
        rw = "dang" if qw == "ding" else "ding"
        if r["type"] == "count":
            step = 0.62
            seg["step"] = step
            for i in range(r["n"]):
                self.sfx.append((rev + 0.3 + i * step, "pop"))
                self.line("ding" if i % 2 == 0 else "dang", NUMS[i + 1] + "!", rev + 0.3 + i * step)
            tr = rev + 0.4 + r["n"] * step
            seg["count_end"] = tr
            t2 = self.line(rw, r["reveal"], tr)
        else:
            t2 = self.line(rw, r["reveal"], rev + 0.45)
        seg["t1"] = t2 + 0.9
        self.segs.append(seg)
        return seg["t1"]


def count_pos(n, mode, seed):
    """Positions (ux, uy) dans [-1, 1] de n objets à compter, en rangées, légèrement décalées."""
    rnd = random.Random(seed * 31 + n)
    per = (n if n <= 5 else (n + 1) // 2) if mode == "long" else (n if n <= 3 else (3 if n <= 9 else 4))
    rows = [list(range(i, min(n, i + per))) for i in range(0, n, per)]
    out = []
    for ri, row in enumerate(rows):
        uy = 0 if len(rows) == 1 else -0.75 + 1.5 * ri / (len(rows) - 1)
        for ci, _ in enumerate(row):
            ux = 0 if len(row) == 1 else -0.85 + 1.7 * ci / (len(row) - 1)
            out.append((ux + rnd.uniform(-0.05, 0.05), uy + rnd.uniform(-0.08, 0.08)))
    return out


NUMS = ["zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]


# ------------------------------------------------------------------ rendu
class Renderer:
    def __init__(self, q):
        self.q = q; self.L = q.L
        self.bg = background(q.theme, q.L)
        self.env = {}
        n = int(q.end * FPS) + 2
        for who in ("ding", "dang"):
            e = np.zeros(n)
            for Ln in q.lines:
                if Ln["who"] not in (who, "both"):
                    continue
                a = Ln["audio"]; hop = SR // FPS
                i0 = int(Ln["t0"] * FPS)
                for j in range(len(a) // hop):
                    if i0 + j < n:
                        e[i0 + j] = max(e[i0 + j], np.sqrt(np.mean(a[j * hop:(j + 1) * hop] ** 2)))
            self.env[who] = np.clip(e / (np.percentile(e[e > 0], 90) + 1e-9 if (e > 0).any() else 1), 0, 1)
        rnd = random.Random(3)
        self.parts = [(rnd.random(), rnd.random(), 0.5 + rnd.random(), rnd.random() * 6) for _ in range(120)]
        self.blinks = {w: sorted(rnd.uniform(0, q.end) for _ in range(int(q.end / 3.5))) for w in ("ding", "dang")}

    # -------------------------------------------------- personnages
    def host(self, c, who, t):
        x, y, s, f = self.L.hosts[who]
        i = min(int(t * FPS), len(self.env[who]) - 1)
        mouth = self.env[who][i]
        st = dict(facing=f, mouth=mouth, emo="happy", armL=0.3, armR=0.3, look=f * 0.5)
        # clignements
        for b in self.blinks[who]:
            if 0 <= t - b < 0.18:
                st["blink"] = math.sin((t - b) / 0.18 * math.pi)
        # joie à chaque révélation
        bounce = 0.0
        for sg in self.q.segs:
            if sg["kind"] == "round" and 0 <= t - sg["rev"] < 1.4:
                u = (t - sg["rev"]) / 1.4
                st["armL"] = st["armR"] = 2.6 - 0.4 * math.sin(u * math.pi * 6)
                st["emo"] = "excited"
                bounce = abs(math.sin(u * math.pi * 3)) * 40 * (1 - u)
            if sg["kind"] in ("intro", "outro") and sg["t0"] <= t < sg["t1"]:
                st["armR" if f > 0 else "armL"] = 2.2 + 0.4 * math.sin(t * 7)
            if sg["kind"] == "round" and sg["cd0"] <= t < sg["cd1"]:
                st["armL"] = 0.9 + 0.1 * math.sin(t * 3); st["look"] = 0
                st["emo"] = "surprised" if who == "dang" else "happy"
        if mouth > 0.1:
            st["armR" if f > 0 else "armL"] = max(st["armR" if f > 0 else "armL"], 0.7 + 0.5 * mouth)
        st["squash"] = 0.02 * math.sin(t * 4 + (0 if who == "ding" else 2))
        D.hedgehog(c, who, x, y - bounce, s, st)

    # -------------------------------------------------- éléments
    def banner(self, c, s, a=1.0, col=None):
        L = self.L
        c.save(); c.select_font_face("Poppins", 0, 1); c.set_font_size(L.banner_fs)
        w = min(L.banner_w, c.text_extents(s).x_advance + 110); h = L.banner_fs * 1.6
        x = L.W / 2 - w / 2; y = L.banner_y - h / 2
        c.push_group()
        rrect(c, x, y + 8, w, h, h / 2); c.set_source_rgba(0, 0, 0, 0.2); c.fill()
        rrect(c, x, y, w, h, h / 2); c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.set_source_rgba(*A.hx(col or THEMES[self.q.theme]["accent"])); c.set_line_width(8); c.stroke()
        text(c, s, L.W / 2, L.banner_y, L.banner_fs, A.hx("#3A2A20"), ow=0, maxw=w - 80)
        c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

    def timer(self, c, t, sg):
        x, y, r = self.L.timer
        rem = sg["cd1"] - t
        u = 1 - (t - sg["cd0"]) / self.q.CD
        sec = int(math.ceil(rem))
        pulse = 1 + 0.12 * max(0, 1 - ((t - sg["cd0"]) % 1) / 0.25)
        c.save(); c.translate(x, y); c.scale(pulse, pulse)
        c.arc(0, 4, r + 8, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.2); c.fill()
        c.arc(0, 0, r + 8, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        col = A.hx("#3CB371") if sec > 3 else (A.hx("#FF9A1F") if sec > 1 else A.hx("#E8402A"))
        c.set_line_width(r * 0.28); c.set_source_rgba(*col)
        c.arc(0, 0, r * 0.78, -math.pi / 2, -math.pi / 2 + 2 * math.pi * max(0, u)); c.stroke()
        text(c, str(max(1, sec)), 0, 0, r * 1.05, col, ow=7)
        c.restore()

    def counter(self, c, k, n):
        x, y = self.L.counter
        c.save(); c.select_font_face("Poppins", 0, 1); c.set_font_size(40)
        s = f"{k} / {n}"; w = c.text_extents(s).x_advance + 50
        rrect(c, x - 20, y - 34, w, 68, 34); c.set_source_rgba(*A.hx(THEMES[self.q.theme]["accent"])); c.fill()
        text(c, s, x - 20 + w / 2, y, 40, (1, 1, 1), ow=0)
        c.restore()

    def word(self, c, s, t, t0, col=None):
        u = (t - t0) / 0.5
        if u <= 0:
            return
        k = back(u)
        L = self.L
        c.save(); c.translate(L.W / 2, L.word_y()); c.scale(k, k)
        text(c, s, 0, 0, 92 if L.mode == "long" else 100, col or (1, 0.84, 0.25), ow=14, maxw=L.board[2] - 120)
        c.restore()

    def card(self, c, x, y, cw, o, t, sg, i, ans, scale=1.0):
        a = sg["t0"] + 0.35 + i * 0.12
        u = back((t - a) / 0.45) if t < a + 0.45 else 1.0
        if t < a:
            return
        rev = t >= sg["rev"]
        alpha, zoom = 1.0, 1.0
        if rev:
            v = ease((t - sg["rev"]) / 0.35)
            if i == ans:
                zoom = 1 + 0.1 * v + 0.04 * math.sin((t - sg["rev"]) * 8) * max(0, 1 - (t - sg["rev"]) / 1.2)
            else:
                alpha = 1 - 0.7 * v
        bob = math.sin(t * 2.2 + i * 1.3) * 6 if not rev else 0
        c.save(); c.translate(x, y + bob); c.scale(u * zoom, u * zoom)
        c.push_group()
        h = cw
        rrect(c, -cw / 2 + 6, -h / 2 + 10, cw, h, 36); c.set_source_rgba(0, 0, 0, 0.15); c.fill()
        rrect(c, -cw / 2, -h / 2, cw, h, 36)
        c.set_source_rgba(*A.hx(CARD_BG[i % len(CARD_BG)])); c.fill_preserve()
        if rev and i == ans:
            c.set_source_rgba(*GOOD); c.set_line_width(14)
        else:
            c.set_source_rgba(*INK, 0.7); c.set_line_width(5)
        c.stroke()
        item(c, o, 0, 0, cw * 0.9 * o.get("scale", 1.0))
        if rev and i == ans:
            c.arc(cw / 2 - 20, -h / 2 + 20, 42, 0, 2 * math.pi); c.set_source_rgba(*GOOD); c.fill_preserve()
            c.set_source_rgb(1, 1, 1); c.set_line_width(6); c.stroke()
            c.set_line_width(12); c.move_to(cw / 2 - 40, -h / 2 + 20); c.line_to(cw / 2 - 25, -h / 2 + 36); c.line_to(cw / 2 + 2, -h / 2 + 2); c.stroke()
        c.pop_group_to_source(); c.paint_with_alpha(alpha)
        c.restore()

    def burst(self, c, t, t0, x, y):
        u = (t - t0)
        if not 0 <= u < 1.1:
            return
        for j in range(14):
            a = j / 14 * 2 * math.pi + t0
            d = 60 + 380 * ease(u / 0.8)
            col = A.hx(["#FFD93B", "#FF6FA8", "#7FE0FF", "#3CB371"][j % 4], 1 - u / 1.1)
            c.save(); A.star_path(c, x + math.cos(a) * d, y + math.sin(a) * d * 0.8, 20, 0.45); c.set_source_rgba(*col); c.fill(); c.restore()

    # -------------------------------------------------- manche
    def draw_round(self, c, t, sg):
        r = sg["r"]; L = self.L; bx, by, bw, bh = L.board
        ty = r["type"]
        cx, cy = bx + bw / 2, by + bh * (0.45 if L.mode == "long" else 0.47)
        big = min(bw, bh) * (0.78 if L.mode == "long" else 0.75)
        rev = t >= sg["rev"]
        app = back((t - sg["t0"] - 0.3) / 0.5) if t < sg["t0"] + 0.8 else 1.0
        if ty == "shadow":
            o = r["opts"][0]
            sil = 1 - ease((t - sg["rev"]) / 0.4) if rev else 1.0
            z = app * (1 + (0.08 * math.sin(min(1, (t - sg["rev"]) / 0.6) * math.pi) if rev else 0))
            c.save(); c.translate(cx, cy); c.scale(z, z); item(c, o, 0, 0, big, sil=sil); c.restore()
            if not rev:
                text(c, "?", bx + bw - 110, by + 130, 150, A.hx("#FFD93B"), ow=14)
        elif ty == "peek":
            o = r["opts"][0]
            px, py = r.get("peek", (0.25, -0.15))
            big *= 1.25
            r0 = big * 0.2
            rr = r0 + (big * 1.2 - r0) * ease((t - sg["rev"]) / 0.7) if rev else r0
            ox, oy = cx + px * big * (1 - (ease((t - sg["rev"]) / 0.7) if rev else 0)), cy + py * big * (1 - (ease((t - sg["rev"]) / 0.7) if rev else 0))
            # le trou de la serrure se déplace pour suivre l'objet
            c.save()
            c.arc(ox, oy, rr * app, 0, 2 * math.pi); c.clip()
            item(c, o, cx, cy, big)
            c.restore()
            c.save(); c.set_line_width(10); c.set_source_rgba(*A.hx(THEMES[self.q.theme]["accent"]))
            if not rev or rr < big:
                c.arc(ox, oy, rr * app, 0, 2 * math.pi); c.stroke()
            c.restore()
            if not rev:
                text(c, "?", bx + 110, by + bh - 150, 170, A.hx("#FFD93B"), ow=14)
        elif ty == "count":
            pos = count_pos(r["n"], L.mode, sg["num"])
            s = {1: 300, 2: 260, 3: 230, 4: 200, 5: 180, 6: 165, 7: 150, 8: 140, 9: 130, 10: 120}[r["n"]] * (big / 434) * (1.1 if L.mode == "short" else 1.25)
            for i, (ux, uy) in enumerate(pos):
                a = sg["t0"] + 0.3 + i * 0.08
                if t < a:
                    continue
                u = back((t - a) / 0.4) if t < a + 0.4 else 1.0
                x, y = cx + ux * bw * 0.42, cy + uy * bh * 0.36
                bob = math.sin(t * 2.5 + i) * 5
                c.save(); c.translate(x, y + bob); c.scale(u, u); item(c, r["opts"][0], 0, 0, s); c.restore()
                if rev:
                    ti = sg["rev"] + 0.3 + i * sg["step"]
                    if t >= ti:
                        k = back((t - ti) / 0.35)
                        c.save(); c.translate(x + s * 0.35, y - s * 0.35); c.scale(k, k)
                        c.arc(0, 0, 38, 0, 2 * math.pi); c.set_source_rgba(*GOOD); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.stroke()
                        text(c, str(i + 1), 0, 0, 46, (1, 1, 1), ow=0)
                        c.restore()
        else:
            opts = r["opts"]
            pos = L.cards(len(opts))
            for i, (o, (x, y, cw)) in enumerate(zip(opts, pos)):
                self.card(c, x, y, cw, o, t, sg, i, r["ans"])
        # mot révélé
        if rev:
            tw = sg.get("count_end", sg["rev"] + 0.3)
            self.word(c, r["word"], t, tw, A.hx(r.get("wcol", "#FFD93B")))
            if ty in ("shadow", "peek"):
                self.burst(c, t, sg["rev"], cx, cy)
            elif ty != "count":
                x, y, cw = L.cards(len(r["opts"]))[r["ans"]]
                self.burst(c, t, sg["rev"], x, y)

    # -------------------------------------------------- image complète
    def frame(self, t, surf):
        q, L = self.q, self.L
        c = cairo.Context(surf)
        c.set_source_surface(self.bg); c.paint()
        # particules (neige, bulles)
        if q.theme in ("xmas", "sea"):
            for (px, py, sz, ph) in self.parts:
                if q.theme == "xmas":
                    x = (px * L.W + math.sin(t * 0.8 + ph) * 30) % L.W; y = (py * L.H + t * 60 * sz) % L.H
                    c.arc(x, y, 3 + sz * 3, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
                else:
                    x = (px * L.W + math.sin(t + ph) * 20) % L.W; y = L.H - (py * L.H + t * 50 * sz) % L.H
                    c.arc(x, y, 4 + sz * 5, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(3); c.stroke()
        sg = next((s for s in q.segs if s["t0"] <= t < s["t1"]), q.segs[-1])
        bx, by, bw, bh = L.board
        if sg["kind"] == "round":
            self.draw_round(c, t, sg)
            # question
            a = ease((t - sg["t0"] - 0.2) / 0.3)
            self.banner(c, sg["r"]["show"], a)
            if sg["cd0"] <= t < sg["cd1"]:
                self.timer(c, t, sg)
            self.counter(c, sg["num"], sg["n"])
        elif sg["kind"] in ("intro", "outro"):
            tt = t - sg["t0"]
            k = back(tt / 0.7)
            c.save(); c.translate(bx + bw / 2, by + bh * 0.36); c.scale(k, k); c.rotate(0.03 * math.sin(t * 2))
            title = q.spec["title"] if sg["kind"] == "intro" else q.spec.get("bye", "Great job!")
            fsz = 120 if L.mode == "long" else 110
            lines = title.split("\n")
            for j, ln in enumerate(lines):
                text(c, ln, 0, (j - (len(lines) - 1) / 2) * fsz * 1.05, fsz, A.hx("#FFD93B"), ow=20, maxw=bw - 100)
            c.restore()
            # vitrine d'objets
            show = q.spec.get("showcase", [])
            for j, key in enumerate(show):
                n = len(show)
                x = bx + bw * (j + 0.5) / n
                y = by + bh * 0.74 + math.sin(t * 3 + j) * 10
                u = back((tt - 0.6 - j * 0.15) / 0.45)
                if u > 0:
                    c.save(); c.translate(x, y); c.scale(u, u)
                    item(c, dict(key=key), 0, 0, min(220, bw / n * 0.85)); c.restore()
            if sg["kind"] == "outro":
                for j in range(3):
                    self.burst(c, t, sg["t0"] + j * 0.6, bx + bw * (0.25 + 0.25 * j), by + bh * 0.4)
        elif sg["kind"] == "level":
            tt = t - sg["t0"]
            k = back(tt / 0.6)
            c.save(); c.translate(bx + bw / 2, by + bh * 0.42); c.scale(k, k); c.rotate(-0.04 + 0.02 * math.sin(t * 3))
            text(c, sg["title"], 0, 0, 170 if L.mode == "long" else 150, A.hx("#FF6FA8"), ow=22, maxw=bw - 80)
            c.restore()
            if sg["sub"]:
                text(c, sg["sub"], bx + bw / 2, by + bh * 0.68, 64, A.hx("#FFFFFF"), ow=12, maxw=bw - 100)
            for j in range(5):
                a = j / 5 * 2 * math.pi + t
                c.save(); A.star_path(c, bx + bw / 2 + math.cos(a) * bw * 0.4, by + bh * 0.42 + math.sin(a) * bh * 0.35, 30, 0.45)
                c.set_source_rgba(*A.hx("#FFD93B")); c.fill(); c.restore()
        for who in ("ding", "dang"):
            self.host(c, who, t)
        if L.mode == "short":
            # étiquette de chaîne en haut
            text(c, "Ding & Dang Quiz", L.W / 2, 150, 52, A.hx("#FFFFFF"), ow=10)

    def render(self, out, wav, t0=0.0, t1=None):
        q, L = self.q, self.L
        t1 = q.end if t1 is None else t1
        N = int((t1 - t0) * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{L.W}x{L.H}",
                              "-r", str(FPS), "-i", "-", "-ss", str(t0), "-i", wav, "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                              "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, L.W, L.H)
        for i in range(N):
            self.frame(t0 + i / FPS, surf)
            surf.flush()
            p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); p.wait()
        return p.returncode == 0


CARD_BG = ["#FFF4D6", "#E3F4FF", "#FFE6EF", "#E6F8E0"]


# ------------------------------------------------------------------ son
def _lp(x, fc):
    return sosfilt(butter(2, fc / (SR / 2), "low", output="sos"), x)


def qsfx(name, rng):
    from serie.engine import sfx
    from engine.music import glock, pluck, mtof
    tt = lambda d: np.arange(int(d * SR)) / SR
    if name == "tick":
        t = tt(0.09)
        return (np.sin(2 * np.pi * 1700 * t) * np.exp(-t / 0.012) + 0.5 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.02)) * 0.5
    if name == "reveal":
        out = np.zeros(int(1.6 * SR))
        for k, m in enumerate([72, 76, 79, 84]):
            a, b = pluck(mtof(m), 0.3) * 0.5, glock(mtof(m + 12), 0.3) * 0.25
            g = np.zeros(max(len(a), len(b))); g[:len(a)] += a; g[:len(b)] += b
            i = int(k * 0.07 * SR); out[i:i + len(g)] += g[: len(out) - i]
        return out * 0.8
    if name in ("tada", "fanfare"):
        out = np.zeros(int(2.2 * SR))
        seq = [(60, 0), (64, 0.12), (67, 0.24), (72, 0.36)] if name == "fanfare" else [(67, 0), (72, 0.15), (76, 0.15), (79, 0.15)]
        for m, dt in seq:
            for mm in (m, m + 12):
                g = pluck(mtof(mm), 0.6) * 0.45
                i = int(dt * SR); out[i:i + len(g)] += g[: len(out) - i]
        return out * 0.8
    return sfx(name, rng)


def render_audio(q, path):
    from serie.engine import music_bed
    rng = np.random.default_rng(5)
    N = int((q.end + 1) * SR)
    dia = np.zeros(N); fx = np.zeros(N)
    for L in q.lines:
        i = int(L["t0"] * SR); a = L["audio"]
        dia[i:i + len(a)] += a[: N - i] * 0.9
    for (t, name) in q.sfx:
        s = qsfx(name, rng); i = int(t * SR); fx[i:i + len(s)] += s[: N - i] * (0.35 if name == "tick" else 0.45)
    mus = music_bed(THEMES[q.theme]["mood"], q.end + 0.5, rng)[:N]
    mus = np.pad(mus, (0, N - len(mus)))
    f = int(1.0 * SR); mus[:f] *= np.linspace(0, 1, f); e = int(q.end * SR); mus[e - f:e] *= np.linspace(1, 0, f); mus[e:] = 0
    # musique plus douce pendant le compte à rebours
    gain = np.ones(N)
    for sg in q.segs:
        if sg["kind"] == "round":
            i, j = int(sg["cd0"] * SR), int(sg["cd1"] * SR)
            gain[i:j] = 0.55
    gain = _lp(gain, 3)
    ir = rng.standard_normal(int(0.4 * SR)) * np.exp(-np.arange(int(0.4 * SR)) / SR / 0.08)
    ir /= np.sqrt((ir ** 2).sum())
    dia = dia + 0.06 * fftconvolve(dia, ir)[:N]
    env = _lp(np.abs(dia), 4)
    duck = 1 - 0.6 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)
    mix = dia + mus * duck * gain * 0.9 + fx
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.9
    sf.write(path, np.stack([mix, mix], 1), SR, subtype="PCM_16")
