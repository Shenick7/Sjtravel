import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const api = require("../assets/disruption-check.js");

test("plain-language visibility labels", () => {
  assert.equal(api.plainLabel({ visibKm: 6, wxCode: "CLR" }).label, "Good visibility");
  assert.equal(api.plainLabel({ visibKm: 4, wxCode: "BR" }).label, "Reduced visibility, delays possible");
  assert.equal(api.plainLabel({ visibKm: 2.4, wxCode: "BR" }).label, "Low visibility, delays possible");
  assert.equal(api.plainLabel({ visibKm: 0.4, wxCode: "FG" }).label, "Very low visibility, delays possible");
  assert.equal(api.plainLabel({ visibKm: null }).label, "Visibility not reported");
});

test("priority airports sort first", () => {
  const sorted = api.sortAirports([
    { iata: "JAI", city: "Jaipur" },
    { iata: "CCU", city: "Kolkata" },
    { iata: "MAA", city: "Chennai" },
    { iata: "DEL", city: "Delhi" }
  ]);
  assert.deepEqual(sorted.map((a) => a.iata), ["MAA", "DEL", "CCU", "JAI"]);
});

test("stale flag from the feed is honoured", () => {
  const fresh = api.feedFreshness({
    status: "ok",
    stale: false,
    fetchedAtUTC: new Date().toISOString(),
    data: [{ observedAtUTC: new Date().toISOString() }]
  });
  const stale = api.feedFreshness({
    status: "ok",
    stale: true,
    fetchedAtUTC: new Date().toISOString(),
    data: [{ observedAtUTC: new Date().toISOString() }]
  });
  assert.equal(fresh.stale, false);
  assert.equal(fresh.label, "Fresh");
  assert.equal(stale.stale, true);
});

test("share text includes sjtravel.in and never invents readings on failure", () => {
  const fail = api.shareText({ failed: true });
  assert.match(fail, /https:\/\/www\.sjtravel\.in\//);
  assert.match(fail, /No figures are shown/);
  assert.doesNotMatch(fail, /\d+ km/);

  const ok = api.shareText({
    failed: false,
    airports: [{ iata: "MAA", city: "Chennai", visibKm: 2.5, wxCode: "BR" }],
    alerts: [],
    observedIST: "02 Jan 2027, 00:30 IST"
  });
  assert.match(ok, /MAA Chennai: Low visibility, delays possible/);
  assert.match(ok, /NOAA AviationWeather METAR/);
  assert.match(ok, /NDMA SACHET/);
  assert.match(ok, /https:\/\/www\.sjtravel\.in\//);
});

test("IST formatter includes IST", () => {
  const text = api.formatIST("2027-01-01T19:00:00.000Z");
  assert.match(text, /IST$/);
});
