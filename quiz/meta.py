"""Métadonnées YouTube + miniatures des quiz du mois : python3 -m quiz.meta e01 s01 ..."""
import json, math, os, sys, cairo
from serie import draw as D
from . import art as A
from .engine import Quiz, Layout, background, text, item, THEMES, rrect
from . import month as M

CH = "Ding Dang Nursery Rhymes"
CREDIT = ("Original quiz, drawings, animation and music by Ding Dang Nursery Rhymes. "
          "Voices: AI synthetic voices (Kokoro TTS).")
TAGS = ["kids quiz", "quiz for kids", "toddler learning", "preschool learning", "guess the animal", "learning videos for toddlers",
        "kindergarten", "educational videos for kids", "ding and dang"]


def mmss(t):
    t = int(t); return f"{t // 60}:{t % 60:02d}"


def thumb(i, path):
    e = M.EPS[i]
    L = Layout("long")
    W, H = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    bg = background(e["theme"], L)
    c.save(); c.scale(W / 1920, H / 1080); c.set_source_surface(bg); c.paint(); c.restore()
    c.set_source_rgba(1, 1, 1, 0.35); c.paint()
    # objets : un en ombre avec « ? », deux en couleur
    keys = [k for k in e["show"] if not k.startswith("shape:")]
    if keys:
        item(c, dict(key=keys[0]), 430, 470, 380, sil=1.0)
        text(c, "?", 620, 400, 150, A.hx("#FFD93B"), ow=16)
        if len(keys) > 1:
            item(c, dict(key=keys[1]), 840, 480, 300)
    else:
        for j, (s, col) in enumerate([("circle", "#E8402A"), ("triangle", "#3D8BEB"), ("square", "#FFD93B"), ("star", "#4CAF50")]):
            A.draw(c, "shape", 330 + j * 210, 470, 190, col, s)
    D.hedgehog(c, "ding", 120, 715, 250, dict(facing=1, emo="excited", armL=2.5, armR=2.5, mouth=0.6))
    D.hedgehog(c, "dang", 1170, 715, 240, dict(facing=-1, emo="excited", armL=2.5, armR=2.5, mouth=0.6))
    lines = e["title"].upper().split("\n")
    for j, ln in enumerate(lines):
        c.save(); c.translate(W / 2, 95 + j * 112); c.rotate(-0.03)
        text(c, ln, 0, 0, 108, A.hx("#FFD93B") if j == 0 else A.hx("#FFFFFF"), ow=22, maxw=1180)
        c.restore()
    # pastille QUIZ
    c.save(); c.translate(1150, 640); c.rotate(-0.12)
    rrect(c, -110, -48, 220, 96, 48); c.set_source_rgba(*A.hx("#E8402A")); c.fill_preserve(); c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.stroke()
    text(c, "QUIZ", 0, 0, 64, (1, 1, 1), ow=0)
    c.restore()
    surf.write_to_png("/tmp/q/thumb.png")
    from PIL import Image
    Image.open("/tmp/q/thumb.png").convert("RGB").save(path, quality=90)


def meta(ident):
    spec, mode, out = M.get(ident)
    q = Quiz(spec, mode)
    d = os.path.dirname(out)
    if mode == "long":
        i = int(ident[1:]) - 1; e = M.EPS[i]
        ch = ["0:00 Hello from Ding & Dang!"]
        names = {"LEVEL 1": "Level 1 – Easy peasy", "LEVEL 2": "Level 2 – A little trickier", "LEVEL 3": "Level 3 – Super tricky"}
        for s in q.segs:
            if s["kind"] == "level":
                ch.append(f"{mmss(s['t0'])} {names[s['title']]}")
            if s["kind"] == "outro":
                ch.append(f"{mmss(s['t0'])} Bye bye!")
        desc = (f"{e['t']} {e['emoji']} Join Ding and Dang, two cheerful little hedgehogs, for a fun quiz for toddlers and preschoolers! "
                "Look, listen and shout your answer before the timer runs out!\n\n"
                "In this video, kids practice:\n" + "\n".join("✔ " + x for x in e["learn"]) +
                "\n\nChapters:\n" + "\n".join(ch) +
                "\n\nPerfect for children aged 2 to 6, at home or in the classroom. A new quiz every Monday, Wednesday and Friday!\n\n"
                + CREDIT + "\n\n#kidsquiz #toddlerlearning #preschool")
        thumb(i, f"{d}/miniature.jpg")
        m = dict(file=out, title=(f"{e['t']} {e['emoji']} for Kids & Toddlers | Ding & Dang" if "Quiz" in e["t"] else f"{e['t']} {e['emoji']} Fun Quiz for Kids | Ding & Dang"), description=desc,
                 tags=TAGS + [e["t"].lower().rstrip("!")], lang="en", kind="long", date=e["date"], time="17:00", channel=CH,
                 thumbnail=f"{d}/miniature.jpg", duration=round(q.end, 1))
    else:
        i = int(ident[1:]) - 1; title, emo, theme, _ = M.SH[i]
        qs = " / ".join(r["show"] for r in spec["levels"][0]["rounds"])
        desc = (f"{title} {emo} A quick 3-question quiz for toddlers and preschoolers with Ding and Dang! How many did you get?\n\n"
                f"{qs}\n\n" + CREDIT + "\n\n#shorts #kidsquiz #toddlerlearning #preschool")
        m = dict(file=out, title=f"{title} {emo} Quiz for Kids #shorts", description=desc, tags=TAGS, lang="en", kind="short",
                 date=M.short_date(i), time="11:00", channel=CH, duration=round(q.end, 1))
    json.dump(m, open(f"{d}/meta.json", "w"), ensure_ascii=False, indent=1)
    return m


if __name__ == "__main__":
    for ident in sys.argv[1:]:
        m = meta(ident)
        print(ident, m["date"], m["time"], m["duration"], m["title"])
