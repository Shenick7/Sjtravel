(function () {
  var DESTINATIONS = [
    {
      id: "dubai",
      name: "Dubai / UAE",
      aliases: "dubai uae united arab emirates",
      visa: "e-visa",
      visaLabel: "e-Visa",
      food: "very-easy",
      foodLabel: "Very Easy",
      processing: "Usually about 48 hours after a complete file",
      fee: "Government fee from about ₹5,400 for a 30-day single-entry visa; airline or agent all-in quotes often ₹8,400–₹9,000",
      passport: "Passport valid for at least 6 months from entry",
      documents: [
        "Passport biodata page copy and a recent colour photo",
        "Return or onward ticket and hotel booking",
        "Apply through a UAE airline, licensed agent, hotel, ICP or GDRFA — UAE embassies do not issue tourist visas",
        "Holders of a valid US, UK, EU or listed residence visa may qualify for a 14-day visa on arrival"
      ],
      foodTips: "Bur Dubai, Karama and Meena Bazaar have many Indian pure-veg kitchens. Ask for Jain preparation: no onion, no garlic, no root vegetables. Request a pure-veg meal (VGML or VJML) on the airline at booking.",
      months: "November to March",
      budget: "₹27,000–₹40,000 per person for 5 days on land; flights extra (from the Dubai kit band for 4 travellers)"
    },
    {
      id: "thailand",
      name: "Thailand",
      aliases: "thailand bangkok phuket pattaya",
      visa: "visa-free",
      visaLabel: "Visa-Free",
      food: "easy",
      foodLabel: "Easy",
      processing: "No visa for tourism up to 30 days. Fill the free TDAC within 72 hours before landing",
      fee: "₹0 visa fee for a tourist stay of up to 30 days. TDAC is free on tdac.immigration.go.th",
      passport: "Passport valid for at least 6 months from entry",
      documents: [
        "Thailand Digital Arrival Card (TDAC) for every traveller, including children",
        "Return or onward ticket and hotel booking",
        "Proof of funds — about THB 20,000 per person or THB 40,000 per family",
        "For stays longer than 30 days, apply on thaievisa.go.th before you fly"
      ],
      foodTips: "Bangkok and Phuket have Indian pure-veg restaurants. Say “jay” and add that you need Jain food: no onion, no garlic, and no shared wok. Street stalls often share pans, so sit-down Indian kitchens are safer.",
      months: "November to February",
      budget: "₹23,000–₹36,000 per person for 5 days on land; flights extra (scaled from the Thailand kit band)"
    },
    {
      id: "malaysia",
      name: "Malaysia",
      aliases: "malaysia kuala lumpur langkawi kl",
      visa: "visa-free",
      visaLabel: "Visa-Free",
      food: "easy",
      foodLabel: "Easy",
      processing: "Visa-free for up to 30 days until 31 December 2026. From 1 January 2027 an eVisa is needed, about 2–7 working days",
      fee: "₹0 visa fee until 31 December 2026. From 1 January 2027, eVisa about ₹3,500 in total. MDAC is free",
      passport: "Passport valid for at least 6 months from entry",
      documents: [
        "Malaysia Digital Arrival Card (MDAC) within 3 days before arrival",
        "Confirmed return ticket and hotel booking",
        "From 1 January 2027: approved eVisa from malaysiavisa.imi.gov.my before you fly"
      ],
      foodTips: "Kuala Lumpur and Penang have Indian pure-veg restaurants, including South Indian kitchens. Ask for Jain food with no onion and no garlic. Mall food courts often have a labelled vegetarian counter.",
      months: "December to February on the west coast; March to October for the east coast islands",
      budget: "₹28,000–₹48,000 per person for 5 days on land; flights extra (from the Malaysia kit band for 4 travellers)"
    },
    {
      id: "sri-lanka",
      name: "Sri Lanka",
      aliases: "sri lanka colombo kandy nuwara eliya",
      visa: "e-visa",
      visaLabel: "e-Visa",
      food: "easy",
      foodLabel: "Easy",
      processing: "Tourist ETA before arrival — usually same day to 2 days",
      fee: "Tourist ETA is free for Indian passports (30 days, double entry)",
      passport: "Passport valid for the stay; 6 months is the safer rule to follow",
      documents: [
        "Apply only on eta.gov.lk before you travel",
        "Passport biodata page and a recent photo if the form asks",
        "Return ticket and hotel booking",
        "Keep the ETA approval on your phone"
      ],
      foodTips: "Colombo, Kandy and the south coast have Indian and Sri Lankan vegetarian kitchens. Ask for Jain food: no onion, no garlic, and confirm the curry is cooked as a plain vegetable dish with no extra savoury flakes.",
      months: "December to March for the west and south; May to September for the east",
      budget: "₹26,000–₹44,000 per person for 5 days on land; flights extra (scaled from the Sri Lanka kit band)"
    },
    {
      id: "vietnam",
      name: "Vietnam",
      aliases: "vietnam hanoi ho chi minh da nang",
      visa: "e-visa",
      visaLabel: "e-Visa",
      food: "plan-ahead",
      foodLabel: "Plan Ahead",
      processing: "Officially 3 working days on evisa.gov.vn",
      fee: "USD 25 single entry (about ₹2,300) or USD 50 multiple entry (about ₹4,650)",
      passport: "Passport valid for at least 6 months from entry, with blank pages",
      documents: [
        "Apply only on evisa.gov.vn",
        "Passport scan and a recent photo that matches the portal rules",
        "Entry and exit dates, and the intended port of entry",
        "Print the e-visa approval; Phu Quoc has a separate 30-day island rule"
      ],
      foodTips: "Plan meals before you land. Indian pure-veg kitchens exist in Hanoi, Ho Chi Minh City and Da Nang, but they are fewer than in Thailand. Carry Jain snacks. Ask kitchens to skip onion, garlic and strong bottled sauces, and to use a clean pan.",
      months: "November to April in the south; March to May and September to November in the north",
      budget: "₹22,000–₹35,000 per person for 5 days on land; flights extra (scaled from the Vietnam kit band)"
    },
    {
      id: "singapore",
      name: "Singapore",
      aliases: "singapore",
      visa: "e-visa",
      visaLabel: "e-Visa",
      food: "very-easy",
      foodLabel: "Very Easy",
      processing: "3–5 working days through an authorised agent",
      fee: "About ₹3,200–₹3,400 per person through an authorised agent, including service charge",
      passport: "Passport valid for at least 6 months from entry",
      documents: [
        "Form 14A, a recent passport-sized colour photo, and a passport biodata copy",
        "Form V39A letter of introduction if the agent asks",
        "Apply within 30 days before arrival through an authorised agent or the Singapore mission",
        "Free SG Arrival Card within 3 days before arrival — it is not a visa"
      ],
      foodTips: "Little India, Serangoon and many malls have Indian pure-veg restaurants. Jain kitchens are easier to find here than in most of Asia. Still confirm no onion and no garlic, and request VGML or VJML on the flight.",
      months: "February to April, and July to September",
      budget: "₹36,000–₹55,000 per person for 5 days on land; flights extra (from the Singapore kit band for 4 travellers)"
    },
    {
      id: "bali",
      name: "Bali / Indonesia",
      aliases: "bali indonesia jakarta",
      visa: "voa",
      visaLabel: "Visa on Arrival",
      food: "easy",
      foodLabel: "Easy",
      processing: "Visa on arrival or e-VOA at the airport; e-VOA can be filed a few days before travel",
      fee: "About IDR 500,000, roughly ₹2,700–₹3,000, plus any official portal charge",
      passport: "Passport valid for at least 6 months from entry",
      documents: [
        "Return or onward ticket and hotel booking",
        "e-VOA approval if you applied before flying, or pay on arrival",
        "Bali tourist levy payment confirmation if required at the time of travel",
        "Proof of funds if immigration asks"
      ],
      foodTips: "Ubud and Seminyak have vegetarian cafes and some Indian kitchens. Ask for no onion, no garlic, and confirm sauces are plain vegetable sauces. Hotel kitchens can often cook a simple Jain plate if you brief them a day ahead.",
      months: "April to October",
      budget: "₹25,000–₹45,000 per person for 5 days on land; flights extra (planning band)"
    },
    {
      id: "maldives",
      name: "Maldives",
      aliases: "maldives male",
      visa: "voa",
      visaLabel: "Visa on Arrival",
      food: "plan-ahead",
      foodLabel: "Plan Ahead",
      processing: "Visa on arrival for tourism, typically up to 30 days",
      fee: "₹0 tourist visa fee on arrival for Indian passports",
      passport: "Passport valid for the stay; 6 months is the safer rule",
      documents: [
        "Confirmed return ticket and resort or hotel booking",
        "Proof of funds or a prepaid resort confirmation",
        "IMUGA traveller declaration before arrival, if the official site still requires it",
        "Passport with a clear biodata page"
      ],
      foodTips: "Resort kitchens can usually prepare pure-veg and Jain plates if you write the request at booking: no onion, no garlic, no root vegetables, separate pans. Male has a few Indian vegetarian options; island resorts need advance notice.",
      months: "November to April",
      budget: "₹45,000–₹90,000 per person for 5 days on land, depending on resort; flights extra (planning band)"
    },
    {
      id: "nepal",
      name: "Nepal",
      aliases: "nepal kathmandu pokhara",
      visa: "visa-free",
      visaLabel: "Visa-Free",
      food: "very-easy",
      foodLabel: "Very Easy",
      processing: "No visa for Indian citizens. Carry accepted identity papers",
      fee: "₹0 visa fee",
      passport: "Indian passport or other accepted Indian identity document; a passport is the simplest for flights",
      documents: [
        "Indian passport, or another identity document Nepal currently accepts for Indian citizens",
        "Return ticket if you fly",
        "Hotel booking for the stay",
        "Keep photocopies of identity papers"
      ],
      foodTips: "Kathmandu and Pokhara have many Indian and Nepali vegetarian kitchens. Jain food is widely understood. Still confirm no onion and no garlic, especially in mixed thali kitchens.",
      months: "October to November, and March to April",
      budget: "₹12,000–₹25,000 per person for 5 days on land; flights extra (planning band)"
    },
    {
      id: "bhutan",
      name: "Bhutan",
      aliases: "bhutan thimphu paro",
      visa: "visa-free",
      visaLabel: "Visa-Free",
      food: "easy",
      foodLabel: "Easy",
      processing: "Indian citizens enter with a permit, not a tourist visa. SDF and permit are arranged before travel",
      fee: "No visa fee. Sustainable Development Fee applies — confirm the current daily rate before booking",
      passport: "Indian passport or Voter ID as currently accepted; a passport is simplest for flights",
      documents: [
        "Entry permit arranged before travel",
        "SDF payment confirmation",
        "Indian passport or other accepted identity document",
        "Hotel or tour booking for the permit file"
      ],
      foodTips: "Hotel kitchens in Thimphu and Paro can cook vegetarian Indian and Jain plates if you brief them. Carry snacks for mountain drives. Ask for no onion and no garlic when that is your rule.",
      months: "March to May, and September to November",
      budget: "₹30,000–₹55,000 per person for 5 days on land, including typical SDF; flights extra (planning band)"
    },
    {
      id: "japan",
      name: "Japan",
      aliases: "japan tokyo osaka kyoto",
      visa: "sticker",
      visaLabel: "Sticker Visa",
      food: "plan-ahead",
      foodLabel: "Plan Ahead",
      processing: "Typically 5–7 working days after VFS or embassy submission",
      fee: "Roughly ₹500–₹2,500 including current VFS or mission charges — confirm the live fee",
      passport: "Passport valid for the stay, with blank pages",
      documents: [
        "Visa application form, photo, and passport",
        "Flight and hotel itinerary",
        "Bank statements and employment or business papers as the mission lists",
        "Apply through the Japanese embassy or the authorised VFS centre for your city"
      ],
      foodTips: "Plan ahead. Tokyo, Osaka and Kyoto have Indian pure-veg restaurants, but many Japanese kitchens use a savoury stock that is not vegetarian. Carry a written Jain card: no onion, no garlic, no animal stock. Convenience-store labels need careful reading.",
      months: "March to May, and October to November",
      budget: "₹55,000–₹95,000 per person for 5 days on land; flights extra (planning band)"
    },
    {
      id: "europe",
      name: "Europe / Schengen",
      aliases: "europe schengen france italy germany spain switzerland netherlands",
      visa: "sticker",
      visaLabel: "Sticker Visa",
      food: "plan-ahead",
      foodLabel: "Plan Ahead",
      processing: "Typically 15 calendar days; apply 4–6 weeks before travel",
      fee: "Schengen visa fee about €90, roughly ₹8,500–₹10,000, plus VFS service charges",
      passport: "Passport valid for at least 3 months beyond the planned exit from Schengen; 6 months is safer",
      documents: [
        "Schengen application, photo, and passport",
        "Travel insurance covering the Schengen area",
        "Flight reservation, hotel bookings, and a day-by-day plan",
        "Bank statements, ITR or employment papers, and cover letter as the mission lists"
      ],
      foodTips: "Plan ahead by city. Paris, Rome, Amsterdam and Swiss tourist towns have Indian pure-veg restaurants, but coverage varies. Brief hotels, carry Jain snacks, and ask for no onion and no garlic. Supermarkets help for self-catered breakfasts.",
      months: "April to June, and September to October",
      budget: "₹70,000–₹1,20,000 per person for 5 days on land; flights extra (planning band)"
    }
  ];

  var listEl = document.getElementById("visaList");
  var statusEl = document.getElementById("visaStatus");
  var qEl = document.getElementById("visaQ");
  var detailEl = document.getElementById("visaDetail");
  var visaKind = "all";
  var foodKind = "all";
  var selectedId = DESTINATIONS[0].id;

  function esc(s) {
    return String(s || "").replace(/[&<>"]/g, function (c) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c];
    });
  }

  function waHref(name) {
    var text = "Hi Shenick, I used the visa checker on sjtravel.in and want a " + name + " trip checked for visa, documents and pure-veg / Jain food (from /visa-checker).";
    return "https://wa.me/919566977211?text=" + encodeURIComponent(text);
  }

  function matches(row) {
    if (visaKind !== "all" && row.visa !== visaKind) return false;
    if (foodKind !== "all" && row.food !== foodKind) return false;
    var q = (qEl.value || "").trim().toLowerCase();
    if (!q) return true;
    return (row.name + " " + row.aliases + " " + row.visaLabel).toLowerCase().indexOf(q) !== -1;
  }

  function renderDetail(row) {
    if (!row) {
      detailEl.innerHTML = "<p>Pick a destination to see visa type, documents, pure-veg notes and a WhatsApp brief.</p>";
      return;
    }
    var docs = row.documents.map(function (d) { return "<li>" + esc(d) + "</li>"; }).join("");
    detailEl.innerHTML =
      "<p class=\"kicker\">" + esc(row.visaLabel) + " · Pure-veg " + esc(row.foodLabel) + "</p>" +
      "<h2>" + esc(row.name) + "</h2>" +
      "<p><b>Visa for Indian passports:</b> " + esc(row.visaLabel) + ". " + esc(row.processing) + ".</p>" +
      "<p><b>Rough fee range:</b> " + esc(row.fee) + ".</p>" +
      "<p class=\"visa-disclaimer\"><b>Visa rules and fees change without notice — confirm latest embassy/VFS rules before booking.</b></p>" +
      "<p><b>Passport validity:</b> " + esc(row.passport) + ".</p>" +
      "<h3>Documents checklist</h3><ul class=\"page-list\">" + docs + "</ul>" +
      "<h3>Pure-veg / Jain food</h3><p>" + esc(row.foodTips) + "</p>" +
      "<p><b>Best travel months:</b> " + esc(row.months) + ".</p>" +
      "<p><b>5-day planning band:</b> " + esc(row.budget) + ".</p>" +
      "<p class=\"buy-row\"><a class=\"btn btn-wa\" data-track=\"whatsapp_click\" href=\"" + waHref(row.name) + "\" target=\"_blank\" rel=\"noopener\">WhatsApp Shenick about " + esc(row.name) + "</a></p>";
  }

  function show() {
    var shown = DESTINATIONS.filter(matches);
    statusEl.textContent = shown.length + " of " + DESTINATIONS.length + " destinations. Planning notes only — confirm official rules before you book.";
    if (!shown.some(function (r) { return r.id === selectedId; })) {
      selectedId = shown.length ? shown[0].id : "";
    }
    listEl.innerHTML = shown.map(function (r) {
      var pressed = r.id === selectedId ? "true" : "false";
      return '<button type="button" class="finder-item visa-card" data-id="' + esc(r.id) + '" aria-pressed="' + pressed + '">' +
        "<h3>" + esc(r.name) + '<span class="kind">' + esc(r.visaLabel) + "</span></h3>" +
        "<p>Pure-veg: " + esc(r.foodLabel) + " · " + esc(r.processing) + "</p></button>";
    }).join("") || "<p>No destination matches those filters. Clear search or pick All.</p>";
    var current = DESTINATIONS.filter(function (r) { return r.id === selectedId; })[0];
    renderDetail(current);
  }

  function bindFilters(selector, attr, setter) {
    document.querySelectorAll(selector).forEach(function (btn) {
      btn.addEventListener("click", function () {
        setter(btn.getAttribute(attr));
        document.querySelectorAll(selector).forEach(function (b) {
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
        show();
      });
    });
  }

  bindFilters("[data-visa]", "data-visa", function (v) { visaKind = v; });
  bindFilters("[data-food]", "data-food", function (v) { foodKind = v; });
  qEl.addEventListener("input", show);
  listEl.addEventListener("click", function (ev) {
    var btn = ev.target.closest("[data-id]");
    if (!btn) return;
    selectedId = btn.getAttribute("data-id");
    show();
    detailEl.scrollIntoView({ behavior: "smooth", block: "start" });
  });
  show();
})();
