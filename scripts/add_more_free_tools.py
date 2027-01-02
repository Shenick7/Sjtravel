#!/usr/bin/env python3
"""Insert the "More free tools from us" footer block into existing HTML.

This script only inserts one marked block immediately before </footer> on
pages that already have <footer class="site">. It does not rewrite any other
bytes in the file. A second run is a no-op.

The site's own tool is omitted. Links are plain <a href> tags.

Run: python3 scripts/add_more_free_tools.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- more-free-tools -->"
END = "<!-- /more-free-tools -->"
LABELS = {
    "en": "More free tools from us",
    "ta": "எங்களிடமிருந்து மேலும் இலவசக் கருவிகள்",
    "kn": "ನಮ್ಮಿಂದ ಇನ್ನಷ್ಟು ಉಚಿತ ಉಪಕರಣಗಳು",
    "te": "మా నుంచి మరిన్ని ఉచిత టూల్స్",
    "hi": "हमारी ओर से और मुफ़्त टूल",
    "mr": "आमच्याकडून आणखी मोफत साधने",
    "bn": "আমাদের থেকে আরও বিনামূল্যের টুল",
}
LINKS = """    <ul>
      <li><a href="https://aikitstart.com/tool-finder">AIKitStart</a> — Answer four short questions to find a free AI tool that suits your work.</li>
      <li><a href="https://darshanslot.pages.dev/ttd-alerts/">DarshanSlot</a> — Get reminders before Tirumala TTD darshan quota releases.</li>
      <li><a href="https://raahvue.pages.dev/share">RaahVue</a> — Make a shareable card for your road trip with the route, distance and journey times.</li>
      <li><a href="https://getsunseat.pages.dev/golden-hour">SunSeat</a> — Check which window to choose for sunrise, sunset or golden hour on your journey.</li>
      <li><a href="https://bharatbuild-site.pages.dev/near-me">Bharat Build</a> — Find expressways, metro lines, airports and other infrastructure projects near you or near a PIN code.</li>
      <li><a href="https://shieldindia.pages.dev/scam-checker/">ShieldIndia</a> — Check a suspicious message, link or UPI ID for warning signs, right on your phone.</li>
      <li><a href="https://preppal-ugcnet.pages.dev/exam-mode/">PrepPal UGC NET</a> — Practise for UGC NET with a free timed mock test.</li>
    </ul>"""


def lang_of(path: str) -> str:
    top = path.split("/", 1)[0]
    return top if top in LABELS and top != "en" else "en"


def block_for(lang: str) -> str:
    label = LABELS[lang]
    return (
        f"{START}\n"
        f'<details class="more-free-tools">\n'
        f"  <summary>{label}</summary>\n"
        f'  <nav aria-label="{label}">\n'
        f"{LINKS}\n"
        f"  </nav>\n"
        f"</details>\n"
        f"{END}\n"
    )


def insert_block(html: str, lang: str) -> str | None:
    if START in html:
        return None
    if '<footer class="site">' not in html:
        return None
    idx = html.rfind("</footer>")
    if idx < 0:
        return None
    line_start = html.rfind("\n", 0, idx) + 1
    return html[:line_start] + block_for(lang) + html[line_start:]


def tracked_html() -> list[str]:
    out = subprocess.check_output(["git", "ls-files", "*.html"], cwd=ROOT, text=True)
    return [line for line in out.splitlines() if line]


def main() -> None:
    changed = 0
    skipped = 0
    for rel in tracked_html():
        path = ROOT / rel
        html = path.read_text(encoding="utf-8")
        new = insert_block(html, lang_of(rel))
        if new is None or new == html:
            skipped += 1
            continue
        path.write_text(new, encoding="utf-8")
        changed += 1
    print(f"updated {changed} files, skipped {skipped}")


if __name__ == "__main__":
    main()
