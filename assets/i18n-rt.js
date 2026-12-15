/* Regional languages: translates text that page scripts write AFTER the page
 * has loaded (form messages, the fares calendar, calculator results, flight
 * search errors). The static page text is already translated at build time;
 * this file only covers what scripts add later. It changes text, never
 * values, links, data or what a script does.
 *
 * window.SJ_RT (written by scripts/i18n/build.py into each translated page):
 *   exact:     { "English text or inner HTML": "translation" }
 *   patterns:  [ ["English template with {0} {1}", "translation template"] ]
 *   fragments: { "English piece": "translation" }  (applied inside {n} values)
 *   prices:    [ ["launch-price HTML", "regular-price HTML"] ]  (from 1 Jan 2027)
 */
(function () {
  var RT = window.SJ_RT;
  if (!RT) return;
  var exact = {}, k;
  function norm(s) {
    return String(s).replace(/&nbsp;| /g, " ").replace(/&middot;/g, "·")
      .replace(/‑/g, "‑").replace(/\s+/g, " ").trim();
  }
  for (k in RT.exact || {}) exact[norm(k)] = RT.exact[k];
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  var pats = (RT.patterns || []).map(function (p) {
    var parts = norm(p[0]).split(/\{(\d)\}/), re = "^", order = [];
    for (var i = 0; i < parts.length; i++) {
      if (i % 2) { re += "(.+?)"; order.push(+parts[i]); } else re += esc(parts[i]);
    }
    return { re: new RegExp(re + "$"), order: order, out: p[1] };
  });
  var frags = Object.keys(RT.fragments || {}).sort(function (a, b) { return b.length - a.length; })
    .map(function (f) {
      var w = /^[A-Za-z]/.test(f) ? "\\b" : "";
      var e = /[A-Za-z]$/.test(f) ? "\\b" : "";
      return [new RegExp(w + esc(f) + e, "g"), RT.fragments[f]];
    });
  function fragment(s) {
    for (var i = 0; i < frags.length; i++) s = s.replace(frags[i][0], frags[i][1]);
    return s;
  }
  function tr(s) {
    var n = norm(s);
    if (!n) return null;
    if (Object.prototype.hasOwnProperty.call(exact, n)) return exact[n];
    for (var i = 0; i < pats.length; i++) {
      var m = n.match(pats[i].re);
      if (!m) continue;
      var vals = {};
      for (var j = 0; j < pats[i].order.length; j++) vals[pats[i].order[j]] = fragment(m[j + 1]);
      return pats[i].out.replace(/\{(\d)\}/g, function (_, d) { return vals[d] != null ? vals[d] : ""; });
    }
    return null;
  }
  var done = typeof WeakMap === "function" ? new WeakMap() : null;
  function visitEl(el) {
    if (!el || el.nodeType !== 1) return;
    var tag = el.nodeName;
    if (tag === "SCRIPT" || tag === "STYLE" || tag === "TEXTAREA" || tag === "INPUT" || tag === "SELECT") return;
    var html = el.innerHTML;
    if (done && done.get(el) === html) return;
    var t = tr(html);
    if (t != null && norm(t) !== norm(html)) {
      el.innerHTML = t;
      if (done) done.set(el, el.innerHTML);
      return;
    }
    for (var c = el.firstElementChild; c; c = c.nextElementSibling) visitEl(c);
  }
  function visitText(node) {
    var p = node.parentNode;
    if (!p || p.nodeType !== 1) return;
    if (p.childNodes.length === 1) { visitEl(p); return; }
    var t = tr(node.nodeValue);
    if (t != null && t.indexOf("<") === -1) node.nodeValue = node.nodeValue.replace(/\S[\s\S]*\S|\S/, t);
  }
  var obs = new MutationObserver(function (list) {
    list.forEach(function (m) {
      if (m.type === "characterData") { visitText(m.target); return; }
      if (m.type === "childList") {
        if (m.target.nodeType === 1 && m.addedNodes.length) {
          var all = true;
          for (var i = 0; i < m.addedNodes.length; i++) if (m.addedNodes[i].nodeType !== 3) all = false;
          if (all) { visitEl(m.target); return; }
        }
        for (var a = 0; a < m.addedNodes.length; a++) {
          var n = m.addedNodes[a];
          if (n.nodeType === 1) visitEl(n); else if (n.nodeType === 3) visitText(n);
        }
      }
    });
  });
  function start() {
    obs.observe(document.body, { childList: true, subtree: true, characterData: true });
    /* Text that scripts wrote before this file ran. */
    var nodes = document.querySelectorAll("main [id], .dprice, .dret, .dnone, button, small");
    for (var i = 0; i < nodes.length; i++) visitEl(nodes[i]);
    /* Launch prices end 31 Dec 2026: site-config.js swaps the English wording;
       here the translated wording is swapped the same way. */
    if (RT.prices && RT.prices.length && window.SJ_PRICES && window.SJ_PRICES.isRegular()) {
      var blocks = document.querySelectorAll("main *, header *, footer *, aside *");
      for (var b = 0; b < blocks.length; b++) {
        var h = blocks[b].innerHTML, h2 = h;
        if (blocks[b].firstElementChild && blocks[b].querySelector("p, li, h1, h2, h3, div")) continue;
        for (var q = 0; q < RT.prices.length; q++) {
          if (h2.indexOf(RT.prices[q][0]) !== -1) h2 = h2.split(RT.prices[q][0]).join(RT.prices[q][1]);
        }
        if (h2 !== h) blocks[b].innerHTML = h2;
      }
      var swapPlain = function (t) {
        for (var q = 0; q < RT.prices.length; q++) {
          if (t.indexOf(RT.prices[q][0]) !== -1) t = t.split(RT.prices[q][0]).join(RT.prices[q][1]);
        }
        return t;
      };
      document.title = swapPlain(document.title);
      var metas = document.querySelectorAll('meta[name="description"], meta[property="og:description"], meta[property="og:title"], meta[name="twitter:title"], meta[name="twitter:description"]');
      for (var mi = 0; mi < metas.length; mi++) {
        var c = metas[mi].getAttribute("content");
        if (c) metas[mi].setAttribute("content", swapPlain(c));
      }
    }
  }
  var oldAlert = window.alert;
  if (oldAlert) window.alert = function (m) { var t = tr(m); return oldAlert.call(window, t != null ? t : m); };
  if (document.body) start(); else document.addEventListener("DOMContentLoaded", start);
})();
