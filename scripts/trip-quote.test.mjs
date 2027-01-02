import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const api = require("../assets/trip-quote-data.js");

test("Dubai band for 4 travellers matches the kit page", () => {
  const result = api.quote({
    destination: "dubai",
    start: "2027-02-10",
    end: "2027-02-14",
    adults: 2,
    children: 2,
    hotel: "kit",
    pace: "standard"
  });
  assert.equal(result.ok, true);
  assert.equal(result.tripDays, 5);
  assert.equal(result.price.status, "indicative");
  assert.equal(result.price.low, 107000);
  assert.equal(result.price.high, 159000);
  assert.equal(result.plan.days.length, 5);
  assert.match(result.disclaimer, /Indicative estimate/);
});

test("a different traveller count scales the published band and does not invent a hotel price", () => {
  const base = api.quote({
    destination: "singapore",
    start: "2027-03-01",
    end: "2027-03-05",
    adults: 2,
    children: 0,
    hotel: "comfort",
    pace: "easy"
  });
  assert.equal(base.price.low, Math.round(145000 * 2 / 4));
  assert.equal(base.price.high, Math.round(220000 * 2 / 4));
  assert.equal(base.plan.days[0].title, "Arrive, Marina Bay and the Gardens by night");
});

test("Tirumala uses the published one-day fare and asks for a price on a longer stay", () => {
  const one = api.quote({
    destination: "tirumala",
    start: "2027-02-02",
    end: "2027-02-02",
    adults: 2,
    children: 1,
    train: "second"
  });
  assert.equal(one.price.low, 660 * 3);
  assert.equal(one.price.high, 740 * 3);

  const longer = api.quote({
    destination: "tirumala",
    start: "2027-02-02",
    end: "2027-02-04",
    adults: 2,
    children: 0,
    train: "chair"
  });
  assert.equal(longer.price.status, "request");
  assert.equal(longer.price.label, "Price on request");
});

test("unknown destination and bad dates are rejected", () => {
  const bad = api.quote({
    destination: "atlantis",
    start: "2027-02-10",
    end: "2027-02-01",
    adults: 0,
    children: -1
  });
  assert.equal(bad.ok, false);
  assert.ok(bad.errors.length >= 2);
});

test("WhatsApp text carries the trip summary and the indicative label", () => {
  const result = api.quote({
    destination: "malaysia",
    start: "2027-04-01",
    end: "2027-04-05",
    adults: 2,
    children: 2,
    hotel: "budget",
    pace: "standard"
  });
  const text = api.whatsappText(result);
  assert.match(text, /Malaysia/);
  assert.match(text, /indicative estimate, final quote confirmed on WhatsApp/);
  assert.match(text, /2 adults, 2 children/);
});

test("published kit bands are the only international prices in the data", () => {
  const bands = Object.fromEntries(api.DESTINATIONS.filter((d) => d.band).map((d) => [d.id, d.band.text]));
  assert.equal(bands.dubai, "₹1,07,000–₹1,59,000");
  assert.equal(bands.thailand, "₹1.1–1.7 lakh");
  assert.equal(bands.singapore, "₹1,45,000–₹2,20,000");
  assert.equal(bands.malaysia, "₹1,11,000–₹1,90,000");
  assert.equal(bands["sri-lanka"], "₹1,27,000–₹2,12,000");
  assert.equal(bands.vietnam, "₹1,24,000–₹1,95,000");
});
