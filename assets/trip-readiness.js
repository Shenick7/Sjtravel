/* SJ Tours and Travels — Trip Readiness & Budget Estimator (client-side planning tool) */
(function () {
  "use strict";

  var DESTINATIONS = {
    dubai: {
      label: "Dubai (UAE)",
      nights: "4–5 nights",
      visa: "Pre-arranged UAE tourist e-visa (apply 10–14 days before travel; passport valid 6+ months).",
      landPerAdult: [38000, 62000],
      flightPerAdult: [20000, 34000],
      vegTip: "Bur Dubai, Karama and Meena Bazaar have dozens of dedicated pure-veg and Jain restaurants; book hotel rooms with breakfast or room-only near Karama/Bur Dubai.",
      localTip: "Use an NOL card for Dubai Metro, or pre-book private airport and city transfers for families with seniors or toddlers."
    },
    thailand: {
      label: "Thailand (Bangkok / Phuket / Krabi)",
      nights: "5–6 nights",
      visa: "Visa-free for Indian ordinary passport holders (up to 30 days) — check current Thailand Digital Arrival Card (TDAC) rules before departure.",
      landPerAdult: [32000, 54000],
      flightPerAdult: [16000, 28000],
      vegTip: "Central Bangkok (Sukhumvit / Pratunam) and Patong/Phuket Town have reliable pure-veg and Jain Indian restaurants; carry dry snacks for island day-tours.",
      localTip: "Keep 10,000 THB per person (or 20,000 THB per family) equivalent cash on arrival as per Thai immigration norms."
    },
    singapore: {
      label: "Singapore",
      nights: "4–5 nights",
      visa: "Pre-arranged Singapore tourist e-visa through an authorised agent (apply 2–3 weeks ahead) plus SG Arrival Card within 3 days of landing.",
      landPerAdult: [45000, 72000],
      flightPerAdult: [18000, 30000],
      vegTip: "Little India (Serangoon Road / Mustafa area) is ideal for pure-veg South Indian, North Indian and Jain meals; MRT connects directly to Sentosa and Marina Bay.",
      localTip: "Pre-book Universal Studios, Night Safari and Gardens by the Bay slots to avoid peak-hour queues."
    },
    malaysia: {
      label: "Malaysia (Kuala Lumpur / Langkawi)",
      nights: "4–6 nights",
      visa: "Check current Malaysia visa-free / MDAC (Malaysia Digital Arrival Card) window for Indian passports and submit MDAC within 3 days before arrival.",
      landPerAdult: [28000, 48000],
      flightPerAdult: [14000, 25000],
      vegTip: "Brickfields (Little India) and Bukit Bintang in KL have wide pure-veg and Jain-friendly dining options; Langkawi has select Indian pure-veg kitchens near Pantai Cenang.",
      localTip: "Use Grab for transparent point-to-point cab fares across KL and Penang."
    },
    vietnam: {
      label: "Vietnam (Phu Quoc / Da Nang / Hanoi / Sa Pa)",
      nights: "6–11 nights",
      visa: "Vietnam e-visa (apply 10–15 working days ahead on the official portal; double-check exact entry port and passport spelling).",
      landPerAdult: [42000, 82000],
      flightPerAdult: [22000, 38000],
      vegTip: "Hanoi Old Quarter, Da Nang and Phu Quoc have established Indian pure-veg restaurants and Buddhist vegetarian kitchens; confirm no-onion/no-garlic requests in advance for Jain meals.",
      localTip: "Include internal domestic flights (Hanoi–Da Nang–Phu Quoc) early — fares jump sharply within 3 weeks of travel."
    },
    srilanka: {
      label: "Sri Lanka (Colombo / Kandy / Bentota / Galle)",
      nights: "4–6 nights",
      visa: "Check current Sri Lanka ETA / free-entry policy for Indian nationals before departure; passport valid 6+ months.",
      landPerAdult: [26000, 46000],
      flightPerAdult: [12000, 22000],
      vegTip: "Colombo, Kandy and Nuwara Eliya have plenty of South Indian and North Indian pure-veg restaurants; local rice-and-curry veg thalis are widely available.",
      localTip: "Hire a dedicated air-conditioned vehicle with driver for the hill-country and south-coast loop."
    },
    india_pilgrimage: {
      label: "India Holiday / Pilgrimage (Tirumala, Rajasthan, Nakoda Ji, South India)",
      nights: "2–5 nights",
      visa: "No passport needed — carry original Aadhaar / government photo ID for darshan tickets, trains and hotel check-in.",
      landPerAdult: [8000, 22000],
      flightPerAdult: [4000, 14000],
      vegTip: "Pure-veg and Jain meals are easy to arrange across Tamil Nadu, Andhra Pradesh, Karnataka and Rajasthan temple circuits.",
      localTip: "Book Tirumala Rs. 300 Special Entry Darshan slots as soon as the monthly TTD quota opens; check IRCTC Tatkal timings (10:00 AC / 11:00 non-AC) if travelling by train."
    },
    corporate_group: {
      label: "Corporate / Artist / Group Flight Bookings (6+ travellers)",
      nights: "Flexible multi-city",
      visa: "Confirm matching passport/ID spelling for every traveller before ticketing; group/corporate fare rules differ from retail tickets.",
      landPerAdult: [12000, 35000],
      flightPerAdult: [9000, 26000],
      vegTip: "Pre-book VGML (vegetarian) or VJML (Jain) airline meals on every PNR at least 48 hours before departure.",
      localTip: "Keep travellers on the same flight and fare class in one PNR where possible, with seat and baggage add-ons locked before issue."
    }
  };

  var GROUPS = {
    solo: { label: "Solo traveller (1 adult)", mult: 1.15, adults: 1, note: "Single-occupancy hotel rooms add roughly 15–25% compared to twin sharing." },
    couple: { label: "Couple (2 adults)", mult: 2.0, adults: 2, note: "Twin/double room sharing gives the cleanest per-person land cost." },
    family_kids: { label: "Family with kids / toddlers (2 adults + 1–2 kids)", mult: 2.6, adults: 3, note: "Keep daily transit under 2 hours, pick hotels with pools or lifts, and check child height rules for theme parks." },
    family_seniors: { label: "Family with senior citizens (3–4 adults)", mult: 3.6, adults: 4, note: "Prefer direct flights from MAA/BLR, wheelchair assistance requests 48 hours prior, and slower 1-major-activity-per-day pacing." },
    group: { label: "Group / Corporate (6+ travellers)", mult: 6.0, adults: 6, note: "Private tempo traveller or coach transfers reduce per-head ground cost; lock flight seats early so fares do not split across buckets." }
  };

  var WINDOWS = {
    urgent: { label: "Within 30 days", mult: 1.18, tip: "Short-notice flights cost more — prioritise visa-free destinations (Thailand, Sri Lanka, Malaysia) or domestic trips unless visas are already held." },
    soon: { label: "1–3 months away", mult: 1.0, tip: "Sweet spot for pre-arranged e-visas (Dubai, Singapore, Vietnam) and reasonable return fares from Chennai or Bengaluru." },
    planned: { label: "3–6 months away", mult: 0.94, tip: "Best window to lock low-fare flight buckets and preferred family rooms." },
    peak: { label: "Peak season (Dec–Jan / Diwali / May)", mult: 1.25, tip: "Peak holiday dates sell out hotels and direct flights fast — lock flights 60–90 days ahead." }
  };

  var MEALS = {
    pure_veg: { label: "Pure-Veg", note: "We shortlist hotels near verified pure-veg restaurants and mark Google Maps dining pins on your itinerary." },
    jain: { label: "Strict Jain (no onion, garlic, root veg)", note: "We flag airline VJML meal codes, confirm Jain-friendly restaurants at each stop, and advise which dry essentials to pack." },
    flexible_veg: { label: "Vegetarian-first (light & flexible)", note: "We balance Indian pure-veg stops with vegetarian-friendly cafes and hotel breakfast spreads." }
  };

  var CITIES = {
    chennai: "Chennai (MAA)",
    bengaluru: "Bengaluru (BLR)",
    ambur_vellore: "Ambur / Vellore / Tirupattur (via MAA or BLR)",
    hyderabad: "Hyderabad (HYD)",
    mumbai: "Mumbai (BOM)",
    delhi: "Delhi (DEL)",
    other: "Other Indian city"
  };

  function fmtInr(n) {
    var rounded = Math.round(n / 1000) * 1000;
    return "₹" + rounded.toLocaleString("en-IN");
  }

  function initWidget(root) {
    var form = root.querySelector("form");
    var out = root.querySelector("[data-tr-output]");
    if (!form || !out) return;

    var destEl = form.querySelector("[name='dest']");
    var cityEl = form.querySelector("[name='city']");
    var groupEl = form.querySelector("[name='group']");
    var mealEl = form.querySelector("[name='meal']");
    var winEl = form.querySelector("[name='window']");

    function render() {
      var d = DESTINATIONS[destEl.value] || DESTINATIONS.dubai;
      var g = GROUPS[groupEl.value] || GROUPS.couple;
      var w = WINDOWS[winEl.value] || WINDOWS.soon;
      var m = MEALS[mealEl.value] || MEALS.pure_veg;
      var cityLabel = CITIES[cityEl.value] || CITIES.chennai;

      var low = (d.landPerAdult[0] + d.flightPerAdult[0]) * g.mult * w.mult;
      var high = (d.landPerAdult[1] + d.flightPerAdult[1]) * g.mult * w.mult;

      var waText =
        "Hi SJ Tours, I used the Trip Readiness Estimator on sjtravel.in.\n" +
        "• Trip: " + d.label + "\n" +
        "• Departure city: " + cityLabel + "\n" +
        "• Group: " + g.label + "\n" +
        "• Food preference: " + m.label + "\n" +
        "• Travel window: " + w.label + "\n" +
        "• Planning band shown: " + fmtInr(low) + " – " + fmtInr(high) + " (approx)\n" +
        "Please share realistic options and an after-tax quote.";

      var waHref = "https://wa.me/919566977211?text=" + encodeURIComponent(waText);

      out.innerHTML =
        '<div class="tr-band">' +
          '<p class="tr-band-kicker">Estimated planning band (' + g.label + ' · ' + d.nights + ')</p>' +
          '<p class="tr-band-num">' + fmtInr(low) + ' – ' + fmtInr(high) + '</p>' +
          '<p class="tr-band-note">Planning range only (land + return flights from ' + cityLabel + '). Live fares and hotel rates are confirmed on WhatsApp at the time of booking — all SJ Tours quotes are shared as final after-tax amounts.</p>' +
        '</div>' +
        '<ul class="tr-checklist">' +
          '<li><strong>Visa &amp; entry:</strong> ' + d.visa + '</li>' +
          '<li><strong>Pure-veg / Jain dining:</strong> ' + d.vegTip + ' ' + m.note + '</li>' +
          '<li><strong>Group &amp; comfort tip:</strong> ' + g.note + '</li>' +
          '<li><strong>Timing note:</strong> ' + w.tip + '</li>' +
          '<li><strong>On-ground logistics:</strong> ' + d.localTip + '</li>' +
        '</ul>' +
        '<div class="buy-row" style="margin-top:16px">' +
          '<a class="btn btn-wa" data-track="whatsapp_click" href="' + waHref + '" target="_blank" rel="noopener">Send this trip brief on WhatsApp</a>' +
          '<a class="btn btn-ghost" href="/family-trip-budget">Open detailed rupee calculator</a>' +
        '</div>';
    }

    form.addEventListener("change", render);
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      render();
    });
    render();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var nodes = document.querySelectorAll("[data-trip-readiness]");
    for (var i = 0; i < nodes.length; i++) {
      initWidget(nodes[i]);
    }
  });
})();
