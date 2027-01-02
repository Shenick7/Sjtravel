#!/usr/bin/env python3
"""Generate Q1 2027 Service x Location long-tail question-answering pages for sjtravel.in.

Idempotently builds HTML pages, updates vercel.json rewrites, and updates sitemap.xml.
Run: python3 scripts/build_service_location_pages.py
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
TODAY_ISO = "2026-12-20"
TODAY_HUMAN = "20 Dec 2026"

WA_BASE = "https://wa.me/919566977211"

HEADER = """<header class="site" id="top">
      <div class="wrap masthead">
        <a class="brand" href="/" aria-label="SJ Tours and Travels — Journeys Made Simple — home">
          <span class="bname">SJ Tours and Travels</span>
          <span class="btag">Journeys Made Simple.</span>
          <span class="bsub"><b>sjtravel.in</b></span>
          <span class="bnote">No S at the end — sjtravels.in is a different company</span>
        </a>
      </div>
      <nav class="title-bar" aria-label="Quick links"><a href="/" class="home-link" aria-label="Home"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline></svg></a><span class="sep">·</span><a href="/travel-kits">Travel Kits</a><span class="sep">·</span><a href="/holiday-packages#pilgrimages">Pilgrimages</a><span class="sep">·</span><a href="/holiday-packages">Holidays</a><span class="sep">·</span><a href="/holiday-packages#groups">Group trips</a><span class="sep">·</span><a href="/flights">Flights</a><span class="sep">·</span><a href="/guides">Guides</a><span class="sep">·</span><a href="/visa-help">Visa help</a><span class="sep">·</span><a href="/about">About</a><span class="sep">·</span><a href="/read">Travel Notes</a><span class="sep">·</span><a href="/contact">Contact</a><span class="sep">·</span><a class="wa-link" data-track="whatsapp_click" href="__PAGEWA__" target="_blank" rel="noopener">WhatsApp</a><button class="menu-toggle" id="menuToggle" aria-expanded="false" aria-controls="mobileMenu" aria-label="Menu">☰</button></nav>
      <div class="mobile-menu" id="mobileMenu" hidden>
        <a href="/travel-kits">Travel Kits</a>
        <a href="/holiday-packages#pilgrimages">Pilgrimages</a>
        <a href="/holiday-packages">Holidays</a>
        <a href="/holiday-packages#groups">Group trips</a>
        <a href="/flights">Flights</a>
        <a href="/guides">Guides</a>
        <a href="/visa-help">Visa help</a>
        <a href="/about">About</a>
        <a href="/read">Travel Notes</a>
        <a href="/contact">Contact</a>
        <a data-track="whatsapp_click" href="__PAGEWA__" target="_blank" rel="noopener">WhatsApp</a>
      </div>
    </header>"""

FOOTER = """<footer class="site">
      <div class="wrap">
        <div>
          <h3>SJ Tours and Travels</h3>
          <p>Holiday packages, flights, visa help and travel kits — from 85/T Bypass Road, Ambur, Tirupattur district, Tamil Nadu 635802.</p>
          <p><strong>sjtravel.in</strong> — no S at the end. sjtravels.in (with an S) is a different company.</p>
        </div>
        <div>
          <h3>Shop</h3>
          <ul>
            <li><a href="/travel-kits">Travel Kits — ₹1,499</a></li>
            <li><a href="/travel-kits#bundles">Bundles — prices: 3 for ₹2,999 · 5 for ₹4,999 · all 6 for ₹5,499</a></li>
            <li><a href="/holiday-packages">Holiday Packages</a></li>
            <li><a href="/flight-finder">Flight Finder — ₹199</a></li>
          </ul>
        </div>
        <div>
          <h3>Contact</h3>
          <ul>
            <li><a href="https://wa.me/919566977211" target="_blank" rel="noopener">WhatsApp: +91 95669 77211</a></li>
            <li>Mon–Sat, 10:00 AM – 8:00 PM IST (Closed Sunday)</li>
            <li><a href="mailto:hello@sjtravel.in">Email: hello@sjtravel.in</a></li>
            <li><a href="/contact">Office &amp; contact details</a></li>
          </ul>
        </div>
        <div>
          <h3>Plan by city &amp; need</h3>
          <ul>
            <li><a href="/international-tour-packages-from-chennai">International tours from Chennai</a></li>
            <li><a href="/international-tour-packages-from-bengaluru">International tours from Bengaluru</a></li>
            <li><a href="/travel-agency-vellore-tirupattur">Travel agency: Vellore &amp; Tirupattur</a></li>
            <li><a href="/pure-veg-international-tours-india">Pure-veg &amp; Jain international tours</a></li>
            <li><a href="/corporate-group-flight-bookings-india">Corporate &amp; group flight bookings</a></li>
          </ul>
        </div>
      </div>
<!-- more-free-tools -->
<details class="more-free-tools">
  <summary>More free tools from us</summary>
  <nav aria-label="More free tools from us">
    <ul>
      <li><a href="https://aikitstart.com/tool-finder">AIKitStart</a> — Answer four short questions to find a free AI tool that suits your work.</li>
      <li><a href="https://darshanslot.pages.dev/ttd-alerts/">DarshanSlot</a> — Get reminders before Tirumala TTD darshan quota releases.</li>
      <li><a href="https://raahvue.pages.dev/share">RaahVue</a> — Make a shareable card for your road trip with the route, distance and journey times.</li>
      <li><a href="https://getsunseat.pages.dev/golden-hour">SunSeat</a> — Check which window to choose for sunrise, sunset or golden hour on your journey.</li>
      <li><a href="https://bharatbuild-site.pages.dev/near-me">Bharat Build</a> — Find expressways, metro lines, airports and other infrastructure projects near you or near a PIN code.</li>
      <li><a href="https://shieldindia.pages.dev/scam-checker/">ShieldIndia</a> — Check a suspicious message, link or UPI ID for warning signs, right on your phone.</li>
      <li><a href="https://preppal-ugcnet.pages.dev/exam-mode/">PrepPal UGC NET</a> — Practise for UGC NET with a free timed mock test.</li>
    </ul>
  </nav>
</details>
<!-- /more-free-tools -->
    </footer>"""

EXTRA_CSS = """<style>
.tr-widget{background:var(--soft);border:1px solid var(--line);border-radius:var(--radius);padding:24px;margin-top:8px}
.tr-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:16px 0}
@media (min-width:900px){.tr-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
.tr-field label{display:block;font-size:0.86rem;font-weight:700;color:var(--ink);margin-bottom:6px}
.tr-field select{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink);font:inherit}
.tr-band{background:#fff;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:16px 18px;margin-top:16px}
.tr-band-kicker{margin:0;font-size:0.82rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:var(--muted)}
.tr-band-num{margin:6px 0;font-family:"Newsreader",Georgia,serif;font-size:1.7rem;font-weight:600;color:var(--accent)}
.tr-band-note{margin:0;font-size:0.88rem;color:var(--muted)}
.tr-checklist{margin:16px 0 0;padding-left:20px}
.tr-checklist li{margin-bottom:8px}
.proof-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-top:14px}
.proof-card{background:var(--soft);border:1px solid var(--line);border-radius:var(--radius);padding:16px}
.proof-card h3{font-size:1.05rem;margin-bottom:6px;color:var(--accent)}
.proof-card p{margin:0;font-size:0.93rem;color:var(--ink)}
@media (max-width:720px){
.prose{max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}
.guide-table{min-width:640px;width:max-content}
.guide-table td,.guide-table th{word-break:normal;overflow-wrap:normal}
}
</style>"""


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def inline(text: str) -> str:
    out = []
    pos = 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)\s]+)\)", text):
        out.append(esc(text[pos:m.start()]))
        out.append(f'<a href="{esc(m.group(2))}">{esc(m.group(1))}</a>')
        pos = m.end()
    out.append(esc(text[pos:]))
    return "".join(out)


def wa_url(msg: str) -> str:
    return f"{WA_BASE}?text={quote(msg)}"


def widget_html(default_dest: str, default_city: str, default_group: str = "couple", default_meal: str = "pure_veg", blurb: str = "") -> str:
    def opts(items: list[tuple[str, str]], selected: str) -> str:
        return "".join(
            f'<option value="{esc(k)}"{" selected" if k == selected else ""}>{esc(v)}</option>'
            for k, v in items
        )

    dests = [
        ("dubai", "Dubai (UAE)"),
        ("thailand", "Thailand (Bangkok / Phuket / Krabi)"),
        ("singapore", "Singapore"),
        ("malaysia", "Malaysia (KL / Langkawi)"),
        ("vietnam", "Vietnam (Phu Quoc / Da Nang / Hanoi)"),
        ("srilanka", "Sri Lanka"),
        ("india_pilgrimage", "India Holiday / Pilgrimage"),
        ("corporate_group", "Corporate / Group Flights"),
    ]
    cities = [
        ("chennai", "Chennai (MAA)"),
        ("bengaluru", "Bengaluru (BLR)"),
        ("ambur_vellore", "Ambur / Vellore / Tirupattur"),
        ("hyderabad", "Hyderabad (HYD)"),
        ("mumbai", "Mumbai (BOM)"),
        ("delhi", "Delhi (DEL)"),
        ("other", "Other Indian city"),
    ]
    groups = [
        ("solo", "Solo (1 adult)"),
        ("couple", "Couple (2 adults)"),
        ("family_kids", "Family with kids / toddlers"),
        ("family_seniors", "Family with senior citizens"),
        ("group", "Group / Corporate (6+)"),
    ]
    meals = [
        ("pure_veg", "Pure-Veg"),
        ("jain", "Strict Jain (no onion/garlic)"),
        ("flexible_veg", "Vegetarian-first (flexible)"),
    ]
    windows = [
        ("urgent", "Within 30 days"),
        ("soon", "1–3 months away"),
        ("planned", "3–6 months away"),
        ("peak", "Peak holiday (Dec–Jan / May / Diwali)"),
    ]

    return f"""<section class="block" id="trip-readiness">
  <div class="wrap">
    <div class="sec-head">
      <h2>Trip Readiness &amp; Budget Estimator</h2>
      <p>{esc(blurb or "Pick your route, departure city, group type and pure-veg preference to get an instant readiness checklist, ballpark rupee band, and a pre-filled WhatsApp brief.")}</p>
    </div>
    <div class="tr-widget" data-trip-readiness>
      <form novalidate>
        <div class="tr-grid">
          <div class="tr-field"><label for="tr-dest">Destination or service</label><select id="tr-dest" name="dest">{opts(dests, default_dest)}</select></div>
          <div class="tr-field"><label for="tr-city">Departure city</label><select id="tr-city" name="city">{opts(cities, default_city)}</select></div>
          <div class="tr-field"><label for="tr-group">Who is travelling</label><select id="tr-group" name="group">{opts(groups, default_group)}</select></div>
          <div class="tr-field"><label for="tr-meal">Food preference</label><select id="tr-meal" name="meal">{opts(meals, default_meal)}</select></div>
          <div class="tr-field"><label for="tr-win">Travel window</label><select id="tr-win" name="window">{opts(windows, "soon")}</select></div>
        </div>
      </form>
      <div data-tr-output aria-live="polite"></div>
    </div>
  </div>
</section>"""


def proof_html(cards: list[tuple[str, str]]) -> str:
    items = "".join(
        f'<div class="proof-card"><h3>{esc(title)}</h3><p>{inline(body)}</p></div>'
        for title, body in cards
    )
    return (
        '<section class="block" id="how-we-work"><div class="wrap">'
        '<div class="sec-head"><h2>Why travellers verify details with SJ Tours before booking</h2>'
        '<p>Real office, direct founder planning, and transparent rupee quotes — no inflated promises or hidden add-ons.</p></div>'
        f'<div class="proof-grid">{items}</div></div></section>'
    )


def blocks_html(blocks: list[dict]) -> str:
    parts = []
    for b in blocks:
        chunks = ['<section class="block"><div class="wrap prose">']
        if b.get("h2"):
            chunks.append(f'<div class="sec-head"><h2>{inline(b["h2"])}</h2></div>')
        for para in b.get("p", []):
            chunks.append(f"<p>{inline(para)}</p>")
        if b.get("ul"):
            lis = "".join(f"<li>{inline(item)}</li>" for item in b["ul"])
            chunks.append(f'<ul class="page-list">{lis}</ul>')
        if b.get("table"):
            headers, rows = b["table"]
            th = "".join(f"<th>{esc(h)}</th>" for h in headers)
            body = "".join(
                "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>"
                for row in rows
            )
            chunks.append(
                f'<table class="guide-table"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'
            )
        chunks.append("</div></section>")
        parts.append("".join(chunks))
    return "\n".join(parts)


def faq_html(faqs: list[tuple[str, str]]) -> str:
    items = "".join(
        f"<details><summary>{esc(q)}</summary><p>{inline(a)}</p></details>"
        for q, a in faqs
    )
    return (
        '<section class="block" id="faq"><div class="wrap">'
        '<div class="sec-head"><h2>Frequently asked questions</h2></div>'
        f'<div class="faq">{items}</div></div></section>'
    )


def related_html(links: list[tuple[str, str, str]]) -> str:
    cards = "".join(
        f'<a href="{esc(href)}">{esc(title)}<span>{esc(blurb)}</span></a>'
        for href, title, blurb in links
    )
    return (
        '<section class="block"><div class="wrap">'
        '<div class="sec-head"><h2>Related guides &amp; tools</h2></div>'
        f'<div class="related">{cards}</div></div></section>'
    )


def json_ld(page: dict) -> str:
    url = f"https://www.sjtravel.in/{page['slug']}"
    crumb_name, crumb_path = page.get("crumb", ("Holiday Packages", "/holiday-packages"))
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.sjtravel.in/"},
            {"@type": "ListItem", "position": 2, "name": crumb_name, "item": f"https://www.sjtravel.in{crumb_path}"},
            {"@type": "ListItem", "position": 3, "name": page["h1"], "item": url},
        ],
    }
    business = {
        "@context": "https://schema.org",
        "@type": ["TravelAgency", "LocalBusiness"],
        "@id": f"{url}#business",
        "name": "SJ Tours and Travels",
        "url": url,
        "description": page["meta"],
        "logo": "https://www.sjtravel.in/assets/IMG_1542.png",
        "image": "https://www.sjtravel.in/assets/IMG_1542.png",
        "telephone": "+91-95669-77211",
        "email": "hello@sjtravel.in",
        "founder": {"@type": "Person", "name": "Shenick Jain"},
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "85/T Bypass Road",
            "addressLocality": "Ambur",
            "addressRegion": "Tamil Nadu",
            "postalCode": "635802",
            "addressCountry": "IN",
        },
        "areaServed": [{"@type": "Place", "name": area} for area in page["areas"]],
        "openingHoursSpecification": [
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
                "opens": "10:00",
                "closes": "20:00",
            }
        ],
        "sameAs": ["https://www.instagram.com/shenick7"],
        "priceRange": "₹₹",
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer service",
            "telephone": "+91-95669-77211",
            "url": WA_BASE,
        },
    }
    return (
        f'<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>'
        f'<script type="application/ld+json">{json.dumps(business, ensure_ascii=False)}</script>'
    )


COMMON_PROOF = [
    (
        "Verified local office in Ambur",
        "SJ Tours and Travels operates from 85/T Bypass Road, Ambur, Tamil Nadu 635802 (Monday to Saturday, 10:00 AM – 8:00 PM IST), serving families across Tamil Nadu, Bengaluru and India over WhatsApp and in person.",
    ),
    (
        "Final after-tax rupee quotes",
        "Every package or flight quote is shared in rupees with taxes included up front and live-fare disclaimers — no surprise markups after you decide.",
    ),
    (
        "Direct planning with Shenick Jain",
        "One point of contact on WhatsApp (+91 95669 77211) from route shortlisting and visa checks to pure-veg restaurant pins and boarding-day support.",
    ),
    (
        "Transparent tools & travel kits",
        "Use our free [Trip Readiness Estimator](#trip-readiness), [Rupee Budget Calculator](/family-trip-budget), [Flight Search](/flights), or ₹1,499 [Country Travel Kits](/travel-kits) before committing to a full package.",
    ),
]


PAGES = [
    {
        "slug": "international-tour-packages-from-chennai",
        "title": "International Tour Packages from Chennai (MAA) — Pure-Veg & Family Trips | SJ Tours",
        "meta": "Plan international tour packages from Chennai (MAA) to Dubai, Singapore, Thailand, Malaysia, Vietnam & Sri Lanka. Use our estimator for an instant checklist.",
        "kicker": "Chennai (MAA) Departures · International Holidays",
        "h1": "International Tour Packages from Chennai (MAA) — Estimate Your Trip & Get an After-Tax Quote",
        "lede": "Planning an international holiday from Chennai International Airport (MAA)? SJ Tours and Travels builds custom family, couple, senior-friendly and pure-veg packages to Dubai, Thailand, Singapore, Malaysia, Vietnam and Sri Lanka — start with our 30-second [Trip Readiness Estimator](#trip-readiness) below.",
        "areas": ["Chennai", "Ambur", "Vellore", "Tamil Nadu", "India"],
        "wa_msg": "Hi SJ Tours, I am looking for an international tour package from Chennai (MAA).",
        "widget": ("dubai", "chennai", "family_kids", "pure_veg"),
        "widget_blurb": "Start with a Chennai (MAA) departure: pick Dubai, Thailand, Singapore, Malaysia, Vietnam or Sri Lanka, then send the rupee band on WhatsApp.",
        "proof": [
            ("Direct MAA family routing", "We shortlist non-stop Chennai flights first, then add hotel, visa lead time and pure-veg pins around that arrival window."),
            ("After-tax rupee quotes", "Chennai package quotes are shared as final after-tax amounts, with live fares flagged until ticketing."),
            ("WhatsApp planning with Shenick Jain", "Most Chennai clients confirm dates, meals and transfers on WhatsApp (+91 95669 77211) without visiting the Ambur office."),
            ("Tools before you commit", "Use the estimator on this page, the [Rupee Budget Calculator](/family-trip-budget), or a ₹1,499 [Country Travel Kit](/travel-kits) before locking a full package."),
        ],
        "blocks": [
            {
                "h2": "Which international destinations work best directly from Chennai (MAA)?",
                "p": [
                    "Chennai has direct non-stop flights to Dubai, Singapore, Kuala Lumpur, Bangkok, Colombo and several Gulf hubs, which keeps travel time under 4.5 hours for most family trips. Shorter flights matter when travelling with toddlers or senior parents.",
                    "Below are realistic planning bands for Chennai departures (land + typical economy return flights per adult on twin sharing). Live fares change daily and are confirmed only at booking.",
                ],
                "table": (
                    ["Destination", "Ideal Duration", "Flight from MAA", "Visa / Entry Step", "Typical Total / Adult (₹)"],
                    [
                        ["Dubai (UAE)", "4–5 nights", "~4h 15m direct", "Pre-arranged e-visa (10–14 days)", "₹58,000 – ₹96,000"],
                        ["Thailand (Bangkok / Phuket)", "5–6 nights", "~3h 30m direct to BKK", "Visa-free up to 30 days + TDAC check", "₹48,000 – ₹82,000"],
                        ["Singapore", "4–5 nights", "~4h 15m direct", "Authorised-agent e-visa + SG Arrival Card", "₹63,000 – ₹1,02,000"],
                        ["Malaysia (KL / Langkawi)", "4–6 nights", "~3h 55m direct to KUL", "Check current visa-free window + MDAC", "₹42,000 – ₹73,000"],
                        ["Sri Lanka (Colombo / South Coast)", "4–5 nights", "~1h 25m direct", "Check current ETA / free-entry policy", "₹38,000 – ₹68,000"],
                        ["Vietnam (Phu Quoc / Da Nang / Hanoi)", "7–11 nights", "1-stop or seasonal direct", "Vietnam e-visa (10–15 working days)", "₹64,000 – ₹1,20,000"],
                    ],
                ),
            },
            {
                "h2": "How far in advance should Chennai families book visas and flights?",
                "ul": [
                    "60–90 days ahead for peak Tamil Nadu school holidays (May, Diwali week, and late December) — direct MAA–DXB and MAA–SIN flights jump 40–60% inside 3 weeks.",
                    "3–4 weeks ahead for Singapore or Vietnam e-visas so there is buffer time for any document query.",
                    "10–14 days ahead for UAE (Dubai) tourist visas, with passport validity strictly above 6 months from return date.",
                    "For urgent trips within 2 weeks, shortlist Sri Lanka, Thailand or Malaysia where entry paperwork is fastest.",
                ],
            },
            {
                "h2": "Pure-veg, Jain food, and senior/toddler logistics from Chennai",
                "p": [
                    "Every SJ Tours itinerary maps verified pure-vegetarian and Jain-friendly restaurants near your hotel with clickable Google Maps pins, so you are never guessing where to eat after a long sightseeing day.",
                    "Airport transfers and private day-cabs are offered as clear optional choices rather than silently inflating your quote. For families with senior citizens or toddlers under 5, we keep sightseeing to one anchor attraction per half-day and request airline VGML/VJML meals and wheelchair assistance 48 hours before departure.",
                ],
            },
        ],
        "faqs": [
            (
                "How much does a 5-day international tour from Chennai cost for a couple or family?",
                "For short-haul destinations like Sri Lanka, Malaysia or Thailand, plan roughly ₹40,000–₹80,000 per adult including return flights from MAA and 3–4 star hotels. Dubai and Singapore typically sit around ₹60,000–₹1,05,000 per adult depending on travel dates and theme park tickets.",
            ),
            (
                "Are your Chennai international package quotes inclusive of taxes?",
                "Yes. Every quote we share on WhatsApp or PDF is presented as a clear final after-tax rupee amount, with live flight fares flagged as subject to availability until ticketing.",
            ),
            (
                "Can SJ Tours arrange pure-veg and Jain meals on trips from Chennai?",
                "Yes. We shortlist hotels near established pure-veg and Jain restaurants (such as Bur Dubai/Karama, Little India Singapore, Brickfields KL, and Sukhumvit Bangkok) and add Google Maps pins plus VGML/VJML flight meal requests.",
            ),
            (
                "Do I need to visit your Ambur office to book a trip from Chennai?",
                "No. Most Chennai clients plan and confirm completely over WhatsApp (+91 95669 77211) and email (hello@sjtravel.in), with e-tickets, hotel vouchers and day-by-day itineraries delivered digitally.",
            ),
        ],
        "related": [
            ("/dubai-tour-package-from-chennai", "Dubai Tour Package from Chennai", "Detailed 5-day Dubai plan with MAA flights, Karama pure-veg dining and visa steps."),
            ("/cheapest-months-chennai-dubai", "Cheapest Months to Fly Chennai to Dubai", "Month-by-month fare patterns from MAA to DXB."),
            ("/pure-veg-international-tours-india", "Pure-Veg & Jain International Tours", "How we plan stress-free pure-veg holidays abroad."),
            ("/travel-kits", "Self-Guided Country Travel Kits (₹1,499)", "Full day-by-day plans for Dubai, Thailand, Singapore, Malaysia, Vietnam & Sri Lanka."),
        ],
    },
    {
        "slug": "international-tour-packages-from-bengaluru",
        "title": "International Tour Packages from Bengaluru (BLR) — Family & Couple Trips | SJ Tours",
        "meta": "Custom international tour packages from Bengaluru (BLR) to Dubai, Singapore, Thailand, Malaysia, Vietnam & Sri Lanka. Estimate budget & checklist instantly.",
        "kicker": "Bengaluru (BLR) Departures · International Holidays",
        "h1": "International Tour Packages from Bengaluru (BLR) — Plan Budgets, Visas & Pure-Veg Stays",
        "lede": "Flying out of Kempegowda International Airport (BLR)? SJ Tours and Travels plans custom international holidays from Bengaluru for couples, young families and senior parents — run the [Trip Readiness Estimator](#trip-readiness) below to get your tailored checklist and rupee range.",
        "areas": ["Bengaluru", "Karnataka", "Hosur", "Ambur", "India"],
        "wa_msg": "Hi SJ Tours, I am looking for an international tour package from Bengaluru (BLR).",
        "widget": ("singapore", "bengaluru", "couple", "pure_veg"),
        "widget_blurb": "Start with a Bengaluru (BLR) departure, including red-eye options, then compare the rupee band before you message us.",
        "proof": [
            ("BLR timing built in", "We add Kempegowda traffic buffers and early-arrival hotel notes so a late-night departure does not waste the first morning."),
            ("MAA vs BLR fare check", "If you live in Hosur, Vellore or Ambur, we compare both airports before locking the itinerary."),
            ("Land-only planning", "Already holding BLR tickets from points or vouchers? We can plan hotels, visas, transfers and pure-veg maps around those flights."),
            ("Clear optional extras", "Private cabs and attraction tickets stay listed separately, so the headline rupee figure stays honest."),
        ],
        "blocks": [
            {
                "h2": "Best short-haul & mid-haul international routes from Bengaluru (BLR)",
                "p": [
                    "Bengaluru (BLR) has some of the best late-night and early-morning international connections in South India — ideal for maximising long weekends without burning extra leave days.",
                    "Use the table below to compare flight durations, visa lead times and realistic rupee bands per adult (twin sharing) before locking dates.",
                ],
                "table": (
                    ["Destination", "Best For", "Direct Flight from BLR", "Visa Lead Time", "Planning Band / Adult (₹)"],
                    [
                        ["Singapore", "Families with kids, first-time flyers", "~4h 30m direct", "2–3 weeks (e-visa)", "₹64,000 – ₹1,05,000"],
                        ["Dubai (UAE)", "Couples, multi-gen families, shopping", "~4h 05m direct", "10–14 days (e-visa)", "₹58,000 – ₹96,000"],
                        ["Thailand (Bangkok / Phuket)", "Long weekends, beaches, value", "~3h 40m direct", "Visa-free (30 days) + TDAC check", "₹48,000 – ₹84,000"],
                        ["Vietnam (Hanoi / Da Nang / Phu Quoc)", "Scenic 7–11 night holidays", "~4h 40m direct to SGN/HAN", "10–15 working days (e-visa)", "₹62,000 – ₹1,18,000"],
                        ["Malaysia (KL / Langkawi)", "Budget-friendly family trips", "~4h 00m direct", "Check current visa-free + MDAC", "₹42,000 – ₹74,000"],
                        ["Sri Lanka", "Quick 4-day coastal & hill escape", "~1h 30m direct", "Check current ETA / free-entry", "₹38,000 – ₹68,000"],
                    ],
                ),
            },
            {
                "h2": "BLR airport timing tips that save half a day",
                "ul": [
                    "Kempegowda International Airport (BLR) is 60–90 minutes from central Bengaluru in peak traffic; we factor traffic buffers into your flight selection so you are not rushing with kids or parents.",
                    "Red-eye departures (11:30 PM – 1:30 AM from BLR to Singapore, Kuala Lumpur or Bangkok) land in the morning — we either arrange early hotel check-in or schedule a light luggage-drop sightseeing morning so you do not sit in a lobby tired.",
                    "For travellers coming from Hosur, Krishnagiri, Ambur or Vellore, BLR is often faster and cheaper on certain international routes than Chennai — we compare both MAA and BLR fares before you book.",
                ],
            },
            {
                "h2": "Transparent quotes vs opaque online packages",
                "p": [
                    "Many portal packages advertise low per-person headlines that exclude airport transfers, attraction tickets, peak surcharges, or taxes. At SJ Tours and Travels, we quote final after-tax rupee figures, separate optional private cabs clearly, and give you verified pure-veg and Jain dining options with Google Maps links.",
                ],
            },
        ],
        "faqs": [
            (
                "Can SJ Tours compare flights from both Bengaluru (BLR) and Chennai (MAA)?",
                "Yes. If you live in Bengaluru, Hosur, Vellore or Ambur, we check live fare differences and direct-flight timings from both BLR and MAA before locking your itinerary.",
            ),
            (
                "Which international trip from Bengaluru works best for a 4-day long weekend?",
                "Sri Lanka (1.5-hour direct flight), Kuala Lumpur, Dubai and Singapore work cleanly in 4 nights / 5 days if you take a late-evening BLR departure.",
            ),
            (
                "Do you book hotels and activities separately if I already booked my BLR flights?",
                "Yes. We regularly plan land-only international packages (hotels, private transfers, visas, sightseeing tickets and pure-veg restaurant maps) if you booked flights using credit card points or airline vouchers.",
            ),
            (
                "How do I start planning a Bengaluru international trip with SJ Tours?",
                "Fill out the Trip Readiness Estimator on this page and tap 'Send this trip brief on WhatsApp' — Shenick Jain replies Monday to Saturday, 10:00 AM to 8:00 PM IST.",
            ),
        ],
        "related": [
            ("/international-tour-packages-from-chennai", "International Tours from Chennai (MAA)", "Compare direct routes and budgets from Chennai airport."),
            ("/pure-veg-international-tours-india", "Pure-Veg & Jain International Tours", "Verified pure-veg and Jain meal planning abroad."),
            ("/flight-finder", "Flight Finder Service (₹199)", "Let us hunt the best-value flight combinations for your dates."),
            ("/family-trip-budget", "Family Trip Budget Calculator", "Add your exact rupee figures for flights, stay, food and visas."),
        ],
    },
    {
        "slug": "travel-agency-vellore-tirupattur",
        "title": "Travel Agency for Vellore, Tirupattur & Vaniyambadi — SJ Tours (Ambur Office)",
        "meta": "Trusted travel agency serving Vellore, Tirupattur, Vaniyambadi, Gudiyatham & Ranipet from our Ambur Bypass Road office. Flights, holidays, visas & Tirumala.",
        "kicker": "Vellore · Tirupattur · Vaniyambadi · Ranipet",
        "h1": "Travel Agency for Vellore, Tirupattur & Vaniyambadi — Holidays, Flights, Visas & Tirumala Trips",
        "lede": "Looking for a reliable local travel agency in Vellore, Tirupattur, Vaniyambadi, Gudiyatham or Ranipet? SJ Tours and Travels operates from 85/T Bypass Road, Ambur (NH-48) — use our [Trip Readiness Estimator](#trip-readiness) or WhatsApp us directly for after-tax rupee quotes.",
        "areas": ["Vellore", "Tirupattur", "Vaniyambadi", "Ambur", "Gudiyatham", "Ranipet", "Arcot", "Jolarpettai", "Pernambut"],
        "wa_msg": "Hi SJ Tours, I am enquiring from Vellore / Tirupattur district about travel planning.",
        "crumb": ("Travel Agent in Ambur", "/travel-agent-ambur"),
        "widget": ("india_pilgrimage", "ambur_vellore", "family_seniors", "pure_veg"),
        "widget_blurb": "Planning from Vellore, Tirupattur or nearby towns? Start with a pilgrimage or holiday checklist, then WhatsApp the Ambur office.",
        "proof": [
            ("Office on NH-48 in Ambur", "Walk-in or WhatsApp planning from 85/T Bypass Road, between Vellore and Tirupattur, Monday to Saturday, 10:00 AM – 8:00 PM IST."),
            ("MAA or BLR, whichever drive is kinder", "We compare Chennai and Bengaluru departures for Vellore, Vaniyambadi, Tirupattur, Gudiyatham and Ranipet families."),
            ("Tirumala and train help", "Darshan slot timing, one-day plans, and IRCTC Tatkal clocks are part of local trip planning, not an afterthought."),
            ("Digital tickets, local backup", "E-tickets and vouchers arrive on WhatsApp, with the option to meet at the Ambur office when you prefer."),
        ],
        "blocks": [
            {
                "h2": "Services we handle for Vellore & Tirupattur district families",
                "p": [
                    "Located right on NH-48 (85/T Bypass Road, Ambur), SJ Tours and Travels sits between Vellore and Tirupattur — making it easy for families and business owners across Vellore, Vaniyambadi, Tirupattur, Gudiyatham, Ranipet, Arcot and Jolarpettai to plan trips either on WhatsApp or in person.",
                ],
                "ul": [
                    "International family & couple holidays: Dubai, Singapore, Thailand, Malaysia, Vietnam and Sri Lanka — comparing both Chennai (MAA) and Bengaluru (BLR) departures so you pick the faster highway drive and lower fare.",
                    "Domestic & international flight bookings: single tickets, family multi-city itineraries, and group/corporate bookings with clean per-PNR e-tickets.",
                    "Visa help & document checks: step-by-step guidance for UAE, Singapore, Vietnam, Schengen and other official visa portals (check our [Visa Help](/visa-help) page).",
                    "Tirumala & South India pilgrimage planning: practical timings, Rs. 300 Special Entry Darshan guidance, and one-day or overnight plans from Vellore, Ambur and Tirupattur.",
                    "IRCTC train planning guides: Tatkal opening clocks and waitlist confirmation checks using our free [IRCTC tools](/irctc-tatkal-booking).",
                ],
            },
            {
                "h2": "Chennai (MAA) vs Bengaluru (BLR) — which airport is better from Vellore & Tirupattur?",
                "table": (
                    ["Your Town", "Drive to Chennai (MAA)", "Drive to Bengaluru (BLR)", "How We Help"],
                    [
                        ["Vellore / Ranipet / Arcot", "~2.5 – 3 hrs via NH-48", "~3.5 – 4 hrs via NH-48", "Usually MAA for direct Gulf/SE Asia flights; BLR when fares are lower."],
                        ["Ambur / Gudiyatham", "~3 – 3.5 hrs via NH-48", "~3 – 3.5 hrs via NH-48", "Almost equidistant — we compare live MAA and BLR flight totals."],
                        ["Vaniyambadi / Tirupattur / Jolarpettai", "~3.5 – 4 hrs", "~2.5 – 3 hrs via Krishnagiri", "Often faster via BLR; direct trains also connect to both cities."],
                    ],
                ),
            },
            {
                "h2": "Office hours, location & how to book without visiting",
                "p": [
                    "Office address: 85/T Bypass Road, Ambur, Tamil Nadu 635802. Open Monday to Saturday, 10:00 AM to 8:00 PM IST (closed Sunday).",
                    "You do not need to drive in for quotes — send your destination, dates and headcount on WhatsApp (+91 95669 77211) or use the estimator below, and we send clean rupee options you can review with your family.",
                ],
            },
        ],
        "faqs": [
            (
                "Where is SJ Tours and Travels located?",
                "Our office is at 85/T Bypass Road, Ambur, Tamil Nadu 635802 — on the Chennai–Bengaluru NH-48 corridor, convenient for Vellore, Vaniyambadi, Tirupattur, Gudiyatham and Ranipet.",
            ),
            (
                "Can you plan international holidays for families in Vellore and Tirupattur completely on WhatsApp?",
                "Yes. Most local families share dates on WhatsApp (+91 95669 77211), receive final after-tax rupee options, and get all flight e-tickets, hotel vouchers and visa updates digitally — with the option to meet in person at our Ambur office whenever you prefer.",
            ),
            (
                "Do you help with Tirumala trips from Vellore and Ambur?",
                "Yes. We help families plan practical Tirumala schedules, darshan slot timing, and transport from Ambur, Vellore, Chennai and Bengaluru. See our [Tirumala Darshan guide](/tirumala-darshan-tickets).",
            ),
            (
                "Are you affiliated with sjtravels.in?",
                "No. Our website is sjtravel.in (no S at the end). sjtravels.in is a completely different company.",
            ),
        ],
        "related": [
            ("/travel-agent-ambur", "Travel Agent in Ambur", "Dedicated page for our Ambur Bypass Road office and local services."),
            ("/tirumala-darshan-tickets", "Tirumala darshan tickets", "Official TTD booking notes, the Rs. 300 special-entry ticket, and allotted time slots."),
            ("/international-tour-packages-from-chennai", "International Tours from Chennai (MAA)", "Direct international packages flying out of Chennai."),
            ("/international-tour-packages-from-bengaluru", "International Tours from Bengaluru (BLR)", "Direct international packages flying out of Bengaluru."),
        ],
    },
    {
        "slug": "pure-veg-international-tours-india",
        "title": "Pure-Veg & Jain International Tour Packages from India | SJ Tours and Travels",
        "meta": "Stress-free pure-veg and Jain-friendly international tours from India to Dubai, Singapore, Thailand, Malaysia, Vietnam & Sri Lanka. Build your trip checklist.",
        "kicker": "Pure-Veg & Jain-Friendly Travel · India Departures",
        "h1": "Pure-Veg & Jain International Tour Packages from India — Verified Dining, Hotels & Flights",
        "lede": "Travelling abroad as a pure-vegetarian or strict Jain family should not mean surviving on bread and fruit. SJ Tours and Travels plans international holidays from India with verified pure-veg restaurants, Google Maps pins, and VGML/VJML flight meals — test your route in our [Trip Readiness Estimator](#trip-readiness).",
        "areas": ["India", "Chennai", "Bengaluru", "Mumbai", "Delhi", "Tamil Nadu"],
        "wa_msg": "Hi SJ Tours, I want to plan a pure-veg / Jain-friendly international holiday from India.",
        "widget": ("dubai", "chennai", "family_seniors", "jain"),
        "widget_blurb": "Choose a destination and Strict Jain or Pure-Veg, then review dining neighbourhoods and airline meal codes before you enquire.",
        "proof": [
            ("Neighbourhood-first hotel picks", "We place the hotel near verified pure-veg and Jain kitchens so seniors and kids are not hunting for dinner after sightseeing."),
            ("VGML and VJML locked early", "Eligible airlines get vegetarian or Jain meal codes at least 48 hours before departure, with low-cost meal rules explained up front."),
            ("Pay-as-you-eat dining pins", "Restaurant maps stay optional, with approximate meal costs, so the package price is not inflated by a fixed buffet."),
            ("Country food guides", "Use the Jain food pages for Dubai, Singapore, Kuala Lumpur, Bangkok, Colombo and Vietnam alongside this checklist."),
        ],
        "blocks": [
            {
                "h2": "Best international destinations for pure-veg & Jain Indian travellers",
                "p": [
                    "Choosing the right neighbourhood for your hotel makes 80% of the difference. When your hotel is a 5–10 minute walk or short metro ride from trusted pure-veg kitchens, seniors and kids stay comfortable every single day.",
                ],
                "table": (
                    ["Destination", "Best Neighbourhoods for Pure-Veg / Jain Food", "Meal Planning Difficulty", "Our Country Food Guide"],
                    [
                        ["Dubai (UAE)", "Bur Dubai, Al Karama, Meena Bazaar", "Very Easy — dozens of pure-veg & Jain spots", "[Jain Food in Dubai](/jain-food-dubai)"],
                        ["Singapore", "Little India (Serangoon Road / Farrer Park)", "Very Easy — South & North Indian pure-veg", "[Jain Food in Singapore](/jain-food-singapore)"],
                        ["Malaysia (KL)", "Brickfields (Little India), Masjid India, Bukit Bintang", "Easy — strong pure-veg & Jain availability", "[Jain Food in Kuala Lumpur](/jain-food-kuala-lumpur)"],
                        ["Thailand (Bangkok / Phuket)", "Sukhumvit, Pratunam, Silom, Patong", "Easy in cities; carry dry snacks on island boats", "[Jain Food in Bangkok](/jain-food-bangkok)"],
                        ["Sri Lanka", "Colombo (Wellawatte / Bambalapitiya), Kandy", "Easy — South Indian pure-veg & local veg thalis", "[Jain Food in Colombo](/jain-food-colombo)"],
                        ["Vietnam", "Hanoi Old Quarter, Da Nang, Phu Quoc", "Moderate — pre-mapped Indian veg & Buddhist veg", "[Jain Food in Vietnam](/read/jain-food-in-vietnam-is-it-possible)"],
                    ],
                ),
            },
            {
                "h2": "What SJ Tours builds into every pure-veg & Jain itinerary",
                "ul": [
                    "Airline meal codes locked early: we request VGML (Vegetarian) or VJML (Vegetarian Jain — no onion, garlic or root vegetables) on full-service carriers at least 48 hours before departure, and advise clearly when low-cost carriers require paid pre-booked veg meals.",
                    "Google Maps dining pins: every itinerary includes optional pay-as-you-eat pure-veg restaurants near each day's sightseeing route with approximate meal costs, so you are never locked into a fixed tour-bus buffet.",
                    "Smart hotel selection: we check whether room-only + nearby pure-veg breakfast saves money and gives better food than a standard hotel buffet.",
                    "Practical packing list for strict Jain travellers: what dry ready-to-eat staples are allowed through customs in UAE, Singapore, Thailand and Vietnam without issues.",
                ],
            },
        ],
        "faqs": [
            (
                "Can strict Jain families (no onion, no garlic, no root vegetables) travel comfortably to Dubai, Singapore or Vietnam?",
                "Yes. Dubai and Singapore have dedicated pure-veg and Jain restaurants within walking distance of major hotels. For Vietnam and Thailand, we map verified Indian pure-veg kitchens in advance and advise on island-tour lunch logistics.",
            ),
            (
                "Are pure-veg meals forced into your package price?",
                "No. We leave pure-veg dining as optional pay-to-use choices with approximate per-meal prices and Google Maps links, so your family eats what you want without paying inflated fixed meal markups.",
            ),
            (
                "Do you handle airline VJML and VGML meal requests?",
                "Yes. Whenever we ticket your flights, we add your VGML (vegetarian) or VJML (Jain) meal preference on eligible airlines and remind you of low-cost airline meal rules before check-in.",
            ),
            (
                "Do you also plan pure-veg India pilgrimage trips like Tirumala or Nakoda Ji?",
                "Yes. Alongside international holidays, we plan Tirumala, Nakoda Ji, Rajasthan and South India family trips. See our [Holiday Packages](/holiday-packages) page.",
            ),
        ],
        "related": [
            ("/jain-food-dubai", "Jain & Pure-Veg Food in Dubai", "Neighbourhoods, restaurants and practical tips."),
            ("/jain-food-singapore", "Jain & Pure-Veg Food in Singapore", "Little India and Sentosa dining notes."),
            ("/jain-food-bangkok", "Jain & Pure-Veg Food in Bangkok", "Where to eat pure-veg in central Bangkok."),
            ("/travel-kits", "Country Travel Kits (₹1,499)", "Self-guided pure-veg friendly country plans."),
        ],
    },
    {
        "slug": "corporate-group-flight-bookings-india",
        "title": "Corporate, Artist & Group Flight Bookings in India — Multi-City PNRs | SJ Tours",
        "meta": "Reliable corporate, artist-tour and group flight bookings across India. Same-PNR grouping, add-ons, disruption support and clean after-tax e-ticket packs.",
        "kicker": "Corporate · Artist Tours · Group Travel (India)",
        "h1": "Corporate, Artist & Group Flight Bookings in India — Clean PNRs, Add-Ons & Live Schedule Support",
        "lede": "Coordinating flights for a company team, touring artist crew, wedding guests or family group of 6+ travellers? SJ Tours and Travels handles multi-city Indian and international group flights with transparent after-tax rupee totals and per-PNR e-tickets — start with our [Trip Readiness Estimator](#trip-readiness).",
        "areas": ["India", "Chennai", "Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Ambur"],
        "wa_msg": "Hi SJ Tours, I need help with a corporate / group flight booking in India.",
        "crumb": ("Flights", "/flights"),
        "widget": ("corporate_group", "chennai", "group", "pure_veg"),
        "widget_blurb": "Use the group-flight defaults below, then send passenger count, dates and veg-meal remarks on WhatsApp for a ticketing brief.",
        "proof": [
            ("Same-flight PNR grouping", "Travellers on the same flight and fare class stay together, while different routes are split so one change does not risk the whole team."),
            ("Add-ons checked before issue", "Seats, extra bags and VGML/VJML meals are confirmed first; if a remark cannot be honoured, we flag it before ticketing."),
            ("Two document packs", "Travellers get price-free itineraries and e-tickets; the coordinator gets the consolidated rupee summary."),
            ("Travel-day schedule watch", "When domestic sectors shift times or gates, we alert the coordinator instead of leaving the group to discover it at the airport."),
        ],
        "blocks": [
            {
                "h2": "Why group & touring-team flight bookings break on self-serve portals",
                "p": [
                    "Booking 6 to 25 seats on a retail travel app often triggers dynamic fare jumps mid-checkout, splits colleagues onto different flights, drops extra baggage or seat preferences, and leaves nobody watching schedule-change emails on travel morning.",
                ],
                "ul": [
                    "Same-flight, same-fare-class PNR grouping: passengers travelling on the exact same flight and fare type are kept together cleanly, while different routes or baggage needs are separated so one change never risks the whole group.",
                    "Every remark honoured before ticketing: extra check-in baggage, front/aisle seats, VGML/VJML pure-veg meals, and tight connection limits are verified first — if any requirement is unavailable, we flag it before issuing.",
                    "Clean e-ticket packs: one crisp PDF e-ticket per PNR plus price-free itinerary sheets for your travellers, and a clear fare summary for your accounts or team manager.",
                    "Active travel-day monitoring: when airlines shift departure times or gates (common on busy domestic sectors like BLR–BOM, DEL–MAA, BOM–BLR), we spot schedule changes and alert your coordinator quickly.",
                ],
            },
            {
                "h2": "How pricing works for corporate & group flights",
                "p": [
                    "Every quote shows final all-inclusive rupee fares (including airline base fare, taxes, and payment/convenience fees) plus our clearly stated service fee — no surprise post-booking fees. Live fares are always confirmed only at ticketing.",
                ],
                "table": (
                    ["Group Type", "Typical Lead Time", "What We Deliver"],
                    [
                        ["Corporate team travel (4–15 pax)", "5–21 days ahead", "Onward/return options, seat/baggage add-ons, per-PNR e-tickets & clean cost summary."],
                        ["Artist / event crew tours", "3–30 days ahead", "Multi-city routing, excess equipment baggage planning, price-free crew itineraries & schedule-change watch."],
                        ["Wedding & family groups (10+ pax)", "30–90 days ahead", "Coordinated arrival windows from multiple Indian cities + optional airport transfer guidance."],
                    ],
                ),
            },
        ],
        "faqs": [
            (
                "What details do you need to quote a corporate or group flight booking?",
                "Send your origin/destination cities, travel dates, preferred time windows, passenger count, baggage/seat/veg-meal remarks, and passport/ID names (when ready to ticket) on WhatsApp (+91 95669 77211).",
            ),
            (
                "Can you provide separate price-free itineraries for our team members and a cost summary for the manager?",
                "Yes. That is our standard workflow for touring teams and corporate groups: travellers receive clean e-tickets and itinerary sheets without internal billing clutter, while the coordinator receives the consolidated rupee summary.",
            ),
            (
                "Is SJ Tours GST-registered for corporate GST invoices?",
                "SJ Tours and Travels is not GST-registered, so our service fee does not add GST on top. Where an airline supports corporate GSTIN entry directly on the airline ticket, we can add your company GSTIN to the passenger booking upon request.",
            ),
            (
                "Do you handle both domestic Indian flights and international group routes?",
                "Yes. We handle domestic multi-city India routes (BLR, BOM, DEL, MAA, HYD, CCU and Tier-2 airports) as well as international group routes to UAE, Southeast Asia and beyond.",
            ),
        ],
        "related": [
            ("/flights", "Flight Search Tool", "Compare live domestic and international fares."),
            ("/flight-finder", "Flight Finder Service (₹199)", "Custom route hunting for complex dates."),
            ("/international-tour-packages-from-chennai", "International Tours from Chennai (MAA)", "Group & family holidays out of Chennai."),
            ("/international-tour-packages-from-bengaluru", "International Tours from Bengaluru (BLR)", "Group & family holidays out of Bengaluru."),
        ],
    },
]


def render_page(page: dict) -> str:
    url = f"https://www.sjtravel.in/{page['slug']}"
    if not 130 <= len(page["meta"]) <= 165:
        raise SystemExit(f"Meta length {len(page['meta'])} out of range for {page['slug']}")

    wa_href = wa_url(page["wa_msg"])
    header = HEADER.replace("__PAGEWA__", esc(wa_href))
    d_dest, d_city, d_group, d_meal = page["widget"]

    body = "\n".join([
        "<main>",
        '<section class="block"><div class="wrap">',
        f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">/</span> <a href="{esc(page.get("crumb", ("Holiday Packages", "/holiday-packages"))[1])}">{esc(page.get("crumb", ("Holiday Packages", "/holiday-packages"))[0])}</a> <span aria-hidden="true">/</span> <span aria-current="page">{esc(page["h1"])}</span></nav>',
        '<div class="page-head">',
        f'<p class="kicker">{esc(page["kicker"])}</p>',
        f'<h1>{esc(page["h1"])}</h1>',
        f'<p class="lede">{inline(page["lede"])}</p>',
        '<div class="buy-row" style="margin-top:18px">'
        '<a class="btn btn-accent" href="#trip-readiness">Run 30-second Trip Estimator</a>'
        f'<a class="btn btn-wa" data-track="whatsapp_click" href="{esc(wa_href)}" target="_blank" rel="noopener">WhatsApp Shenick Jain</a>'
        "</div>",
        "</div></div></section>",
        widget_html(d_dest, d_city, d_group, d_meal, page.get("widget_blurb", "")),
        blocks_html(page["blocks"]),
        proof_html(page.get("proof", COMMON_PROOF)),
        faq_html(page["faqs"]),
        related_html(page["related"]),
        f'<section class="block"><div class="wrap prose"><p class="aff-note">Last reviewed: {TODAY_HUMAN}. Business details verified for SJ Tours and Travels, 85/T Bypass Road, Ambur, Tamil Nadu 635802. Visa rules and live airfares change frequently — confirm final rules and live fares on WhatsApp before paying.</p></div></section>',
        "</main>",
    ])

    return f"""<!doctype html>
<html lang="en">
  <head>
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-YPM6XLXTVQ"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());
      gtag('config', 'G-YPM6XLXTVQ');
    </script>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <meta name="color-scheme" content="light" />
    <title>{esc(page["title"])}</title>
    <meta name="description" content="{esc(page["meta"])}" />
    <link rel="canonical" href="{url}" />
    <meta property="og:title" content="{esc(page["title"])}" />
    <meta property="og:description" content="{esc(page["meta"])}" />
    <meta property="og:url" content="{url}" />
    <meta property="og:type" content="website" />
    <meta property="og:site_name" content="SJ Tours and Travels" />
    <meta property="og:image" content="https://www.sjtravel.in/assets/IMG_1542.png" />
    <meta name="twitter:card" content="summary" />
    <meta name="twitter:title" content="{esc(page["title"])}" />
    <meta name="twitter:description" content="{esc(page["meta"])}" />
    {json_ld(page)}
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23034694'/%3E%3Ctext x='32' y='44' font-family='Georgia, serif' font-size='30' fill='%23ffffff' text-anchor='middle'%3ESJ%3C/text%3E%3C/svg%3E" />
    <link rel="manifest" href="/assets/manifest.webmanifest" />
    <meta name="theme-color" content="#034694" />
    <link rel="apple-touch-icon" href="/assets/IMG_1541.png" />
    <link rel="stylesheet" href="/assets/guide.css" />
    <link rel="stylesheet" href="/assets/extras.css" />
    {EXTRA_CSS}
    <script>
    (function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window, document, "clarity", "script", "zee487ap4w");
    </script>
  </head>
  <body>
    {header}
    {body}
    {FOOTER}
    <a class="wa-float" data-track="whatsapp_click" href="{esc(wa_href)}" target="_blank" rel="noopener" aria-label="WhatsApp SJ Tours"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path></svg><span>WhatsApp Us</span></a>
    <script src="/assets/site.js?v=20261117-1"></script>
    <script src="/assets/trip-readiness.js?v=20261221-1"></script>
  </body>
</html>
"""


def update_vercel_json(slugs: list[str]) -> int:
    path = ROOT / "vercel.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    rewrites = data.setdefault("rewrites", [])
    existing = {r.get("source") for r in rewrites}
    added = 0
    for slug in slugs:
        src = f"/{slug}"
        if src not in existing:
            rewrites.append({"destination": f"/{slug}.html", "source": src})
            existing.add(src)
            added += 1
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return added


def update_sitemap(slugs: list[str]) -> int:
    path = ROOT / "sitemap.xml"
    text = path.read_text(encoding="utf-8")
    added = 0
    inserts = []
    for slug in slugs:
        loc = f"https://www.sjtravel.in/{slug}"
        if f"<loc>{loc}</loc>" not in text:
            inserts.append(
                f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{TODAY_ISO}</lastmod>\n  </url>"
            )
            added += 1
    if inserts:
        text = text.replace("</urlset>", "\n".join(inserts) + "\n</urlset>")
        path.write_text(text, encoding="utf-8")
    return added


def main() -> None:
    slugs = []
    for page in PAGES:
        out = ROOT / f"{page['slug']}.html"
        out.write_text(render_page(page), encoding="utf-8")
        slugs.append(page["slug"])
        print(f"Wrote {out.name} ({out.stat().st_size} bytes)")
    v_added = update_vercel_json(slugs)
    s_added = update_sitemap(slugs)
    print(f"vercel.json rewrites added: {v_added}")
    print(f"sitemap.xml URLs added: {s_added}")


if __name__ == "__main__":
    main()
