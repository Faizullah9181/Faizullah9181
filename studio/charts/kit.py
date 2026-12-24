"""Small SVG kit, standard library only. Text is drawn as outlines, so the files need no fonts.
glyphs.json holds outlines of Geist and Geist Mono, SIL Open Font License 1.1, see LICENSES."""
import json
from html import escape as _esc
from pathlib import Path
from tokens import T
escape = lambda t: _esc(t, quote=False)
HERE = Path(__file__).resolve().parent
FACES = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))
def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s

def width(s, face, size, track=0):
    F = FACES[face]
    return (sum(F["g"][c][0] + F["k"].get(s[i:i + 2], 0) for i, c in enumerate(s))) * size / F["upm"] + track * size * max(0, len(s) - 1)

CSS = ("@keyframes f{from{opacity:0}}@keyframes u{from{opacity:0;transform:translateY(6px)}}@keyframes w{from{transform:scaleX(0)}}"
       "@keyframes z{from{opacity:0;transform:scale(.97)}}"
       ".f{animation:f .3s ease-out both}.u{animation:u .4s cubic-bezier(.2,.7,.2,1) both}.w{animation:w .6s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box;transform-origin:0 50%}"
       ".z{animation:z .4s ease-out both;transform-box:fill-box;transform-origin:50% 50%}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

class Svg:
    def __init__(s, w, h, title, desc, card=True, r=6):
        s.w, s.h, s.title, s.desc = w, h, title, desc
        s.b, s.defs, s.used, s.boxes, s.uid = [], [], {}, [], 0; s.misfit = []
        if card: s.card(0, 0, w, h, r)
    def card(s, x, y, w, h, r=6): s.rect(x + .5, y + .5, w - 1, h - 1, "surface", r=r, extra=f' stroke="{T["border"]}"')
    def add(s, x): s.b.append(x)
    def c(s, k): return T[k] if k in T else k
    def id(s, p="c"): s.uid += 1; return f"{p}{s.uid}"
    @staticmethod
    def an(cls, delay=0): return f' class="{cls}"' + (f' style="animation-delay:{n(delay)}s"' if delay else "")
    def text(s, x, y, t, face="r", size=13, fill="ink1", anchor="start", track=0, extra=""):
        F = FACES[face]; w = width(t, face, size, track); k = size / F["upm"]
        x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0); pen, out = 0, []
        for i, c in enumerate(t):
            adv, d = F["g"][c]
            if d:
                gid = s.used.setdefault((face, c), f"g{len(s.used)}"); out.append(f'<use href="#{gid}" x="{round(pen)}"/>')
            pen += adv + F["k"].get(t[i:i + 2], 0) + track * F["upm"]
        body = "".join(out); tr = f'transform="translate({n(x0)} {n(y)}) scale({k:.5f} {-k:.5f})"'
        s.add(f'<g fill="{s.c(fill)}" {tr}{extra}>{body}</g>'); s.boxes.append((x0, y - F["cap"] * k, x0 + w, y + .2 * size, t, size)); return w
    def rect(s, x, y, w, h, fill, r=0, extra=""):
        s.add(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{n(r)}"' if r else "") + f' fill="{s.c(fill)}"{extra}/>')
    def ink(s, x, y, w, h, fill, r=2, extra="", sw=2):
        """A flat inked mark: the outline is drawn inside the box, so sizes stay exact."""
        s.rect(x + sw / 2, y + sw / 2, max(.1, w - sw), max(.1, h - sw), fill, r, f' stroke="{T["ink"]}" stroke-width="{sw}"{extra}')
    def path(s, d, fill="none", stroke=None, sw=1, extra=""):
        s.add(f'<path d="{d}" fill="{s.c(fill)}"' + (f' stroke="{s.c(stroke)}" stroke-width="{sw}"' if stroke else "") + extra + "/>")
    def poly(s, pts, fill, extra=""): s.path("M" + "L".join(f"{n(a)} {n(b)}" for a, b in pts) + "Z", fill, extra=extra)
    def clip(s, inner): i = s.id(); s.defs.append(f'<clipPath id="{i}">{inner}</clipPath>'); return i
    def check(s):
        bad, B = [f"does not fit its cell: {m!r}" for m in s.misfit], s.boxes
        for i, a in enumerate(B):
            if a[0] < 8 or a[2] > s.w - 8 or a[1] < 8 or a[3] > s.h - 4: bad.append(f"edge: {a[4]!r}")
            for b in B[i + 1:]:
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]: bad.append(f"overlap: {a[4]!r} / {b[4]!r}")
        return bad
    def render(s):
        g = "".join(f'<path id="{i}" d="{FACES[f]["g"][c][1]}"/>' for (f, c), i in s.used.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(s.w)} {n(s.h)}" width="{n(s.w)}" height="{n(s.h)}" role="img" aria-labelledby="t d">'
                f'<title id="t">{escape(s.title)}</title><desc id="d">{escape(s.desc)}</desc><style>{CSS}</style><defs>{g}{"".join(s.defs)}</defs>' + "\n".join(s.b) + "</svg>\n")
