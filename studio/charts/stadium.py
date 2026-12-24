"""The commit stadium. Every year is a tier and every week a section, so the ground gets a new tier each January.
The last eleven days are the team, and under it all runs the total since the first day, on its way to the next thousand."""
import math
from datetime import date, timedelta
from kit import Svg, n, width
from tokens import T

DAY, WEEK, HUE = (1, 5, 15, 35, 100), (1, 12, 30, 70, 150), ("#5b46c9", "#a488ff", "#f27fb5", "#ffbf85", "#fff3c4")
SEAT = "#251d5c"
def tone(v, steps=DAY):
    c = None
    for lo, k in zip(steps, HUE):
        if v >= lo: c = k
    return c
def mix(a, b, t):
    A, B = ([int(x[i:i + 2], 16) for i in (1, 3, 5)] for x in (a, b)); return "#" + "".join(f"{round(p + (q - p) * t):02x}" for p, q in zip(A, B))
nice = lambda d: f"{d.day} {d:%b}"

def season(days, today):
    """days: {iso date: count} since the account began. Zero days may be missing."""
    d = min(date.fromisoformat(k) for k in days); years = list(range(max(d.year, today.year - 9), today.year + 1)); flat = []
    while d <= today: flat.append((d, days.get(d.isoformat(), 0))); d += timedelta(days=1)
    week = {(y, w): 0 for y in years for w in range(53)}; best = run = 0
    for d, v in flat:
        run = run + 1 if v else 0; best = max(best, run); w = (d.timetuple().tm_yday - 1) // 7
        if (d.year, w) in week: week[d.year, w] += v
    if flat and not flat[-1][1] and len(flat) > 11: shown = flat[:-1]          # early in the morning today is still empty, so the team ends with yesterday
    else: shown = flat
    now = (today.timetuple().tm_yday - 1) // 7; xi = ([(today - timedelta(days=k), 0) for k in range(10, -1, -1)] + shown)[-11:]
    return {"years": years, "week": week, "now": now, "flat": flat, "total": sum(v for _, v in flat), "active": sum(v > 0 for _, v in flat), "run": best, "top": max(flat, key=lambda x: (x[1], x[0])), "xi": xi}

def stadium(ph, days, today):
    S = season(days, today); Y = len(S["years"]); W, H = (380, 884) if ph else (850, 882); cx, cy = (190, 372) if ph else (425, 420); full = 62 if ph else 140
    dr = min((full / 6, full / Y)[Y > 6], full / 6); dz = dr * (.6 if ph else .5); ax, ay, ex, ez, p = (110, 206, .78, .62, 3.4) if ph else (250, 168, .77, .64, 3.4)
    goal = (S["total"] // 1000 + 1) * 1000
    s = Svg(W, H, "The commit stadium", f"A football stadium drawn from all my GitHub contributions, private work included. Each tier is a year, {S['years'][0]} by the pitch to {S['years'][-1]} at the top, and each section a week; brighter seats and taller light mean more work. {S['total']:,} contributions so far on {S['active']} days, longest run {S['run']} days, best day {nice(S['top'][0])} {S['top'][0].year} with {S['top'][1]}. On the pitch are my last eleven days. Below, the running total climbs towards {goal:,}.")
    s.add("<style>@keyframes mw{0%,5%,to{transform:none}2.5%{transform:translateY(-3px)}}.m{animation:mw 9s ease-in-out infinite}@keyframes tw{0%,88%,to{opacity:0}92%{opacity:1}}.t{animation:tw 4s linear infinite;opacity:0}@keyframes gl{50%{opacity:.62}}.g{animation:gl 2.6s ease-in-out infinite}</style>")
    clip = s.clip(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="6"/>'); s.add(f'<g clip-path="url(#{clip})">')
    # night sky in flat bands, then the glow of the bowl
    top = 190 if ph else 150
    for k, c in enumerate(["#1a1450", "#231a66", "#2f217c"]): s.add(f'<ellipse cx="{cx}" cy="{cy - (40 if ph else 60)}" rx="{(300 if ph else 640) - k * (45 if ph else 95)}" ry="{(400 if ph else 370) - k * 48}" fill="{c}"/>')
    # one ring of the bowl: a rounded rectangle (superellipse), cut in sections of equal length
    def raw(t, r):
        c, q = math.cos(t), math.sin(t); f = (abs(c) ** p + abs(q) ** p) ** (-1 / p); return c * f * (ax + r), q * f * (ay + r)
    N = 1440; L = [0]; mid = Y * dr / 2; P_ = [raw(2 * math.pi * k / N, mid) for k in range(N + 1)]
    for a, b in zip(P_, P_[1:]): L.append(L[-1] + math.dist(a, b))
    gap = .046 if not ph else .05                      # the players' gate is on the right; time runs under us to the left, then along the far stand to now
    def angle(u):
        u = (gap / 2 + u * (1 - gap)) * L[-1]; k = next(i for i in range(1, N + 1) if L[i] >= u); return -2 * math.pi * (k - 1 + (u - L[k - 1]) / (L[k] - L[k - 1])) / N
    cuts = [angle(k / 53) for k in range(54)]
    def pt(t, r, z=0): x, y = raw(t, r); return cx + x, cy - y * ex - z * ez
    def ring(r, z): return "M" + "L".join(f"{n(a)} {n(b)}" for a, b in (pt(2 * math.pi * k / 160, r, z) for k in range(160))) + "Z"
    # the shell
    R = Y * dr; Z = Y * dz; lift = 16 if ph else 26
    s.path(ring(R + 12 if not ph else R + 7, -lift), T["ink"]); s.path(ring(R + 8 if not ph else R + 5, -lift + 6), "#3a2e85"); s.path(ring(R + (6 if not ph else 4), Z + 4), "#4d3fa8", "ink", 2.5); s.path(ring(-2, -2), "#120d35", "ink", 2)
    # pitch
    pw, phh = (ax * .82, ay * ex * .80) if ph else (ax * .88, ay * ex * .80); x0, y0 = cx - pw, cy - phh; g = s.clip(f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(2 * pw)}" height="{n(2 * phh)}" rx="3"/>'); s.add(f'<g clip-path="url(#{g})">')
    for k in range(10):
        c = "#2f9d6b" if k % 2 else "#37ad75"
        if ph: s.rect(x0, y0 + k * phh / 5, 2 * pw, phh / 5 + .5, c)
        else: s.rect(x0 + k * pw / 5, y0, pw / 5 + .5, 2 * phh, c)
    s.add("</g>"); ln = ' stroke="#d9ffe9" stroke-width="1.6" fill="none" opacity=".75"'; i = 7 if ph else 9
    s.add(f'<g{ln}><rect x="{n(x0 + i)}" y="{n(y0 + i)}" width="{n(2 * pw - 2 * i)}" height="{n(2 * phh - 2 * i)}"/>')
    if ph:
        s.add(f'<path d="M{n(x0 + i)} {cy}H{n(cx + pw - i)}"/><ellipse cx="{cx}" cy="{cy}" rx="29" ry="{n(29 * ex)}"/>')
        for q in (-1, 1): s.add(f'<path d="M{cx - 42} {n(cy + q * (phh - i))}v{-q * 34}h84v{q * 34}M{cx - 18} {n(cy + q * (phh - i))}v{-q * 13}h36v{q * 13}"/>')
    else:
        s.add(f'<path d="M{cx} {n(y0 + i)}V{n(cy + phh - i)}"/><ellipse cx="{cx}" cy="{cy}" rx="38" ry="{n(38 * ex)}"/>')
        for q in (-1, 1): s.add(f'<path d="M{n(cx + q * (pw - i))} {cy - 50}h{-q * 50}v100h{q * 50}M{n(cx + q * (pw - i))} {cy - 21}h{-q * 19}v42h{q * 19}"/>')
    s.add("</g>")
    # floodlight masts behind the far stand
    masts = [(-.80, 1), (.80, 1)] if ph else [(-.86, 1), (.86, 1)]
    for q, _ in masts:
        mx = cx + q * (ax + R) * .98; my = cy - (ay + R) * ex - Z * ez + (26 if ph else 34); hh = 46 if ph else 58; lw, lh = (38, 22) if ph else (58, 34); sg = 1 if q < 0 else -1
        s.poly([(mx - 3, my + 40), (mx - 2, my - hh), (mx + 2, my - hh), (mx + 3, my + 40)], "#6a5cc4")
        s.add('<g class="g">'); s.poly([(mx - sg * lw / 2, my - hh), (mx + sg * lw / 2, my - hh + 8), (cx + sg * pw * .7, cy + phh * .55), (cx - sg * pw * .75, cy + phh * .1)], "#cfe9ff", ' opacity=".10"'); s.add("</g>")
        s.ink(mx - lw / 2, my - hh - lh / 2, lw, lh, "#8b80d8", 3)
        for a in range(4):
            for b in range(2): s.add(f'<circle cx="{n(mx - lw / 2 + lw * (a + .5) / 4)}" cy="{n(my - hh - lh / 2 + lh * (b + .5) / 2)}" r="{3 if ph else 4.6}" fill="#fffbe6"/>')
    # stands, far sections first
    tall = {}; order = sorted(range(53), key=lambda w: -raw((cuts[w] + cuts[w + 1]) / 2, 0)[1]); beams = []
    for w in order:
        a, b = cuts[w], cuts[w + 1]; e = (b - a) * .055; far = raw((a + b) / 2, 0)[1] > 0; s.add(f'<g class="m" style="animation-delay:{n(w * .085 - 9)}s">')
        for k in (range(Y - 1, -1, -1) if far else range(Y)):
            y_ = S["years"][k]; v = S["week"][y_, w]; coming = k == Y - 1 and w > S["now"]
            r0, r1 = k * dr + dr * .07, (k + 1) * dr - dr * .07; z = k * dz; q = [pt(a + e, r0, z), pt(b - e, r0, z), pt(b - e, r1, z + dz * .85), pt(a + e, r1, z + dz * .85)]
            c = tone(v, WEEK) or SEAT; s.poly(q, '#1a1450' if coming else c); m = (sum(x for x, _ in q) / 4, sum(y for _, y in q) / 4)
            if v:                                            # a crowd: heads in a lighter and a darker tone
                for j in range(3 if ph else 6):
                    u, t_ = ((j * .37 + .17 + k * .11) % 1) * .8 + .1, (.3 if j % 2 else .72); hx = (q[0][0] * (1 - u) + q[1][0] * u) * (1 - t_) + (q[3][0] * (1 - u) + q[2][0] * u) * t_; hy = (q[0][1] * (1 - u) + q[1][1] * u) * (1 - t_) + (q[3][1] * (1 - u) + q[2][1] * u) * t_
                    s.add(f'<circle cx="{n(hx)}" cy="{n(hy)}" r="{1 if ph else 1.9}" fill="{mix(c, "#ffffff" if j % 3 else "#0a0722", .55)}"/>')
            if v >= WEEK[3]: beams.append((m, v, c, (y_, w), q))
        s.add("</g>")
    # light rising from the big days: the height goes with the square root of the count
    up = 2.6 if ph else 4.6
    for (x, y), v, c, d, q in sorted(beams, key=lambda t: t[0][1]):
        h = min(up * math.sqrt(v), 80 if ph else 130); bw = max(2.6 if ph else 6, (max(a for a, _ in q) - min(a for a, _ in q)) * .30)
        s.add('<g class="g">'); s.poly([(x - bw * .5, y), (x + bw * .5, y), (x + bw * .95, y - h), (x - bw * .95, y - h)], c, ' opacity=".42"'); s.poly([(x - bw * .2, y), (x + bw * .2, y), (x + bw * .34, y - h), (x - bw * .34, y - h)], "#ffffff", ' opacity=".8"'); s.add("</g>"); tall[d] = (x, y - h, v, c)
    big = sorted(tall.items(), key=lambda t: -t[1][2])[:2]
    for j, (d, (x, y, v, c)) in enumerate(big):               # fireworks for the two best weeks
        rr = (20 if ph else 34) * (1 if j == 0 else .8); s.add('<g class="g">')
        for a in range(14):
            t = a * 2 * math.pi / 14; f = 1 if a % 2 else .72; s.add(f'<path d="M{n(x + rr * .34 * math.cos(t))} {n(y + rr * .34 * math.sin(t))}L{n(x + rr * f * math.cos(t))} {n(y + rr * f * math.sin(t))}" stroke="{["#ffd65c", "#f27fb5", "#8ff5d2"][a % 3]}" stroke-width="{2 if ph else 3.2}" stroke-linecap="round"/>')
        s.add("</g>")
    # camera flashes
    for j in range(9 if ph else 16):
        t = (j * 2.399) % (2 * math.pi); r = R * ((j * .37) % 1); x, y = pt(t, r, r / dr * dz); q = 2.6 if ph else 4.6
        s.add(f'<path class="t" style="animation-delay:{n(j * .53 % 4 - 4)}s" d="M{n(x - q)} {n(y)}L{n(x)} {n(y - q * .25)}L{n(x)} {n(y - q)}L{n(x + q * .25)} {n(y)}L{n(x + q)} {n(y)}L{n(x)} {n(y + q * .25)}L{n(x)} {n(y + q)}L{n(x - q * .25)} {n(y)}Z" fill="#fff"/>')
    # the eleven: oldest in goal, today up front
    form = [(0, 0)] + [(1, v) for v in (-1, -.34, .34, 1)] + [(2, v) for v in (-.72, 0, .72)] + [(3, v) for v in (-.8, .8, 0)]; pos = []
    for k, (l, v) in enumerate(form):
        front = .12 if k == 10 else 0
        pos.append((cx + v * pw * .74, cy + phh * (.80 - .52 * l - front)) if ph else (cx - pw * .84 + pw * (.52 * l + front), cy + v * phh * .70 - 4))
    s.path("M" + "L".join(f"{n(a)} {n(b)}" for a, b in pos), stroke="#eafff4", sw=1.4, extra=' stroke-dasharray="3 5" opacity=".7"')
    for k, ((x, y), (d, v)) in enumerate(zip(pos, S["xi"])):
        c = tone(v) or "#6f8f86"; t = str(v); r = (15 if ph else 18) * (1.24 if len(t) > 2 else 1); s.add(f'<ellipse cx="{n(x)}" cy="{n(y + r + 1)}" rx="{r}" ry="4" fill="#0a0722" opacity=".35"/>')
        s.path(f"M{n(x - r * .62)} {n(y - r)}L{n(x - r * .25)} {n(y - r)}Q{n(x)} {n(y - r * .6)} {n(x + r * .25)} {n(y - r)}L{n(x + r * .62)} {n(y - r)}L{n(x + r * 1.28)} {n(y - r * .3)}L{n(x + r * .92)} {n(y + r * .14)}L{n(x + r * .72)} {n(y)}V{n(y + r)}H{n(x - r * .72)}V{n(y)}L{n(x - r * .92)} {n(y + r * .14)}L{n(x - r * 1.28)} {n(y - r * .3)}Z", c, "ink", 2, ' stroke-linejoin="round"')
        fs = 14; s.text(x, y + 7, t, "x", fs, "#ffffff" if c == HUE[0] else "on", "middle", -.05 if len(t) > 2 else 0)
    # the ball goes through the team, day by day
    kf = "".join(f"{n(k * 100 / 12)}%{{transform:translate({n(x + (16 if not ph else 13))}px,{n(y + 13)}px)}}" for k, (x, y) in enumerate(pos)); x, y = pos[-1]
    s.add(f'<style>@keyframes bl{{{kf}to{{transform:translate({n(x + (16 if not ph else 13))}px,{n(y + 13)}px)}}}}.b{{transform:translate({n(x + (16 if not ph else 13))}px,{n(y + 13)}px);animation:bl 9s cubic-bezier(.5,0,.2,1) infinite}}</style><g class="b"><circle r="5" fill="#fff" stroke="#0a0722" stroke-width="1.8"/><circle r="1.7" fill="#0a0722"/></g>')
    s.add("</g>")
    # the year of each tier, on the stairs by the players' gate; the months go round the rim
    if not ph:
        for k, y_ in enumerate(S["years"]):
            if (Y - 1 - k) % (1 + (Y > 7)): continue
            x, y = pt(0, (k + .5) * dr, k * dz); s.text(x, y + 2, f"{y_ % 100:02}", "s", 13, "#ffffff", "middle")
    for m in range(12):
        w = (date(2025, m + 1, 15).timetuple().tm_yday - 1) / 7; k = int(w); t = cuts[k] + (cuts[k + 1] - cuts[k]) * (w - k); far = raw(t, 0)[1] > 0; x, y = pt(t, R + (13 if ph else 24), Z + 4) if far else pt(t, R, Z); lab = f"{date(2025, m + 1, 1):%b}"; lw = width(lab, "s", 14)
        x = x + (lw * .3 if x > cx + ax * .9 else -lw * .3 if x < cx - ax * .9 else 0); y = y + (2 if far else 22 if ph else 32)
        if lw / 2 + 10 < x < W - lw / 2 - 10 and (far and not ph or abs(x - cx) < ax * (1.05 if ph else 1.2)): s.text(x, y, lab, "s", 14, "#e4dcff", "middle")
    M = 16 if ph else 24; s.text(M, 40 if ph else 52, "The commit stadium", "x", 26 if ph else 34, "ink1", track=-.03)
    if ph: s.text(M, 62, "A tier for every year, a section for every week.", "r", 14, "ink2"); s.text(M, 82, "On the pitch: my last 11 days.", "r", 14, "ink2")
    else: s.text(M, 78, "A tier for every year, a section for every week. On the pitch: my last 11 days.", "r", 15.5, "ink2")
    # the climb: everything since the first day, and the next goal
    top = H - (252 if ph else 196); bh = 238 if ph else 178; bw = W - 2 * M; s.ink(M, top, bw, bh, "#0a0722", 6, sw=2.5)
    tx = M + (14 if ph else 22); t = f"{S['total']:,}"; tw = s.text(tx, top + (42 if ph else 54), t, "mono", 36 if ph else 44, "#ffd65c", track=-.04)
    if ph: s.text(tx + tw + 12, top + 26, "all time, and climbing", "s", 14.5, "ink1"); s.text(tx + tw + 12, top + 45, f"next goal {goal:,}", "r", 14, "ink2")
    else:
        s.text(tx, top + 78, "all time, and climbing", "s", 15.5, "ink1")
        for k, t in enumerate((f"Best day {S['top'][1]}, {nice(S['top'][0])} {S['top'][0].year}", f"Longest run {S['run']} days", "Private work included")): s.text(tx, top + 108 + 21 * k, t, "r", 14, "ink2")
    gx, gy, gw, gh = (M + bw - 62, top + 62, 46, 32) if ph else (M + bw - 84, top + 18, 64, 44); x0, x1 = (tx, gx - 26) if ph else (M + 262, gx - 40); yb = top + bh - (54 if ph else 32); yt = gy + gh * .55
    F = S["flat"]; X = lambda k: x0 + (x1 - x0) * k / max(1, len(F) - 1); Yv = lambda v: yb - (yb - yt) * v / goal; run = 0; line = []; step = max(1, len(F) // 260)
    for k, (d, v) in enumerate(F):
        run += v
        if k % step == 0 or k == len(F) - 1: line.append((X(k), Yv(run)))
        if (d.month == 1 and d.day == 1 or k == 0 and d.month < 7) and (today.year - d.year) % (1 + (today.year - F[0][0].year) // 8) == 0 and X(k) < x1 - 24:
            lab = f"{d.year}" if not ph else f"{d.year % 100:02}"; s.path(f"M{n(X(k))} {n(yb)}v5", stroke="#6a5cc4", sw=1.5); s.text(X(k), yb + 20, lab, "mono", 14 if ph else 13, "ink2")
    s.poly([(x0, yb)] + line + [(x1, yb)], "#3a2e85"); band = [(x, min(yb, y + 9)) for x, y in line]; s.poly(line + band[::-1], "#8b6cf0")
    s.path("M" + "L".join(f"{n(a)} {n(b)}" for a, b in line), stroke="#ffbf85", sw=3.5, extra=' stroke-linejoin="round" stroke-linecap="round"')
    net = "".join(f"M{n(gx + gw * k / 6)} {n(gy)}V{n(gy + gh)}" for k in range(1, 6)) + "".join(f"M{n(gx)} {n(gy + gh * k / 4)}h{gw}" for k in range(1, 4)); s.path(net, stroke="#8276da", sw=1.2); s.path(f"M{n(gx)} {n(gy + gh)}V{n(gy)}h{gw}V{n(gy + gh)}", stroke="#ffffff", sw=4, extra=' stroke-linejoin="round" stroke-linecap="round"')
    if not ph: s.text(gx + gw / 2, gy + gh + 22, f"{goal:,}", "mono", 15, "#ffffff", "middle"); s.text(gx + gw / 2, gy + gh + 41, "next goal", "r", 13, "ink2", "middle")
    bx, by = line[-1]; s.path(f"M{n(bx + 9)} {n(by - 4)}Q{n((bx + gx) / 2 + 6)} {n(by - 22)} {n(gx + 6)} {n(gy + gh * .45)}", stroke="#d9ffe9", sw=2, extra=' stroke-dasharray="2 5" stroke-linecap="round"')
    r = 7 if ph else 8.5; s.add(f'<g class="g"><circle cx="{n(bx)}" cy="{n(by)}" r="{n(r * 1.9)}" fill="#ffd65c" opacity=".3"/></g><circle cx="{n(bx)}" cy="{n(by)}" r="{r}" fill="#fff" stroke="#0a0722" stroke-width="2"/>')
    s.add('<path d="M' + "L".join(f"{n(bx + r * .42 * math.cos(-math.pi / 2 + k * 2 * math.pi / 5))} {n(by + r * .42 * math.sin(-math.pi / 2 + k * 2 * math.pi / 5))}" for k in range(5)) + 'Z" fill="#0a0722"/>')
    if ph: s.text(tx, top + bh - 13, f"Best day {S['top'][1]}. Longest run {S['run']} days.", "r", 14, "ink2")
    return s
