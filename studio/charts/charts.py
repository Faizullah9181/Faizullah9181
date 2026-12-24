"""The charts. Each function draws one figure at one width; phone figures are laid out again, not scaled.
Drawing rules, taken from the hero: flat hard-edged tones, a near-black ink line round every mark, no gradient, one lit mark per chart.
Call use(facts.build(...)) first."""
import math
from drawings import DRAW, GROUND, KIND, Pen
from facts import LAYERS, drawn, shorten, word
from kit import *
from stadium import stadium as ground
from tokens import T
PW = 380      # phone figures: about 343 CSS px on a 375 px phone, so 14 units is about 12.6 px
def use(F): globals().update(F)

def head(s, x, title, sub, ph, y=0, size=None):
    """Title in one heavy voice, then one quiet line. Returns the last baseline."""
    fs = size or (23 if ph else 28); lim = s.w - x - 14
    while width(title, "x", fs, -.025) > lim: fs -= .5
    yy = y + (44 if ph else 52); s.text(x, yy, title, "x", fs, "ink1", track=-.025)
    if sub: yy += 27 if ph else 28; s.text(x, yy, sub, "r", 14.5 if ph else 15, "ink2")
    return yy

def lit(s, x, y, w, h, extra="", t=5):
    """The one lit edge of a chart: a hard highlight down the left side of a mark, inside its ink line."""
    s.rect(x + 2, y + 2, t, h - 4, "#ffffff", 0, extra)

def cut(t, face, size, w, least=None, track=0):
    """A name made to fit: smaller type down to `least`, then fewer letters. Returns the text and its size."""
    while width(t, face, size, track) > w and size > (least or size): size -= .5
    if width(t, face, size, track) > w:
        while t and width(t + "…", face, size, track) > w: t = t[:-1]
        t = t.rstrip(" -_.") + "…"
    return t, size

# ------------------------------------------------------------------ stack
STACK_COLS = {False: [["Agents", "Data"], ["Backend", "Frontend"], ["Cloud", "Languages"], ["Delivery", "Ops, security"]], True: [["Agents", "Cloud", "Data", "Languages"], ["Backend", "Frontend", "Delivery", "Ops, security"]]}
def pack(names, W, fs, pad):
    """Full rows, nearly in the given order: each row starts with the next name and takes the one of the following five that fills it best."""
    left, out = list(names), []; w = lambda t: width(t, "s", fs, -.01) + 2 * pad
    while left:
        row = [left.pop(0)]; room = W - w(row[0])
        while (fit := [t for t in left[:5] if w(t) + 2 <= room]): t = max(fit, key=lambda t: (w(t) > room * .62, -left.index(t) if w(t) > room * .62 else w(t))); left.remove(t); row.append(t); room -= w(t) + 2
        out.append(row)
    return out

DRAWN = {}
def stack(ph):
    N = NTOOLS; W = PW if ph else 850; M = 14 if ph else 24; G = {g["name"]: g for g in STACK}; gap = 8 if ph else 10
    hh = 32 if ph else 38; gg = 10 if ph else 12; fs = 16 if ph else 18; pad = 7 if ph else 9; r0, lead = (29, 38) if ph else (33, 46); cols = [[g for g in c if g in G] for c in STACK_COLS[ph]]; cw = (W - 2 * M - gap * (len(cols) - 1)) / len(cols)
    def lay(g):
        """[(names, kind)]: the first tool of a group leads in large type, and what sits inside a tool follows it."""
        out, run = [], []; edge = 5 if g["name"] == "Agents" else 0
        def flush(): out.extend((r, "row") for r in pack(run, cw - 4 - edge, fs, pad)); run.clear()
        for k, t in enumerate(g["tools"]):
            sub = g.get("inside", {}).get(t)
            if k == 0 or sub: flush(); out.append(([t], "row" if k else "lead")); out.extend((r, "sub") for r in pack(sub or [], cw - 18, fs - 1, pad - 1))
            else: run.append(t)
        flush(); return out
    R = {g: lay(G[g]) for g in G}; size = lambda g: hh + sum(lead if k == "lead" else r0 for _, k in R[g]) + gg
    for g in G:                                                                  # a group this file does not know goes to the shortest column
        if not any(g in c for c in cols): min(cols, key=lambda c: sum(map(size, c))).append(g)
    top = 68 if ph else 82; tall = max(sum(map(size, c)) - gg for c in cols); H = top + tall + (14 if ph else 24); title = "What I build with"
    s = Svg(W, H, title, f"Every tool in the stack, {N} in {len(G)} groups. " + " ".join(f"{g}: " + ", ".join(t + (f" ({', '.join(G[g]['inside'][t])})" if t in G[g].get("inside", {}) else "") for t in G[g]["tools"]) + "." for g in G))
    head(s, M, title, None, ph, size=26 if ph else 36); names = DRAWN[ph] = []
    for ci, gs in enumerate(cols):
        x, y = M + ci * (cw + gap), top; more = min(9, (tall - sum(map(size, gs)) + gg) / max(1, sum(len(R[g]) for g in gs)))      # shorter columns get taller rows, so all end level
        for g in gs:
            hi, lo = T[G[g]["layer"]]; A = g == "Agents"; h = size(g) - gg + more * len(R[g]); fz = 16 if ph else 19
            s.rect(x, y, cw, h, "ink", 4); s.rect(x + 2, y + 2, cw - 4, hh - 4, hi, 2)
            if A: lit(s, x, y, cw, h)
            s.text(x + (14 if A else pad + 2), y + hh / 2 + fz * .35, g, "x", fz, "on", track=-.025); y += hh
            for k, (row, kind) in enumerate(R[g]):
                an = s.an("f", .05 + .03 * k); rh = (lead if kind == "lead" else r0) + more; sub = kind == "sub"; more_sub = k + 1 < len(R[g]) and R[g][k + 1][1] == "sub"; face = "x" if kind == "lead" else "s"; f2 = fs - 1 if sub else fs; tr = -.025 if kind == "lead" else -.01
                x0 = x + 2 + (5 if A else 14 if sub else 0); w = x + cw - 2 - x0
                if kind == "lead": f2 = cut(row[0], "x", 22 if ph else 27, w - 2 * pad, fs, tr)[1]
                ws = [width(t, face, f2, tr) for t in row]; slack = (w - 2 * (len(row) - 1) - sum(ws)) / len(row)
                if slack < 9: s.misfit.append(row[0])
                if sub: s.rect(x + 2, y - 1, 13, rh - (not more_sub), lo); s.rect(x + 7, y - 1, 3, rh - (0 if more_sub else 8), hi)
                for t, tw in zip(row, ws):
                    s.rect(x0, y - 1, tw + slack, rh - 1, hi if A else "nest" if sub else lo, 0, an); s.text(x0 + min(pad, slack / 2 if len(row) > 1 else pad), y + rh / 2 + f2 * .34 - 1, t, face, f2, "on" if A else "ink1", track=tr); names.append(t); x0 += tw + slack + 2
                y += rh
            y += gg
    return s

# ------------------------------------------------------------------ roles
def roles(ph):
    W = PW if ph else 850; M = 16 if ph else 24; rows = sorted(ROLES, key=lambda r: -r["from"]); y_, mo = divmod(CAREER, 12)
    title = f"{y_} yr{f' {mo} mo' if mo else ''}, {word(len(rows))} roles"; pitch = 66 if ph else 54; top = 96 if ph else 106; H = top + pitch * len(rows) + (34 if ph else 40)
    s = Svg(W, H, title, f"Timeline of {len(rows)} roles since {OLDEST['a']}, newest first. " + " ".join(f"{r['role']}, {r['company']}, {r['a']} to {r['b']}, {r['months']} months." for r in rows))
    head(s, M, title, f"In roles since {OLDEST['a']}" if ph else None, ph, size=None if ph else 36)
    if not ph: s.text(W - M, 52, f"In roles since {OLDEST['a']}", "r", 15, "ink2", "end")
    a0 = OLDEST["from"] // 12 * 12; x0 = M if ph else 300; x1 = W - M; u = (x1 - x0) / (NOW - a0); X = lambda m: x0 + (m - a0) * u; yb = top + pitch * len(rows)
    yrs = [(y, X(y * 12), min(X(y * 12 + 12), x1)) for y in range(a0 // 12, NOW // 12 + 1)]
    for q, (y, a, b) in enumerate(yrs):
        if not ph: s.rect(a, top - 6, b - a, yb - top + 6, T["sky"][q % 2])
        if b - a > (75 if ph else 70): s.text(a + (0 if ph else 8), yb + (18 if ph else 24), str(y), "mono", 14 if ph else 13, "ink3")
    for i, r in enumerate(rows):
        y = top + i * pitch; bx, bw = X(r["from"]), r["months"] * u; k = len(rows) - 1 - i; d = f"{r['months']} mo"; co = r["company"]
        if ph:
            s.text(M, y + 14, r["role"], "s", 16, "ink1"); s.text(W - M, y + 14, d, "x", 15.5, "ink1", "end"); s.text(M, y + 32, co, "r", 14.5, "ink2"); by, bh = y + 38, 16
            for q, (_, a, b) in enumerate(yrs): s.rect(a, by, b - a, bh, T["sky"][q % 2])
        else: s.text(M, y + 18, r["role"], "s", 17, "ink1"); s.text(M, y + 37, co + (f" ({r['name']})" if r["name"] == "GUS" else ""), "r", 14.5, "ink2"); by, bh = y + 5, 34
        an = s.an("w", .08 * k); s.ink(bx, by, bw, bh, T["Agents"][0] if r["now"] else "role", 2, an)
        if r["now"]: lit(s, bx, by, bw, bh, an, 3 if ph else 5)
        if not ph:
            if bw > width(d, "x", 16) + 11: s.text(bx + (12 if r["now"] else 10 if bw > 70 else 7), by + 23, d, "x", 16, "on")
            else: s.text(bx - 10, by + 23, d, "x", 16, "ink1", "end")
    s.text(x1, yb + (18 if ph else 24), "now", "mono", 14 if ph else 13, "ink1", "end")
    return s

# ------------------------------------------------------------------ layers: the owner's own estimate, estimates.json
LNAME = {"App": "Backend, web", "Delivery": "Delivery, ops"}
def layers(ph):
    W = PW if ph else 850; M = 16 if ph else 24; rows = sorted(ROLES, key=lambda r: r["from"])[-6:]; each = "each role" if len(rows) == len(ROLES) else f"my last {word(len(rows))} roles"; name = lambda e: e.get("label") or LNAME.get(e["layer"], e["layer"])
    H = 500 if ph else 560; y0 = 162 if ph else 106; y1 = H - (34 if ph else 44); title = "Agents, on top of a full stack"
    s = Svg(W, H, title, f"Stacked columns: where my work went in {each}, my own estimate, oldest role first. " + " ".join(f"{r['name']}: " + ", ".join(f"{name(e).lower() if 'label' not in e else e['label']} {e['share']}%" for e in reversed(WORK[r['name']])) + "." for r in rows))
    head(s, M, title, "Where my work went in each role, my own estimate" if len(rows) == len(ROLES) else f"{each[0].upper()}{each[1:]}, my own estimate of the work", ph, size=22 if ph else 32)
    if ph:
        kx, ky = M, 104
        for l in reversed(LAYERS):
            w = width(LNAME.get(l, l), "r", 14) + 19
            if kx + w > W - M: kx = M; ky += 24
            s.ink(kx, ky - 11, 13, 13, T[l][0], 1, sw=1.5); kx += 19; kx += s.text(kx, ky, LNAME.get(l, l), "r", 14, "ink2") + 12
    x0 = M; g = 6 if ph else 10; cw = (W - 2 * M - g * (len(rows) - 1)) / len(rows)
    for i, r in enumerate(rows):
        x = x0 + i * (cw + g); y = y1; hh = y1 - y0; s.rect(x, y0, cw, hh, "ink", 3)
        for q, e in enumerate(WORK[r["name"]]):
            h = e["share"] / 100 * hh; y -= h; an = s.an("f", .06 * i + .05 * q); star = r["now"] and e["layer"] == "Agents"; lab = f"{n(e['share'])}%"; nm = name(e)
            s.ink(x, y, cw, h, T[e["layer"]][0], 2, an)
            if star: lit(s, x, y, cw, h, an, 4 if ph else 6)
            if h < (22 if ph else 17): continue
            px = x + (15 if star and not ph else 9 if star else 11 if not ph else 7)
            if ph:
                fs = 24 if star else 17; b = y + (30 if star else min(h / 2 + fs * .36, 26)); s.text(px, b, lab, "x", fs, "on", track=-.04)
                if "label" in e and h > 80: [s.text(px, b + 20 + 17 * j, w, "s", 14, "on", track=-.02) for j, w in enumerate(nm.split(" "))]
            elif h > 62: fs = cut(lab, "x", 56 if star else 30, cw - px + x - 8, 18, -.045)[1]; s.text(px, y + fs * .74 + 14, lab, "x", fs, "on", track=-.045); s.text(px, y + fs * .74 + (41 if star else 36), nm, "s", 17 if star else 15.5, "on")
            else: fs = 13.5 if h < 24 else 18; w = s.text(px, y + h / 2 + fs * .36, lab, "x", fs, "on", track=-.03); f2 = 13.5 if h < 24 else 14; nm = nm if px + w + 5 + width(nm, "s", f2) < x + cw - 5 else nm.split(",")[0]; s.text(px + w + 5, y + h / 2 + f2 * .36, nm, "s", f2, "on")
        nm = r["name"].replace(" Global", "") if ph else r["name"]; nm, fs = cut(nm, "s", 14 if ph else 17, cw + (g - 2 if ph else 0), 14); s.text(x + (cw / 2 if ph else 2), y1 + (22 if ph else 27), nm, "s", fs, "ink1", "middle" if ph else "start", track=-.02 if ph else 0)
    return s

# ------------------------------------------------------------------ products
WIDE = {"gigan": 390, "f433": 346, "kachua": 382, "esketcher": 386, "codestash": 394, "cloudcost": 368, "agent": 364, "model": 376, "infra": 376, "data": 376, "api": 376, "web": 374, "terminal": 370, "parts": 372}
class Vary:
    """Small steady differences between two products that share a drawing, from the repository's own number."""
    def __init__(v, seed, ground):
        v.seed = seed; c = [T[k][0] for k in ("teal", "pink", "violet", "peach", "grass") if k != ground]; q = seed // 7 % len(c); v.c = (c[q:] + c[:q])[:3]
    def r(v, k, m): x = (v.seed + 1) * 2654435761 + k * 40503 * 65537; x ^= x >> 15; return (x * 2246822519 >> 13) % m if m else 0

def grounds():
    """Each drawing keeps its own ground; the others take one that differs from the two products before and after."""
    out = [GROUND.get(p["drawing"]) for p in PRODUCTS]
    for k, p in enumerate(PRODUCTS):
        if not out[k]: near = out[max(0, k - 2):k] + out[k + 1:k + 3]; free = [c for c in ("teal", "pink", "violet", "peach", "cream", "grass") if c not in near]; out[k] = free[p["seed"] % len(free)]
    return out
def products(ph):
    N = len(PRODUCTS); W = PW if ph else 850; M = 14 if ph else 24; g = 8; top = 14 if ph else 24; cap = 66 if ph else 74; per = 1 if ph else 2; rh = 246 if ph else 264; last = 226
    lone = not ph and N % 2; nr = N // per + bool(N % per); H = top + nr * (rh + g) - g + ((last - rh) if lone else 0) + (14 if ph else 24)
    s = Svg(W, H, "Projects", f"One drawing for each of {word(N)} products. " + " ".join(f"{p['name']}: {p['line'].rstrip('.…')}." + (" Live demo." if p["live"] else "") for p in PRODUCTS))
    gr = grounds()
    for k, p in enumerate(PRODUCTS):
        r, c = divmod(k, per); wide = lone and k == N - 1; y = top + r * (rh + g); h = last if wide else rh; d = 0 if ph or wide else (18 if r % 2 else -18); mid = W / 2
        L = (M, M) if ph or c == 0 else (mid + d + g / 2, mid - d + g / 2); Rr = (W - M, W - M) if ph or c == 1 or wide else (mid + d - g / 2, mid - d - g / 2)
        pts = ((L[0], y), (Rr[0], y), (Rr[1], y + h), (L[1], y + h)); hi, lo = T[gr[k]]; out = "M" + "L".join(f"{n(a)} {n(b)}" for a, b in pts) + "Z"; start = len(s.b)
        i = s.clip(f'<path d="{out}"/>'); s.add(f'<g clip-path="url(#{i})">'); s.path(out, hi); w = Rr[0] - L[0]; tone = lo
        if p["drawing"] == "f433":
            for q in range(0, 8, 2): s.poly([(L[0] - 20 + q * w / 7, y), (L[0] - 20 + (q + 1) * w / 7, y), (L[1] - 20 + (q + 1) * w / 7, y + h), (L[1] - 20 + q * w / 7, y + h)], tone)
        else: s.poly([(max(Rr) + 2, y + h * .34), (max(Rr) + 2, y + h), (min(L) + w * .30, y + h)], tone)
        s.add("</g>")
        left = max(L) if d else L[0]; right = min(Rr); left = max(L[0] + (L[1] - L[0]) * .3, L[0]) + 17; fs = 23 if ph else 25; ink = "on"; pill = "live"; pw = width(pill, "s", 14) + 29 if p["live"] else 0
        if wide: fs = 34
        tw = (W / 2 - 60 if wide else Rr[0] + (Rr[1] - Rr[0]) * .3 - 12 - left); nm, fs = cut(p["name"], "x", fs, tw - (pw + 10 if pw and not wide else 0), 18, -.025); yb = y + (84 if wide else 34 if ph else 38); x = left + s.text(left, yb, nm, "x", fs, ink, track=-.025) + 10
        lf = 14.5 if ph else 15.5 if not wide else 17; fits = lambda t: width(t, "s", lf) <= tw; full = drawn(p["line"]); line = shorten(full, fits); lines = [line]
        if wide and line != full and line:                                       # the wide panel has room for two lines
            w1 = full.split(" "); k1 = next(j for j in range(len(w1), 0, -1) if fits(" ".join(w1[:j]))); lines = [" ".join(w1[:k1]), shorten(" ".join(w1[k1:]), fits)]
        for j, line in enumerate(t for t in lines if t): s.text(left, yb + (30 if wide else 23) + 24 * j, line, "s", lf, ink)
        if pw:
            px, py = (left, yb + 22 + 24 * len(lines)) if wide else (x, yb - 18); s.add(f'<circle cx="{n(px + 9)}" cy="{n(py + 12)}" r="5" fill="{T["ink"][0] if isinstance(T["ink"], (tuple, list)) else T["ink"]}"/>'); s.text(px + 19, py + 17, pill, "s", 14, ink)          # a status, not a button: the links are in the table
        lw = WIDE[p["drawing"]]; a0, a1 = max(L) + 12, min(Rr) - 12
        if wide: a0 = W - M - lw - 40
        kk = min(1, (a1 - a0) / lw); pen = Pen(s, a0 + (a1 - a0 - lw * kk) / 2, y + (20 if wide else cap + ((rh - cap - 12) - 184 * kk) / 2), kk)
        if p["drawing"] in DRAW: DRAW[p["drawing"]](pen, s, ph)
        else: KIND[p["drawing"]](pen, s, ph, Vary(p["seed"], gr[k]))
        pen.flush(); s.path(out, stroke="ink", sw=3, extra=' stroke-linejoin="round"'); s.b[start:] = [f'<g{s.an("u", .06 * k)}>' + "".join(s.b[start:]) + "</g>"]
    return s

def stadium(ph): return ground(ph, COMMITS, TODAY)

CHARTS = {"stack": stack, "roles": roles, "layers": layers, "products": products, "stadium": stadium}
