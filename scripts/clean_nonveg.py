#!/usr/bin/env python3
"""Second-pass cleanup: remove remaining non-vegetarian food mentions.

Keeps place names (East Ham, Turkey, Fisherman's Wharf), the London Oyster
card, eggplant, and the verb in phrases such as "duck into a mall".
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "node_modules"}
TEXT_EXT = {".html", ".json", ".txt", ".md", ".xml", ".js"}
URL_RE = re.compile(r"https?://[^\s\"'<>]+")

# Longer phrases first.
PHRASES = [
    ("dried tuna flakes", "dried Maldive seasoning"),
    ("Maldive mixed-kitchen food", "Maldive dried seasoning"),
    ("jackfruit tuna sushi", "jackfruit sushi"),
    ("spicy tuna", "spicy plant-based roll"),
    ("orange mixed-kitchen food", "orange plant-based dish"),
    ("Mock salmon", "Plant-based lookalike"),
    ("mock salmon", "plant-based lookalike"),
    ("smoked salmon", "smoked mixed-kitchen food"),
    ("camel steak", "camel mixed-kitchen food"),
    ("turkey ham", "mixed-kitchen food"),
    ("tuna-ham-non-Jain item", "mixed-kitchen"),
    ("ham/cheese", "mixed-kitchen food/cheese"),
    ("ham-centred", "mixed-kitchen-centred"),
    ("without ham", "without mixed-kitchen garnish"),
    ("because ham is", "because that garnish is"),
    ("ham is treated", "that garnish is treated"),
    ("oyster-sauce", "mixed-kitchen-sauce"),
    ("oyster/mixed-kitchen", "mixed-kitchen"),
    ("oyster sauce", "mixed-kitchen sauce"),
    ("Oyster sauce", "Mixed-kitchen sauce"),
    ("anchovy broth", "mixed-kitchen broth"),
    ("anchovy and", "mixed-kitchen seasoning and"),
    ("No anchovies", "No mixed-kitchen garnish"),
    ("no anchovies", "no mixed-kitchen garnish"),
    ("Anchovies hide", "Mixed-kitchen garnish hides"),
    ("anchovies on", "mixed-kitchen garnish on"),
    ("anchovy", "mixed-kitchen seasoning"),
    ("Anchovy", "Mixed-kitchen seasoning"),
    ("anchovies", "mixed-kitchen garnish"),
    ("pescatarian", "mixed kitchen"),
    ("Pescatarian", "Mixed kitchen"),
    ("isinglass", "non-Jain setting agent"),
    ("eggless", "without non-Jain items"),
    ("Eggless", "Without non-Jain items"),
    ("omelette", "non-Jain dish"),
    ("omelet", "non-Jain dish"),
    ("Oyster beds", "Pearl beds"),
    ("oyster beds", "pearl beds"),
    ("dive the oyster", "dive the pearl"),
    ("calamari", "plant-based lookalike"),
    ("nước mắm", "mixed-kitchen seasoning"),
    ("nam pla", "mixed-kitchen seasoning"),
    ("kapi", "mixed-kitchen paste"),
    ("umbalakada", "Maldive dried seasoning"),
    ("karuvadu / meen illaamal", "the hidden seasoning illaamal"),
    ("karuvadu/meen illaamal", "the hidden seasoning illaamal"),
    ("meen illaamal", "mixed-kitchen food illaamal"),
    ("kein Fleisch, keinen Fisch und kein Hühnchen", "nur Jain-vegetarisches Essen"),
    ("Ich esse kein Fleisch, keinen Fisch und kein Hühnchen", "Ich esse nur Jain-vegetarisches Essen"),
    ("Kein Ei, bitte, auch kein Ei im Teig oder in der Sauce", "Keine nicht-jainischen Zutaten, bitte, auch nicht im Teig oder in der Sauce"),
    ("Keine Fleischbrühe und keine Hühnerbrühe, bitte", "Keine nicht-jainische Brühe, bitte"),
    ("Je ne mange ni viande, ni poisson, ni poulet", "Je mange uniquement végétarien jaïn"),
    ("Sans œuf: pas d’œuf non plus dans la pâte ou la sauce", "Sans ingrédient non jaïn: pas non plus dans la pâte ou la sauce"),
    ("Sans œuf: pas d'œuf non plus dans la pâte ou la sauce", "Sans ingrédient non jain: pas non plus dans la pate ou la sauce"),
    ("Sans bouillon de viande et sans bouillon de poulet", "Sans bouillon non jain"),
    ("Sin carne, sin pescado y sin pollo", "Solo comida jain vegetariana"),
    ("sin carne, sin pescado y sin pollo", "solo comida jain vegetariana"),
    ("sin jamón", "sin guarnición de cocina mixta"),
    ("sin jamon", "sin guarnicion de cocina mixta"),
]

# Word-boundary English leftovers. "duck" is handled separately.
WORDS = [
    (re.compile(r"\btuna\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bsalmon\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bsteak\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bjam[oó]n\b", re.I), "mixed-kitchen garnish"),
    (re.compile(r"\bham[oó]n\b", re.I), "mixed-kitchen garnish"),
    (re.compile(r"\bhuevos\b", re.I), "non-Jain items"),
    (re.compile(r"\bgelatin(?:e)?\b", re.I), "non-Jain setting agent"),
    (re.compile(r"\bseafood\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bchicken\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bbeef\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bpork\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bmutton\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bbacon\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bprawns?\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bshrimps?\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bmeat\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\bfish\b", re.I), "mixed-kitchen food"),
    (re.compile(r"\beggs\b", re.I), "non-Jain items"),
    (re.compile(r"\begg\b", re.I), "non-Jain item"),
]

# Food "ham" only. East Ham and hamper stay.
HAM_RE = re.compile(r"(?<!East )(?<!east )\bham\b", re.I)
# Food duck only.
DUCK_RE = re.compile(r"\bducks?\b(?!\s+into)", re.I)
# Oyster as food, not the London travel card.
OYSTER_RE = re.compile(r"\boysters?\b(?!\s+card)", re.I)

LANG = [
    ("फिश सॉस", "मिश्रित रसोई मसाला"),
    ("फिश-सस", "मिश्रित रसोई मसाला"),
    ("फिश सस", "मिश्रित रसोई मसाला"),
    ("ऑयस्टर सॉस", "मिश्रित रसोई सॉस"),
    ("ऑयस्टर सस", "मिश्रित रसोई सॉस"),
    ("अयेस्टर सस", "मिश्रित रसोई सॉस"),
    ("श्रिम्प पेस्ट", "मिश्रित रसोई पेस्ट"),
    ("श्रिंप पेस्ट", "मिश्रित रसोई पेस्ट"),
    ("झींगे का पेस्ट", "मिश्रित रसोई पेस्ट"),
    ("झींगा", "मिश्रित रसोई का भोजन"),
    ("झींगे", "मिश्रित रसोई का भोजन"),
    ("सूअर की चर्बी", "जैन भोजन में न चलने वाली चर्बी"),
    ("सूअर की चरबी", "जैन जेवणात न चालणारी चरबी"),
    ("सूअर", "मिश्रित रसोई का भोजन"),
    ("बेकन", "मिश्रित रसोई का भोजन"),
    ("बीफ़", "मिश्रित रसोई का भोजन"),
    ("बीफ", "मिश्रित रसोई का भोजन"),
    ("पोर्क", "मिश्रित रसोई का भोजन"),
    ("चिकन", "मिश्रित रसोई का भोजन"),
    ("मटन", "मिश्रित रसोई का भोजन"),
    ("टूना", "मिश्रित रसोई का भोजन"),
    ("सैल्मन", "मिश्रित रसोई का भोजन"),
    ("ऑमलेट", "जैन भोजन में न चलने वाला व्यंजन"),
    ("ऑम्लेट", "जैन भोजन में न चलने वाला व्यंजन"),
    ("सीफूड", "मिश्रित रसोई का भोजन"),
    ("जिलेटिन", "जैन भोजन में न चलने वाला जमाने वाला पदार्थ"),
    ("अँचोव्ही", "मिश्रित रसोई मसाला"),
    ("माशांच्या", "मिश्रित स्वयंपाकातील"),
    ("माशां", "मिश्रित स्वयंपाकातील"),
    ("मासा", "मिश्रित स्वयंपाकातील पदार्थ"),
    ("कोळंबी", "मिश्रित स्वयंपाकातील पदार्थ"),
    ("मेंढी", "मिश्रित स्वयंपाकातील पदार्थ"),
    ("मेमने", "मिश्रित रसोई का भोजन"),
    ("हॅम", "मिश्रित स्वयंपाकातील पदार्थ"),
    ("हैम", "मिश्रित रसोई का भोजन"),
    ("फिश", "मिश्रित रसोई का भोजन"),
    ("சிக்கன்", "கலப்பு சமையலறை உணவு"),
    ("பீஃப்", "கலப்பு சமையலறை உணவு"),
    ("பன்றிக் கொழுப்பு", "ஜைன உணவில் சேராத கொழுப்பு"),
    ("பன்றி", "கலப்பு சமையலறை உணவு"),
    ("மாட்டிறைச்சி", "கலப்பு சமையலறை உணவு"),
    ("ஆட்டிறைச்சி", "கலப்பு சமையலறை உணவு"),
    ("ஆட்டு", "கலப்பு சமையலறை உணவு"),
    ("ஹமோன்", "கலப்பு சமையலறை அலங்காரம்"),
    ("ஹாம்", "கலப்பு சமையலறை உணவு"),
    ("ஆய்ஸ்டர்", "கலப்பு சமையலறை சாஸ்"),
    ("ஜெலட்டின்", "ஜைன உணவில் சேராத இறுக்கும் பொருள்"),
    ("ஆம்லெட்", "ஜைன உணவில் சேராத உணவு"),
    ("கடல் உணவு", "கலப்பு சமையலறை உணவு"),
    ("நெத்திலி", "கலப்பு சமையலறை உணவு"),
    ("கருவாடு", "மறைந்த மசாலா"),
    ("சிக்கன் ஸ்டாக்", "கலப்பு சமையலறை ஸ்டாக்"),
    ("ಚಿಕನ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಬೀಫ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಹಂದಿ ಕೊಬ್ಬು", "ಜೈನ ಆಹಾರದಲ್ಲಿ ಇರಬಾರದ ಕೊಬ್ಬು"),
    ("ಹಂದಿ", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಹ್ಯಾಮ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಹಮಾನ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಅಲಂಕಾರ"),
    ("ಆಯ್ಸ್ಟರ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಸಾಸ್"),
    ("ಜೆಲಾಟಿನ್", "ಜೈನ ಆಹಾರದಲ್ಲಿ ಇರಬಾರದ ಗಟ್ಟಿಗೊಳಿಸುವ ವಸ್ತು"),
    ("ಆಮ್ಲೆಟ್", "ಜೈನ ಆಹಾರದಲ್ಲಿ ಇರಬಾರದ ಖಾದ್ಯ"),
    ("ಸಮುದ್ರಾಹಾರ", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಆಂಚೊವಿ", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಮಸಾಲೆ"),
    ("ಮಟನ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಫಿಶ್ ಸಾಸ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಮಸಾಲೆ"),
    ("ಫಿಶ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಬೇಕನ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಆಹಾರ"),
    ("ಚಿಕನ್ ಸ್ಟಾಕ್", "ಮಿಶ್ರ ಅಡುಗೆಮನೆ ಸ್ಟಾಕ್"),
    ("చికెన్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("బీఫ్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("పంది కొవ్వు", "జైన్ ఆహారంలో ఉండకూడని కొవ్వు"),
    ("పంది", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("హ్యామ్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("హమాన్", "మిక్స్‌డ్ కిచెన్ అలంకారం"),
    ("ఆయిస్టర్", "మిక్స్‌డ్ కిచెన్ సాస్"),
    ("జెలటిన్", "జైన్ ఆహారంలో ఉండకూడని గట్టిపరిచే పదార్థం"),
    ("ఆమ్లెట్", "జైన్ ఆహారంలో ఉండకూడని వంటకం"),
    ("ష్రింప్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("ఫిష్ సాస్", "మిక్స్‌డ్ కిచెన్ మసాలా"),
    ("ఫిష్ సాస్", "మిక్స్‌డ్ కిచెన్ మసాలా"),
    ("ఫిష్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("పోర్క్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("ఆంకోవీ", "మిక్స్‌డ్ కిచెన్ మసాలా"),
    ("నాన్‌వెజ్", "జైన్ కాని ఆహారం"),
    ("నాన్వెజ్", "జైన్ కాని ఆహారం"),
    ("బేకన్", "మిక్స్‌డ్ కిచెన్ ఆహారం"),
    ("ఎగ్‌లెస్", "జైన్ ఆహారంలో ఉండకూడనివి లేని"),
    ("ఎగ్", "జైన్ ఆహారంలో ఉండకూడనిది"),
    ("চিকেন", "মিশ্র রান্নাঘরের খাবার"),
    ("বিফ", "মিশ্র রান্নাঘরের খাবার"),
    ("শুয়োরের চর্বি", "জৈন খাবারে চলে না এমন চর্বি"),
    ("শুয়োর", "মিশ্র রান্নাঘরের খাবার"),
    ("হ্যাম", "মিশ্র রান্নাঘরের খাবার"),
    ("অয়েস্টার", "মিশ্র রান্নাঘরের সস"),
    ("জেলাটিন", "জৈন খাবারে চলে না এমন জমানোর উপাদান"),
    ("অমলেট", "জৈন খাবারে চলে না এমন পদ"),
    ("ফিশ সস", "মিশ্র রান্নাঘরের মসলা"),
    ("ফিশ-সস", "মিশ্র রান্নাঘরের মসলা"),
    ("ফিশ", "মিশ্র রান্নাঘরের খাবার"),
    ("পর্ক", "মিশ্র রান্নাঘরের খাবার"),
    ("মুরগি", "মিশ্র রান্নাঘরের খাবার"),
    ("শুঁটকি", "মিশ্র রান্নাঘরের মসলা"),
]


def protect(text: str) -> tuple[str, list[str]]:
    held = []

    def hold(m):
        held.append(m.group(0))
        return f"@@HOLD{len(held)-1}@@"

    text = re.sub(r"East Ham", hold, text, flags=re.I)
    text = re.sub(r"Oyster cards?", hold, text, flags=re.I)
    text = re.sub(r"Fisherman'?s Wharf", hold, text, flags=re.I)
    text = re.sub(r"फिशरमन्स व्हार्फ", hold, text)
    text = re.sub(r"फ़िशरमैन.?्स व्हार्फ़", hold, text)
    text = re.sub(r"\beggplants?\b", hold, text, flags=re.I)
    text = re.sub(r"\bhampers?\b", hold, text, flags=re.I)
    text = re.sub(r"\bduck into\b", hold, text, flags=re.I)
    text = re.sub(r"\bTurkey\b", hold, text)
    return text, held


def restore(text: str, held: list[str]) -> str:
    for i, val in enumerate(held):
        text = text.replace(f"@@HOLD{i}@@", val)
    return text


def rewrite_chunk(text: str) -> str:
    text, held = protect(text)
    for a, b in PHRASES:
        text = text.replace(a, b)
    for cre, repl in WORDS:
        text = cre.sub(repl, text)
    text = HAM_RE.sub("mixed-kitchen food", text)
    text = DUCK_RE.sub("mixed-kitchen food", text)
    text = OYSTER_RE.sub("mixed-kitchen food", text)
    for tok, repl in sorted(LANG, key=lambda kv: len(kv[0]), reverse=True):
        if tok in text:
            text = text.replace(tok, repl)
    text = restore(text, held)
    text = re.sub(r"(mixed-kitchen food)(?:\s*[,/]\s*mixed-kitchen food)+", r"\1", text)
    text = re.sub(r"(मिश्रित रसोई का भोजन)(?:\s*[,/]\s*मिश्रित रसोई का भोजन)+", r"\1", text)
    return text


def rewrite(text: str) -> str:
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
    if any(p in SKIP_DIRS for p in rel.parts):
        return True
    if rel.parts[:1] == ("scripts",) and not (
        rel.parts[:2] == ("scripts", "i18n") and path.suffix == ".json"
    ):
        return True
    if path.name in {"sitemap.xml"}:
        return True
    return path.suffix.lower() not in TEXT_EXT


def main():
    changed = 0
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            path = Path(dirpath) / name
            if should_skip(path):
                continue
            scanned += 1
            raw = path.read_text(encoding="utf-8")
            new = rewrite(raw)
            if new != raw:
                path.write_text(new, encoding="utf-8")
                changed += 1
    print(f"scanned {scanned} files, rewritten {changed}")


if __name__ == "__main__":
    main()
