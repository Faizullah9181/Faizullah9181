"""python studio/charts/test_refresh.py   No network: GitHub is simulated. Every test works on a copy of testdata/, a frozen set,
so the tests keep passing when the real data changes."""
import contextlib, hashlib, io, json, os, random, re, shutil, tempfile, unittest
import xml.etree.ElementTree as ET
from datetime import date, datetime
from pathlib import Path
from unittest import mock
import charts, facts, refresh
HERE = Path(__file__).resolve().parent; TODAY = date(2026, 12, 23); DATA = facts.load(HERE / "testdata"); TOPIC = DATA["projects"]["topic"]
PAGE = f"# Hello\r\n\r\nabove | <b>text</b>\r\n{refresh.START}\r\nold rows\r\n{refresh.END}\r\nbelow\r\n"

def repo(name, k=0, **more):
    """A made-up repository as GitHub's list returns it."""
    return {"id": 9000 + k, "name": name, "private": False, "fork": False, "archived": False, "created_at": f"2027-01-{k % 28 + 1:02}T00:00:00Z", "pushed_at": f"2027-02-{k % 28 + 1:02}T00:00:00Z", "description": "A small tool", "language": "Python", "topics": [TOPIC], "homepage": "", **more}
def six(): return [repo(p["repo"], k, id=p["id"], topics=list(p["topics"]), description=p["description"], language=p["language"], homepage=p["homepage"], created_at="2026-04-01T00:00:00Z", pushed_at=f"2026-12-{k + 1:02}T00:00:00Z") for k, p in enumerate(DATA["github"]["products"])]
class Hub:
    """Answers refresh.get. fail: text in an address that should fail."""
    def __init__(s, repos, fail=None, body=None, days=None, calendar=None): s.R, s.fail, s.body, s.days, s.calendar = repos, fail, body, DATA["commits"]["days"] if days is None else days, calendar
    def __call__(s, url, token=None, tries=3, body=None):
        if s.fail and s.fail in url: raise refresh.Refused(f"{url} answered 500")
        if "/users/" in url: k = int(re.search(r"&page=(\d+)", url).group(1)); return s.body if s.body is not None else json.dumps(s.R[(k - 1) * 100:k * 100])
        if s.calendar: return s.calendar
        v = json.loads(body)["variables"]
        if "a" not in v: return json.dumps({"data": {"user": {"createdAt": "2021-01-18T14:40:30Z"}}})
        D = [{"date": k, "contributionCount": n} for k, n in s.days.items() if k[:4] == v["a"][:4]]; return json.dumps({"data": {"user": {"contributionsCollection": {"contributionCalendar": {"totalContributions": sum(d["contributionCount"] for d in D), "weeks": [{"contributionDays": D}]}}}}})

class Case(unittest.TestCase):
    def setUp(s):
        s.dir = Path(tempfile.mkdtemp()); s.addCleanup(shutil.rmtree, s.dir); shutil.copytree(HERE / "testdata", s.dir / "data"); s.md = s.dir / "README.md"; s.md.write_bytes(PAGE.encode()); s.ok(six()); s.before = s.state()
    def state(s): return {str(p.relative_to(s.dir)): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns) for p in sorted(s.dir.rglob("*")) if p.is_file()}
    def run_(s, repos=None, *a, today=TODAY, env=None, **k):
        class Clock(datetime):
            @classmethod
            def now(cls, tz=None): return datetime(today.year, today.month, today.day, 9, tzinfo=tz)
        s.err, s.log = io.StringIO(), io.StringIO()
        with mock.patch.object(refresh, "get", Hub(repos or [], **k)), mock.patch.object(refresh, "datetime", Clock), mock.patch.dict(os.environ, {"PROFILE_LOGIN": "someone", "GITHUB_TOKEN": "t"} if env is None else env, clear=True), contextlib.redirect_stdout(s.log), contextlib.redirect_stderr(s.err):
            return refresh.main([*a, "--data", str(s.dir / "data"), "--out", str(s.dir / "svg"), "--readme", str(s.md)])
    def ok(s, repos, *a, **k): s.assertEqual(s.run_(repos, *a, **k), 0, s.err.getvalue())
    def refused(s, *a, says="", **k): s.assertEqual(s.run_(*a, **k), 1); s.assertEqual(s.state(), s.before); s.assertIn(says, s.err.getvalue())
    def rows(s): return [l for l in s.md.read_bytes().decode().split("\r\n") if l.startswith("| **")]
    def svg(s, n="products-desktop"): return (s.dir / "svg" / f"{n}.svg").read_text(encoding="utf-8")
    def edit(s, f, old, new): p = s.dir / f"data/{f}.json"; t = p.read_text(encoding="utf-8"); s.assertIn(old, t); p.write_text(t.replace(old, new, 1), encoding="utf-8"); s.before = s.state()

    # ---- products come and go
    def test_unchanged_run_touches_nothing(s): s.ok(six()); s.assertEqual(s.state(), s.before); s.assertIn("0 of 13", s.log.getvalue())
    def test_only_the_marked_part_of_the_readme_changes(s): t = s.md.read_bytes().decode(); s.assertTrue(t.startswith("# Hello\r\n\r\nabove | <b>text</b>\r\n") and t.endswith("\r\nbelow\r\n")); s.assertNotIn("old rows", t); s.assertEqual(len(s.rows()), 6); s.assertEqual(t.count("\n"), t.count("\r\n"))
    def test_seventh_product(s):
        s.ok(six() + [repo("queue-watch", 1, description="Watches job queues and says which one is stuck", topics=[TOPIC, "cli"], homepage="https://queue.test-site.dev")]); s.assertEqual(len(s.rows()), 7)
        s.assertIn("queue&#45;watch", s.rows()[6]); s.assertIn("(https://github.com/someone/queue-watch)", s.rows()[6]); s.assertIn("[Live&nbsp;demo](https://queue.test-site.dev)", s.rows()[6]); s.assertIn("queue-watch", s.svg()); s.assertIn("queue-watch", s.svg("products-phone"))
    def test_twelfth_and_more(s):
        more = [repo(f"extra-{k:02}", k) for k in range(1, 7)]; s.ok(six() + more); s.assertEqual(len(s.rows()), 12); s.assertNotIn("more than", s.log.getvalue())
        s.ok(six() + more + [repo("extra-07", 7)]); s.assertEqual(len(s.rows()), 12); s.assertIn("more than 12", s.log.getvalue()); s.assertIn("without Gigan", s.log.getvalue()); s.assertIn("extra&#45;07", s.rows()[-1])
    def test_topic_removed(s): s.ok(six() + [repo("extra", 1)]); s.assertEqual(len(s.rows()), 7); s.ok(six() + [repo("extra", 1, topics=[])]); s.assertEqual({k: v[0] for k, v in s.state().items()}, {k: v[0] for k, v in s.before.items()})
    def test_forks_archives_and_private_ones_stay_out(s): s.ok(six() + [repo("a", 1, fork=True), repo("b", 2, archived=True), repo("c", 3, private=True), repo("d", 4, topics=["other"])]); s.assertEqual(s.state(), s.before)
    def test_second_page_of_repositories(s): s.ok([repo(f"old-{k}", k, topics=[]) for k in range(130)] + six() + [repo("late", 500)]); s.assertEqual(len(s.rows()), 7)
    def test_deleted_or_private_product(s):
        s.ok(six()[1:]); s.assertEqual(len(s.rows()), 5); s.assertNotIn("Gigan", s.svg()); s.assertIn("gone or private", s.log.getvalue()); r = six(); r[2]["private"] = True; s.ok(r); s.assertNotIn("Kachua", s.svg())
    def test_renamed_product(s): r = six(); r[2]["name"] = "kachua-app"; s.ok(r); s.assertEqual(len(s.rows()), 6); s.assertIn("[Kachua](https://github.com/someone/kachua-app)", s.rows()[2]); s.assertIn("Kachua", s.svg())
    def test_override(s):
        s.edit("projects", '\n ]', ',\n  {"repo": "extra", "name": "Extra Thing", "line": "Does one thing", "order": 1.5, "drawing": "model", "live": false}\n ]'); s.ok(six() + [repo("extra", 1, homepage="https://extra.dev")]); s.assertIn("[Extra Thing]", s.rows()[1]); s.assertIn("Does one thing", s.svg()); s.assertNotIn("extra.dev", s.rows()[1]); s.ok(six()); s.assertEqual(len(s.rows()), 6)
    def test_repository_without_code_or_description(s): s.ok(six() + [repo("empty", 1, language=None, description=None)]); s.assertEqual(len(s.rows()), 7)

    # ---- untrusted text
    def test_hostile_text(s):
        bad = '<script>alert(1)</script> | a `b` [x](javascript:alert(1)) <img src=x onerror=y> ]]> &lt; $(rm x) "q" \'q\' **b** \\ @someone www.evil.dev\n| new | row |\n<!-- projects:end -->\u202e\u0000\x07'
        for k, home in enumerate(("javascript:alert(1)", "data:text/html,x", "//evil.dev", "https://user:pass@evil.dev", "https://evil.dev/a)b|c <d>\"'", "http://localhost:3000", "http://127.0.0.1", "ftp://evil.dev", "https://github.com/someone/x", "https://evil.dev\n| x |")):
            with s.subTest(home):
                s.ok(six() + [repo("bad", 1, description=bad, homepage=home, language="<b>|", topics=[TOPIC, "<script>"])]); t = s.md.read_bytes().decode(); s.assertEqual(len(s.rows()), 7); r = s.rows()[6]; s.assertEqual(r.count("|"), 4); s.assertEqual(t.count(refresh.END), 1); s.assertTrue(t.endswith("\r\nbelow\r\n"))
                s.assertNotRegex(r.replace("**[", "").replace("]**", ""), r"[<>`\\\u202e]"); s.assertNotIn("javascript:", r); s.assertNotIn("www.", r); s.assertTrue(all(u.startswith(("https://", "http://")) for u in re.findall(r"\]\(([^)]*)\)", r))); s.assertEqual("[Live&nbsp;demo](https://evil.dev/a%29b%7Cc" in r, k == 4); s.assertEqual("Live&nbsp;demo" in r, k == 4)
                for f in (s.dir / "svg").glob("*.svg"):
                    x = ET.fromstring(f.read_text(encoding="utf-8")); s.assertLessEqual({e.tag.split("}")[1] for e in x.iter()}, {"svg", "title", "desc", "style", "defs", "clipPath", "g", "use", "path", "rect", "circle", "ellipse"}); s.assertFalse([a for e in x.iter() for a in e.attrib if a.startswith("on") or (a.endswith("href") and not e.attrib[a].startswith("#"))])
    def test_names_in_other_scripts(s): s.ok(six() + [repo("kachua-2", 1, description="कछुआ 🐢 draws maps — naïvely :rocket:")]); s.assertIn("कछुआ", s.rows()[6]); s.assertIn("draws maps", s.svg())
    def test_long_names_and_descriptions(s):
        long = "a-very-long-repository-name-that-goes-on-and-on-until-the-limit-of-one-hundred-characters-is-reached"; d = "Converts supercalifragilistic configuration repositories into documentation that people can read, compare and search, with a history of every change since the first commit"
        s.ok(six() + [repo(long, 1, description=d, homepage="https://long.dev"), repo("x", 2, description="W" * 300)])
        cell = s.rows()[6].split(" | ")[1]; s.assertTrue(cell.endswith("…")); s.assertIn(cell[:-1], d); s.assertIn(d[len(cell) - 1], " ,"); s.assertEqual(s.rows()[7].split("|")[2].strip(), "")
        w = set(re.findall(r"\w+", d)); s.assertTrue(all(facts.shorten(d, lambda t: len(t) <= k).rstrip("…") == "" or set(re.findall(r"\w+", facts.shorten(d, lambda t: len(t) <= k))) <= w for k in range(1, 170)))

    # ---- the stadium
    def test_new_commits_grow_the_stadium(s):
        old = sum(DATA["commits"]["days"].values()); s.assertIn(f"{old:,} contributions", s.svg("stadium-desktop")); D = {**DATA["commits"]["days"], "2026-12-24": 7}; s.ok(six(), days=D, today=date(2026, 12, 24)); s.assertIn(f"{old + 7:,} contributions", s.svg("stadium-phone")); s.assertIn("2026-12-24", (s.dir / "data/commits.json").read_text())
    def test_a_new_year_adds_a_tier(s): s.ok(six(), today=date(2027, 1, 2)); s.assertIn("to 2027 at the top", s.svg("stadium-desktop"))
    def test_every_thousand_moves_the_goal(s): n = sum(DATA["commits"]["days"].values()); g = (n // 1000 + 1) * 1000; s.assertIn(f"towards {g:,}.", s.svg("stadium-desktop")); s.ok(six(), days={**DATA["commits"]["days"], "2026-12-22": g - n + 35}); s.assertIn(f"towards {g + 1000:,}.", s.svg("stadium-desktop"))
    def test_bad_contributions(s):
        s.refused(six(), days={"2026-12-01": 3}, says="the contributions fell"); s.refused(six(), days={}, says="fell"); s.refused(six(), calendar='{"errors": [{}], "data": {"user": null}}', says="do not look right"); s.refused(six(), calendar='{"data": {"user": null}}'); s.refused(six(), calendar="[]"); s.refused(six(), calendar="<html>")
    def test_without_a_token_the_stadium_stays(s): s.ok(six(), env={"PROFILE_LOGIN": "someone"}, days={}); s.assertEqual(s.state(), s.before)
    def test_the_stadium_in_any_year(s):
        rnd = random.Random(5); D = dict(DATA["commits"]["days"])
        for y in range(2027, 2045):
            for _ in range(60): D[f"{y}-{rnd.randrange(1, 13):02}-{rnd.randrange(1, 29):02}"] = rnd.choice((1, 9, 40, 400, 1500))
            for t in (date(y, 1, 1), date(y, 7, 4), date(y, 12, 31)):
                with s.subTest(t): refresh.draw({**DATA, "commits": {"days": D}}, t)
        refresh.draw({**DATA, "commits": {"days": {"2026-12-20": 1}}}, TODAY)

    # ---- failures
    def test_any_failed_request(s):
        for f in ("/users/", "/graphql"):
            with s.subTest(f): s.refused(six(), fail=f)
    def test_implausible_answers(s):
        s.refused([]); s.refused(six()[:2], says="only 2 of the 6"); s.refused([repo("other", k) for k in range(3)]); s.refused(six(), body='{"message": "x"}'); s.refused(six(), body="<html>"); s.refused(six(), body='[{"id": 1, "name": "../x", "topics": []}]');
        s.ok(six()[:2], "--accept-lower"); s.assertEqual(len(s.rows()), 2)
    def test_login(s): s.refused(six(), env={}, says="PROFILE_LOGIN"); s.refused(six(), env={"PROFILE_LOGIN": "a/../b"})
    def test_drawing_fault(s):
        with mock.patch.object(charts.Svg, "check", lambda self: ["overlap"]): s.refused(six())
    def test_readme_markers(s):
        s.md.write_bytes(b"no table"); s.ok(six()); s.assertEqual(s.md.read_bytes(), b"no table")
        for t in (refresh.START, refresh.END + refresh.START, PAGE + PAGE): s.md.write_bytes(t.encode()); s.before = s.state(); s.refused(six(), says="the README needs")
        s.md.unlink(); s.before = s.state(); s.refused(six(), says="no README.md")

    # ---- the hand-edited files
    def test_one_line_adds_a_tool(s): s.edit("stack", '"LangGraph",', '"LangGraph",\n   "CrewAI",'); s.ok(six()); s.assertIn("in the stack, 94 in", s.svg("stack-desktop")); s.assertIn("CrewAI", s.svg("stack-phone"))
    def test_clear_messages(s):
        keep = {f: (s.dir / f"data/{f}.json").read_text(encoding="utf-8") for f in ("stack", "roles", "estimates", "projects")}
        for f, a, b, says in (("stack", '"LangGraph",', '"LangGraph"', "stack.json, line"), ("stack", '"LangGraph"', '"Redis"', "Redis is listed twice"), ("stack", '"LangGraph"', '"語"', "cannot draw"), ("stack", '"layer": "Agents"', '"layer": "Agent"', "must be one of"), ("stack", '"LangGraph"', '7', "a name in quotes"),
                ("roles", '"2025-11"', '"Nov 2025"', "dates look like"), ("roles", '"from": "2025-11"', '"from": "2026-11"', "ends before it starts"), ("roles", '"name": "GUS"', '"name": "New Co"', "nothing for New Co"), ("estimates", '"share": 60', '"share": 50', "add up to 90, not 100"),
                ("projects", '"drawing": "gigan"', '"drawing": "whale"', "no drawing called 'whale'"), ("projects", '"always": true', '"allways": true', "unknown field allways"), ("projects", '"topic": "showcase"', '"topic": "Show Case"', "needs a topic")):
            with s.subTest(says): s.edit(f, a, b); s.refused(six(), says=says); (s.dir / f"data/{f}.json").write_text(keep[f], encoding="utf-8")
    def test_time_moves_the_roles(s):
        s.ok(six(), today=date(2027, 2, 3)); s.assertIn("4 yr, five roles", s.svg("roles-desktop")); s.ok(six(), today=date(2031, 6, 3)); s.assertIn("8 yr 4 mo", s.svg("roles-phone"))

    def test_more_jobs(s):
        d = json.loads(json.dumps(DATA)); d["roles"][0]["to"] = "2027-03"
        for k in range(4): d["roles"].append({"name": f"Northwind {k}", "role": "Principal Platform Engineer", "company": "Northwind Trading", "from": f"{2027 + k}-03", "to": None if k == 3 else f"{2028 + k}-03"}); d["estimates"]["roles"][f"Northwind {k}"] = [{"layer": "Agents", "share": 70}, {"layer": "Cloud", "share": 30, "label": "Cloud, DevOps"}]
        o = refresh.draw(d, date(2031, 1, 5)); s.assertIn("last six roles", o["layers-desktop.svg"]); s.assertIn("nine roles", o["roles-phone.svg"])

    # ---- layout: any number of products, any text
    def test_many_shapes(s):
        rnd = random.Random(4); W = "agent tool for the cloud WWWWWW data-pipeline a supercalifragilistic-configuration map of it all in one place iiii &<>".split(); L = ["Python", "TypeScript", "Go", "Rust", "Jupyter Notebook", "HCL", "C++", "Visual Basic .NET", "PLpgSQL", None]; tags = [t for _, w in facts.RULES for t in w.split()]
        for k in range(150):
            N = rnd.randrange(1, 13); R = six(); rnd.shuffle(R); R = (R + [repo("-".join(rnd.choice(W).strip("&<>") or "x" for _ in range(rnd.randrange(1, 7)))[:100], q, id=rnd.randrange(10 ** 9), description=" ".join(rnd.choice(W) for _ in range(rnd.randrange(0, 30))), language=(l := rnd.choice(L)), topics=[TOPIC, *rnd.sample(tags, rnd.randrange(4))], homepage=rnd.choice(["", "https://a.dev"])) for q in range(12)])[max(0, 6 - N):][:N]
            G = {"products": [{"repo": r["name"], "id": r["id"], "url": "https://github.com/someone/x", "description": r["description"], "language": r["language"] or "", "topics": r["topics"], "homepage": r["homepage"]} for r in R]}
            with s.subTest(k=k, N=N): refresh.draw({**DATA, "github": G}, TODAY)

if __name__ == "__main__": unittest.main()
