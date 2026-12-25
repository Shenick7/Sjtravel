#!/usr/bin/env python3
"""Build the regional-language copies of sjtravel.in pages.

  python3 scripts/i18n/build.py extract   # write source.json + pages.json (English strings)
  python3 scripts/i18n/build.py status    # how many strings each language still needs
  python3 scripts/i18n/build.py todo LANG [PAGE ...]   # write todo-LANG.json for a translator
  python3 scripts/i18n/build.py merge LANG FILE   # check a translated to-do file, add it to strings/LANG.json
  python3 scripts/i18n/build.py build     # write /ta/, /kn/, /te/, /hi/, /mr/ pages,
                                          # language bars + hreflang on English pages, sitemap

English pages stay the source of truth. Translations live in
scripts/i18n/strings/<lang>.json as {string_id: translated_html}. A page is
published in a language only when every string on it has a translation, so a
reader never sees half English, half Tamil.

Edit English pages as usual, then run extract + build: any changed sentence
gets a new id, and that page drops out of the language until it is
translated again.
"""
import json, os, re, sys
from bs4 import BeautifulSoup, NavigableString, Tag

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from segment import (segments, sid, norm, body_runs, attr_targets, head_targets,
                     ld_scripts, ld_replace, LETTER)

SITE = "https://www.sjtravel.in"
LANGS = [
    # code, hreflang, og locale, native name, English name
    ("ta", "ta-IN", "ta_IN", "தமிழ்", "Tamil"),
    ("kn", "kn-IN", "kn_IN", "ಕನ್ನಡ", "Kannada"),
    ("te", "te-IN", "te_IN", "తెలుగు", "Telugu"),
    ("hi", "hi-IN", "hi_IN", "हिन्दी", "Hindi"),
    ("mr", "mr-IN", "mr_IN", "मराठी", "Marathi"),
    ("bn", "bn-IN", "bn_IN", "বাংলা", "Bangla"),
]
CODES = [l[0] for l in LANGS]
PAGES_FILE = os.path.join(HERE, "pages.json")      # pages offered for translation, in priority order
SOURCE_FILE = os.path.join(HERE, "source.json")    # {id: english}
STR_DIR = os.path.join(HERE, "strings")
CSS_VER = "20261216-1"

HEAD_START, HEAD_END = "<!-- i18n:head -->", "<!-- /i18n:head -->"
BAR_START, BAR_END = "<!-- i18n:bar -->", "<!-- /i18n:bar -->"


# ---------- paths ----------
def file_to_url(f):
    f = f.replace(os.sep, "/")
    if f == "index.html":
        return "/"
    if f.endswith("/index.html"):
        return "/" + f[: -len("/index.html")]
    return "/" + f[: -len(".html")]


def url_to_file(path):
    path = path.split("#")[0].split("?")[0]
    if path in ("", "/"):
        return "index.html"
    path = path.rstrip("/")
    if path.endswith(".html"):
        path = path[: -len(".html")]
    return path.lstrip("/") + ".html"


def load(p, default):
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    return default


def save(p, data):
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1, sort_keys=isinstance(data, dict))
        fh.write("\n")


def strings(lang):
    return load(os.path.join(STR_DIR, lang + ".json"), {})


def read(f):
    with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
        return fh.read()


def write(f, text):
    p = os.path.join(ROOT, f)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def strip_markers(html):
    html = re.sub(re.escape(HEAD_START) + r".*?" + re.escape(HEAD_END) + r"\n?", "", html, flags=re.S)
    html = re.sub(r"[ \t]*" + re.escape(BAR_START) + r".*?" + re.escape(BAR_END) + r"\n?", "", html, flags=re.S)
    return html


# ---------- extract / status ----------
def page_ids(f):
    return [sid(s) for s in segments(strip_markers(read(f)))]


def cmd_extract():
    pages = load(PAGES_FILE, [])
    src = {}
    for f in pages:
        for s in segments(strip_markers(read(f))):
            src[sid(s)] = s
    save(SOURCE_FILE, src)
    print(f"{len(pages)} pages, {len(src)} strings")


def ready_pages(lang, pages=None):
    st = strings(lang)
    out = []
    for f in pages or load(PAGES_FILE, []):
        if all(i in st for i in page_ids(f)):
            out.append(f)
    return out


def cmd_status():
    pages = load(PAGES_FILE, [])
    src = load(SOURCE_FILE, {})
    for code, *_ in LANGS:
        st = strings(code)
        missing = [i for i in src if i not in st]
        words = sum(len(BeautifulSoup(src[i], "html.parser").get_text(" ").split()) for i in missing)
        print(f"{code}: {len(ready_pages(code, pages))}/{len(pages)} pages ready, {len(missing)} strings ({words} words) to translate")


def cmd_todo(lang, only=None):
    src = load(SOURCE_FILE, {})
    st = strings(lang)
    ids = []
    for f in (only or load(PAGES_FILE, [])):
        for i in page_ids(f):
            if i not in st and i not in ids:
                ids.append(i)
    out = {i: src[i] for i in ids}
    p = os.path.join(HERE, f"todo-{lang}.json")
    save(p, out)
    print(p, len(out))


def cmd_merge(lang, path):
    """Check a translated to-do file and add it to strings/<lang>.json."""
    import subprocess
    todo = os.path.join(HERE, f"todo-{lang}.json")
    tmpdir = os.path.join(HERE, ".check", lang)
    os.makedirs(tmpdir, exist_ok=True)
    out = os.path.join(tmpdir, "out.json")
    save(out, load(path, {}))
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check.py"), todo, out],
                       capture_output=True, text=True)
    print(r.stdout.strip())
    if any(x in r.stdout for x in ("MISSING", "TAGS", "NUMBERS", "EXTRA")) or r.returncode:
        sys.exit("not merged: fix the problems above")
    st = strings(lang)
    st.update(load(path, {}))
    save(os.path.join(STR_DIR, lang + ".json"), dict(sorted(st.items())))
    print(f"merged {len(load(path, {}))} strings into strings/{lang}.json")


# ---------- build ----------
def lang_bar(cur, alts, live):
    """alts: {code_or_en: url}. Links go to the same page in that language
    where it exists, otherwise to that language's Travel Notes."""
    items = []
    def item(code, label, href, hl):
        if code == cur:
            items.append(f'<span class="lang-cur" aria-current="true" lang="{hl}">{label}</span>')
        else:
            items.append(f'<a href="{href}" hreflang="{hl}" lang="{hl}">{label}</a>')
    item("en", "English", alts.get("en", "/"), "en-IN")
    for code, hl, _, native, _ in LANGS:
        if code in live:
            item(code, native, alts.get(code, f"/{code}/read"), hl)
    sep = '<span class="lang-sep" aria-hidden="true">·</span>'
    return (f'      {BAR_START}<nav class="lang-bar" aria-label="Language / மொழி / भाषा">'
            f'<span class="lang-ico" aria-hidden="true">🌐</span>{sep.join(items)}</nav>{BAR_END}\n')


def head_block(alts_abs):
    lines = [HEAD_START, f'<link rel="stylesheet" href="/assets/i18n.css?v={CSS_VER}">']
    if len(alts_abs) > 1:
        hl = {"en": "en-IN", **{c: h for c, h, *_ in LANGS}}
        for code in ["en"] + CODES:
            if code in alts_abs:
                lines.append(f'<link rel="alternate" hreflang="{hl[code]}" href="{alts_abs[code]}">')
        lines.append(f'<link rel="alternate" hreflang="x-default" href="{alts_abs["en"]}">')
    lines.append(HEAD_END)
    return "\n".join(lines) + "\n"


def inject(html, head, bar):
    html = strip_markers(html)
    html = html.replace("</head>", head + "</head>", 1)
    if bar:
        m = re.search(r'<header class="site"[^>]*>\n?', html)
        if m:
            html = html[: m.end()] + bar + html[m.end():]
    return html


def absolutize(href, base_file):
    """Turn a relative link into a root-relative one, as seen from base_file."""
    if not href or href.startswith(("/", "#", "http:", "https:", "mailto:", "tel:", "data:", "javascript:", "sms:", "whatsapp:", "upi:")):
        return href
    base_dir = os.path.dirname(base_file)
    joined = os.path.normpath(os.path.join("/", base_dir, href)).replace(os.sep, "/")
    if href.endswith("/") and not joined.endswith("/"):
        joined += "/"
    return joined


def localize_href(href, lang, available):
    """Point an internal page link at the language copy when one exists."""
    h = href
    if h.startswith(SITE):
        h = h[len(SITE):] or "/"
    if not h.startswith("/") or h.startswith("//") or h.startswith("/assets/") or h.startswith("/api/"):
        return href
    m = re.match(r"([^#?]*)(.*)", h)
    path, rest = m.group(1), m.group(2)
    f = url_to_file(path)
    if f in available:
        return f"/{lang}{file_to_url(f) if f != 'index.html' else ''}{rest}" or f"/{lang}"
    return href


def translate_page(f, lang, st, available, alts_abs, alts_rel, live):
    code, hl, locale, native, ename = next(l for l in LANGS if l[0] == lang)
    html = strip_markers(read(f))
    soup = BeautifulSoup(html, "html.parser")

    def tr(s):
        k = sid(s)
        if k not in st:
            raise KeyError(f"{f}: missing {lang} {k}: {norm(s)[:80]}")
        return st[k]

    # <html lang>
    if soup.html:
        soup.html["lang"] = hl
    # head
    for kind, el in list(head_targets(soup)):
        if kind == "title":
            el.string = BeautifulSoup(tr(el.string), "html.parser").get_text()
        else:
            el["content"] = BeautifulSoup(tr(el["content"]), "html.parser").get_text()
    en_url = SITE + file_to_url(f)
    my_url = alts_abs[lang]
    for link in soup.find_all("link", rel="canonical"):
        link["href"] = my_url
    for m in soup.find_all("meta", property="og:url"):
        m["content"] = my_url
    if soup.head and not soup.head.find("meta", property="og:locale"):
        ogl = soup.new_tag("meta", property="og:locale", content=locale)
        soup.head.append(ogl)
    for s, data in list(ld_scripts(soup)):
        data = ld_replace(data, lambda v: BeautifulSoup(tr(v), "html.parser").get_text())

        def fix(o):
            if isinstance(o, dict):
                o = {k: fix(v) for k, v in o.items()}
                if o.get("@type") in ("Article", "BlogPosting", "NewsArticle", "WebPage", "FAQPage", "ItemList", "CollectionPage", "HowTo"):
                    o["inLanguage"] = hl
                return o
            if isinstance(o, list):
                return [fix(v) for v in o]
            if isinstance(o, str) and (o == en_url or o == en_url + "/"):
                return my_url
            return o
        s.string = "\n" + json.dumps(fix(data), ensure_ascii=False, indent=2) + "\n    "
    # body text runs
    if soup.body:
        for run in body_runs(soup.body):
            src = "".join(str(n) for n in run)
            new = BeautifulSoup(tr(src), "html.parser")
            first = run[0]
            for node in list(new.contents):
                first.insert_before(node)
            for node in run:
                node.extract()
        for el, a in list(attr_targets(soup)):
            # Body-run translation can already replace an inline element's
            # aria-label. If that translated value still contains a Latin
            # brand such as WhatsApp, attr_targets sees it again; skip it
            # unless the current text is still an English source string.
            if sid(el[a]) not in st:
                continue
            el[a] = BeautifulSoup(tr(el[a]), "html.parser").get_text()
    # links
    for el in soup.find_all(["a", "link", "img", "script", "source", "form", "iframe"]):
        for a in ("href", "src", "action", "srcset"):
            v = el.get(a)
            if not isinstance(v, str):
                continue
            if a == "srcset":
                el[a] = ", ".join(" ".join([absolutize(p.split()[0], f)] + p.split()[1:]) for p in v.split(",") if p.strip())
                continue
            v2 = absolutize(v, f)
            if el.name == "a" and a == "href":
                v3 = localize_href(v2, lang, available)
                # a Travel Notes article not yet translated: say it opens in English
                if v3 == v2 and re.match(r"(https://www\.sjtravel\.in)?/read/[^#?]", v2):
                    el["data-i18n-en"] = ""
                    el["hreflang"] = "en"
                v2 = v3
            el[a] = v2
    # inline style url("assets/...") inside <style> would break under /xx/, make them root-relative
    out = str(soup)
    out = re.sub(r'url\((["\']?)(?!data:|https?:|/)([^"\')]+)\1\)',
                 lambda m: f'url({m.group(1)}{absolutize(m.group(2), f)}{m.group(1)})', out)
    rt = rt_block(f, lang, html, st, available)
    if rt and "</body>" in out:
        i = out.rindex("</body>")
        out = out[:i] + rt + out[i:]
    head = head_block(alts_abs)
    bar = lang_bar(lang, alts_rel, live)
    return inject(out, head, bar)


# ---------- text written by page scripts (assets/i18n-rt.js) ----------
def fix_links(frag, f, lang, available):
    """Give a translated fragment the same link targets the built page has."""
    def rep(m):
        v2 = absolutize(m.group(2), f)
        return m.group(1) + localize_href(v2, lang, available) + m.group(3)
    return re.sub(r'(<a\b[^>]*?\bhref=")([^"]*)(")', rep, frag)


RT_SOURCE = os.path.join(HERE, "rt-source.json")
RT_DIR = os.path.join(HERE, "rt")
_price_pairs = None


def price_pairs():
    """Launch -> regular wording table, read from assets/site-config.js."""
    global _price_pairs
    if _price_pairs is None:
        js = read("assets/site-config.js")
        blk = js[js.index("var PRICE_SWAP"):js.index("var AMOUNTS")]
        _price_pairs = [(json.loads('"' + a + '"'), json.loads('"' + b + '"'))
                        for a, b in re.findall(r'\["((?:[^"\\]|\\.)*)",\s*"((?:[^"\\]|\\.)*)"\]', blk)]
    return _price_pairs


def price_swap(s):
    out, done = s, []
    for i, (a, b) in enumerate(price_pairs()):
        if a in out:
            ph = "\x00%d\x00" % i
            out = out.replace(a, ph)
            done.append((ph, b))
    for ph, b in done:
        out = out.replace(ph, b)
    return out


LAUNCH_RE = re.compile(r"[Ll]aunch pric|Prices:|prices you pay")


def regular_variants():
    """English strings as they read from 1 Jan 2027 (launch wording swapped)."""
    src = load(SOURCE_FILE, {})
    out = {}
    for k, v in src.items():
        if LAUNCH_RE.search(v):
            r = price_swap(v)
            if r != v:
                out[sid(r)] = r
    return out


def rt_block(f, lang, html, st, available=()):
    rtsrc = load(RT_SOURCE, {})
    rtl = load(os.path.join(RT_DIR, lang + ".json"), {})
    page = html
    m = re.search(r'src="[^"]*assets/flight-search\.js', html)
    if m:
        page += read("assets/flight-search.js")
    def present(t):
        parts = [p for p in re.split(r"\{\d\}|<[^>]+>", t) if p.strip()]
        key = max(parts, key=len).strip() if parts else t
        key = key.replace("\u2026", "").replace("\u2014", "")[:40].strip()
        return key and (key in page or key.replace("'", "\\'") in page)
    data = {"exact": {}, "patterns": [], "fragments": {}}
    for t in rtsrc.get("exact", []):
        if t in rtl and present(t):
            data["exact"][t] = rtl[t]
    for t in rtsrc.get("patterns", []):
        if t in rtl and present(t):
            data["patterns"].append([t, rtl[t]])
    if data["patterns"]:
        for t in rtsrc.get("fragments", []):
            if t in rtl:
                data["fragments"][t] = rtl[t]
    # launch prices end 31 Dec 2026: translated launch wording -> translated regular wording
    pairs = []
    soup = BeautifulSoup(html, "html.parser")
    if soup.body and LAUNCH_RE.search(html):
        for run in body_runs(soup.body):
            src = "".join(str(n) for n in run)
            if not LAUNCH_RE.search(src):
                continue
            reg = price_swap(src)
            a, b = st.get(sid(src)), st.get(sid(reg))
            if a and b:
                a, b = fix_links(a, f, lang, available), fix_links(b, f, lang, available)
            if a and b and a != b:
                pairs.append([a, b])
                a2 = price_swap(a)
                if a2 != a:
                    pairs.append([a2, b])
    for kind, el in list(head_targets(soup)):
        v = el.string if kind == "title" else el.get("content")
        if v and LAUNCH_RE.search(v):
            a, b = st.get(sid(v)), st.get(sid(price_swap(v)))
            if a and b:
                a = BeautifulSoup(a, "html.parser").get_text()
                b = BeautifulSoup(b, "html.parser").get_text()
                if a != b:
                    pairs.append([a, b])
                    if price_swap(a) != a:
                        pairs.append([price_swap(a), b])
    if pairs:
        data["prices"] = pairs
    if not (data["exact"] or data["patterns"] or pairs):
        return ""
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return (f'<script>window.SJ_RT={js};</script>\n'
            f'<script src="/assets/i18n-rt.js?v={CSS_VER}" defer></script>\n')


def cmd_build():
    pages = load(PAGES_FILE, [])
    ready = {code: set(ready_pages(code, pages)) for code in CODES}
    # Safety stop: if the home page or the Travel Notes index lost even one
    # translated sentence, building now would take that language off the whole
    # site (no language bar anywhere). Translate first: build.py todo <lang>.
    for code in CODES:
        if os.path.isdir(os.path.join(ROOT, code)):
            gone = [f for f in ("index.html", "read.html") if f in pages and f not in ready[code]]
            if gone:
                sys.exit(f"stopped: {code} is missing translations for {', '.join(gone)}. "
                         f"Run: python3 scripts/i18n/build.py extract; build.py todo {code}; "
                         f"translate; build.py merge {code} <file>; then build again.")
    # every English page gets the CSS + bar; translated ones also get hreflang
    all_en = sorted(
        os.path.relpath(os.path.join(d, n), ROOT).replace(os.sep, "/")
        for d, _, files in os.walk(ROOT)
        if not os.path.relpath(d, ROOT).split(os.sep)[0] in CODES + [".git", "scripts", "node_modules", "assets", "content", "api", "data"]
        for n in files if n.endswith(".html") and not n.startswith("_")
    )
    # clear old language folders
    for code in CODES:
        d = os.path.join(ROOT, code)
        if os.path.isdir(d):
            for dp, _, files in os.walk(d):
                for n in files:
                    if n.endswith(".html"):
                        os.remove(os.path.join(dp, n))
    built = {c: 0 for c in CODES}
    # a language shows in the bar once its Travel Notes index is translated
    live = [c for c in CODES if "read.html" in ready[c]]
    for f in all_en:
        url = file_to_url(f)
        alts_rel = {"en": url}
        alts_abs = {"en": SITE + url}
        for code in CODES:
            if f in ready[code]:
                lu = f"/{code}" + ("" if url == "/" else url)
                alts_rel[code] = lu
                alts_abs[code] = SITE + lu
        html = read(f)
        has_header = '<header class="site"' in html
        new = inject(html, head_block(alts_abs), lang_bar("en", alts_rel, live) if (has_header and live) else "")
        if new != html:
            write(f, new)
        for code in CODES:
            if f in ready[code]:
                st = strings(code)
                write(f"{code}/{f}", translate_page(f, code, st, ready[code], alts_abs, alts_rel, live))
                built[code] += 1
    update_sitemap(ready)
    print("built:", built)


def update_sitemap(ready):
    p = os.path.join(ROOT, "sitemap.xml")
    xml = read("sitemap.xml")
    xml = re.sub(r"\s*<!-- i18n:sitemap -->.*?<!-- /i18n:sitemap -->", "", xml, flags=re.S)
    if 'xmlns:xhtml=' not in xml:
        xml = xml.replace("<urlset ", '<urlset xmlns:xhtml="http://www.w3.org/1999/xhtml" ', 1)
    files = sorted(set().union(*ready.values()))
    hl = {"en": "en-IN", **{c: h for c, h, *_ in LANGS}}
    entries = []
    for f in files:
        url = file_to_url(f)
        alts = {"en": SITE + url}
        for code in CODES:
            if f in ready[code]:
                alts[code] = SITE + f"/{code}" + ("" if url == "/" else url)
        links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{hl[c]}" href="{u}"/>' for c, u in alts.items())
        links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{alts["en"]}"/>'
        # Keep the English URL in the sitemap even when it was never added to the
        # hand-maintained base list. Language URLs stay in this generated block only.
        if f"<loc>{alts['en']}</loc>" not in xml:
            entries.append(f"  <url>\n    <loc>{alts['en']}</loc>{links}\n  </url>")
        for code in CODES:
            if code in alts:
                entries.append(f"  <url>\n    <loc>{alts[code]}</loc>{links}\n  </url>")
    block = "\n  <!-- i18n:sitemap -->\n" + "\n".join(entries) + "\n  <!-- /i18n:sitemap -->"
    xml = xml.replace("</urlset>", block + "\n</urlset>", 1)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(xml)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "extract":
        cmd_extract()
    elif cmd == "status":
        cmd_status()
    elif cmd == "todo":
        cmd_todo(sys.argv[2], sys.argv[3:] or None)
    elif cmd == "merge":
        cmd_merge(sys.argv[2], sys.argv[3])
    elif cmd == "build":
        cmd_build()
    else:
        print(__doc__)
