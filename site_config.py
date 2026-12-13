#!/usr/bin/env python3
"""Run from the repo root.
  python3 tools/site_config.py domain https://www.example.com   # rewrites every absolute URL + writes CNAME
  python3 tools/site_config.py gbp "https://..."                # footer link (both pages) + JSON-LD sameAs
  python3 tools/site_config.py price 325                        # every $ amount in html + llms.txt + schema
"""
import re, sys
from pathlib import Path
rd = lambda p: Path(p).read_text(encoding="utf-8")
def wr(p, s): Path(p).write_text(s, encoding="utf-8")
FILES = [f for f in ("index.html","completed.html","sitemap.xml","robots.txt","llms.txt") if Path(f).exists()]
cmd, arg = (sys.argv + [None, None])[1:3]
if cmd == "domain" and arg:
    new = arg.rstrip("/") + "/"
    old = re.search(r'<link rel="canonical" href="([^"]+/)"', rd("index.html")).group(1)
    for f in FILES: wr(f, rd(f).replace(old, new))
    host = re.sub(r"^https?://", "", new).strip("/")
    if "/" not in host: wr("CNAME", host + "\n")
    print(f"{old} -> {new}" + ("  (CNAME written)" if "/" not in host else "  (path URL: no CNAME)"))
elif cmd == "gbp" and arg:
    link = f'<!-- GBP-LINK-START --> · <a href="{arg}" rel="noopener" style="color:var(--muted)">Google Business Profile</a><!-- GBP-LINK-END -->'
    for f in ("index.html", "completed.html"):
        s = re.sub(r"<!-- GBP-LINK-START -->.*?<!-- GBP-LINK-END -->", lambda m: link, rd(f), flags=re.S)
        if f == "index.html": s = re.sub(r'"sameAs": \[[^\]]*\]', lambda m: f'"sameAs": ["{arg}"]', s)
        wr(f, s)
    print("GBP link set")
elif cmd == "price" and arg and arg.isdigit():
    old = re.search(r'"price": "(\d+)"', rd("index.html")).group(1)
    for f in FILES:
        s = rd(f).replace("$" + old, "$" + arg).replace(f'"price": "{old}"', f'"price": "{arg}"'); wr(f, s)
    print(f"{old} -> {arg}")
else:
    sys.exit(__doc__)
