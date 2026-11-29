"""python3 -m quiz.build <module épisodes> <id> [check t1 t2 ...|render]
Exemple : python3 -m quiz.build quiz.month e01 check 3 20"""
import importlib, sys, os, cairo
from .engine import Quiz, Renderer, render_audio


def make(spec, mode, out, check=None):
    q = Quiz(spec, mode)
    r = Renderer(q)
    if check is not None:
        for t in check:
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, q.L.W, q.L.H)
            r.frame(t, surf); surf.write_to_png(f"/tmp/q/chk_{mode}_{t:.1f}.png")
        return q
    os.makedirs(os.path.dirname(out), exist_ok=True)
    wav = out[:-4] + ".wav"
    render_audio(q, wav)
    ok = r.render(out, wav)
    os.remove(wav)
    return q if ok else None


if __name__ == "__main__":
    mod = importlib.import_module(sys.argv[1])
    spec, mode, out = mod.get(sys.argv[2])
    if sys.argv[3] == "check":
        q = make(spec, mode, out, [float(x) for x in sys.argv[4:]])
        print("durée", round(q.end, 1))
        for s in q.segs:
            print(s["kind"], round(s["t0"], 1), round(s["t1"], 1), s.get("r", {}).get("show", s.get("title", "")))
    else:
        q = make(spec, mode, out)
        print("ok" if q else "ÉCHEC", out, round(q.end, 1) if q else "")
