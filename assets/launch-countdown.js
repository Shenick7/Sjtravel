(function () {
  var END = Date.parse("2026-12-31T23:59:59+05:30");
  if (!isFinite(END) || Date.now() > END) return;

  function daysLeft() {
    var ms = END - Date.now();
    if (ms <= 0) return 0;
    return Math.max(1, Math.ceil(ms / 86400000));
  }

  function hide(bar) {
    if (bar && bar.parentNode) bar.parentNode.removeChild(bar);
  }

  function render() {
    var existing = document.getElementById("launchCountdown");
    if (Date.now() > END) {
      hide(existing);
      return;
    }
    var days = daysLeft();
    var dayWord = days === 1 ? "day" : "days";
    var text = days + " " + dayWord + " left: Travel Kits at ₹999 launch price (goes to ₹1,499 on 1 Jan 2027) → Explore Kits";
    if (existing) {
      var link = existing.querySelector("a");
      if (link) link.textContent = text;
      return;
    }
    var bar = document.createElement("div");
    bar.id = "launchCountdown";
    bar.setAttribute("role", "status");
    bar.style.cssText = "background:#0A2A52;color:#fff;text-align:center;padding:8px 16px;font:700 0.86rem/1.4 Manrope,system-ui,sans-serif;";
    var a = document.createElement("a");
    a.href = "/travel-kits";
    a.textContent = text;
    a.style.cssText = "color:#fff;text-decoration:none;";
    bar.appendChild(a);
    var body = document.body;
    if (body.firstChild) body.insertBefore(bar, body.firstChild);
    else body.appendChild(bar);
  }

  if (document.body) render();
  else document.addEventListener("DOMContentLoaded", render);
  setInterval(render, 60 * 60 * 1000);
})();
