/* Instant Trip Quote page: form, on-screen plan, browser PDF, WhatsApp. */
(function () {
  "use strict";

  var api = window.SJTripQuote;
  if (!api) return;

  var form = document.getElementById("quoteForm");
  var out = document.getElementById("quoteOut");
  var err = document.getElementById("quoteError");
  if (!form || !out) return;

  var last = null;

  function esc(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function hotelLabel(value) {
    if (value === "budget") return "Budget stay";
    if (value === "comfort") return "Comfort stay";
    return "Stay as in the kit band";
  }

  function paceLabel(value) {
    return value === "easy" ? "Easy pace" : "Standard pace";
  }

  function render(result) {
    var priceHtml;
    if (result.price.status === "indicative") {
      priceHtml = "<p class=\"tq-price\">" + esc(result.price.label) + "</p>" +
        "<p class=\"tq-flag\">Indicative estimate, final quote confirmed on WhatsApp.</p>" +
        "<p>" + esc(result.price.detail) + "</p>";
    } else {
      priceHtml = "<p class=\"tq-price\">Price on request</p>" +
        "<p class=\"tq-flag\">Indicative estimate, final quote confirmed on WhatsApp.</p>" +
        "<p>" + esc(result.price.detail) + "</p>";
    }

    var days = result.plan.days.map(function (day) {
      return "<li><strong>Day " + day.day + " · " + esc(day.date) + "</strong> — " +
        esc(day.title) + "<span>" + esc(day.detail) + "</span></li>";
    }).join("");

    var outline = "";
    if (result.destination.outline) {
      outline = "<p>Places named on the kit page: " + esc(result.destination.outline.join(", ")) + ".</p>";
    }

    var wa = "https://wa.me/919566977211?text=" + encodeURIComponent(api.whatsappText(result));

    out.hidden = false;
    out.innerHTML =
      "<h2>Your trip plan</h2>" +
      "<p>" + esc(result.destination.name) + " · " + esc(result.start) + " to " + esc(result.end) +
      " · " + result.adults + " adults, " + result.children + " children · " +
      esc(hotelLabel(result.hotel)) + " · " + esc(paceLabel(result.pace)) + "</p>" +
      priceHtml +
      "<p class=\"checked\">Hotel class and pace do not change the published band. The site does not print a separate price for those choices.</p>" +
      "<p>" + esc(result.destination.stayNote) + "</p>" +
      outline +
      "<h3>Day by day</h3>" +
      "<ol class=\"tq-days\">" + days + "</ol>" +
      (result.plan.note ? "<p>" + esc(result.plan.note) + "</p>" : "") +
      "<p class=\"checked\">Plan source: <a href=\"" + esc(result.plan.sourceUrl) + "\">" + esc(result.plan.sourceName) + "</a>. " +
      "Price source: <a href=\"" + esc(result.destination.bandUrl) + "\">" + esc(result.destination.bandSource) + "</a>. " +
      "Read on sjtravel.in on " + esc(result.readOn) + ".</p>" +
      "<div class=\"buy-row\">" +
      "<button type=\"button\" class=\"btn btn-accent\" id=\"quotePdf\">Download PDF</button>" +
      "<a class=\"btn btn-wa\" data-track=\"whatsapp_click\" href=\"" + wa + "\" target=\"_blank\" rel=\"noopener\">Send to SJ on WhatsApp</a>" +
      "</div>";

    var pdfBtn = document.getElementById("quotePdf");
    if (pdfBtn) pdfBtn.addEventListener("click", function () { downloadPdf(result); });
  }

  function pdfEscape(text) {
    return String(text)
      .replace(/₹/g, "Rs ")
      .replace(/[–—]/g, "-")
      .replace(/[’‘]/g, "'")
      .replace(/[“”]/g, "\"")
      .replace(/[^\x20-\x7E]/g, " ")
      .replace(/\\/g, "\\\\")
      .replace(/\(/g, "\\(")
      .replace(/\)/g, "\\)");
  }

  function wrapLine(text, width) {
    var words = String(text).split(/\s+/);
    var lines = [];
    var line = "";
    words.forEach(function (word) {
      var next = line ? line + " " + word : word;
      if (next.length > width && line) {
        lines.push(line);
        line = word;
      } else {
        line = next;
      }
    });
    if (line) lines.push(line);
    return lines;
  }

  function buildPdf(result) {
    var pageW = 595;
    var pageH = 842;
    var pages = [];
    var links = [];
    var y = 0;
    var pageIndex = -1;

    function newPage() {
      pages.push([]);
      pageIndex += 1;
      y = 800;
    }

    function ensure(need) {
      if (pageIndex < 0 || y - need < 56) newPage();
    }

    function text(str, size, x) {
      ensure(size + 6);
      pages[pageIndex].push("BT /F1 " + size + " Tf " + x + " " + y + " Td (" + pdfEscape(str) + ") Tj ET");
      y -= size + 6;
    }

    function linkLine(label, url, size) {
      ensure(size + 8);
      var safe = pdfEscape(label);
      pages[pageIndex].push("BT /F1 " + size + " Tf 0.04 0.16 0.32 rg " + 40 + " " + y + " Td (" + safe + ") Tj ET 0 0 0 rg");
      var w = Math.min(500, label.length * size * 0.5);
      links.push({ page: pageIndex, x1: 40, y1: y - 2, x2: 40 + w, y2: y + size, url: url });
      y -= size + 8;
    }

    newPage();
    pages[pageIndex].push("0.04 0.16 0.32 rg 0 792 595 50 re f 0 0 0 rg");
    pages[pageIndex].push("BT /F1 16 Tf 1 1 1 rg 40 812 Td (SJ Tours and Travels) Tj ET 0 0 0 rg");
    pages[pageIndex].push("BT /F1 10 Tf 1 1 1 rg 40 798 Td (Instant Trip Quote) Tj ET 0 0 0 rg");
    y = 768;
    linkLine("sjtravel.in", "https://sjtravel.in", 12);

    var bannerTop = y + 8;
    var bannerH = 28 + api.SITES.length * 17;
    pages[pageIndex].push("0.96 0.93 0.85 rg 28 " + (bannerTop - bannerH) + " 539 " + bannerH + " re f 0 0 0 rg");
    text("Shenick Jain's sites — tap a link", 11, 40);
    api.SITES.forEach(function (site) {
      linkLine(site.label, site.href, 9);
    });
    y -= 10;

    text(result.destination.name, 14, 40);
    text(result.start + " to " + result.end + "  |  " + result.tripDays + " days", 11, 40);
    text(result.adults + " adults, " + result.children + " children", 11, 40);
    text(hotelLabel(result.hotel) + "  |  " + paceLabel(result.pace), 11, 40);
    y -= 4;
    if (result.price.status === "indicative") {
      text(result.price.label.replace(/₹/g, "Rs "), 14, 40);
    } else {
      text("Price on request", 14, 40);
    }
    text("Indicative estimate, final quote confirmed on WhatsApp.", 10, 40);
    wrapLine(result.price.detail.replace(/₹/g, "Rs "), 88).forEach(function (line) { text(line, 9, 40); });
    wrapLine(result.destination.stayNote, 88).forEach(function (line) { text(line, 9, 40); });
    y -= 4;
    text("Day by day", 12, 40);
    result.plan.days.forEach(function (day) {
      text("Day " + day.day + "  " + day.date + "  " + day.title, 10, 40);
      wrapLine(day.detail, 92).forEach(function (line) { text(line, 9, 48); });
    });
    if (result.plan.note) wrapLine(result.plan.note, 92).forEach(function (line) { text(line, 9, 40); });
    y -= 4;
    wrapLine("Plan source: " + result.plan.sourceName + " (" + result.plan.sourceUrl + ")", 92).forEach(function (line) { text(line, 8, 40); });
    wrapLine("Price source: " + result.destination.bandSource, 92).forEach(function (line) { text(line, 8, 40); });
    text("Read on sjtravel.in on " + result.readOn + ".", 8, 40);
    text("Hotel class and pace do not change the published band.", 8, 40);

    var objects = [];
    function add(obj) { objects.push(obj); return objects.length; }

    var fontId = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>");
    var pageIds = [];
    var contentIds = [];
    pages.forEach(function (ops, i) {
      var footer = "BT /F1 9 Tf 0.04 0.16 0.32 rg 40 28 Td (Book your next trip at sjtravel.in) Tj ET 0 0 0 rg";
      links.push({ page: i, x1: 40, y1: 26, x2: 250, y2: 40, url: "https://sjtravel.in" });
      var stream = ops.join("\n") + "\n" + footer;
      contentIds[i] = add("<< /Length " + stream.length + " >>\nstream\n" + stream + "\nendstream");
    });
    var pagesId = objects.length + pages.length + 1;
    pages.forEach(function (ops, i) {
      var annots = links.filter(function (lnk) { return lnk.page === i; }).map(function (lnk) {
        return "<< /Type /Annot /Subtype /Link /Rect [" + lnk.x1 + " " + lnk.y1 + " " + lnk.x2 + " " + lnk.y2 + "] /Border [0 0 0] /A << /S /URI /URI (" + pdfEscape(lnk.url) + ") >> >>";
      });
      pageIds[i] = add("<< /Type /Page /Parent " + pagesId + " 0 R /MediaBox [0 0 " + pageW + " " + pageH + "] /Contents " + contentIds[i] + " 0 R /Resources << /Font << /F1 " + fontId + " 0 R >> >> /Annots [" + annots.join(" ") + "] >>");
    });
    var kids = pageIds.map(function (id) { return id + " 0 R"; }).join(" ");
    add("<< /Type /Pages /Kids [" + kids + "] /Count " + pages.length + " >>");
    var catalogId = add("<< /Type /Catalog /Pages " + pagesId + " 0 R >>");

    var pdf = "%PDF-1.4\n";
    var offsets = [0];
    objects.forEach(function (obj, i) {
      offsets.push(pdf.length);
      pdf += (i + 1) + " 0 obj\n" + obj + "\nendobj\n";
    });
    var xref = pdf.length;
    pdf += "xref\n0 " + (objects.length + 1) + "\n0000000000 65535 f \n";
    for (var n = 1; n <= objects.length; n++) {
      pdf += String(offsets[n]).padStart(10, "0") + " 00000 n \n";
    }
    pdf += "trailer\n<< /Size " + (objects.length + 1) + " /Root " + catalogId + " 0 R >>\nstartxref\n" + xref + "\n%%EOF";
    return pdf;
  }

  function downloadPdf(result) {
    var blob = new Blob([buildPdf(result)], { type: "application/pdf" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = "SJ-trip-quote-" + result.destination.id + ".pdf";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1500);
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var result = api.quote({
      destination: form.destination.value,
      start: form.start.value,
      end: form.end.value,
      adults: form.adults.value,
      children: form.children.value,
      hotel: form.hotel.value,
      pace: form.pace.value,
      train: form.train ? form.train.value : "second"
    });
    if (!result.ok) {
      err.hidden = false;
      err.textContent = result.errors.join(" ");
      out.hidden = true;
      last = null;
      return;
    }
    err.hidden = true;
    last = result;
    render(result);
    out.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  var dest = document.getElementById("quoteDest");
  var trainWrap = document.getElementById("trainWrap");
  function syncTrain() {
    if (!trainWrap || !dest) return;
    trainWrap.hidden = dest.value !== "tirumala";
  }
  if (dest) dest.addEventListener("change", syncTrain);
  syncTrain();
})();
