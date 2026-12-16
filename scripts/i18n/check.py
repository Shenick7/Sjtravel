"""Check a translated chunk against its English chunk.
usage: python3 -I check.py work/chunk-01.json work/ta/chunk-01.json
Reports: missing/extra keys, changed HTML tags or link targets, numbers that
went missing, and leftover English sentences."""
import json, re, sys, collections
from bs4 import BeautifulSoup
src = json.load(open(sys.argv[1], encoding="utf-8"))
out = json.load(open(sys.argv[2], encoding="utf-8"))
SCRIPT = {"ta": r"[஀-௿]", "kn": r"[ಀ-೿]", "te": r"[ఀ-౿]", "hi": r"[ऀ-ॿ]", "mr": r"[ऀ-ॿ]", "bn": r"[ঀ-৿]"}
lang = sys.argv[2].replace("\\", "/").split("/")[-2]
probs = []
for k in src:
    if k not in out:
        probs.append((k, "MISSING")); continue
    a, b = BeautifulSoup(src[k], "html.parser"), BeautifulSoup(out[k], "html.parser")
    ta = collections.Counter((t.name, t.get("href"), t.get("class") and " ".join(t["class"])) for t in a.find_all(True))
    tb = collections.Counter((t.name, t.get("href"), t.get("class") and " ".join(t["class"])) for t in b.find_all(True))
    if ta != tb:
        probs.append((k, f"TAGS differ: en {sorted(ta.items())} vs {sorted(tb.items())}"))
    na = collections.Counter(re.findall(r"\d+", a.get_text(" ")))
    nb = collections.Counter(re.findall(r"\d+", b.get_text(" ")))
    miss = na - nb
    if miss:
        probs.append((k, f"NUMBERS missing: {dict(miss)}"))
    txt = b.get_text(" ")
    if re.search(r"[A-Za-z]", a.get_text()) and not re.search(SCRIPT[lang], txt):
        probs.append((k, "NO TARGET SCRIPT (left in English? fine only for names/brands)"))
for k in out:
    if k not in src:
        probs.append((k, "EXTRA key"))
for k, p in probs:
    print(k, p, "|", src.get(k, "")[:90])
print(f"{len(src)} strings, {len(probs)} issues")
