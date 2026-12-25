# Translating new or changed pages (Tamil, Kannada, Telugu, Hindi, Marathi, Bangla)

English pages are the source. A page appears in a language only when every
sentence on it is translated, so an untranslated page simply stays English
(its language buttons go to that language's Travel Notes list). Run this after
publishing or editing any English page.

## Steps

1. New page? Add its file path (for example `read/my-new-article.html`) to
   `scripts/i18n/pages.json`. Put new Travel Notes articles near the top.
2. `python3 scripts/i18n/build.py extract`
3. `python3 scripts/i18n/build.py status` shows what is missing per language.
4. For each language code `ta kn te hi mr bn`:
   - `python3 scripts/i18n/build.py todo LANG` writes `scripts/i18n/todo-LANG.json`
     ({id: English HTML}).
   - Translate every value into a new file with the same keys, for example
     `/tmp/LANG.json`, following `scripts/i18n/STYLE.md` and the term list in
     `scripts/i18n/glossary/LANG.md` (reuse its choices every time).
   - `python3 scripts/i18n/build.py merge LANG /tmp/LANG.json` checks it (same
     tags and links, same numbers, no missing keys) and adds it. Fix anything it
     reports and run merge again.
5. `python3 scripts/i18n/build.py build` writes the /ta /kn /te /hi /mr pages,
   language bars, hreflang tags and sitemap.
6. `python3 scripts/i18n/audit.py` must show no broken links or hreflang problems.
   English left in a page is fine only for phrase cards, URLs and quotes.
7. Commit everything (strings, built pages, sitemap) together.

## Travel Notes list (read.html) — read this before editing it

- Add a new article's card to the existing read.html (newest first). Never
  rebuild read.html from an older copy: it holds the search box and every card.
- After any change to read.html, run `python3 scripts/read_search.py`. It puts
  back the search box if it is missing and adds a card for any read/ article not
  yet listed. Then run the steps above.
- Translations go into `scripts/i18n/strings/LANG.json` through the merge
  command, not by editing the /ta /kn /te /hi /mr /bn pages by hand; `build`
  rewrites those pages from the strings, so hand edits there are lost.

## Home page (index.html) — where a new article's card goes

- Put the new article's card at the top of the "Latest from Travel Notes"
  grid (`<div class="svc-grid" id="latest-notes">`) and keep 6 cards there.
  Never put article cards in the "Trips we run" grid; that grid is for services.
- Don't delete the `<!-- i18n:... -->` blocks (language bar, hreflang) by hand.
  `build.py build` rewrites them. If build stops with "missing translations
  for index.html/read.html", translate those strings first (steps above);
  building without them would take that language off the whole site.

## Rules that matter

- Keep every HTML tag and attribute exactly as in the English. Translate only
  the visible text.
- Keep numbers, prices, dates' digits, times, phone numbers, URLs, emails,
  flight and train numbers, brand names and "Shenick Jain" unchanged. Western
  digits only.
- Natural everyday language, like a good travel blog in that language. Never
  add, drop or change facts.
- Kit prices: the launch-price wording ends on 31 Dec 2026. For any new sentence
  with launch-price wording, also translate its regular-price version (the
  English after `site-config.js` swaps the prices) so the language pages switch
  correctly on 1 Jan 2027.
- Messages that page scripts show after load live in `scripts/i18n/rt-source.json`
  with translations in `scripts/i18n/rt/LANG.json` (keyed by the English text).
  A new script message needs an entry in both.
- Append new term choices to `scripts/i18n/glossary/LANG.md`; never rewrite it.
