"""
מקורות חיצוניים לחיפוש יצירות.

- IMSLP: חיפוש חי דרך ה-API הציבורי של האתר (MediaWiki).
- Henle Verlag, Sheet Music Plus, Musicnotes, Piano Syllabus: אין להם API ציבורי לחיפוש,
  ולכן האפליקציה פותחת חיפוש באתר עצמו עם הקריטריונים שהוזנו (דרך גוגל, מוגבל לאתר).
  כך לא מבצעים גרידה (scraping) של האתרים.
"""
import json
import urllib.parse
import urllib.request
from collections import Counter

from search import all_pieces

IMSLP_API = "https://imslp.org/api.php"
USER_AGENT = "MusicTeachersApp/1.0 (educational project)"

SITES = [
    ("IMSLP", "imslp.org"),
    ("Henle Verlag", "henle.de"),
    ("Sheet Music Plus", "sheetmusicplus.com"),
    ("Musicnotes", "musicnotes.com"),
    ("Piano Syllabus", "pianosyllabus.com"),
]

INSTRUMENT_EN = {
    "פסנתר": "piano", "כינור": "violin", "ויולה": "viola", "צ'לו": "cello",
    "קונטרבס": "double bass", "גיטרה": "guitar", "גיטרה בס": "bass guitar", "נבל": "harp",
    "חליל צד": "flute", "חלילית": "recorder", "קלרינט": "clarinet", "אבוב": "oboe",
    "בסון": "bassoon", "סקסופון": "saxophone", "חצוצרה": "trumpet", "קרן יער": "horn",
    "טרומבון": "trombone", "תופים": "percussion", "אחר": "",
}

KEY_EN = {
    "דו מז'ור": "C major", "סול מז'ור": "G major", "רה מז'ור": "D major", "לה מז'ור": "A major",
    "מי מז'ור": "E major", "פה מז'ור": "F major", "סי במול מז'ור": "B-flat major",
    "מי במול מז'ור": "E-flat major", "לה במול מז'ור": "A-flat major", "רה במול מז'ור": "D-flat major",
    "לה מינור": "A minor", "מי מינור": "E minor", "סי מינור": "B minor", "רה מינור": "D minor",
    "סול מינור": "G minor", "דו מינור": "C minor", "פה מינור": "F minor",
    "פה דיאז מינור": "F-sharp minor", "דו דיאז מינור": "C-sharp minor", "סול דיאז מינור": "G-sharp minor",
}


def _surname(composer_en):
    name = composer_en.split("(")[0].strip()
    return name.split()[-1] if name else ""


def composer_english(text):
    """שם מלחין לחיפוש: אם הוזן בעברית, מנסים להתאים למלחינים במאגר המקומי."""
    text = (text or "").strip()
    if not text:
        return ""
    if text.isascii():
        return text
    found = Counter(
        _surname(p["composer_en"]) for p in all_pieces()
        if p["composer_en"] and text.lower() in p["composer_he"].lower()
    )
    return found.most_common(1)[0][0] if found else ""


def search_terms(c):
    """(מלחין, כלי, סולם) באנגלית, כל אחד עשוי להיות ריק."""
    return (
        composer_english(c.get("composer")),
        INSTRUMENT_EN.get(c.get("instrument"), ""),
        KEY_EN.get(c.get("key") or "", ""),
    )


def site_search_url(domain, c):
    composer, instrument, key = search_terms(c)
    terms = " ".join(x for x in (composer, instrument, key) if x)
    query = f"site:{domain} {terms}".strip()
    return "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)


def _imslp_query(query, limit, timeout):
    params = urllib.parse.urlencode({
        "action": "query", "list": "search", "srsearch": query,
        "srlimit": limit, "format": "json",
    })
    req = urllib.request.Request(f"{IMSLP_API}?{params}", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data.get("query", {}).get("search", [])


def imslp_search(c, limit=15, timeout=8):
    """
    מחזיר רשימת {title, url} מ-IMSLP. מנסה קודם מלחין+כלי+סולם, ואם אין תוצאות מרפה את התנאים.
    זורק חריגה אם אין חיבור או שהאתר לא ענה.
    """
    composer, instrument, key = search_terms(c)
    attempts = []
    for parts in ((composer, instrument, key), (composer, instrument), (composer,), (instrument,)):
        q = " ".join(x for x in parts if x)
        if q and q not in attempts:
            attempts.append(q)
    for q in attempts:
        hits = _imslp_query(q, limit, timeout)
        if hits:
            return [
                {"title": h["title"],
                 "url": "https://imslp.org/wiki/" + urllib.parse.quote(h["title"].replace(" ", "_"), safe="(),_.'-")}
                for h in hits
            ]
    return []
