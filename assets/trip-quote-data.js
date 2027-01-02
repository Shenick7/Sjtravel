/* Instant Trip Quote — figures and day plans copied from pages already on sjtravel.in.
   No price is invented here. A destination without a published band returns price on request. */
(function (root) {
  "use strict";

  var READ_ON = "2 January 2027";

  var SITES = [
    { label: "sjtravel.in", href: "https://sjtravel.in" },
    { label: "aikitstart.com", href: "https://aikitstart.com" },
    { label: "darshanslot.pages.dev", href: "https://darshanslot.pages.dev" },
    { label: "raahvue.pages.dev", href: "https://raahvue.pages.dev" },
    { label: "getsunseat.pages.dev", href: "https://getsunseat.pages.dev" },
    { label: "bharatbuild-site.pages.dev", href: "https://bharatbuild-site.pages.dev" },
    { label: "shieldindia.pages.dev", href: "https://shieldindia.pages.dev" },
    { label: "preppal-ugcnet.pages.dev", href: "https://preppal-ugcnet.pages.dev" }
  ];

  var DESTINATIONS = [
    {
      id: "dubai",
      name: "Dubai",
      kitDays: 5,
      kitLabel: "5-day plan",
      band: { low: 107000, high: 159000, forTravellers: 4, text: "₹1,07,000–₹1,59,000" },
      bandSource: "Dubai Travel Kit, budget for 4 travellers, land costs, international flights extra",
      bandUrl: "/dubai-travel-kit",
      stayNote: "Stay in Bur Dubai or Karama. That is where the Jain kitchens and the Derasar are.",
      staySource: "/dubai-travel-kit",
      planSource: "Dubai with parents: a slow 5-day itinerary",
      planUrl: "/read/dubai-with-parents-slow-5-day-itinerary-seniors",
      days: [
        { title: "Arrive slow: Dubai Creek and Al Fahidi", detail: "Land, check in, rest two hours. A short abra ride across Dubai Creek, then a walk in Al Fahidi. Keep the first evening short." },
        { title: "Burj Khalifa and Dubai Mall, in the morning", detail: "Book the first slot at Burj Khalifa. Afterwards stay inside Dubai Mall, rest, and watch the Dubai Fountain in the evening." },
        { title: "Dubai Frame in the morning, Miracle Garden in the evening", detail: "Dubai Frame is a one-hour stop with flat floors. Miracle Garden is flat and full of benches. The Museum of the Future is closed to visitors until early 2027, so admire it from outside." },
        { title: "Desert camp, without the dune bashing", detail: "Book a camp-only evening: private transfer straight to camp, then the evening programme and photos. Leave in the late afternoon and be back by 9:30–10 pm." },
        { title: "Global Village, then fly home", detail: "Keep the last morning free for packing. Global Village in the afternoon. Leave for the airport three hours before departure." }
      ]
    },
    {
      id: "thailand",
      name: "Thailand",
      kitDays: 6,
      kitLabel: "Bangkok 3N + Phuket 3N, 6 days",
      band: { low: 110000, high: 170000, forTravellers: 4, text: "₹1.1–1.7 lakh" },
      bandSource: "Thailand Travel Kit, budget for 4 travellers, land costs, international flights extra. The kit page prints ₹1.1–1.7 lakh.",
      bandUrl: "/thailand-travel-kit",
      stayNote: "The kit plan is Bangkok plus Phuket. The free family itinerary on this site uses Bangkok and Pattaya.",
      staySource: "/thailand-travel-kit",
      planSource: "Bangkok and Pattaya, 5 days, family itinerary",
      planUrl: "/read/bangkok-and-pattaya-5-days-family-itinerary",
      days: [
        { title: "Land in Bangkok and do very little", detail: "Pick a hotel a short walk from a BTS station on the Sukhumvit line. Unpack, then take one short outing." },
        { title: "Grand Palace early, Wat Arun after", detail: "Grand Palace at opening time. After lunch and a rest, cross the river to Wat Arun. Keep the evening free." },
        { title: "Coach to Pattaya", detail: "Coach from Ekkamai to Pattaya, about two hours when traffic behaves. Naklua and Jomtien give families an easier evening than the centre." },
        { title: "Sanctuary of Truth, then a slow beach afternoon", detail: "Morning at the Sanctuary of Truth in Naklua. Lunch, a rest, then the beach or the pool." },
        { title: "Return to Bangkok with time in hand", detail: "Coach back to Ekkamai and on to the airport, or sleep the last night in Bangkok if the flight leaves in the morning." }
      ],
      planNote: "This day plan is the free 5-day Bangkok and Pattaya itinerary. The Thailand kit’s own plan is 6 days, Bangkok plus Phuket. The kit band is the kit’s figure, not a new price for the Pattaya plan."
    },
    {
      id: "singapore",
      name: "Singapore",
      kitDays: 5,
      kitLabel: "5-day plan, optional Day 6",
      band: { low: 145000, high: 220000, forTravellers: 4, text: "₹1,45,000–₹2,20,000" },
      bandSource: "Singapore Travel Kit, budget for 4 travellers, land costs, flights extra",
      bandUrl: "/singapore-travel-kit",
      stayNote: "Little India is the easiest base for Jain and pure vegetarian food. One major attraction per half day.",
      staySource: "/singapore-5-days-family",
      planSource: "Singapore in 5 days with family",
      planUrl: "/singapore-5-days-family",
      days: [
        { title: "Arrive and settle in Little India", detail: "Day 1, arrive and settle in Little India." },
        { title: "Marina Bay and Gardens by the Bay", detail: "Day 2, Marina Bay and Gardens by the Bay." },
        { title: "Sentosa", detail: "Day 3, Sentosa." },
        { title: "Zoo or Bird Paradise, then Chinatown and Kampong Glam", detail: "Day 4, the Zoo or Bird Paradise, then Chinatown and Kampong Glam." },
        { title: "Shopping, then Jewel Changi on the way home", detail: "Day 5, shopping on Orchard Road or Bugis Street, then Jewel Changi on the way home." }
      ],
      easyDays: [
        { title: "Arrive, Marina Bay and the Gardens by night", detail: "Keep the first day light. Merlion Park and the Marina Bay waterfront, then Gardens by the Bay in the evening." },
        { title: "Singapore Zoo, then a slow afternoon", detail: "The Zoo is the one full morning. After lunch, rest. Little India only if everyone is still fresh." },
        { title: "Sentosa: the Oceanarium and the beach", detail: "Oceanarium, then Palawan Beach. Save Universal Studios for a later trip if height limits matter." },
        { title: "Botanic Gardens, Little India, fly home", detail: "A gentle morning at the Botanic Gardens, lunch in Little India, then the MRT to Changi." }
      ],
      easyPlanSource: "Singapore with toddlers, 4-day easy itinerary",
      easyPlanUrl: "/read/singapore-with-toddlers-4-day-easy-itinerary"
    },
    {
      id: "malaysia",
      name: "Malaysia",
      kitDays: 6,
      kitLabel: "3 nights Kuala Lumpur + 3 nights Langkawi",
      band: { low: 111000, high: 190000, forTravellers: 4, text: "₹1,11,000–₹1,90,000" },
      bandSource: "Malaysia Travel Kit, budget for 4 travellers, land costs, international flights extra",
      bandUrl: "/malaysia-travel-kit",
      stayNote: "Stay near KLCC or Bukit Bintang in Kuala Lumpur, and near Pantai Cenang in Langkawi.",
      staySource: "/read/malaysia-honeymoon-5-days-kuala-lumpur-langkawi",
      planSource: "Malaysia honeymoon, 5 days, Kuala Lumpur and Langkawi",
      planUrl: "/read/malaysia-honeymoon-5-days-kuala-lumpur-langkawi",
      days: [
        { title: "Arrive in Kuala Lumpur", detail: "KLIA Ekspres to KL Sentral. Keep day 1 light: KLCC Park as the towers light up, then an early night." },
        { title: "Towers in the morning, Batu Caves after", detail: "Petronas Twin Towers first. After lunch, Batu Caves. Cover shoulders and knees." },
        { title: "Fly to Langkawi", detail: "The nonstop flight takes about 1 hour. Walk the beach at sunset and keep the evening free. This site quotes no fare for the hop." },
        { title: "SkyCab and the SkyBridge", detail: "Morning at the Langkawi SkyCab and SkyBridge. Keep the afternoon for the beach or the pool." },
        { title: "Slow morning, fly home", detail: "Late breakfast, one last beach walk, then fly back to Kuala Lumpur for the connection home." }
      ],
      planNote: "This day plan is the free 5-day Kuala Lumpur and Langkawi itinerary. The Malaysia kit’s own plan is 6 days, 3 nights in each place. A sixth day, if you have one, belongs to Langkawi, as that itinerary says."
    },
    {
      id: "sri-lanka",
      name: "Sri Lanka",
      kitDays: 6,
      kitLabel: "6-day plan",
      band: { low: 127000, high: 212000, forTravellers: 4, text: "₹1,27,000–₹2,12,000" },
      bandSource: "Sri Lanka Travel Kit, budget for 4 travellers on a 6-day trip, land costs, international flights extra",
      bandUrl: "/sri-lanka-travel-kit",
      stayNote: "The kit route is Colombo, Kandy, Nuwara Eliya, then back to Colombo.",
      staySource: "/sri-lanka-travel-kit",
      planSource: "Sri Lanka Travel Kit route, published on the kit page",
      planUrl: "/sri-lanka-travel-kit",
      days: [
        { title: "Colombo", detail: "Kit route: Colombo, 2 nights. The public kit page does not print the timed stops for this day." },
        { title: "Colombo", detail: "Second night in Colombo, as the kit route states." },
        { title: "Kandy", detail: "Kit route: Kandy, 1 night." },
        { title: "Nuwara Eliya", detail: "Kit route: Nuwara Eliya, 2 nights." },
        { title: "Nuwara Eliya", detail: "Second night in Nuwara Eliya, as the kit route states." },
        { title: "Back to Colombo", detail: "Kit route: back to Colombo." }
      ],
      planNote: "The public kit page prints the 6-day route and the nights in each place. It does not print the timed sights. Those stay in the kit and in the WhatsApp quote."
    },
    {
      id: "vietnam",
      name: "Vietnam",
      kitDays: 7,
      kitLabel: "7-day plan",
      band: { low: 124000, high: 195000, forTravellers: 4, text: "₹1,24,000–₹1,95,000" },
      bandSource: "Vietnam Travel Kit, budget for 4 travellers for 7 days, international flights extra",
      bandUrl: "/vietnam-travel-kit",
      stayNote: "The kit’s 7-day plan covers Hanoi, Ha Long Bay, Da Nang, Ba Na Hills and Hoi An.",
      staySource: "/vietnam-travel-kit",
      planSource: "Vietnam Travel Kit, places named on the kit page",
      planUrl: "/vietnam-travel-kit",
      days: [],
      outline: ["Hanoi", "Ha Long Bay", "Da Nang", "Ba Na Hills", "Hoi An"],
      planNote: "The public kit page names the places on the 7-day plan. It does not print which place falls on which day. This quote does not invent that order. Confirm the day order on WhatsApp."
    },
    {
      id: "tirumala",
      name: "Tirumala, one day from Chennai",
      kitDays: 1,
      kitLabel: "One day, no stay",
      band: null,
      perPerson: {
        second: { low: 660, high: 740, text: "about ₹660–₹740 per person in second sitting" },
        chair: { low: 1080, high: 1160, text: "about ₹1,080–₹1,160 in chair car" }
      },
      bandSource: "Tirumala one-day trip from Chennai. Fares seen 21 November 2026. Second sitting includes the ₹300 darshan ticket",
      bandUrl: "/read/tirumala-one-day-trip-from-chennai-timings-budget",
      stayNote: "The published plan is one day, no stay. Book the ₹300 Special Entry Darshan first.",
      staySource: "/read/tirumala-one-day-trip-from-chennai-timings-budget",
      planSource: "Tirumala one-day trip from Chennai: timings and budget",
      planUrl: "/read/tirumala-one-day-trip-from-chennai-timings-budget",
      days: [
        { title: "Chennai to Tirumala and back the same day", detail: "Chennai Central 06:30 to Tirupati 09:50, darshan at Tirumala, Tirupati 18:05 to Chennai 22:15. Trains named on the guide: Sapthagiri Express 16057 out and 16058 back." }
      ]
    }
  ];

  function byId(id) {
    for (var i = 0; i < DESTINATIONS.length; i++) {
      if (DESTINATIONS[i].id === id) return DESTINATIONS[i];
    }
    return null;
  }

  function parseDay(iso) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(iso || "")) return null;
    var p = iso.split("-");
    var d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]));
    if (d.getUTCFullYear() !== +p[0] || d.getUTCMonth() !== +p[1] - 1 || d.getUTCDate() !== +p[2]) return null;
    return d;
  }

  function dayCount(startIso, endIso) {
    var a = parseDay(startIso);
    var b = parseDay(endIso);
    if (!a || !b || b < a) return 0;
    return Math.round((b - a) / 86400000) + 1;
  }

  function addDays(iso, n) {
    var d = parseDay(iso);
    if (!d) return "";
    d.setUTCDate(d.getUTCDate() + n);
    var m = String(d.getUTCMonth() + 1).padStart(2, "0");
    var day = String(d.getUTCDate()).padStart(2, "0");
    return d.getUTCFullYear() + "-" + m + "-" + day;
  }

  function formatInr(n) {
    return "₹" + Math.round(n).toLocaleString("en-IN");
  }

  function scaleBand(band, travellers) {
    return {
      low: Math.round(band.low * travellers / band.forTravellers),
      high: Math.round(band.high * travellers / band.forTravellers)
    };
  }

  function itineraryFor(dest, pace, startIso, tripDays) {
    var sourceDays = dest.days || [];
    var sourceName = dest.planSource;
    var sourceUrl = dest.planUrl;
    if (dest.id === "singapore" && pace === "easy" && dest.easyDays) {
      sourceDays = dest.easyDays;
      sourceName = dest.easyPlanSource;
      sourceUrl = dest.easyPlanUrl;
    }
    var out = [];
    var i;
    if (!sourceDays.length) {
      for (i = 0; i < tripDays; i++) {
        out.push({
          day: i + 1,
          date: addDays(startIso, i),
          title: "Day " + (i + 1) + " of the published " + dest.kitDays + "-day plan",
          detail: dest.planNote || "Confirm this day on WhatsApp."
        });
      }
      return { days: out, sourceName: sourceName, sourceUrl: sourceUrl, note: dest.planNote || "" };
    }
    var use = Math.min(tripDays, sourceDays.length);
    for (i = 0; i < use; i++) {
      out.push({
        day: i + 1,
        date: addDays(startIso, i),
        title: sourceDays[i].title,
        detail: sourceDays[i].detail
      });
    }
    for (i = sourceDays.length; i < tripDays; i++) {
      out.push({
        day: i + 1,
        date: addDays(startIso, i),
        title: "Extra day beyond the published plan",
        detail: "The public plan on this site covers " + sourceDays.length + (sourceDays.length === 1 ? " day" : " days") + ". This extra day is confirmed on WhatsApp. No new stops are added here."
      });
    }
    var note = dest.planNote || "";
    if (tripDays < sourceDays.length) {
      note = (note ? note + " " : "") + "Your dates cover " + tripDays + " days. The published plan is " + sourceDays.length + " days, so only the first " + tripDays + " published days are shown.";
    }
    if (pace === "easy" && dest.id !== "singapore") {
      note = (note ? note + " " : "") + "Easy pace keeps the same published stops. This site does not publish a second, slower day list for this destination.";
    }
    return { days: out, sourceName: sourceName, sourceUrl: sourceUrl, note: note };
  }

  function quote(input) {
    var dest = byId(input.destination);
    var adults = Number(input.adults);
    var children = Number(input.children);
    var errors = [];
    if (!dest) errors.push("Pick a destination from the list.");
    if (!parseDay(input.start) || !parseDay(input.end)) errors.push("Enter a start date and an end date.");
    var tripDays = dayCount(input.start, input.end);
    if (parseDay(input.start) && parseDay(input.end) && tripDays < 1) errors.push("The end date must be on or after the start date.");
    if (!(adults >= 1) || adults !== Math.floor(adults)) errors.push("Enter at least 1 adult.");
    if (!(children >= 0) || children !== Math.floor(children)) errors.push("Children cannot be a negative number.");
    if (adults + children > 20) errors.push("For more than 20 travellers, ask on WhatsApp.");
    if (errors.length) return { ok: false, errors: errors };

    var travellers = adults + children;
    var hotel = input.hotel || "kit";
    var pace = input.pace || "standard";
    var train = input.train || "second";
    var plan = itineraryFor(dest, pace, input.start, tripDays);
    var price;

    if (dest.id === "tirumala") {
      if (tripDays !== 1) {
        price = {
          status: "request",
          label: "Price on request",
          detail: "The published Tirumala figure is for the one-day Chennai plan. A longer stay is confirmed on WhatsApp."
        };
      } else {
        var row = train === "chair" ? dest.perPerson.chair : dest.perPerson.second;
        price = {
          status: "indicative",
          low: row.low * travellers,
          high: row.high * travellers,
          label: formatInr(row.low * travellers) + "–" + formatInr(row.high * travellers),
          detail: row.text + ", multiplied by " + travellers + " traveller" + (travellers === 1 ? "" : "s") + ". " + dest.bandSource
        };
      }
    } else if (!dest.band) {
      price = { status: "request", label: "Price on request", detail: "No package price is published for this destination." };
    } else {
      var scaled = scaleBand(dest.band, travellers);
      var durationNote = tripDays === dest.kitDays
        ? "Your dates match the kit’s " + dest.kitLabel + "."
        : "The published band is for the kit’s " + dest.kitLabel + ". Your dates cover " + tripDays + " days, so this figure is not resized by day. The final quote is confirmed on WhatsApp.";
      price = {
        status: "indicative",
        low: scaled.low,
        high: scaled.high,
        label: formatInr(scaled.low) + "–" + formatInr(scaled.high),
        detail: "The kit band is " + dest.band.text + " for 4 travellers. This estimate scales that band to " + travellers + " traveller" + (travellers === 1 ? "" : "s") + ". Land costs. International flights extra. " + durationNote
      };
    }

    return {
      ok: true,
      destination: dest,
      adults: adults,
      children: children,
      travellers: travellers,
      start: input.start,
      end: input.end,
      tripDays: tripDays,
      hotel: hotel,
      pace: pace,
      train: train,
      price: price,
      plan: plan,
      readOn: READ_ON,
      disclaimer: "Indicative estimate, final quote confirmed on WhatsApp."
    };
  }

  function whatsappText(result) {
    if (!result || !result.ok) return "Hi SJ Tours, I want a trip quote.";
    var priceLine = result.price.status === "indicative"
      ? result.price.label + " (indicative estimate, final quote confirmed on WhatsApp)"
      : "Price on request";
    return [
      "Hi SJ Tours, I used Instant Trip Quote on sjtravel.in.",
      "Destination: " + result.destination.name,
      "Dates: " + result.start + " to " + result.end + " (" + result.tripDays + " days)",
      "Travellers: " + result.adults + " adults, " + result.children + " children",
      "Hotel preference: " + (result.hotel === "budget" ? "Budget stay" : result.hotel === "comfort" ? "Comfort stay" : "As in the kit band"),
      "Pace: " + (result.pace === "easy" ? "Easy pace" : "Standard pace"),
      "Estimate: " + priceLine,
      "Please confirm the final quote."
    ].join("\n");
  }

  var api = {
    READ_ON: READ_ON,
    SITES: SITES,
    DESTINATIONS: DESTINATIONS,
    byId: byId,
    dayCount: dayCount,
    quote: quote,
    whatsappText: whatsappText,
    formatInr: formatInr,
    scaleBand: scaleBand
  };

  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.SJTripQuote = api;
})(typeof window !== "undefined" ? window : globalThis);
