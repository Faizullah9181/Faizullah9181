"""Everything the charts and the README rows print, from the files in data/ and one date. Repository text is cleaned here, once.
Written by hand: stack.json, roles.json, estimates.json, projects.json. Written by refresh.py: github.json."""
import json, re, unicodedata
from collections import OrderedDict
from datetime import timedelta, timezone
from urllib.parse import quote, urlsplit
from drawings import DRAW, KIND
from kit import FACES

IST = timezone(timedelta(hours=5, minutes=30))
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
WORD = "zero one two three four five six seven eight nine ten eleven twelve".split()
LAYERS = ["App", "Data", "Cloud", "Delivery", "Agents"]        # bottom to top of a column
MOST = 12                                                      # products on the page
word = lambda k: WORD[k] if 0 <= k < len(WORD) else str(k)
ym = lambda s: int(s[:4]) * 12 + int(s[5:7]) - 1
myear = lambda m: f"{MON[m % 12]} {m // 12}"
class Refused(Exception): """Something is wrong with the data. The message says what, and nothing gets written."""

# ---------------------------------------------------------------- repository text
def plain(t):
    """One line of ordinary text: no control characters, no direction overrides, no emoji codes."""
    t = "".join(" " if c.isspace() else c for c in unicodedata.normalize("NFC", str(t or ""))); t = "".join(c for c in t if unicodedata.category(c)[0] != "C")
    return re.sub(r"\s+", " ", re.sub(r"(?<!\w):[a-z0-9_+-]{2,40}:(?!\w)", " ", t)).strip()
def drawn(t):
    """The part of a text that the outlined font can draw."""
    G = FACES["r"]["g"]; t = plain(t); return re.sub(r"\s+", " ", "".join(c if c in G else "".join(d for d in unicodedata.normalize("NFKD", c) if d in G) for c in t)).strip(" -–—:|")
def shorten(t, fits):
    """Whole words only. A first word that does not fit gives nothing rather than a piece of it."""
    if fits(t): return t
    w = t.split(" ")
    while w:
        w.pop(); s = " ".join(w).rstrip(" ,.;:–—-|/(&")
        if s and s.split(" ")[-1].lower() in ("a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "is", "of", "on", "or", "the", "to", "with", "that", "your"): continue
        if s and fits(s + "…"): return s + "…"
    return ""
def link(u):
    """An address fit to print, or None: http or https, a real host, no user name, every odd character percent-encoded."""
    try: p = urlsplit(str(u or "").strip()); host, port = (p.hostname or "").lower(), p.port
    except ValueError: return None
    if p.scheme.lower() not in ("http", "https") or p.username is not None or not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z][a-z0-9-]*[a-z0-9]", host): return None
    keep = "/:@!$&'*+,;=~%-._"; q = lambda s, more="": quote(s, safe=keep.replace("'", "").replace("*", "") + more)
    return f"{p.scheme.lower()}://{host}" + (f":{port}" if port else "") + q(p.path) + (f"?{q(p.query, '?')}" if p.query else "") + (f"#{q(p.fragment, '?')}" if p.fragment else "")
def live(u):
    """A homepage counts as a live link when it is somewhere other than the repository itself."""
    u = link(u); h = urlsplit(u).hostname if u else ""; return u if u and h not in ("github.com", "www.github.com") and not h.endswith((".local", ".localhost", ".test", ".example", ".invalid", ".internal")) else None
def md(t):
    """Text for a Markdown table cell: every character that could mean something to Markdown or HTML becomes an entity."""
    t = re.sub(r"(?i)\b(www)\.", r"\1&#46;", "".join(c if c.isalnum() or unicodedata.category(c)[0] == "M" or c in " .,'’“”‘–—…%?" or ord(c) > 0x2000 else f"&#{ord(c)};" for c in plain(t))); return t

# ---------------------------------------------------------------- the hand-edited files
def load(d):
    """Reads and checks every file, and says plainly what to fix."""
    out, bad = {}, []
    for f in ("stack", "roles", "estimates", "projects", "github", "commits"):
        p = d / f"{f}.json"
        try: out[f] = json.loads(p.read_text(encoding="utf-8"))
        except FileNotFoundError: bad.append(f"{p.name} is missing")
        except json.JSONDecodeError as e: bad.append(f"{p.name}, line {e.lineno}: {e.msg}. A missing or extra comma is the usual cause")
    if bad: raise Refused("; ".join(bad))
    bad += check_stack(out["stack"]) + check_roles(out["roles"]); bad += check_estimates(out["estimates"], out["roles"]) if not bad else []; bad += check_projects(out["projects"])
    if bad: raise Refused("; ".join(bad))
    return out
text = lambda t: isinstance(t, str) and bool(t.strip())
def odd(t): return sorted(set(t) - set(FACES["s"]["g"]))
def check_stack(S):
    bad, seen = [], {}
    if not isinstance(S, list) or not S: return ["stack.json must be a list of groups"]
    for g in S:
        if not isinstance(g, dict) or not text(g.get("name")) or not isinstance(g.get("tools"), list) or not g["tools"]: bad.append("stack.json: every group needs a name and a list of tools"); continue
        if g.get("layer") not in LAYERS: bad.append(f"stack.json, {g['name']}: the layer must be one of {', '.join(LAYERS)}")
        inside = g.get("inside", {})
        if not isinstance(inside, dict) or not all(isinstance(v, list) and v for v in inside.values()): bad.append(f"stack.json, {g['name']}: 'inside' must be a tool name with a list"); inside = {}
        for k in inside:
            if k not in g["tools"]: bad.append(f"stack.json, {g['name']}: 'inside' names {k}, which is not in the tools of that group")
        for t in g["tools"] + [t for v in inside.values() for t in v]:
            if not text(t): bad.append(f"stack.json, {g['name']}: a tool must be a name in quotes, found {t!r}"); continue
            if odd(t): bad.append(f"stack.json: {t!r} has characters the font cannot draw: {' '.join(odd(t))}")
            if t.lower() in seen: bad.append(f"stack.json: {t} is listed twice, in {seen[t.lower()]} and {g['name']}")
            seen[t.lower()] = g["name"]
    return bad
def check_roles(R):
    bad = [] if isinstance(R, list) and R else ["roles.json must be a list of roles"]; names = []
    for r in R if not bad else []:
        if not isinstance(r, dict) or not all(text(r.get(k)) for k in ("name", "role", "company", "from")): bad.append("roles.json: every role needs name, role, company and from"); continue
        names.append(r["name"]); ds = [r["from"]] + ([r["to"]] if r.get("to") is not None else [])
        if not all(isinstance(d, str) and re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", d) for d in ds): bad.append(f"roles.json, {r['name']}: dates look like \"2026-08\", and a current role has \"to\": null")
        elif len(ds) == 2 and ds[1] < ds[0]: bad.append(f"roles.json, {r['name']}: it ends before it starts")
        if odd(r["role"] + r["company"] + r["name"]): bad.append(f"roles.json, {r['name']}: characters the font cannot draw: {' '.join(odd(r['role'] + r['company'] + r['name']))}")
    if len(names) != len(set(names)): bad.append("roles.json: two roles have the same name")
    return bad
def check_estimates(E, R):
    E = E.get("roles") if isinstance(E, dict) else None; bad = []
    if not isinstance(E, dict): return ["estimates.json needs a 'roles' block"]
    for r in R:
        e = E.get(r["name"])
        if not isinstance(e, list) or not e: bad.append(f"estimates.json has nothing for {r['name']}, which is in roles.json"); continue
        if not all(isinstance(x, dict) and x.get("layer") in LAYERS and isinstance(x.get("share"), (int, float)) and x["share"] > 0 for x in e): bad.append(f"estimates.json, {r['name']}: each part needs a layer ({', '.join(LAYERS)}) and a share above 0"); continue
        if len({x["layer"] for x in e}) != len(e): bad.append(f"estimates.json, {r['name']}: a layer is there twice")
        if sum(x["share"] for x in e) != 100: bad.append(f"estimates.json, {r['name']}: the shares add up to {sum(x['share'] for x in e)}, not 100")
    return bad + [f"estimates.json has {k}, which is not in roles.json" for k in E if k not in {r["name"] for r in R}]
FIELDS = {"repo", "id", "always", "name", "line", "about", "drawing", "order", "live"}
def check_projects(P):
    if not isinstance(P, dict) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,49}", str(P.get("topic"))) or not isinstance(P.get("projects"), list): return ["projects.json needs a topic and a list called projects"]
    bad = []
    for e in P["projects"]:
        if not isinstance(e, dict) or not re.fullmatch(r"[\w.-]{1,100}", str(e.get("repo")), re.A): bad.append("projects.json: every entry needs a repo, the repository's name on GitHub"); continue
        w = f"projects.json, {e['repo']}: "
        if set(e) - FIELDS: bad.append(w + f"unknown field {', '.join(sorted(set(e) - FIELDS))}; use {', '.join(sorted(FIELDS))}")
        if e.get("drawing", "parts") not in {**DRAW, **KIND}: bad.append(w + f"no drawing called {e['drawing']!r}; there are {', '.join([*DRAW, *KIND])}")
        if not all(text(e.get(k, "x")) for k in ("name", "line", "about")): bad.append(w + "name, line and about must be text")
        if not isinstance(e.get("order", 0), (int, float)): bad.append(w + "order must be a number")
        if e.get("live") not in (None, False) and not live(e["live"]): bad.append(w + "live must be a web address, or false for none")
    return bad

# ---------------------------------------------------------------- products
RULES = (("agent", "agent agents ai-agent ai-agents agentic agentic-ai agentic-workflow llm llms chatbot rag mcp langchain langgraph google-adk generative-ai openai gemini"),
         ("model", "machine-learning deep-learning ml neural-network computer-vision nlp pytorch tensorflow keras data-science reinforcement-learning recommendation-system"),
         ("data", "database sql postgresql etl data data-engineering data-pipeline analytics kafka spark duckdb visualization dashboard"),
         ("terminal", "cli command-line terminal shell tui bash automation developer-tools linter"),
         ("api", "api rest rest-api graphql grpc backend microservices server fastapi django flask express redis websocket queue"),
         ("infra", "infrastructure infrastructure-as-code iac terraform docker kubernetes k8s helm devops ansible cloud aws gcp azure platform-engineering serverless"),
         ("web", "web website frontend react nextjs vue svelte css tailwindcss ui webapp portfolio game threejs"),
         ("parts", "library package sdk framework template boilerplate starter-kit"))          # first in this list wins a tie
BYLANG = {"Jupyter Notebook": "model", "HCL": "infra", "Dockerfile": "infra", "Shell": "terminal", "PowerShell": "terminal", "Rust": "terminal", "Go": "api", "Java": "api", "Kotlin": "api", "C#": "api", "PHP": "api", "Ruby": "api", "TypeScript": "web", "JavaScript": "web", "HTML": "web", "CSS": "web", "Vue": "web", "Svelte": "web", "Dart": "web", "Python": "terminal", "PLpgSQL": "data", "SQL": "data", "R": "data"}
def kinds(topics, language):
    """The drawings that fit a repository, best first: by how many of its topics point to one, then by its main language."""
    score = {k: sum(t in w.split() for t in topics) for k, w in RULES}; fit = [k for k in sorted(score, key=lambda k: -score[k]) if score[k]]
    return fit or [BYLANG.get(language, "parts")]
def entry(P, r):
    """The hand-written entry for a repository: by its number, which survives a rename, else by its name."""
    E = P["projects"]; return next((e for e in E if e.get("id") == r["id"]), None) or next((e for e in E if "id" not in e and e["repo"].lower() == r["repo"].lower()), {})
def products(P, G):
    out, used = [], []
    for k, r in enumerate(G["products"]):
        e = entry(P, r); name = drawn(e.get("name")) or drawn(r["repo"]); full = plain(e.get("line") or r["description"] or (f"{r['language']} project" if r["language"] else ""))
        full = re.sub(rf"(?i)^(?:{re.escape(name)}|{re.escape(r['repo'])})\s*(?:[-–—:|]+|\bis\b)\s*", "", full) or full; full = full[:1].upper() + full[1:]; d = e.get("drawing")
        if not d: fit = kinds(r["topics"], r["language"]); d = min(fit, key=lambda f: (used.count(f), fit.index(f)))
        used.append(d); out.append({"name": name, "label": plain(e.get("name")) or r["repo"], "line": full, "about": plain(e.get("about")) or full, "live": None if e.get("live") is False else live(e.get("live")) or live(r["homepage"]), "url": link(r["url"]), "drawing": d, "seed": int(r["id"]), "language": drawn(r["language"]), "order": e.get("order", k + 1)})
    return sorted(out, key=lambda p: p["order"])

def build(data, today):
    """data: the files by name. today: a date in India time. Returns every name the charts use."""
    NOW = today.year * 12 + today.month - 1; ROLES = []
    for r in data["roles"]:
        a = ym(r["from"]); b = NOW if r.get("to") is None else ym(r["to"]); ROLES.append({**r, "from": a, "to": b, "now": r.get("to") is None, "a": myear(a), "b": "now" if r.get("to") is None else myear(b), "months": max(1, b - a)})
    old = min(ROLES, key=lambda r: r["from"]); est = data["estimates"]["roles"]; PRODUCTS = products(data["projects"], data["github"])
    return {"STACK": data["stack"], "NTOOLS": sum(len(g["tools"]) + sum(map(len, g.get("inside", {}).values())) for g in data["stack"]), "ROLES": ROLES, "NOW": NOW, "OLDEST": old, "CAREER": NOW - old["from"],
            "WORK": {r["name"]: sorted(est[r["name"]], key=lambda e: LAYERS.index(e["layer"])) for r in ROLES}, "PRODUCTS": PRODUCTS, "COMMITS": data["commits"]["days"], "TODAY": today}

def rows(data, today):
    """The clickable product rows for README.md."""
    out = ["| Project | What it does | |", "|---|---|---|"]
    for p in products(data["projects"], data["github"]):
        go = f"[Live&nbsp;demo]({p['live']})" if p["live"] else ""
        out.append(f"| **[{md(p['label'])}]({p['url']})** | {md(shorten(p['about'], lambda s: len(s) <= 160))} | {go} |")
    return "\n".join(out)
