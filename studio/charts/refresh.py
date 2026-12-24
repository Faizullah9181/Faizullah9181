"""Redraws the profile charts and the product rows in README.md. Python 3.11 or later, standard library only.

    python studio/charts/refresh.py             fetch, check, redraw
    python studio/charts/refresh.py --offline   redraw from the files in data/, no network

Fetching needs the account name in PROFILE_LOGIN, or GITHUB_REPOSITORY_OWNER, which GitHub Actions sets by itself. GITHUB_TOKEN is
needed for the contributions; without it the stadium keeps the ones it has.

Which products: the entries in projects.json marked "always", and every public repository of the account that carries the topic named there,
unless it is a fork or archived. A repository that is gone or private drops out. More than twelve: the twelve pushed to most recently.

All or nothing: every reply is checked and everything is drawn in memory before the first file is written. If anything fails, all files stay
as they are and the exit code is 1. A run that finds nothing new writes nothing."""
import argparse, json, os, re, sys, tempfile, time, urllib.error, urllib.request
from datetime import date, datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import charts, facts
from facts import MOST, Refused
START, END = "<!-- projects:start -->", "<!-- projects:end -->"

# ---------------------------------------------------------------- network
def get(url, token=None, tries=3, body=None):
    h = {"User-Agent": "profile-charts", "Accept": "application/vnd.github+json"} | ({"Authorization": f"Bearer {token}"} if token else {}); what = url.split("?")[0]
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h, data=body), timeout=30) as r: return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code < 500 or k == tries - 1: raise Refused(f"{what} answered {e.code}" + (", probably the rate limit" if e.code in (403, 429) else "")) from None
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if k == tries - 1: raise Refused(f"{what} could not be reached: {e}") from None
        time.sleep(2 * (k + 1))

def repositories(login, token):
    """Every public repository of the account."""
    out, page = [], 1
    while True:
        rows = json.loads(get(f"https://api.github.com/users/{login}/repos?type=owner&per_page=100&page={page}", token))
        if not isinstance(rows, list): raise Refused("the list of repositories is not a list")
        out += rows
        if len(rows) < 100: break
        page += 1
    for r in out:
        if not isinstance(r, dict) or not isinstance(r.get("id"), int) or not re.fullmatch(r"[\w.-]{1,100}", str(r.get("name")), re.A) or not isinstance(r.get("topics"), list): raise Refused("the list of repositories does not look right")
    return [r for r in out if not r.get("private") and r.get("visibility", "public") == "public"]

def commits(login, token, today):
    """Every day with contributions since the account began, private ones included when the account shows them. One question per year."""
    def ask(q, **v):
        r = json.loads(get("https://api.github.com/graphql", token, body=json.dumps({"query": q, "variables": {"login": login, **v}}).encode()))
        try: return r["data"]["user"] if not r.get("errors") else 1 / 0
        except (KeyError, TypeError, AttributeError, ZeroDivisionError): raise Refused("the contributions do not look right") from None
    days = {}
    try:
        for y in range(int(ask("query($login:String!){user(login:$login){createdAt}}")["createdAt"][:4]), today.year + 1):
            c = ask("query($login:String!,$a:DateTime!,$b:DateTime!){user(login:$login){contributionsCollection(from:$a,to:$b){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}", a=f"{y}-01-01T00:00:00Z", b=f"{y}-12-31T23:59:59Z")["contributionsCollection"]["contributionCalendar"]
            got = {d["date"]: d["contributionCount"] for w in c["weeks"] for d in w["contributionDays"] if d["contributionCount"]}
            if sum(got.values()) != c["totalContributions"] or not all(date.fromisoformat(k).year == y and isinstance(v, int) and v > 0 for k, v in got.items()): raise Refused(f"the contributions of {y} do not add up")
            days |= got
    except (KeyError, TypeError, ValueError): raise Refused("the contributions do not look right") from None
    return dict(sorted(days.items()))

# ---------------------------------------------------------------- choose and check
def choose(P, repos, log=print):
    """The repositories on the page, in page order: the listed ones as listed, then the ones with the topic, oldest first."""
    ids = {r["id"]: r for r in repos}; names = {r["name"].lower(): r for r in repos}; out = []
    for e in P["projects"]:
        if not e.get("always"): continue
        r = ids.get(e["id"]) if "id" in e else names.get(e["repo"].lower())
        if not r: log(f"{e['repo']} is gone or private, so it is left out"); continue
        if "id" not in e: log(f"tip: add \"id\": {r['id']} to {e['repo']} in projects.json, so that a rename does not lose it")
        out.append(r)
    have = {r["id"] for r in out}; out += sorted((r for r in repos if P["topic"] in r["topics"] and not r.get("fork") and not r.get("archived") and r["id"] not in have), key=lambda r: (str(r.get("created_at")), r["id"]))
    if len(out) > MOST:
        keep = {r["id"] for r in sorted(out, key=lambda r: str(r.get("pushed_at")), reverse=True)[:MOST]}; log(f"{len(out)} products, more than {MOST}: showing the {MOST} pushed to most recently, without {', '.join(r['name'] for r in out if r['id'] not in keep)}"); out = [r for r in out if r["id"] in keep]
    return out

def fetch(data, today, accept_lower=False):
    login, token = os.environ.get("PROFILE_LOGIN") or os.environ.get("GITHUB_REPOSITORY_OWNER"), os.environ.get("GITHUB_TOKEN")
    if not login: raise Refused("set PROFILE_LOGIN or GITHUB_REPOSITORY_OWNER")
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", login): raise Refused("that is not a GitHub account name")
    old = {p["id"]: p for p in data["github"]["products"]}; shown = choose(data["projects"], repositories(login, token)); new = []
    if not shown: raise Refused("GitHub shows none of the products")
    left = sum(r["id"] in old for r in shown)
    if left * 2 < len(old) and not accept_lower: raise Refused(f"only {left} of the {len(old)} products on the page are left. If that is right, run once with --accept-lower")
    for r in shown:
        new.append({"repo": r["name"], "id": r["id"], "url": f"https://github.com/{login}/{r['name']}", "description": facts.plain(r.get("description")), "language": facts.plain(r.get("language")), "topics": sorted(str(t) for t in r["topics"]), "homepage": facts.link(r.get("homepage")) or ""})
    was = data["commits"]["days"]; days = was
    if token:
        days = commits(login, token, today); a, b = sum(was.values()), sum(days.values())
        if b < a * .9 and not accept_lower: raise Refused(f"the contributions fell from {a} to {b}. If that is right, run once with --accept-lower")
    else: print("no GITHUB_TOKEN, so the stadium keeps the contributions it has")
    print(f"{len(new)} products, {sum(days.values())} contributions"); return {**data, "github": {"products": new}, "commits": {"days": days}}

# ---------------------------------------------------------------- draw and write
def draw(data, today):
    """Every SVG as text. Refuses if any words collide, leave the card or fall below the smallest size."""
    charts.use(facts.build(data, today)); out, bad = {}, []
    for name, f in charts.CHARTS.items():
        for ph in (False, True):
            file = f"{name}-{'phone' if ph else 'desktop'}.svg"
            s = f(ph); out[file] = s.render(); bad += [f"{file}: {b}" for b in s.check()]; small = min(b[5] for b in s.boxes)
            if small < (14 if ph else 13): bad.append(f"{file}: type at {small}")
    if bad: raise Refused("the drawing has faults. " + "; ".join(bad[:6]))
    return out

def readme(text, rows):
    """The README with new rows between the two markers, and nothing else touched."""
    if START not in text and END not in text: return text          # no table wanted
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END): raise Refused(f"the README needs one {START} and, after it, one {END}")
    nl = "\r\n" if "\r\n" in text else "\n"; a, b = text.index(START) + len(START), text.index(END); return text[:a] + nl + rows.replace("\n", nl) + nl + text[b:]

def write(files):
    """All temporary files first, then the renames, so an error cannot leave a mix. Files that would not change are not touched."""
    done = []
    try:
        for path, new in files.items():
            if path.exists() and path.read_bytes() == new: continue
            path.parent.mkdir(parents=True, exist_ok=True); fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
            with os.fdopen(fd, "wb") as f: f.write(new)
            os.chmod(tmp, 0o644); done.append((tmp, path))
        for tmp, path in done: os.replace(tmp, path)
    finally:
        for tmp, _ in done: Path(tmp).unlink(missing_ok=True)
    return len(done)

def main(argv=None):
    a = argparse.ArgumentParser(description="Redraws the profile charts and the product rows in README.md.")
    a.add_argument("--offline", action="store_true", help="use the files in data/, no network"); a.add_argument("--date", type=date.fromisoformat, help="draw as if today were this date, with --offline")
    a.add_argument("--accept-lower", action="store_true", help="accept that most products, or many contributions, are gone")
    a.add_argument("--data", type=Path, default=HERE / "data"); a.add_argument("--out", type=Path, default=ROOT / "assets/charts"); a.add_argument("--readme", type=Path, default=ROOT / "README.md"); o = a.parse_args(argv)
    if o.date and not o.offline: a.error("--date needs --offline")
    today = o.date or datetime.now(facts.IST).date()
    try:
        data = facts.load(o.data)
        if not o.readme.exists(): raise Refused(f"there is no {o.readme.name}")
        old = o.readme.read_bytes().decode("utf-8"); readme(old, ""); new = data if o.offline else fetch(data, today, o.accept_lower)
        files = {o.out / f: t.encode() for f, t in draw(new, today).items()}; files[o.readme] = readme(old, facts.rows(new, today)).encode()
        if not o.offline: files |= {o.data / f"{f}.json": (json.dumps(new[f], indent=1, ensure_ascii=False) + "\n").encode() for f in ("github", "commits")}
        k = write(files)
    except Exception as e:
        print(f"nothing was changed: {e if isinstance(e, Refused) else f'{type(e).__name__}: {e}'}", file=sys.stderr); return 1
    print(f"{k} of {len(files)} files changed, as of {today}"); return 0

if __name__ == "__main__": sys.exit(main())
