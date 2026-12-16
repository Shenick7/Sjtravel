"""Keep the Travel Notes page (read.html) complete: search box, every article card.

Run after any change to read.html:  python3 scripts/read_search.py
Safe to run again: it adds only what is missing.
 - adds a card for any read/*.html article not yet listed (title, description, date from the article)
 - adds the search box, its style and script, and the English search words (data-q) on every card
"""
import glob, html as H, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "read.html")
MONTHS = "January February March April May June July August September October November December".split()

s = open(P, encoding="utf-8").read()

# 1. missing article cards
listed = set(re.findall(r'href="/read/([^"#?]+)"', s))
missing = []
for f in sorted(glob.glob(os.path.join(ROOT, "read", "*.html"))):
    slug = os.path.basename(f)[:-5]
    if slug.startswith("_") or slug in listed:
        continue
    a = open(f, encoding="utf-8").read()
    if 'http-equiv="refresh"' in a:
        continue
    t = re.search(r"<h1[^>]*>(.*?)</h1>", a, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', a)
    dp = re.search(r'"datePublished":\s*"(\d{4})-(\d\d)-(\d\d)', a)
    if not (t and d and dp):
        continue
    date = f"{int(dp.group(3))} {MONTHS[int(dp.group(2)) - 1]} {dp.group(1)}"
    cat = "Food" if "pure-veg" in slug or "jain-food" in slug else "Tips"
    missing.append((dp.group(0)[-10:], slug, t.group(1).strip(), d.group(1), date, cat))
for _, slug, title, desc, date, cat in missing:
    card = (f'            <article class="article-card" data-cat="{cat}">\n'
            f'              <p class="meta">{cat} · {date}</p>\n'
            f'              <h3><a href="/read/{slug}">{title}</a></h3>\n'
            f'              <p>{desc}</p>\n'
            f'              <p><a href="/read/{slug}">Read the article →</a></p>\n'
            f'            </article>\n\n')
    # place it before the first card with the same or an older date
    pos = None
    for m in re.finditer(r'<article class="article-card"[^>]*>\s*<p class="meta">[^·]*·\s*(\d+) (\w+) (\d{4})', s):
        dd = f"{m.group(3)}-{MONTHS.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}"
        if dd <= f"{date.split()[2]}-{MONTHS.index(date.split()[1]) + 1:02d}-{int(date.split()[0]):02d}":
            pos = s.rfind("            <article", 0, m.end())
            break
    if pos is None:
        pos = s.index('          </div>\n          <p class="pager"')
    s = s[:pos] + card + s[pos:]
    print("added card:", slug)

# 2. search words on every card
def addq(m):
    block = m.group(0)
    if "data-q=" in block:
        return block
    title = re.search(r'<h3><a href="([^"]*)">(.*?)</a></h3>', block, re.S)
    desc = re.search(r"</h3>\s*<p>(.*?)</p>", block, re.S)
    meta = re.search(r'<p class="meta">(.*?)</p>', block, re.S)
    words = " ".join(re.sub("<[^>]+>", "", H.unescape(x)) for x in
                     (title.group(2), desc.group(1) if desc else "", meta.group(1) if meta else ""))
    words += " " + title.group(1).rsplit("/", 1)[-1].replace("-", " ")
    words = re.sub(r"\s+", " ", words.lower()).strip()
    return block.replace('<article class="article-card"', '<article class="article-card" data-q="%s"' % H.escape(words, quote=True), 1)
s = re.sub(r'<article class="article-card".*?</article>', addq, s, flags=re.S)
n = s.count('<article class="article-card"')

# 3. search box, style
if 'id="readSearch"' not in s:
    fb = '          <div class="filter-bar" role="group"'
    s = s.replace(fb, '''          <div class="read-search" role="search">
            <label for="readSearch">Search Travel Notes</label>
            <input type="search" id="readSearch" name="q" placeholder="Country, city, visa, Jain food…" autocomplete="off" enterkeyhint="search">
          </div>
''' + fb, 1)
if ".read-search{" not in s:
    s = s.replace("      .filter-bar{display:flex", '''      .read-search{margin:26px 0 0;max-width:36rem}
      .read-search label{display:block;font-weight:700;font-size:.95rem;margin-bottom:8px}
      .read-search input{width:100%;box-sizing:border-box;font:inherit;font-size:1rem;padding:12px 16px 12px 44px;border:1.5px solid var(--line);border-radius:999px;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%23667' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cline x1='21' y1='21' x2='16.65' y2='16.65'/%3E%3C/svg%3E") no-repeat 16px center;min-height:2.9rem;color:var(--ink)}
      .read-search input:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px rgba(0,0,0,.06)}
      .filter-bar{display:flex''', 1)

# 4. count line and empty notes
s = re.sub(r'<p class="pager"[^>]*>[^<]*</p>', '<p class="pager" id="readPager" aria-live="polite"></p>', s, count=1)
if 'id="searchEmpty"' not in s:
    e = '<p class="empty-note" hidden>No articles in this category yet — check back soon.</p>'
    s = s.replace(e, e + '\n          <p class="empty-note" id="searchEmpty" hidden>No articles match your search. Try another word, or tap All.</p>', 1)

# 5. script
if 'getElementById("readSearch")' not in s:
    i = s.index('          var btns = document.querySelectorAll(".filter-btn");')
    j = s.index("        })();", i)
    s = s[:i] + r'''          var btns = document.querySelectorAll(".filter-btn");
          var cards = document.querySelectorAll(".article-card");
          var pager = document.getElementById("readPager");
          var catEmpty = document.querySelector(".empty-note:not(#searchEmpty)");
          var searchEmpty = document.getElementById("searchEmpty");
          var box = document.getElementById("readSearch");
          var total = cards.length, cat = "all";
          function fold(t) {
            t = String(t || "").toLowerCase();
            if (t.normalize) t = t.normalize("NFD").replace(/[̀-ͯ]/g, "");
            return t.replace(/[’']/g, "").replace(/&/g, " and ");
          }
          var hay = [];
          cards.forEach(function (c) { hay.push(fold(c.textContent + " " + (c.getAttribute("data-q") || ""))); });
          function apply() {
            var q = box ? fold(box.value).trim() : "";
            var words = q ? q.split(/\s+/) : [];
            var shown = 0;
            cards.forEach(function (c, i) {
              var ok = cat === "all" || c.getAttribute("data-cat") === cat;
              for (var w = 0; ok && w < words.length; w++) if (hay[i].indexOf(words[w]) === -1) ok = false;
              c.hidden = !ok;
              if (ok) shown++;
            });
            if (pager) pager.textContent = "Showing " + shown + " of " + total + " travel notes";
            if (searchEmpty) searchEmpty.hidden = !(shown === 0 && words.length);
            if (catEmpty) catEmpty.hidden = !(shown === 0 && !words.length);
          }
          btns.forEach(function (btn) {
            btn.addEventListener("click", function () {
              btns.forEach(function (b) { b.setAttribute("aria-pressed", "false"); });
              btn.setAttribute("aria-pressed", "true");
              cat = btn.getAttribute("data-filter");
              apply();
            });
          });
          if (box) {
            try { var q0 = new URLSearchParams(location.search).get("q"); if (q0) box.value = q0; } catch (e) {}
            box.addEventListener("input", apply);
            box.addEventListener("search", apply);
            box.addEventListener("keydown", function (e) { if (e.key === "Escape") { box.value = ""; apply(); } });
          }
          apply();
''' + s[j:]

open(P, "w", encoding="utf-8").write(s)
print("cards:", n)
