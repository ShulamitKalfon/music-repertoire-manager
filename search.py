"""לוגיקת החיפוש (ללא ממשק), כדי שיהיה קל לבדוק ולהרחיב."""
import re

import database
from catalog import CATALOG
from config import DURATION_TOLERANCE, LEVEL_TOLERANCE


def all_pieces():
    """המאגר ההתחלתי + יצירות שהמנהל הכניס."""
    return CATALOG + database.all_pieces()


def search_pieces(c, catalog=None):
    """
    c: instrument, difficulty, duration, key (או None), composer (טקסט חופשי או ""),
       period (או None), origin (או None; "לועזיים"/"ישראליים", רלוונטי לתקופה "שירים"), tempo (או None)
    """
    if catalog is None:
        catalog = all_pieces()
    results = []
    composer = c.get("composer", "").strip().lower()
    for p in catalog:
<<<<<<< HEAD
        # יצירה שהכלי, הרמה או התקופה שלה לא צוינו לא מסוננת לפי המאפיין הזה
        if p["instruments"] and c["instrument"] not in p["instruments"]:
            continue
        level_gap = 0 if p.get("difficulty") is None else abs(p["difficulty"] - c["difficulty"])
=======
        if c["instrument"] not in p["instruments"]:
            continue
        level_gap = abs(p["difficulty"] - c["difficulty"])
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        if level_gap > LEVEL_TOLERANCE:
            continue
        # יצירה שאורכה לא צוין לא מסוננת לפי אורך
        dur_gap = 0 if p.get("minutes") is None else abs(p["minutes"] - c["duration"])
        if dur_gap > DURATION_TOLERANCE:
            continue
<<<<<<< HEAD
        if c.get("key") and p.get("key") and p["key"] != c["key"]:
            continue
        if composer and composer not in ((p["composer_he"] or "") + " " + (p["composer_en"] or "")).lower():
            continue
        if c.get("period") and p.get("period") and p["period"] != c["period"]:
            continue
        if c.get("origin") and p.get("song_origin") and p["song_origin"] != c["origin"]:
=======
        if c.get("key") and p["key"] != c["key"]:
            continue
        if composer and composer not in ((p["composer_he"] or "") + " " + (p["composer_en"] or "")).lower():
            continue
        if c.get("period") and p["period"] != c["period"]:
            continue
        if c.get("origin") and p.get("song_origin") != c["origin"]:
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
            continue
        if c.get("tempo") and p.get("tempo") != c["tempo"]:
            continue
        results.append((level_gap, dur_gap, p["title"], p))
    results.sort(key=lambda r: r[:3])
    return [r[3] for r in results]


def _tokens(text):
    return [t for t in re.split(r"[\s,;]+", (text or "").lower()) if t]


def search_teachers(c, teachers):
    """
    c: instrument, level, age, mode ('to_teacher' / 'to_student' / None), region (או None),
       keywords (טקסט), prev_place (או None), prev_name (טקסט)
    """
    kw = _tokens(c.get("keywords"))
    prev = _tokens(c.get("prev_name")) + _tokens(c.get("prev_place"))
    scored = []
    for t in teachers:
        if not t["open_to_students"]:
            continue
        if c["instrument"] not in t["instruments"]:
            continue
        if not (t["level_min"] <= c["level"] <= t["level_max"]):
            continue
        if not (t["age_min"] <= c["age"] <= t["age_max"]):
            continue
        if c.get("mode") == "to_student" and not t["travels_to_student"]:
            continue
        if c.get("region") and t.get("region") != c["region"]:
            continue
        haystack = " ".join([
            t["professional_name"], t.get("notes") or "", t.get("address") or "",
            t.get("region") or "", " ".join(t["instruments"]),
        ]).lower()
        if kw and not any(k in haystack for k in kw):
            continue
        score = sum(1 for k in kw if k in haystack) + sum(1 for k in prev if k in haystack)
        scored.append((-score, t["professional_name"], t))
    scored.sort(key=lambda r: r[:2])
    return [r[2] for r in scored]
