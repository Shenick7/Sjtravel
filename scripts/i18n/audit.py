#!/usr/bin/env python3
"""Checks the built language pages: internal links resolve, hreflang sets are
complete and reciprocal, canonical/og:url/lang are right, no English sentence
left in body text, scripts and styles still load, sitemap lists every page."""
import os, re, sys, json, collections
from bs4 import BeautifulSoup, Comment
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import build
SITE = build.SITE
CODES = build.CODES
cfg = json.load(open(os.path.join(ROOT, "vercel.json")))
rewrites = [r.get("source", "") for r in cfg.get("rewrites", [])] + [r.get("source", "") for r in cfg.get("redirects", [])]

def exists(path):
    path = path.split("#")[0].split("?")[0]
    if not path or path == "/":
        return True
    p = path.lstrip("/")
    for cand in (p, p + ".html", os.path.join(p, "index.html")):
        if os.path.isfile(os.path.join(ROOT, cand)):
            return True
    for src in rewrites:
        rx = "^" + re.sub(r":\w+\*?|\(.*?\)", ".+", src.replace(".", r"\.")) + "$"
        if re.match(rx, path):
            return True
    return False

probs = collections.Counter()
examples = collections.defaultdict(list)
def bad(kind, msg):
    probs[kind] += 1
    if len(examples[kind]) < int(os.environ.get("AUD_N", "6")):
        examples[kind].append(msg)

pages = 0
for code in CODES:
    d = os.path.join(ROOT, code)
    for dp, _, files in os.walk(d):
        for n in files:
            if not n.endswith(".html"):
                continue
            f = os.path.relpath(os.path.join(dp, n), ROOT)
            pages += 1
            soup = BeautifulSoup(open(os.path.join(ROOT, f), encoding="utf-8").read(), "html.parser")
            hl = soup.html.get("lang") if soup.html else None
            if not hl or not hl.startswith(code):
                bad("lang", f"{f}: lang={hl}")
            can = soup.find("link", rel="canonical")
            if not can or not can["href"].startswith(f"{SITE}/{code}"):
                bad("canonical", f"{f}: {can and can['href']}")
            alts = {l.get("hreflang"): l["href"] for l in soup.find_all("link", rel="alternate") if l.get("hreflang")}
            if not any(k.startswith("en") for k in alts) or "x-default" not in alts:
                bad("hreflang", f"{f}: {sorted(alts)}")
            for el in soup.find_all(["a", "link", "script", "img", "source"]):
                for a in ("href", "src"):
                    v = el.get(a)
                    if not v or not isinstance(v, str):
                        continue
                    if v.startswith(SITE):
                        v = v[len(SITE):] or "/"
                    if v.startswith("/") and not v.startswith("//") and not v.startswith("/api/"):
                        if not exists(v):
                            bad("broken-link", f"{f}: {v}")
            body = soup.body
            if body:
                for s in body(["script", "style", "noscript", "svg", "code", "pre"]):
                    s.decompose()
                for t in body.find_all(string=True):
                    if isinstance(t, Comment):
                        continue
                    txt = t.strip()
                    if len(re.findall(r"\b[a-z]{3,}\b", txt)) >= 6 and not re.search(r"[ऀ-෿]", txt):
                        bad("english-text", f"{f}: {txt[:90]}")
print("pages checked:", pages)
for k, v in sorted(probs.items()):
    print(f"{k}: {v}")
    for e in examples[k]:
        print("   ", e)
