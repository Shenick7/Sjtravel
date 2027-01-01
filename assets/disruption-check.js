/* SJ Tours and Travels — Travel disruption check.
   Live airport visibility (NOAA AviationWeather METAR) and NDMA SACHET alerts
   from the shared public API only. Observations, not delay predictions. */
(function (root) {
  "use strict";

  var API = "https://india-intel-worker.darshancalendar.workers.dev";
  var SITE = "https://www.sjtravel.in/";
  var PRIORITY = ["MAA", "BLR", "DEL", "BOM", "HYD", "CCU"];
  var OBS_STALE_MS = 90 * 60 * 1000;
  var FETCH_STALE_MS = 30 * 60 * 1000;

  function pad(n) {
    return n < 10 ? "0" + n : String(n);
  }

  function formatIST(value) {
    var d = value instanceof Date ? value : new Date(value);
    if (!value || isNaN(d.getTime())) return "";
    try {
      return (
        new Intl.DateTimeFormat("en-IN", {
          timeZone: "Asia/Kolkata",
          day: "2-digit",
          month: "short",
          year: "numeric",
          hour: "2-digit",
          minute: "2-digit",
          hour12: true
        }).format(d) + " IST"
      );
    } catch (e) {
      var ist = new Date(d.getTime() + 330 * 60 * 1000);
      return (
        pad(ist.getUTCDate()) +
        " " +
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][ist.getUTCMonth()] +
        " " +
        ist.getUTCFullYear() +
        ", " +
        pad(ist.getUTCHours()) +
        ":" +
        pad(ist.getUTCMinutes()) +
        " IST"
      );
    }
  }

  function visNumber(km) {
    if (km === null || km === undefined || km === "") return null;
    var n = Number(km);
    return isFinite(n) ? n : null;
  }

  function plainLabel(airport) {
    var vis = visNumber(airport && airport.visibKm);
    var code = String((airport && airport.wxCode) || "").toUpperCase();
    var fog = code.indexOf("FG") !== -1;
    var storm = code.indexOf("TS") !== -1;
    if (vis === null) {
      return { tone: "unknown", label: "Visibility not reported" };
    }
    if (vis < 1 || (fog && vis < 1.5)) {
      return { tone: "severe", label: "Very low visibility, delays possible" };
    }
    if (vis < 3 || fog) {
      return { tone: "low", label: "Low visibility, delays possible" };
    }
    if (vis < 5 || storm) {
      return { tone: "reduced", label: storm ? "Thunderstorm reported, delays possible" : "Reduced visibility, delays possible" };
    }
    return { tone: "good", label: "Good visibility" };
  }

  function observationMs(airport) {
    var raw = airport && (airport.observedAtUTC || airport.observedAtIST);
    var t = raw ? Date.parse(raw) : NaN;
    return isNaN(t) ? null : t;
  }

  function feedFreshness(feed, nowMs) {
    nowMs = nowMs || Date.now();
    if (!feed || feed.status && feed.status !== "ok") {
      return { stale: true, label: "Stale or unavailable" };
    }
    if (feed.stale === true) {
      return { stale: true, label: "Stale" };
    }
    var fetched = Date.parse(feed.fetchedAtUTC || "");
    if (!isNaN(fetched) && nowMs - fetched > FETCH_STALE_MS) {
      return { stale: true, label: "Stale" };
    }
    var oldest = null;
    var rows = Array.isArray(feed.data) ? feed.data : [];
    for (var i = 0; i < rows.length; i++) {
      var obs = observationMs(rows[i]);
      if (obs !== null && (oldest === null || obs < oldest)) oldest = obs;
    }
    if (oldest !== null && nowMs - oldest > OBS_STALE_MS) {
      return { stale: true, label: "Stale observation" };
    }
    return { stale: false, label: "Fresh" };
  }

  function sortAirports(list) {
    var rows = Array.isArray(list) ? list.slice() : [];
    rows.sort(function (a, b) {
      var ia = PRIORITY.indexOf(a && a.iata);
      var ib = PRIORITY.indexOf(b && b.iata);
      if (ia === -1) ia = 99;
      if (ib === -1) ib = 99;
      if (ia !== ib) return ia - ib;
      return String((a && a.city) || "").localeCompare(String((b && b.city) || ""));
    });
    return rows;
  }

  function textOf(value) {
    if (value === null || value === undefined) return "";
    if (typeof value === "string" || typeof value === "number") return String(value).trim();
    if (Array.isArray(value)) {
      return value
        .map(textOf)
        .filter(Boolean)
        .join(", ");
    }
    if (typeof value === "object") {
      return textOf(value.name || value.label || value.title || value.description || value.areaDesc || "");
    }
    return "";
  }

  function alertTitle(alert) {
    if (!alert || typeof alert !== "object") return textOf(alert) || "NDMA alert";
    return (
      textOf(alert.headline) ||
      textOf(alert.title) ||
      textOf(alert.event) ||
      textOf(alert.description) ||
      textOf(alert.summary) ||
      "NDMA alert"
    );
  }

  function alertArea(alert) {
    if (!alert || typeof alert !== "object") return "";
    return (
      textOf(alert.areaDesc) ||
      textOf(alert.area) ||
      textOf(alert.areas) ||
      textOf(alert.state) ||
      textOf(alert.districts) ||
      textOf(alert.district) ||
      ""
    );
  }

  function safeHttps(url) {
    if (typeof url !== "string") return "";
    try {
      var u = new URL(url);
      return u.protocol === "https:" ? u.href : "";
    } catch (e) {
      return "";
    }
  }

  function alertHref(alert) {
    if (!alert || typeof alert !== "object") return "";
    return (
      safeHttps(alert.url) ||
      safeHttps(alert.link) ||
      safeHttps(alert.web) ||
      safeHttps(alert.capUrl) ||
      safeHttps(alert.href) ||
      ""
    );
  }

  function shareText(state) {
    var lines = ["Travel disruption check — SJ Tours and Travels"];
    if (!state || state.failed) {
      lines.push("Live airport visibility and NDMA alerts could not be loaded. No figures are shown.");
      lines.push(SITE);
      return lines.join("\n");
    }
    var airports = (state.airports || []).slice(0, 6);
    for (var i = 0; i < airports.length; i++) {
      var a = airports[i];
      var plain = plainLabel(a);
      var vis = visNumber(a.visibKm);
      lines.push(
        (a.iata || "") +
          " " +
          (a.city || "") +
          ": " +
          plain.label +
          (vis === null ? "" : " (" + vis + " km)")
      );
    }
    var alerts = state.alerts || [];
    if (!alerts.length) {
      lines.push("NDMA SACHET: no alerts in the latest feed.");
    } else {
      lines.push("NDMA SACHET: " + alerts.length + " alert" + (alerts.length === 1 ? "" : "s") + ".");
      lines.push(alertTitle(alerts[0]));
    }
    if (state.observedIST) lines.push("Observed: " + state.observedIST);
    lines.push("Sources: NOAA AviationWeather METAR; NDMA SACHET");
    lines.push(SITE);
    return lines.join("\n");
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  function fetchJson(path) {
    return fetch(API + path, { method: "GET", credentials: "omit", cache: "no-store" }).then(function (res) {
      if (!res.ok) throw new Error("HTTP " + res.status);
      return res.json();
    });
  }

  function mount(section) {
    if (!section || section.getAttribute("data-disruption-ready") === "1") return;
    section.setAttribute("data-disruption-ready", "1");

    var statusEl = section.querySelector("[data-disruption-status]");
    var airportsEl = section.querySelector("[data-disruption-airports]");
    var alertsEl = section.querySelector("[data-disruption-alerts]");
    var metaEl = section.querySelector("[data-disruption-meta]");
    var shareBtn = section.querySelector("[data-disruption-share]");
    var refreshBtn = section.querySelector("[data-disruption-refresh]");
    var state = { failed: true, airports: [], alerts: [] };

    function setStatus(text) {
      if (statusEl) statusEl.textContent = text;
    }

    function renderFailure(message) {
      state = { failed: true, airports: [], alerts: [] };
      setStatus(message);
      if (airportsEl) airportsEl.replaceChildren();
      if (alertsEl) {
        alertsEl.replaceChildren();
        alertsEl.appendChild(el("p", "disruption-empty", "NDMA alerts could not be loaded. No alert text is shown."));
      }
      if (metaEl) {
        metaEl.replaceChildren();
        metaEl.appendChild(el("p", "", "Sources: NOAA AviationWeather METAR; NDMA SACHET."));
        metaEl.appendChild(el("p", "", "Fetch time: " + formatIST(new Date()) + "."));
        metaEl.appendChild(el("p", "disruption-fresh is-stale", "Freshness: unavailable"));
      }
    }

    function render(metar, sachet, fetchedAt) {
      var airports = sortAirports(metar && metar.data);
      var alerts = sachet && Array.isArray(sachet.data) ? sachet.data : [];
      var metarFresh = feedFreshness(metar, fetchedAt.getTime());
      var sachetFresh = feedFreshness(sachet, fetchedAt.getTime());
      var stale = metarFresh.stale || sachetFresh.stale;
      var observedIST = "";
      if (airports.length) {
        observedIST = airports[0].observedAtIST || formatIST(airports[0].observedAtUTC);
      } else if (metar && metar.sourceUpdatedAtIST) {
        observedIST = metar.sourceUpdatedAtIST;
      }

      state = {
        failed: false,
        airports: airports,
        alerts: alerts,
        observedIST: observedIST
      };

      setStatus(
        stale
          ? "Live data loaded. Some readings are stale — treat them as older observations."
          : "Live data loaded. These are observations, not delay predictions."
      );

      if (airportsEl) {
        airportsEl.replaceChildren();
        if (!airports.length) {
          airportsEl.appendChild(el("li", "disruption-empty", "No airport observations were returned. No figures are shown."));
        }
        airports.forEach(function (airport) {
          var plain = plainLabel(airport);
          var item = el("li", "disruption-airport tone-" + plain.tone);
          var head = el("div", "disruption-airport-head");
          head.appendChild(el("strong", "disruption-code", airport.iata || airport.icao || "—"));
          head.appendChild(el("span", "disruption-city", airport.city || ""));
          item.appendChild(head);
          item.appendChild(el("p", "disruption-label", plain.label));
          var facts = [];
          var vis = visNumber(airport.visibKm);
          if (vis !== null) facts.push(vis + " km visibility");
          if (airport.wxLabel) facts.push(airport.wxLabel);
          if (airport.tempC !== null && airport.tempC !== undefined && airport.tempC !== "") {
            facts.push(airport.tempC + "°C");
          }
          if (facts.length) item.appendChild(el("p", "disruption-facts", facts.join(" · ")));
          var obs = airport.observedAtIST || formatIST(airport.observedAtUTC);
          if (obs) item.appendChild(el("p", "disruption-obs", "Observed: " + obs));
          airportsEl.appendChild(item);
        });
      }

      if (alertsEl) {
        alertsEl.replaceChildren();
        if (!alerts.length) {
          alertsEl.appendChild(
            el("p", "disruption-empty", "No NDMA SACHET alerts in the latest feed.")
          );
        } else {
          var list = el("ul", "disruption-alert-list");
          alerts.forEach(function (alert) {
            var li = el("li", "disruption-alert");
            var title = alertTitle(alert);
            var href = alertHref(alert);
            if (href) {
              var a = el("a", "", title);
              a.href = href;
              a.rel = "noopener noreferrer";
              a.target = "_blank";
              li.appendChild(a);
            } else {
              li.appendChild(el("p", "disruption-alert-title", title));
            }
            var area = alertArea(alert);
            if (area) li.appendChild(el("p", "disruption-facts", area));
            var sev = textOf(alert && (alert.severity || alert.urgency));
            if (sev) li.appendChild(el("p", "disruption-label", "Severity: " + sev));
            var when = textOf(alert && (alert.sentIST || alert.onsetIST || alert.effectiveIST || alert.sent || alert.onset));
            if (when) li.appendChild(el("p", "disruption-obs", when));
            list.appendChild(li);
          });
          alertsEl.appendChild(list);
        }
      }

      if (metaEl) {
        metaEl.replaceChildren();
        metaEl.appendChild(el("p", "", "Source: NOAA AviationWeather METAR"));
        metaEl.appendChild(el("p", "", "Source: NDMA SACHET"));
        if (observedIST) metaEl.appendChild(el("p", "", "Observation time: " + observedIST));
        var metarFetched = (metar && metar.fetchedAtIST) || formatIST(fetchedAt);
        var sachetFetched = (sachet && sachet.fetchedAtIST) || formatIST(fetchedAt);
        metaEl.appendChild(el("p", "", "Fetch time: " + formatIST(fetchedAt) + " (page); METAR feed " + metarFetched + "; SACHET feed " + sachetFetched));
        var fresh = el(
          "p",
          "disruption-fresh" + (stale ? " is-stale" : " is-fresh"),
          "Freshness: METAR " + metarFresh.label + "; NDMA SACHET " + sachetFresh.label
        );
        metaEl.appendChild(fresh);
      }
    }

    function load() {
      setStatus("Loading live airport and alert data…");
      if (shareBtn) shareBtn.disabled = true;
      var fetchedAt = new Date();
      Promise.allSettled([fetchJson("/v1/status"), fetchJson("/v1/public/metar"), fetchJson("/v1/public/sachet")]).then(
        function (results) {
          var metar = results[1].status === "fulfilled" ? results[1].value : null;
          var sachet = results[2].status === "fulfilled" ? results[2].value : null;
          var metarOk = metar && (!metar.status || metar.status === "ok");
          var sachetOk = sachet && (!sachet.status || sachet.status === "ok");
          if (!metarOk && !sachetOk) {
            renderFailure("Live airport visibility and NDMA alerts could not be loaded. No figures are shown.");
          } else {
            render(metarOk ? metar : { status: "error", stale: true, data: [] }, sachetOk ? sachet : { status: "error", stale: true, data: [] }, fetchedAt);
            if (!metarOk) {
              setStatus("Airport visibility could not be loaded. No visibility figures are shown. NDMA alerts are from the latest feed.");
              if (airportsEl) {
                airportsEl.replaceChildren();
                airportsEl.appendChild(el("li", "disruption-empty", "Airport visibility could not be loaded. No figures are shown."));
              }
              state.airports = [];
            } else if (!sachetOk) {
              setStatus("NDMA alerts could not be loaded. No alert text is shown. Airport visibility is from the latest METAR feed.");
              if (alertsEl) {
                alertsEl.replaceChildren();
                alertsEl.appendChild(el("p", "disruption-empty", "NDMA alerts could not be loaded. No alert text is shown."));
              }
              state.alerts = [];
            }
          }
          if (shareBtn) shareBtn.disabled = false;
        }
      );
    }

    if (shareBtn) {
      shareBtn.addEventListener("click", function () {
        var text = shareText(state);
        var href = "https://wa.me/?text=" + encodeURIComponent(text);
        window.open(href, "_blank", "noopener");
      });
    }
    if (refreshBtn) refreshBtn.addEventListener("click", load);
    load();
  }

  function start() {
    var sections = document.querySelectorAll("[data-disruption-check]");
    for (var i = 0; i < sections.length; i++) mount(sections[i]);
  }

  var api = {
    formatIST: formatIST,
    plainLabel: plainLabel,
    feedFreshness: feedFreshness,
    sortAirports: sortAirports,
    shareText: shareText,
    alertTitle: alertTitle
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  root.SJDisruptionCheck = api;

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
    else start();
  }
})(typeof window !== "undefined" ? window : globalThis);
