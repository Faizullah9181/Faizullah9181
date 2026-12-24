"""Local preview of README.md: rendered by GitHub's own markdown API, reloads itself when a file changes.

    python studio/preview.py [port]     # needs the gh CLI, signed in
"""
import functools
import http.server
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4180
PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>README preview</title>
<style>body{margin:0;font:16px/1.5 -apple-system,"Segoe UI",sans-serif}body.dark{background:#0d1117;color:#f0f6fc}
nav{position:sticky;top:0;z-index:2;display:flex;gap:8px;align-items:center;padding:8px 16px;background:inherit;border-bottom:1px solid #8885;font-size:13px}
nav button{font:inherit;padding:4px 12px;border:1px solid #8888;border-radius:6px;background:none;color:inherit;cursor:pointer}
nav button.on{background:#1f6feb;color:#fff;border-color:#1f6feb}nav span{margin-left:auto;opacity:.7}
main{max-width:846px;margin:24px auto;border:1px solid #8884;border-radius:6px;padding:24px;box-sizing:border-box}
main.phone{max-width:390px;padding:16px}img{max-width:100%}a{color:#0969da;text-decoration:none}.dark a{color:#4493f8}
h2{font-size:1.5em;border-bottom:1px solid #8883;padding-bottom:.3em;margin:24px 0 16px}
table{border-collapse:collapse;display:block;overflow:auto}td,th{border:1px solid #8884;padding:6px 13px;text-align:left}</style>
<body><nav><button data-k=phone>Phone</button><span id=s>live</span></nav><main></main>
<script>
const st={...JSON.parse(localStorage.st||'{}'),dark:true},m=document.querySelector('main');let v='',html='';
function draw(){document.body.className=st.dark?'dark':'';m.className=st.phone?'phone':'';m.innerHTML=html;
 m.querySelectorAll('picture').forEach(p=>{const i=p.querySelector('img'),all=[...p.querySelectorAll('source')];
  const hit=all.find(s=>{const q=s.media;return !/reduced-motion/.test(q)&&(!/max-width/.test(q)||st.phone)&&(!/dark/.test(q)||st.dark)});
  if(hit)i.setAttribute('src',hit.getAttribute('srcset'));all.forEach(s=>s.remove())});
 m.querySelectorAll('img').forEach(i=>i.src=i.getAttribute('src').split('?')[0]+'?v='+v);
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.k=='phone'?st.phone:b.dataset.k=='dark'?st.dark:!st.dark))}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{const k=b.dataset.k;if(k=='phone')st.phone=!st.phone;else st.dark=k=='dark';localStorage.st=JSON.stringify(st);draw()});
async function tick(){try{const r=await(await fetch('/__state')).json();if(r.v!=v){v=r.v;html=r.html;draw();s.textContent='updated '+new Date().toLocaleTimeString()}}catch(e){s.textContent='waiting'}setTimeout(tick,1500)}tick()
</script>"""
cache = {}


def render(md):
    if md not in cache:
        r = subprocess.run(["gh", "api", "markdown", "--input", "-"], capture_output=True,
                           input=json.dumps({"text": md, "mode": "gfm", "context": "Faizullah9181/Faizullah9181"}).encode())
        cache.clear()
        cache[md] = r.stdout.decode("utf-8") or f"<pre>{r.stderr.decode()}</pre>"
    return cache[md]


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            return self.reply(PAGE.encode(), "text/html; charset=utf-8")
        if self.path == "/__state":
            files = [ROOT / "README.md", *sorted((ROOT / "assets").rglob("*.*"))]
            stamp = str(hash(tuple(f.stat().st_mtime_ns for f in files)) & 0xFFFFFFFF)
            body = json.dumps({"v": stamp, "html": render((ROOT / "README.md").read_text(encoding="utf-8"))})
            return self.reply(body.encode(), "application/json")
        return super().do_GET()

    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


print(f"http://localhost:{PORT}")
http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(Handler, directory=str(ROOT))).serve_forever()
