"""One drawing per product: what goes in, what happens, what comes out. All drawn here from paths, no images.
A drawing works in its own box, about 380 x 190 units; Pen places it on the figure. Words inside a drawing are set at figure size, never scaled."""
from kit import n
from tokens import T
INK = T["ink"]

class Pen:
    """Shapes in local units, grouped under one transform. Every shape gets the set's ink line unless sw=0."""
    def __init__(p, s, x, y, k=1): p.s, p.x, p.y, p.k, p.b = s, x, y, k, []
    def flush(p):
        if p.b: p.s.add(f'<g transform="translate({n(p.x)} {n(p.y)}) scale({p.k:.3f})" stroke-linejoin="round" stroke-linecap="round">' + "".join(p.b) + "</g>"); p.b = []
    def raw(p, x): p.b.append(x)
    def path(p, d, fill="none", sw=2.5, stroke=INK, extra=""): p.raw(f'<path d="{d}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(sw)}"' if sw else "") + extra + "/>")
    def box(p, x, y, w, h, fill, r=3, sw=2.5, stroke=INK, extra=""): p.raw(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(sw)}"' if sw else "") + extra + "/>")
    def disc(p, x, y, r, fill, sw=2.5, stroke=INK, ry=None, extra=""): p.raw(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(r)}" ry="{n(ry or r)}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(sw)}"' if sw else "") + extra + "/>")
    def line(p, d, c, sw=3, under=True, extra=""):
        """A cable: a coloured line on an ink line."""
        if under: p.path(d, sw=sw + 4)
        p.path(d, sw=sw, stroke=c, extra=extra)
    def text(p, x, y, t, face="s", size=14, fill="on", anchor="start", track=0): p.flush(); return p.s.text(p.x + x * p.k, p.y + y * p.k, t, face, size, fill, anchor, track)
    def arrow(p, x, y, w=26, fill="#ffffff", h=22): a = h * .5; p.path(f"M{n(x)} {n(y - h * .2)}h{n(w - a)}v{n(-h * .3)}l{n(a)} {n(h * .5)}l{n(-a)} {n(h * .5)}v{n(-h * .3)}h{n(a - w)}z", fill)

def bot(p, x, y, w, c, shade, brow=0, look=0, mouth="", eye="#ffffff"):
    """An agent. x, y is the middle of the head; brow = 1 is cross, look moves the eyes sideways."""
    h = w * .78; p.path(f"M{n(x)} {n(y - h / 2)}v{n(-w * .2)}", sw=3); p.disc(x, y - h / 2 - w * .24, w * .085, T["gold"])
    for q in (-1, 1): p.box(x + q * (w / 2 + w * .02) - w * .06, y - h * .17, w * .12, h * .36, shade, 2)
    p.box(x - w / 2, y - h / 2, w, h, c, w * .2, 0); p.path(f"M{n(x - w / 2)} {n(y + h * .16)}H{n(x + w / 2)}V{n(y + h / 2 - w * .2)}q0 {n(w * .2)} {n(-w * .2)} {n(w * .2)}h{n(-w * .6)}q{n(-w * .2)} 0 {n(-w * .2)} {n(-w * .2)}z", shade, 0)
    p.box(x - w / 2, y - h / 2, w, h, "none", w * .2); vy, vh = y - h * .3, h * .46; p.box(x - w * .37, vy, w * .74, vh, T["night"], w * .1)
    for q in (-1, 1):
        ex = x + q * w * .17 + look * w * .07; ey = vy + vh * .52; p.box(ex - w * .055, ey - h * .12, w * .11, h * .24, eye, w * .05, 0)
        if brow: p.path(f"M{n(ex - w * .1)} {n(ey - h * .1 + q * -h * .07)}L{n(ex + w * .1)} {n(ey - h * .1 + q * h * -.07 * -1 * -1)}", sw=0)
        if brow: a, b = (-.17, -.02) if q < 0 else (-.02, -.17); p.path(f"M{n(ex - w * .1)} {n(ey + a * h)}L{n(ex + w * .1)} {n(ey + b * h)}L{n(ex + w * .1)} {n(ey - .2 * h)}H{n(ex - w * .1)}z", T["night"], 0)
    if mouth == "open": p.path(f"M{n(x - w * .13)} {n(y + h * .25)}h{n(w * .26)}l{n(-w * .04)} {n(h * .16)}h{n(-w * .18)}z", INK, 1.5)
    elif mouth: p.path(f"M{n(x - w * .12)} {n(y + h * .3)}q{n(w * .12)} {n(h * .12)} {n(w * .24)} 0", sw=2.5)

def server(p, x, y, w, h, c, lamp="#ffffff"):
    p.box(x, y, w, h, c, 2)
    for k in range(1, 3): p.path(f"M{n(x)} {n(y + h * k / 3)}h{n(w)}", sw=2)
    for k in range(3): p.disc(x + 7, y + h * (k + .5) / 3, 1.8, lamp, 0); p.path(f"M{n(x + 13)} {n(y + h * (k + .5) / 3)}h{n(w - 19)}", sw=1.8)
def drum(p, x, y, w, h, c, top):
    e = w * .2; p.path(f"M{n(x)} {n(y + e)}v{n(h - 2 * e)}a{n(w / 2)} {n(e)} 0 0 0 {n(w)} 0v{n(2 * e - h)}", c); p.disc(x + w / 2, y + e, w / 2, top, ry=e)
def bucket(p, x, y, w, h, c, top): p.path(f"M{n(x)} {n(y + 5)}l{n(w * .14)} {n(h - 7)}q{n(w * .36)} 6 {n(w * .72)} 0l{n(w * .14)} {n(7 - h)}", c); p.disc(x + w / 2, y + 5, w / 2, top, ry=5)

# ------------------------------------------------------------------ Gigan: a broken cloud in a glass case, an agent with its arm inside, and the replay bar
def gigan(p, s, ph):
    p.path("M8 42h44l16 16v72h-60z", T["paper"]); p.path("M52 42v16h16z", T["steel"])
    for k, w in enumerate((30, 42, 24, 36)): p.path(f"M17 {72 + k * 12}h{w}", sw=3.6, stroke=T["violet"][1] if k in (0, 3) else "#8a7a9c")
    p.text(38, 153, "Terraform", "s", 14, anchor="middle"); p.arrow(74, 88, 30)
    p.box(110, 4, 206, 136, T["night"], 8, 3); p.box(118, 12, 190, 120, "none", 4, 1.6, "#6f64c4", ' stroke-dasharray="5 5"')
    p.line("M150 50H206M232 50H276V96M150 62V100H206", "#7fe6d8", 3, False); server(p, 131, 30, 38, 42, T["teal"][0]); drum(p, 260, 82, 34, 40, T["violet"][0], T["steel"]); bucket(p, 134, 88, 36, 34, T["grass"][0], "#d8f7c8"); p.box(200, 100, 34, 22, T["pink"][0], 2); p.path("M207 111h20", sw=3)
    p.path("M229 20l7 14 16-8-5 17 18 2-14 11 12 13-17-1 1 17-14-9-8 15-7-15-15 8 3-17-18-1 13-12-12-13 18 0-2-18 14 10z", T["gold"], 2.2); server(p, 211, 40, 36, 40, T["fault"])
    p.path("M131 6l-18 30v26L149 6zM166 6l-53 88v10L174 6z", "#ffffff", 0, extra=' opacity=".13"')
    p.path("M334 90h44l8 50h-60z", T["steel"]); bot(p, 356, 58, 62, "#ffffff", T["steel"], look=-1, mouth="smile", eye=T["gold"])
    p.line("M340 112Q300 134 262 78", "#ffffff", 8); p.path("M246 60l5 11 11-2 3-11q9 10 1 19-9 8-18 1-8-8-2-18z", T["steel"], 2.4)
    p.box(110, 154, 206, 26, "#ffffff", 13); p.path("M133.500 163.500a7 7 0 1 1-4-3.500", sw=3); p.path("M127 154.500l7 6-8 4z", INK, 1)
    p.path("M150 167H300", sw=5, stroke=T["steel"]); p.path("M150 167H262", sw=5, stroke=T["violet"][1]); p.path("M196 159l8 8-8 8-8-8z", T["fault"], 2); p.disc(262, 167, 9, T["grass"][0], 2.2); p.path("M258 167l3 3.500 5.500-6", sw=2.4)
    p.text(326, 172, "replay", "s", 14)

# ------------------------------------------------------------------ F433: a pitch, and pundits who disagree
def f433(p, s, ph):
    p.path("M170 26V64", sw=3, stroke="#ffffff"); p.disc(170, 112, 48, "none", 3, "#ffffff")
    p.path("M20 6h98q12 0 12 12v40q0 12-12 12H88L76 90 68 70H20Q8 70 8 58V18Q8 6 20 6z", "#ffffff"); p.text(69, 51, "2–1", "x", 34, anchor="middle", track=-.04)
    p.path("M202 26l26 0 6-20 20 14 20-20 10 20 26-12 0 20 28 0-14 18 24 14-26 6 8 20-26-6-6 16-18-10-28 24 2-26-26 8 2-18-26-4 16-14-20-12z", T["fault"]); p.text(268, 58, "0–3", "x", 34, "#ffffff", "middle", -.04)
    bot(p, 62, 142, 78, T["violet"][0], T["violet"][1], 1, 1, "open", T["gold"]); bot(p, 286, 146, 78, T["peach"][0], T["peach"][1], 1, -1, "open"); bot(p, 172, 164, 50, T["steel"], "#9c95cf", 0, 1, "smile")
    p.disc(170, 104, 21, "#ffffff"); p.path("M170 95l9 6.500-3.500 10.500h-11L161 101.500z", INK, 1); p.path("M170 95V84M179 101.500l10-3M175.500 112l6 9M164.500 112l-6 9M161 101.500l-10-3", sw=2)

# ------------------------------------------------------------------ Kachua (tortoise in Hindi): code on one side, the diagram on its back
def kachua(p, s, ph):
    hi = T["violet"][0]
    p.box(4, 2, 334, 182, "#efe9ff", 7, 3); p.path("M5.500 24V9q0-5.500 5.500-5.500H331q5.500 0 5.500 5.500V24z", T["steel"], 0); p.path("M4 24H338", sw=2.5)
    for k, c in enumerate((T["fault"], T["gold"], T["grass"][1])): p.disc(18 + k * 14, 13.500, 4.2, c, 1.8)
    p.path("M5.500 25.500H112V182.500H11q-5.500 0-5.500-5.500z", T["night"], 0); p.path("M112 24V184", sw=2.5)
    for k, (x, w, c) in enumerate(((14, 44, hi), (24, 62, T["teal"][0]), (24, 40, T["peach"][0]), (14, 10, hi), (14, 56, hi), (24, 34, T["teal"][0]), (34, 54, T["peach"][0]), (24, 48, T["teal"][0]), (14, 10, hi))): p.path(f"M{x} {42 + k * 16}h{w}", sw=5, stroke=c)
    g, gd = T["teal"]
    p.path("M148 148h34v22q0 8-8 8h-18q-8 0-8-8zM258 148h34v22q0 8-8 8h-18q-8 0-8-8z", gd); p.path("M136 146q-12 4-18 14 14 2 24-4z", gd)
    p.path("M296 144q22 6 30-14 2-26 26-27 22 1 21 23-2 28-38 34-22 2-39-4z", g); p.disc(357, 118, 4.500, "#ffffff", 0); p.disc(358, 118, 2.6, INK, 0); p.path("M354 134q8 1 13-4", sw=2.2)
    p.path("M130 150C130 80 166 38 216 38S304 80 304 150Q216 166 130 150z", "#2a2163", 3)
    p.line("M174 122L216 70M174 122H258", "#7fe6d8", 3.5, False); p.line("M216 70L258 122", T["gold"], 5, False)
    hx = lambda x, y, r, c: p.path(f"M{n(x)} {n(y - r)}l{n(r * .87)} {n(r / 2)}v{n(r)}l{n(-r * .87)} {n(r / 2)}l{n(-r * .87)} {n(-r / 2)}v{n(-r)}z", c)
    hx(216, 70, 21, T["gold"]); hx(170, 122, 20, T["pink"][0]); hx(216, 126, 18, T["grass"][0]); hx(262, 122, 20, T["peach"][0])
    p.path("M219 58l-9 14h6l-3 11 10-14h-6z", INK, 0); drum(p, 253, 111, 18, 22, "#ffffff", "#ffffff"); p.box(161, 120, 18, 13, "#ffffff", 2, 2); p.path("M165 119v-4a5 5 0 0 1 10 0v4", sw=2.2); p.path("M208 122h16M208 130h16", sw=3)
    p.path("M228 78l5 26 7-7 8 10 7-6-8-9 9-4z", "#ffffff", 2.4)

# ------------------------------------------------------------------ Jev eSketcher: a sketch, one part selected, and the paint a model picks for it
def esketcher(p, s, ph):
    pen = "#6b5f7d"; body = "M54 84C80 42 146 34 190 62 204 71 212 80 218 84 204 104 176 122 136 122 98 122 70 108 54 84z"
    p.path("M8 8L262 2 266 150 12 156z", T["paper"], 3)
    p.path("M218 84C228 66 240 50 254 40 248 64 246 90 254 128 238 116 228 98 218 84M120 45C134 22 158 16 180 20 172 34 172 46 176 54M112 120C110 136 98 144 82 148 84 134 88 124 92 116M160 118C164 132 174 140 188 140 186 126 182 118 178 112", "none", 2.2, pen)
    p.path("M226 80l18-20M228 88l16 22M134 38l24-12M94 138l8-16", "none", 1.6, pen); p.path("M24 136q12-8 24 0t24 0M200 138q10-7 20 0t20 0M22 34q10-7 20 0", "none", 1.8, pen)
    c = s.id(); s.defs.append(f'<clipPath id="{c}"><path d="{body}"/></clipPath>')
    p.raw(f'<g clip-path="url(#{c})">'); p.path(body, "#fff8ec", 0); p.path("M40 30h96q-16 26 4 44t-10 60H40z", T["fault"], 0); p.path("M150 30q24 20 14 44 22 10 34-6 18-20-4-44zM150 128q4-22 24-20t24 20z", T["fault"], 0)
    p.path("M40 104q50 22 100 10t80-24v50H40z", "#c22f55", 0, extra=' opacity=".55"'); p.path("M66 68q18-18 40-24M176 58q12 6 20 14", sw=5, stroke="#ff9a8f")
    for x, y in ((106, 66), (124, 78), (106, 92), (142, 94), (124, 106), (160, 80), (178, 92), (160, 106)): p.path(f"M{x} {y}q9 8 0 16", sw=2.2, stroke="#7d1d45")
    p.raw("</g>"); p.path(body, "none", 2.8); p.path("M92 58q12 24 0 50", sw=2.5); p.disc(76, 76, 5, "#ffffff", 2.2); p.disc(75, 76, 2.2, INK, 0)
    p.path("M44 30H226V130H44z", "none", 2.6, T["violet"][1], ' stroke-dasharray="7 5"')
    for x, y in ((44, 30), (226, 30), (44, 130), (226, 130)): p.box(x - 5, y - 5, 10, 10, "#ffffff", 1, 2.4)
    p.box(292, 6, 92, 140, T["night"], 6, 3)
    for k, (c1, w) in enumerate(((T["fault"], 42), (T["teal"][0], 22), (T["violet"][0], 12), (T["gold"], 7))):
        y = 17 + k * 32; p.box(300, y, 24, 22, c1, 2, 2.2); q = ("M304 34l12-14M311 36l11-13", f"M303 {y + 8}q5-5 10 0t10 0M303 {y + 15}q5-5 10 0t10 0", f"M307 {y + 7}h.1M315 {y + 7}h.1M311 {y + 14}h.1M319 {y + 14}h.1", f"M312 {y + 3}V{y + 19}M306 {y + 3}V{y + 19}M318 {y + 3}V{y + 19}")[k]
        p.path(q, sw=2.4 if k != 2 else 3.4, stroke="#ffffff" if k == 0 else INK); p.box(332, y + 5, w, 12, "#ffffff" if not k else "#6f64c4", 1, 0)
    p.path("M296 28C268 20 254 34 236 56", sw=9); p.path("M296 28C268 20 254 34 240 50", sw=4.5, stroke=T["fault"]); p.path("M228 68l2-22 17 11z", T["fault"], 2.4)
    p.text(136, 176, "sketch", "s", 14, anchor="middle"); p.text(338, 168, "model", "s", 14, anchor="middle")

# ------------------------------------------------------------------ codestash: three choices wired into one agent, seated in a starter board
def codestash(p, s, ph):
    X = (6, 92, 178); pick = (1, 0, 2); w, h = 72, 36; Y = lambda r: 24 + r * 46
    for c, lab in enumerate(("provider", "framework", "pattern")): p.text(X[c] + w / 2, 12, lab, "s", 14, anchor="middle", track=-.02)
    for c in range(3):
        for r in range(3): p.box(X[c], Y(r), w, h, "#ffffff" if pick[c] == r else T["Delivery"][1], 4)
    y = [Y(r) + h / 2 for r in pick]; p.line(f"M{X[0] + w} {y[0]}h7V{y[1]}h7M{X[1] + w} {y[1]}h7V{y[2]}h7M{X[2] + w} {y[2]}h12V70h14", T["gold"], 5)
    def at(c, r, d): p.path(f"M{n(X[c] + w / 2)} {n(Y(r) + h / 2)}" + d, "none", 3, INK if pick[c] == r else "#ffb3d8")
    at(0, 0, "m-9 7l9-15 9 15z"); at(0, 1, "m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0"); at(0, 2, "m-8-8h16v16h-16z")
    at(1, 0, "m-9-7l-8 7 8 7m18-14l8 7-8 7m-6-17l-6 20"); at(1, 1, "m-14 0h28m-20-7v14m12-14v14"); at(1, 2, "m-14-7h28m-28 7h18m-18 7h24")
    at(2, 0, "m-16 0h32m-6-6l6 6-6 6"); at(2, 1, "m0-10v8m-14 11v-7h28v7m-14-7v7"); at(2, 2, "m9-6a10 9 0 1 0 2 9m-2-15v7h-8")
    p.path("M268 130h124v30H268z", T["night"], 3); p.path("M284 130v-9M299 130v-9M314 130v-9M328 130v-9M342 130v-9M356 130v-9M374 130v-9", sw=5, stroke=T["gold"])
    p.box(280, 16, 100, 106, T["peach"][0], 8, 0); p.path("M280 98h100v16q0 8-8 8h-84q-8 0-8-8z", T["peach"][1], 0); p.box(280, 16, 100, 106, "none", 8, 3); bot(p, 330, 74, 64, "#ffffff", T["steel"], mouth="smile", eye=T["gold"])
    p.text(330, 150, "FastAPI, React", "s", 14, "#ffffff", "middle", -.01)

# ------------------------------------------------------------------ CloudCost Analyzer: four clouds rain into a bar chart
def cloudcost(p, s, ph):
    names = ("AWS", "Azure", "GCP", "DigitalOcean"); hgt = (62, 38, 50, 24); col = (T["peach"][0], T["violet"][0], T["pink"][0], T["gold"]); B = 168
    p.box(8, 0, 354, 28, "#ffffff", 14); p.text(24, 19, "What did I spend this month?", "s", 14); p.disc(346, 14, 9, T["night"], 0); p.path("M342 14h8m-3.500-3.500l3.500 3.500-3.500 3.500", sw=2, stroke="#ffffff")
    for k in range(4):
        x = 4 + k * 91; y = 35 + (k % 2) * 5
        for q, d in enumerate((14, 30, 46, 62)): p.path(f"M{x + d + 4} {y + 41 + (q % 2) * 4}l-5 {max(3, B - hgt[k] - y - 52)}", sw=3.4, stroke="#ffffff", extra=' stroke-dasharray="11 8"')
        p.box(x + 12, B - hgt[k], 54, hgt[k], col[k], 2, 3)
        cl = f"M{x + 16} {y + 36}q-15-1-14-14 2-11 15-11 4-15 21-14 15 1 18 12 17-3 20 11 1 15-15 16z"
        p.path(cl, "#ffffff", 0); p.path(f"M{x + 16} {y + 36}q-13-1-14-12 14 8 28 3 14 6 28 1 12 3 18-5-1 12-15 13z", T["steel"], 0); p.path(cl, "none", 3)
        p.text(x + 39, B + 18, names[k], "s", 14, anchor="middle", track=-.02)
    p.path(f"M2 {B}H366", sw=3.5)

# ------------------------------------------------------------------ products that add themselves: a drawing by kind of work, varied by the repository's own number
def terminal(p, s, ph, v):
    p.box(14, 4, 300, 172, T["night"], 8, 3); p.path("M15.500 30V12q0-6.500 6.500-6.500H306q6.500 0 6.500 6.500V30z", T["steel"], 0); p.path("M14 30H314", sw=2.5)
    for k, c in enumerate((T["fault"], T["gold"], T["grass"][1])): p.disc(30 + k * 15, 17.500, 4.4, c, 1.8)
    p.path("M32 48l10 9-10 9M50 67h14", sw=4.5, stroke=T["gold"]); p.path(f"M74 58h{70 + v.r(0, 60)}", sw=6, stroke="#ffffff")
    for k in range(3):
        y = 86 + k * 21; p.disc(38, y, 7, v.c[k], 0); p.path(f"M34.500 {y}l2.500 3 4.500-5.500", sw=2, stroke=INK); p.path(f"M54 {y}h{50 + v.r(k + 1, 90)}", sw=5, stroke="#8f86d8")
    p.path("M34 156H292", sw=12, stroke="#3a3180"); p.path(f"M34 156H{150 + v.r(5, 90)}", sw=12, stroke=v.c[0])
    p.path("M296 74h62q8 0 8 8v62q0 8-8 8h-62q-8 0-8-8V82q0-8 8-8z", v.c[1], 3); p.path("M313 98l-12 15 12 15M341 98l12 15-12 15M331 94l-8 38", sw=4)
def web(p, s, ph, v):
    p.box(10, 2, 300, 176, "#ffffff", 8, 3); p.path("M11.500 28V10q0-6.500 6.500-6.500H302q6.500 0 6.500 6.500V28z", T["steel"], 0); p.path("M10 28H310", sw=2.5)
    for k, c in enumerate((T["fault"], T["gold"], T["grass"][1])): p.disc(26 + k * 15, 15.500, 4.4, c, 1.8)
    p.box(24, 42, 130, 72, v.c[0], 4); p.path("M25.500 104l34-32 24 22 20-16 49 26v5q0 3.500-3.500 3.500H29q-3.500 0-3.500-3.500z", v.c[1], 2.2); p.disc(128, 60, 8, T["gold"], 2.2)
    p.path(f"M172 52h{80 + v.r(0, 36)}", sw=8, stroke=T["night"]); p.path(f"M172 70h{100 + v.r(1, 20)}M172 84h{60 + v.r(2, 50)}", sw=5, stroke=T["steel"]); p.box(170, 96, 60, 20, v.c[2], 10)
    for k in range(3): p.box(24 + k * 76, 128, 66, 36, (v.c[2], T["steel"], v.c[1])[k], 4)
    p.box(290, 50, 80, 134, T["night"], 12, 3); p.box(298, 62, 64, 104, "#ffffff", 4, 2); p.box(304, 69, 52, 34, v.c[0], 3, 2.2); p.path("M306 114h46M306 125h32", sw=4.5, stroke=T["steel"]); p.box(304, 138, 52, 18, v.c[2], 9, 2.2)
    p.path("M204 106l6 34 9-10 10 14 9-6-10-13 12-5z", "#ffffff", 2.6)
def data(p, s, ph, v):
    for k in range(3): drum(p, 12, 10 + k * 56, 70, 50, v.c[k], "#ffffff")
    p.line("M84 34H118Q128 34 128 46V88M84 92H128M84 148H118Q128 148 128 138V92", "#ffffff", 5); p.path("M112 62h62l-20 32v26l-22 10V94z", T["gold"], 3); p.arrow(164, 104, 32)
    p.box(206, 6, 166, 168, T["night"], 8, 3); hs = [34 + v.r(k, 76) for k in range(5)]
    for k, h in enumerate(hs): p.box(220 + k * 29, 160 - h, 20, h, v.c[k % 3], 2, 2)
    p.path("M" + "L".join(f"{230 + k * 29} {146 - h}" for k, h in enumerate(hs)), sw=3.5, stroke="#ffffff")
    for k, h in enumerate(hs): p.disc(230 + k * 29, 146 - h, 4.5, "#ffffff", 0)
def api(p, s, ph, v):
    p.box(10, 10, 74, 48, T["night"], 4, 3); p.box(17, 17, 60, 34, v.c[0], 2, 0); p.path("M2 64h90l-6 8H8z", T["steel"]); p.box(24, 92, 44, 84, T["night"], 8, 3); p.box(30, 102, 32, 58, v.c[1], 2, 0); p.disc(46, 168, 3, "#ffffff", 0)
    p.line("M96 40H132V80H158M74 134H132V106H158", "#ffffff", 5); p.path("M196 38l44 25v52l-44 25-44-25V63z", T["gold"], 3); p.path("M184 72l-14 17 14 17M208 72l14 17-14 17M201 68l-10 42", sw=4.5)
    p.line("M242 90H278", "#ffffff", 5)
    for k in range(3):
        y = 14 + k * 53; p.box(276, y, 96, 46, v.c[k], 4, 3)
        for q in range(2): p.disc(291, y + 15 + q * 16, 4, "#ffffff", 1.8); p.path(f"M304 {y + 15 + q * 16}h{26 + v.r(k * 2 + q, 26)}", sw=4)
def infra(p, s, ph, v):
    cl = "M30 62q-24-2-22-24 4-18 24-17 8-24 34-22 24 2 28 20 26-4 32 18 0 23-24 25z"; p.path(cl, "#ffffff", 0); p.path("M30 62q-22-2-22-20 20 12 44 4 22 10 44 2 20 5 30-8-2 20-24 22z", T["steel"], 0); p.path(cl, "none", 3)
    p.path("M66 64V92M66 92a8 8 0 1 0 8 8", sw=4); p.path("M12 176H372", sw=4)
    def crate(x, y, w, c):
        p.box(x, y, w, 40, c, 2, 3)
        for q in range(1, int(w // 15)): p.path(f"M{n(x + q * w / (w // 15))} {y + 8}v24", sw=2.4)
    p.path("M66 108L30 122M66 108l36 14", sw=3); crate(20, 122, 92, v.c[0])
    for k, (x, y, w) in enumerate(((150, 134, 104), (260, 134, 104), (172, 92, 88), (266, 92, 88), (214, 50, 96))): crate(x, y, w, (v.c[1], v.c[2], T["gold"], v.c[0], v.c[1])[(k + v.r(0, 5)) % 5])
    p.path("M262 50V24M262 24l26 9-26 9", T["fault"], 2.6)
def agent(p, s, ph, v):
    p.line("M190 92L62 42M190 92L62 140M190 92L318 42M190 92L318 140", "#ffffff", 5)
    for k, (x, y) in enumerate(((52, 38), (52, 142), (328, 38), (328, 142))): p.disc(x, y, 34, (v.c[0], v.c[1], v.c[2], T["gold"])[k], 3)
    p.disc(48, 34, 11, "#ffffff", 3.5); p.path("M56 43l12 13", sw=5.5); p.path("M37 128h30v22H51l-8 8v-8h-6z", "#ffffff"); drum(p, 314, 22, 28, 34, "#ffffff", "#ffffff"); p.path("M318 132l-10 11 10 11M338 132l10 11-10 11M331 128l-6 30", sw=4)
    bot(p, 190, 98, 104, "#ffffff", T["steel"], look=(-1, 0, 1)[v.r(0, 3)], mouth="smile", eye=T["gold"])
def model(p, s, ph, v):
    p.box(8, 38, 84, 104, "#ffffff", 4, 3)
    for k in range(16): p.box(15 + k % 4 * 18, 53 + k // 4 * 19, 15, 16, (T["night"], v.c[0], T["steel"])[v.r(k, 3)], 1, 0)
    L = ((136, 3), (198, 4), (260, 3)); at = lambda i, k: 92 + (k - (L[i][1] - 1) / 2) * 46
    for i in range(2): p.path("".join(f"M{L[i][0]} {n(at(i, a))}L{L[i + 1][0]} {n(at(i + 1, b))}" for a in range(L[i][1]) for b in range(L[i + 1][1])), sw=2.4)
    hot = [v.r(i, L[i][1]) for i in range(3)]; p.line("M" + "L".join(f"{L[i][0]} {n(at(i, hot[i]))}" for i in range(3)), "#ffffff", 4.5)
    for i in range(3):
        for k in range(L[i][1]): p.disc(L[i][0], at(i, k), 15, T["gold"] if k == hot[i] else v.c[i], 3)
    p.box(296, 24, 78, 136, T["night"], 6, 3)
    for k in range(3): p.path(f"M308 {at(2, k)}h{50 if k == hot[2] else 12 + v.r(k + 4, 14)}", sw=13, stroke=T["gold"] if k == hot[2] else "#6f64c4")
def parts(p, s, ph, v):
    p.path("M118 96l72 30 72-30v54l-72 32-72-32z", v.c[0], 3); p.path("M190 126l72-30v54l-72 32z", v.c[1], 0); p.path("M118 96l72 30v56M190 126l72-30M118 96v54l72 32 72-32V96", sw=3); p.path("M118 96l-34 20 70 30 36-20zM262 96l34 20-70 30-36-20z", T["steel"], 3)
    def cube(x, y, r, c, d): p.path(f"M{x} {y - r}l{n(r * .9)} {n(r * .5)}v{r}l{n(-r * .9)} {n(r * .5)}l{n(-r * .9)} {n(-r * .5)}v{-r}z", c); p.path(f"M{x} {n(y)}l{n(r * .9)} {n(-r * .5)}v{r}l{n(-r * .9)} {n(r * .5)}z", d, 0); p.path(f"M{x} {y - r}l{n(r * .9)} {n(r * .5)}v{r}l{n(-r * .9)} {n(r * .5)}l{n(-r * .9)} {n(-r * .5)}v{-r}zM{n(x - r * .9)} {n(y - r * .5)}l{n(r * .9)} {n(r * .5)} {n(r * .9)} {n(-r * .5)}M{x} {n(y)}v{r}", sw=3)
    cube(190, 74, 28, T["gold"], T["peach"][1]); cube(116, 44, 24, v.c[2], T["steel"]); cube(268, 40, 26, "#ffffff", T["steel"]); cube(38, 130, 24, v.c[1], T["steel"]); cube(344, 128, 26, v.c[0], T["steel"]); cube(190, 20, 18, v.c[1], T["steel"])
    p.path("M52 34h20M62 24v20M312 16l14 14M326 16l-14 14M20 60h.1M358 76h.1", sw=4)

DRAW = {"gigan": gigan, "f433": f433, "kachua": kachua, "esketcher": esketcher, "codestash": codestash, "cloudcost": cloudcost}
GROUND = {"gigan": "peach", "f433": "grass", "kachua": "violet", "esketcher": "cream", "codestash": "pink", "cloudcost": "teal"}
KIND = {"agent": agent, "model": model, "infra": infra, "data": data, "api": api, "web": web, "terminal": terminal, "parts": parts}
