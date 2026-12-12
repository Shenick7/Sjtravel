"""Split an HTML page into translatable segments, and put translations back.

A segment is a run of text plus inline markup inside one block element
(for example the whole inside of a <p>, keeping its <a> and <b> tags), an
attribute (alt, title, aria-label, placeholder), the <title>, a meta
description, or a text value inside JSON-LD.
"""
import hashlib, json, re
from bs4 import BeautifulSoup, NavigableString, Comment, Doctype, Tag

INLINE = {"a", "abbr", "b", "bdi", "bdo", "br", "cite", "data", "dfn", "em", "i",
          "kbd", "mark", "q", "s", "samp", "small", "span", "strong", "sub", "sup",
          "time", "u", "var", "wbr", "img"}
SKIP = {"script", "style", "svg", "noscript", "template", "code", "pre", "textarea", "head"}
ATTRS = ("alt", "title", "aria-label", "placeholder", "data-tooltip")
META_KEYS = {"description", "og:title", "og:description", "twitter:title",
             "twitter:description", "og:image:alt", "twitter:image:alt"}
LD_KEYS = {"name", "headline", "description", "text", "alternativeHeadline",
           "articleSection", "caption", "about", "keywords", "abstract", "disambiguatingDescription"}
LETTER = re.compile(r"[A-Za-z]")
NO_TRANSLATE = re.compile(r"^\s*(https?://\S+|[\w.+-]+@[\w.-]+|\+?[\d\s()-]{6,}|sjtravel\.in|SJ Tours and Travels|WhatsApp|₹?[\d,.\s]+)\s*$")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def sid(s):
    return hashlib.sha1(norm(s).encode("utf-8")).hexdigest()[:12]


def has_block_desc(el):
    for d in el.descendants:
        if isinstance(d, Tag) and d.name not in INLINE and d.name not in ("svg", "path", "polyline", "circle", "line", "rect", "g", "polygon", "use"):
            return True
    return False


def is_inline(node):
    if isinstance(node, Comment):
        return False
    if isinstance(node, NavigableString):
        return True
    return node.name in INLINE and not has_block_desc(node)


def wanted(text_html):
    plain = BeautifulSoup(text_html, "html.parser").get_text(" ")
    return bool(LETTER.search(plain)) and not NO_TRANSLATE.match(plain)


def body_runs(root):
    """Yield lists of sibling nodes that make one translatable run."""
    out = []

    def flush(run):
        while run and isinstance(run[0], NavigableString) and not run[0].strip():
            run.pop(0)
        while run and isinstance(run[-1], NavigableString) and not run[-1].strip():
            run.pop()
        if run:
            html = "".join(str(n) for n in run)
            if wanted(html):
                out.append(list(run))

    def walk(el):
        run = []
        for ch in list(el.children):
            if isinstance(ch, (Doctype,)):
                continue
            if isinstance(ch, Tag) and ch.name in SKIP:
                flush(run); run = []
                continue
            if is_inline(ch):
                run.append(ch)
            else:
                flush(run); run = []
                if isinstance(ch, Tag):
                    walk(ch)
        flush(run)

    walk(root)
    return out


def ld_strings(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and k in LD_KEYS and LETTER.search(v) and not v.startswith("http"):
                yield v
            else:
                yield from ld_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from ld_strings(v)


def ld_replace(obj, tr):
    if isinstance(obj, dict):
        return {k: (tr(v) if isinstance(v, str) and k in LD_KEYS and LETTER.search(v) and not v.startswith("http") else ld_replace(v, tr)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [ld_replace(v, tr) for v in obj]
    return obj


def attr_targets(soup):
    body = soup.body or soup
    for el in body.find_all(True):
        if any(p.name in ("script", "style", "template") for p in el.parents):
            continue
        for a in ATTRS:
            v = el.get(a)
            if isinstance(v, str) and LETTER.search(v) and not NO_TRANSLATE.match(v):
                yield el, a
        if el.name == "input" and el.get("type") in ("submit", "button") and el.get("value") and LETTER.search(el["value"]):
            yield el, "value"


def head_targets(soup):
    head = soup.head
    if not head:
        return
    if head.title and head.title.string and LETTER.search(head.title.string):
        yield ("title", head.title)
    for m in head.find_all("meta"):
        key = m.get("name") or m.get("property")
        if key in META_KEYS and m.get("content") and LETTER.search(m["content"]):
            yield ("meta", m)


def ld_scripts(soup):
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(s.string or "")
        except Exception:
            continue
        yield s, data


def segments(html):
    """Return the list of English source strings on a page (deduplicated, in order)."""
    soup = BeautifulSoup(html, "html.parser")
    seen, out = set(), []

    def add(s):
        k = sid(s)
        if k not in seen:
            seen.add(k); out.append(norm(s))

    for kind, el in head_targets(soup):
        add(el.string if kind == "title" else el["content"])
    for _, data in ld_scripts(soup):
        for s in ld_strings(data):
            add(s)
    if soup.body:
        for run in body_runs(soup.body):
            add("".join(str(n) for n in run))
        for el, a in attr_targets(soup):
            add(el[a])
    return out
