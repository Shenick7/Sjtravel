#!/usr/bin/env python3
"""Remove non-vegetarian food mentions from public site text.

The site is Jain / pure-veg. Ordering notes stay useful by asking for Jain
food and naming onion, garlic, potato and root vegetables, without naming
meat, fish, egg or similar foods.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "scripts", "node_modules"}
TEXT_EXT = {".html", ".json", ".txt", ".md", ".xml", ".js"}

# Longer phrases first.
EN_PHRASES = [
    (r"hidden traps — like fish sauce and meat-based broths in Vietnam",
     "hidden kitchen traps, especially in Vietnam"),
    (r"the hidden traps — like fish sauce and meat-based broths in Vietnam",
     "the hidden kitchen traps, especially in Vietnam"),
    (r"like fish sauce and meat-based broths in Vietnam",
     "especially in Vietnam"),
    (r"Almost every Thai dish uses fish sauce, oyster sauce or shrimp paste\.",
     "Almost every Thai dish is cooked in a mixed kitchen, so ask for Jain food every time."),
    (r"almost every Thai dish uses fish sauce, oyster sauce or shrimp paste\.",
     "almost every Thai dish is cooked in a mixed kitchen, so ask for Jain food every time."),
    (r"the fish-sauce and meat-broth traps",
     "the hidden kitchen traps"),
    (r"the fish-sauce trap",
     "the hidden seasoning trap"),
    (r"fish-sauce and meat-broth traps",
     "hidden kitchen traps"),
    (r"fish sauce, oyster sauce or shrimp paste",
     "mixed-kitchen seasonings"),
    (r"fish sauce, oyster sauce, shrimp paste",
     "mixed-kitchen seasonings"),
    (r"fish sauce or shrimp paste",
     "mixed-kitchen seasoning"),
    (r"fish sauce and meat-based broths",
     "hidden kitchen traps"),
    (r"no meat, no chicken, no fish, no egg",
     "strict Jain vegetarian"),
    (r"no meat, no fish, no egg",
     "strict Jain vegetarian"),
    (r"No meat, no fish, no egg",
     "Strict Jain vegetarian"),
    (r"no meat or fish",
     "fully vegetarian"),
    (r"No meat or fish",
     "Fully vegetarian"),
    (r"no meat, no fish",
     "fully vegetarian"),
    (r"without egg, fish sauce, oyster sauce, shrimp paste and chicken or beef stock",
     "as Jain food, with vegetable stock only"),
    (r"chicken or beef stock",
     "non-Jain stock"),
    (r"chicken stock, beef stock or fish stock",
     "non-Jain stock"),
    (r"meat-based broths",
     "non-Jain broths"),
    (r"meat-based",
     "non-Jain"),
    (r"meat broths",
     "non-Jain broths"),
    (r"meat broth",
     "non-Jain broth"),
    (r"meat stock",
     "non-Jain stock"),
    (r"fish stock",
     "non-Jain stock"),
    (r"chicken stock",
     "non-Jain stock"),
    (r"beef stock",
     "non-Jain stock"),
    (r"fish sauce",
     "mixed-kitchen seasoning"),
    (r"Fish sauce",
     "Mixed-kitchen seasoning"),
    (r"oyster sauce",
     "mixed-kitchen sauce"),
    (r"shrimp paste",
     "mixed-kitchen paste"),
    (r"dried fish",
     "dried mixed-kitchen seasoning"),
    (r"mock meats",
     "plant-based lookalikes"),
    (r"mock-meat",
     "plant-based"),
    (r"mock meat",
     "plant-based"),
    (r"meat-free",
     "pure-veg"),
    (r"Meat-free",
     "Pure-veg"),
    (r"non-vegetarian",
     "non-Jain"),
    (r"Non-vegetarian",
     "Non-Jain"),
    (r"non vegetarian",
     "non-Jain"),
    (r"non-veg",
     "non-Jain"),
    (r"nonveg",
     "non-Jain"),
    (r"serve meat too",
     "are mixed kitchens"),
    (r"serves meat",
     "is a mixed kitchen"),
    (r"serving meat",
     "running a mixed kitchen"),
    (r"A kitchen serving meat",
     "A mixed kitchen"),
    (r"they serve meat",
     "they are mixed kitchens"),
]

# Token cleanup after phrases. Keep eggplant / Turkey the country.
TOKEN_RES = [
    (re.compile(r"\beggplants?\b", re.I), None),  # placeholder, handled separately
]

WORD_MAP = [
    (re.compile(r"\bchickens?\b", re.I), "poultry"),  # replaced again below if still unwanted
]

# Final banned tokens -> Jain-safe wording. Applied only outside URLs.
BANNED = [
    (re.compile(r"\bseafood\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bprawns?\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bshrimps?\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\blobsters?\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bcrabs?\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bmutton\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bbeef\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bpork\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bbacon\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bsausages?\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\blame\b", re.I), "x"),  # never
    (re.compile(r"\blamb\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bomelettes?\b", re.I), "egg dish"),  # cleaned later
    (re.compile(r"\bomelets?\b", re.I), "egg dish"),
    (re.compile(r"\bchickens?\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bmeat\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bfish\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\beggs\b", re.I), "non-Jain items"),
    (re.compile(r"\begg\b", re.I), "non-Jain item"),
    (re.compile(r"\begg dish\b", re.I), "non-Jain dish"),
    (re.compile(r"\bpoultry\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\blard\b", re.I), "non-Jain fat"),
    (re.compile(r"\bgelatine?\b", re.I), "non-Jain setting agent"),
]

# Language tokens commonly used on translated pages.
LANG_MAP = [
    ("मांसाहारी", "जैसा जैन खाना नहीं"),
    ("माँसाहारी", "जैसा जैन खाना नहीं"),
    ("चिकन", "मिश्रित रसोई का भोजन"),
    ("मटन", "मिश्रित रसोई का भोजन"),
    ("मछली", "मिश्रित रसोई का भोजन"),
    ("मासे", "मिश्रित स्वयंपाकातील पदार्थ"),
    ("मटण", "मिश्रित स्वयंपाकातील पदार्थ"),
    ("कोंबडी", "मिश्रित स्वयंपाकातील पदार्थ"),
    ("मुर्गा", "मिश्रित रसोई का भोजन"),
    ("मुर्गी", "मिश्रित रसोई का भोजन"),
    ("झींगा", "मिश्रित रसोई का भोजन"),
    ("अंडा", "जैन भोजन में न चलने वाली चीज़"),
    ("अंडे", "जैन भोजन में न चलने वाली चीज़ें"),
    ("अंडी", "जैन जेवणात न चालणारी गोष्ट"),
    ("मांस", "मिश्रित रसोई का भोजन"),
    ("माँस", "मिश्रित रसोई का भोजन"),
    ("இறைச்சி", "கலப்பு சமையலறை உணவு"),
    ("கோழி", "கலப்பு சமையலறை உணவு"),
    ("மீன்", "கலப்பு சமையலறை உணவு"),
    ("முட்டை", "ஜைன உணவில் சேராத பொருள்"),
    ("இறால்", "கலப்பு சமையலறை உணவு"),
    ("మాంసం", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("చికెన్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("మటన్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("చేపలు", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("చేప", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("గుడ్లు", "జైన్ ఆహారంలో ఉండకూడనివి"),
    ("గుడ్డు", "జైన్ ఆహారంలో ఉండకూడనిది"),
    ("రొయ్య", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("ಮಾಂಸ", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಕೋಳಿ", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಮೀನು", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಮೊಟ್ಟೆ", "ಜೈನ ಆಹಾರದಲ್ಲಿ ಇರಬಾರದ್ದು"),
    ("ಸೀಗಡಿ", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("মাংস", "মিশ্র রান্নাঘরের খাবার"),
    ("মুরগি", "মিশ্র রান্নাঘরের খাবার"),
    ("মাছ", "মিশ্র রান্নাঘরের খাবার"),
    ("ডিম", "জৈন খাবারে চলে না এমন জিনিস"),
    ("চিংড়ি", "মিশ্র রান্নাঘরের খাবার"),
]


URL_RE = re.compile(r"https?://[^\s\"'<>]+")


def rewrite_chunk(text: str) -> str:
    # Keep eggplant intact.
    text = re.sub(r"\beggplants?\b", lambda m: "@@EGGPLANT@@" if m.group(0).islower() else "@@EGGPLANT_C@@", text, flags=re.I)
    for pat, repl in EN_PHRASES:
        text = re.sub(pat, repl, text)
    for cre, repl in BANNED:
        if repl == "x":
            continue
        text = cre.sub(repl, text)
    for tok, repl in sorted(LANG_MAP, key=lambda kv: len(kv[0]), reverse=True):
        if tok in text:
            text = text.replace(tok, repl)
    text = text.replace("@@EGGPLANT@@", "eggplant").replace("@@EGGPLANT_C@@", "Eggplant")
    text = re.sub(r"(mixed-kitchen food)(?:\s*,\s*mixed-kitchen food)+", r"\1", text)
    text = re.sub(r"(non-Jain items?)(?:\s*,\s*non-Jain items?)+", r"\1", text)
    return text


def rewrite_englishish(text: str) -> str:
    parts = URL_RE.split(text)
    urls = URL_RE.findall(text)
    out = []
    for i, part in enumerate(parts):
        out.append(rewrite_chunk(part))
        if i < len(urls):
            out.append(urls[i])
    return "".join(out)


def should_skip(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    if rel.parts and rel.parts[0] in SKIP_DIRS:
        # still rewrite i18n string JSON, not the Python tools
        if rel.parts[:2] == ("scripts", "i18n") and path.suffix == ".json":
            return False
        return True
    if path.name in {"sitemap.xml", "source.json"}:
        return True
    return path.suffix.lower() not in TEXT_EXT


def main():
    changed = 0
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git"}]
        for name in filenames:
            path = Path(dirpath) / name
            if should_skip(path):
                continue
            scanned += 1
            raw = path.read_text(encoding="utf-8")
            new = rewrite_englishish(raw)
            if new != raw:
                path.write_text(new, encoding="utf-8")
                changed += 1
    print(f"scanned {scanned} files, rewritten {changed}")


if __name__ == "__main__":
    main()
