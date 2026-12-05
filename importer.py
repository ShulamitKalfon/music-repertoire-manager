"""
ייבוא יצירות מקובץ (למנהל). ללא ממשק, כדי שיהיה קל לבדוק.

<<<<<<< HEAD
פורמט הקובץ (txt או csv), שורה לכל יצירה. שם היצירה בא ראשון. שאר המאפיינים כולם רשות, בכל סדר,
בעברית או באנגלית: מלחין, קצב (Largo...Presto), כלי, רמה, אורך, סולם, תקופה.
שדות מופרדים ב-Tab, ב-|, ב-; או במקף עם רווחים. למשל:
    Für Elise - Beethoven - Moderato - piano - רמה 3 - 3 דקות - לה מינור - קלאסי
    Badinerie - J.S. Bach - flute - level 4 - baroque
רמה ואורך בשורת טקסט מזוהים לפי מילת תווית (רמה / level, אורך / דקות / min / length).
אפשר גם "שם היצירה by מלחין" או "שם היצירה מאת מלחין". בקובץ csv אפשר שורת כותרות
(יצירה, מלחין, קצב, כלי, רמה, אורך, סולם, תקופה / title, composer, tempo, instrument, level, length, key, period),
ואז גם מספר פשוט בעמודת הרמה או האורך מזוהה.

מאפיין שלא נכתב בקובץ נלקח מערך ברירת המחדל שבמסך הייבוא; ואם גם שם לא נבחר, הוא נשאר ריק.
=======
פורמט הקובץ (txt או csv), שורה לכל יצירה: שם היצירה, מלחין, קצב. הסדר חופשי חוץ מכך ששם היצירה
בא ראשון, והקצב מזוהה לפי שמו (Largo, Adagio, Andante, Moderato, Allegro, Vivace, Presto או התעתיק
בעברית). שדות מופרדים ב-Tab, ב-|, ב-; או במקף עם רווחים (למשל: Für Elise - Beethoven - Moderato).
אפשר גם "שם היצירה by מלחין" או "שם היצירה מאת מלחין". בקובץ csv אפשר שורת כותרות
(יצירה, מלחין, קצב / title, composer, tempo).

הכלי, הרמה, התקופה, הסולם והאורך נקבעים פעם אחת לכל הקובץ, במסך הייבוא.
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
"""
import csv
import io
import os
import re
from collections import Counter

<<<<<<< HEAD
from config import KEYS, LEVEL_MAX, LEVEL_MIN, PERIODS, SONGS_PERIOD, TEMPOS
from search import all_pieces
from sources import INSTRUMENT_EN, KEY_EN
=======
from config import SONGS_PERIOD, TEMPOS
from search import all_pieces
<<<<<<< HEAD
from sources import INSTRUMENT_EN
=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72

_QUOTES = re.compile(r"[\"'׳’`״]")
_SPLIT = re.compile(r"\t|\s*\|\s*|\s*;\s*|\s+[-–—]\s+|\s*[–—]\s*")
_BY = re.compile(r"\s+(?:by|מאת)\s+", re.IGNORECASE)

_TITLE_HEADERS = {"title", "name", "piece", "שם", "שם היצירה", "יצירה"}
_COMPOSER_HEADERS = {"composer", "מלחין", "שם המלחין"}
_TEMPO_HEADERS = {"tempo", "קצב", "שם הקצב"}
<<<<<<< HEAD
_INSTRUMENT_HEADERS = {"instrument", "כלי", "כלי נגינה"}
_LEVEL_HEADERS = {"level", "difficulty", "רמה", "רמת קושי", "קושי"}
_LENGTH_HEADERS = {"length", "duration", "minutes", "אורך", "משך", "דקות", "אורך בדקות"}
_KEY_HEADERS = {"key", "scale", "סולם"}
_PERIOD_HEADERS = {"period", "era", "תקופה"}
=======
<<<<<<< HEAD
_INSTRUMENT_HEADERS = {"instrument", "כלי", "כלי נגינה"}
=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72


def _norm(text):
    return _QUOTES.sub("", text or "").strip().casefold()


def _tempo_index():
    index = {}
    for name, _desc in TEMPOS:
        m = re.match(r"(.+?)\s*\((.+)\)", name)
        for alias in (name, m.group(1), m.group(2)):
            index[_norm(alias)] = name
    return index


_TEMPO_INDEX = _tempo_index()

<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
# שמות כלים באנגלית ובעברית -> השם התקני. כינויים נוספים מוסיפים כאן.
_INSTRUMENT_INDEX = {_norm(en): he for he, en in INSTRUMENT_EN.items() if en}
_INSTRUMENT_INDEX.update({_norm(he): he for he in INSTRUMENT_EN if he != "אחר"})
_INSTRUMENT_INDEX.update({
    "sax": "סקסופון", "french horn": "קרן יער", "drums": "תופים", "drum": "תופים",
    "transverse flute": "חליל צד", "double-bass": "קונטרבס", "contrabass": "קונטרבס",
    "electric bass": "גיטרה בס", "bass": "גיטרה בס", "bassoon": "בסון",
})


def parse_instrument(text):
    """שם כלי (עברי או אנגלי) -> השם התקני מ-config.INSTRUMENTS, או None אם לא מזוהה."""
    return _INSTRUMENT_INDEX.get(_norm(text))

<<<<<<< HEAD
=======
=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72

def parse_tempo(text):
    """שם קצב (לטיני או עברי) -> השם התקני מ-config.TEMPOS, או None אם לא מזוהה."""
    text = re.sub(r"^\s*(?:קצב|tempo)\s*[:：]\s*", "", text or "", flags=re.IGNORECASE)
    return (_TEMPO_INDEX.get(_norm(text))
            or _TEMPO_INDEX.get(_norm(re.sub(r"\(.*?\)", "", text))))


<<<<<<< HEAD
def _prefix_re(*words):
    return r"^\s*(?:" + "|".join(words) + r")\s*[:：]?\s*"


# ---------- סולם ----------
def _norm_key(text):
    t = _norm(text).replace("♭", " flat ").replace("♯", " sharp ").replace("#", " sharp ").replace("-", " ")
    t = re.sub(r"\bmaj\b", "major", t)
    t = re.sub(r"\bmin\b", "minor", t)
    return re.sub(r"\s+", " ", t).strip()


_KEY_INDEX = {}
for _he in KEYS:
    _KEY_INDEX[_norm_key(_he)] = _he
    _KEY_INDEX[_norm_key(_he.replace("מז'ור", "מג'ור"))] = _he
    if _he in KEY_EN:
        _KEY_INDEX[_norm_key(KEY_EN[_he])] = _he


def parse_key(text):
    """שם סולם (עברי או אנגלי, למשל "A minor" או "לה מינור") -> השם התקני מ-config.KEYS, או None."""
    text = re.sub(_prefix_re("סולם", "key", "scale"), "", text or "", flags=re.IGNORECASE)
    return _KEY_INDEX.get(_norm_key(text))


# ---------- תקופה ----------
_PERIOD_INDEX = {_norm(p): p for p in PERIODS}
_PERIOD_INDEX.update({
    "baroque": "בארוק", "classical": "קלאסי", "classic": "קלאסי", "romantic": "רומנטי",
    "modern": "מודרני", "songs": "שירים", "song": "שירים", "israeli": "ישראלית",
    "pre classical": "טרום קלאסית", "pre-classical": "טרום קלאסית", "preclassical": "טרום קלאסית",
    "impressionist": "אימפרסיוניסטית או בת-זמננו", "impressionism": "אימפרסיוניסטית או בת-זמננו",
    "contemporary": "אימפרסיוניסטית או בת-זמננו", "20th century": "המאה 20-21",
    "20th-21st century": "המאה 20-21", "20th/21st century": "המאה 20-21",
    "אימפרסיוניסטית": "אימפרסיוניסטית או בת-זמננו", "בת-זמננו": "אימפרסיוניסטית או בת-זמננו",
    "בארוק": "בארוק", "ברוק": "בארוק",
})


def parse_period(text):
    """שם תקופה (עברי או אנגלי) -> השם התקני מ-config.PERIODS, או None."""
    text = re.sub(_prefix_re("תקופה", "period", "era"), "", text or "", flags=re.IGNORECASE)
    return _PERIOD_INDEX.get(_norm(text))


# ---------- רמה ואורך ----------
_LEVEL_LABEL = re.compile(_prefix_re("רמת קושי", "רמה", "קושי", "level", "difficulty") + r"(\d+)\s*(?:/\s*5)?\s*$",
                          re.IGNORECASE)
_LENGTH_LABEL = re.compile(_prefix_re("אורך", "משך", "length", "duration") + r"(\d+)\s*"
                           r"(?:דקות|דקה|דק|minutes?|mins?|m)?\s*$", re.IGNORECASE)
_LENGTH_UNIT = re.compile(r"^\s*(\d+)\s*(?:דקות|דקה|דק|minutes?|mins?)\s*$", re.IGNORECASE)


def parse_level(text, bare=False):
    """רמה 1-5: "רמה 3" / "level 3" (או מספר בלבד אם bare=True) -> int, או None אם לא מזוהה/מחוץ לטווח."""
    t = (text or "").strip()
    m = _LEVEL_LABEL.match(t) or (re.match(r"^(\d+)$", t) if bare else None)
    if not m:
        return None
    n = int(m.group(1))
    return n if LEVEL_MIN <= n <= LEVEL_MAX else None


def parse_length(text, bare=False):
    """אורך בדקות: "3 דקות" / "length 3" / "3 min" (או מספר בלבד אם bare=True) -> int, או None."""
    t = (text or "").strip()
    m = _LENGTH_LABEL.match(t) or _LENGTH_UNIT.match(t) or (re.match(r"^(\d+)$", t) if bare else None)
    if not m:
        return None
    n = int(m.group(1))
    return n if n >= 1 else None


=======
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
def read_file_text(path):
    raw = open(path, "rb").read()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1255", errors="replace")   # קידוד עברי נפוץ בקבצי Windows/Excel ישנים


def _rows_from_text(text, path):
    """[(מספר שורה, [תאים])]."""
    if os.path.splitext(path)[1].lower() == ".csv":
        first = text.split("\n", 1)[0]
        delim = "\t" if "\t" in first else (";" if first.count(";") > first.count(",") else ",")
        reader = csv.reader(io.StringIO(text), delimiter=delim)
        return [(reader.line_num, [c.strip() for c in row]) for row in reader if any(c.strip() for c in row)]
    rows = []
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if line and not line.startswith("#"):
            rows.append((n, [c.strip() for c in _SPLIT.split(line)]))
    return rows


def _header_map(cells):
<<<<<<< HEAD
    """אם זו שורת כותרות מחזיר {title: i, composer: i, tempo: i, instrument: i, level: i, ...}, אחרת None."""
=======
    """אם זו שורת כותרות מחזיר {title: i, composer: i, tempo: i}, אחרת None."""
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
    norm = [_norm(c) for c in cells]
    m = {}
    for i, c in enumerate(norm):
        if c in _TITLE_HEADERS:
            m.setdefault("title", i)
        elif c in _COMPOSER_HEADERS:
            m.setdefault("composer", i)
        elif c in _TEMPO_HEADERS:
            m.setdefault("tempo", i)
<<<<<<< HEAD
        elif c in _INSTRUMENT_HEADERS:
            m.setdefault("instrument", i)
        elif c in _LEVEL_HEADERS:
            m.setdefault("level", i)
        elif c in _LENGTH_HEADERS:
            m.setdefault("length", i)
        elif c in _KEY_HEADERS:
            m.setdefault("key", i)
        elif c in _PERIOD_HEADERS:
            m.setdefault("period", i)
=======
<<<<<<< HEAD
        elif c in _INSTRUMENT_HEADERS:
            m.setdefault("instrument", i)
=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
    return m if "title" in m else None


def parse_file(path):
    """
<<<<<<< HEAD
    מחזיר (entries, skipped). כל entry: line, title, composer, notes (רשימת הערות), ואת המאפיינים
    tempo, instrument, difficulty, minutes, key, period - כל אחד שם תקני/מספר, או None אם לא צוין בשורה.
=======
<<<<<<< HEAD
    מחזיר (entries, skipped). כל entry: line, title, composer, tempo (שם תקני או None),
    instrument (שם תקני או None אם לא צוין בשורה), notes (רשימת הערות).
=======
    מחזיר (entries, skipped). כל entry: line, title, composer, tempo (שם תקני או None), notes (רשימת הערות).
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
    skipped: [(מספר שורה, סיבה)].
    """
    rows = _rows_from_text(read_file_text(path), path)
    header = _header_map(rows[0][1]) if rows else None
    if header:
        rows = rows[1:]
    entries, skipped = [], []
    for line, cells in rows:
        notes = []
<<<<<<< HEAD
        e = {"tempo": None, "instrument": None, "difficulty": None, "minutes": None, "key": None, "period": None}
        if header:
            get = lambda k: cells[header[k]] if k in header and header[k] < len(cells) else ""
            title, composer = get("title"), get("composer")
            raw = {k: get(k) for k in ("tempo", "instrument", "level", "length", "key", "period")}
            e["tempo"] = parse_tempo(raw["tempo"]) if raw["tempo"] else None
            e["instrument"] = parse_instrument(raw["instrument"]) if raw["instrument"] else None
            e["difficulty"] = parse_level(raw["level"], bare=True) if raw["level"] else None
            e["minutes"] = parse_length(raw["length"], bare=True) if raw["length"] else None
            e["key"] = parse_key(raw["key"]) if raw["key"] else None
            e["period"] = parse_period(raw["period"]) if raw["period"] else None
            for field, label, raw_key in (("tempo", "קצב", "tempo"), ("instrument", "כלי", "instrument"),
                                          ("difficulty", "רמה", "level"), ("minutes", "אורך", "length"),
                                          ("key", "סולם", "key"), ("period", "תקופה", "period")):
                if raw[raw_key] and e[field] is None:
                    notes.append(f"{label} לא מזוהה: {raw[raw_key]}")
        else:
            rest = []
            for i, cell in enumerate(cells):
                if i == 0:
                    rest.append(cell)               # התא הראשון הוא שם היצירה
                    continue
                if e["tempo"] is None and parse_tempo(cell):
                    e["tempo"] = parse_tempo(cell)
                elif e["instrument"] is None and parse_instrument(cell):
                    e["instrument"] = parse_instrument(cell)
                elif e["difficulty"] is None and parse_level(cell):
                    e["difficulty"] = parse_level(cell)
                elif e["minutes"] is None and parse_length(cell):
                    e["minutes"] = parse_length(cell)
                elif e["key"] is None and parse_key(cell):
                    e["key"] = parse_key(cell)
                elif e["period"] is None and parse_period(cell):
                    e["period"] = parse_period(cell)
=======
<<<<<<< HEAD
        instrument, instrument_raw = None, ""
        if header:
            get = lambda k: cells[header[k]] if k in header and header[k] < len(cells) else ""
            title, composer, tempo_raw = get("title"), get("composer"), get("tempo")
            instrument_raw = get("instrument")
            instrument = parse_instrument(instrument_raw) if instrument_raw else None
        else:
            tempo_raw = ""
            rest = []
            for i, cell in enumerate(cells):
                if not tempo_raw and parse_tempo(cell):
                    tempo_raw = cell
                elif i > 0 and not instrument and parse_instrument(cell):   # התא הראשון הוא שם היצירה
                    instrument = parse_instrument(cell)
=======
        if header:
            get = lambda k: cells[header[k]] if k in header and header[k] < len(cells) else ""
            title, composer, tempo_raw = get("title"), get("composer"), get("tempo")
        else:
            tempo_raw = ""
            rest = []
            for cell in cells:
                if not tempo_raw and parse_tempo(cell):
                    tempo_raw = cell
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
                else:
                    rest.append(cell)
            rest = [c for c in rest if c]
            title = rest[0] if rest else ""
            composer = rest[1] if len(rest) > 1 else ""
<<<<<<< HEAD
            for extra in rest[2:]:
                notes.append(f"שדה לא מזוהה (לא נקלט): {extra}")
=======
            if len(rest) > 2:
                if not tempo_raw:
                    tempo_raw = rest[2]          # שדה שלישי שאינו קצב מוכר: מדווחים עליו כקצב לא מזוהה
                    rest = rest[:2] + rest[3:]
                if len(rest) > 2:
                    notes.append("עמודות עודפות לא נקלטו")
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        if not title:
            skipped.append((line, "אין שם יצירה"))
            continue
        if not composer:
            parts = _BY.split(title, maxsplit=1)
            if len(parts) == 2 and parts[0].strip() and parts[1].strip():
                title, composer = parts[0].strip(), parts[1].strip()
        if not composer:
            notes.append("לא צוין מלחין")
<<<<<<< HEAD
        entries.append({"line": line, "title": title, "composer": composer, **e, "notes": notes})
=======
        tempo = parse_tempo(tempo_raw) if tempo_raw else None
        if tempo_raw and not tempo:
            notes.append(f"קצב לא מזוהה: {tempo_raw}")
<<<<<<< HEAD
        if instrument_raw and not instrument:
            notes.append(f"כלי לא מזוהה: {instrument_raw} (ייעשה שימוש בכלי שנבחר בטופס)")
        entries.append({"line": line, "title": title, "composer": composer, "tempo": tempo,
                        "instrument": instrument, "notes": notes})
=======
        entries.append({"line": line, "title": title, "composer": composer, "tempo": tempo, "notes": notes})
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
    return entries, skipped


def _known_composers():
    return {(p["composer_he"], p["composer_en"]) for p in all_pieces()
            if p["composer_he"] and p["composer_en"]}


def resolve_composer(text, known):
    """
    מחזיר (שם בעברית, שם באנגלית). אם המלחין מוכר מהמאגר (לפי שם מלא או שם משפחה) משלימים את
    השם בשפה השנייה, אחרת שומרים את מה שהוזן בשפה שבה הוזן.
    """
    text = (text or "").strip()
    if not text:
        return "", ""
    words = _norm(text).split()
    hits = Counter()
    if sum(len(w) for w in words) >= 3:
        for he, en in known:
            for name in (he, en):
                name_words = _norm(name).split()
                if _norm(name) == _norm(text) or all(w in name_words for w in words):
                    hits[(he, en)] += 1
    if hits:
        return hits.most_common(1)[0][0]
    return ("", text) if text.isascii() else (text, "")


def build_rows(entries, params):
    """
<<<<<<< HEAD
    params (הכול רשות; ערך שחסר בשורה נלקח מכאן, ואם גם כאן חסר הוא נשאר ריק):
    instrument, difficulty (1-5), period, origin (לשירים), key, minutes.
    מחזיר רשימת יצירות במבנה של המאגר.
=======
<<<<<<< HEAD
    params: instrument (כלי ברירת מחדל לשורות שלא צוין בהן כלי), difficulty (1-5), period,
    origin (לשירים), key (או None), minutes (או None). מחזיר רשימת יצירות במבנה של המאגר.
=======
    params: instrument, difficulty (1-5), period, origin (לשירים), key (או None), minutes (או None).
    מחזיר רשימת יצירות במבנה של המאגר.
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
    """
    known = _known_composers()
    rows = []
    for e in entries:
        he, en = resolve_composer(e["composer"], known)
<<<<<<< HEAD
        instrument = e.get("instrument") or params.get("instrument")
        period = e.get("period") or params.get("period")
        rows.append({
            "title": e["title"], "composer_he": he, "composer_en": en,
            "period": period,
            "song_origin": params.get("origin") if period == SONGS_PERIOD else None,
            "key": e.get("key") or params.get("key"),
            "minutes": e.get("minutes") or params.get("minutes"),
            "difficulty": e.get("difficulty") or params.get("difficulty"),
            "tempo": e["tempo"],
            "instruments": [instrument] if instrument else [],
=======
        rows.append({
            "title": e["title"], "composer_he": he, "composer_en": en,
            "period": params["period"],
            "song_origin": params.get("origin") if params["period"] == SONGS_PERIOD else None,
            "key": params.get("key"), "minutes": params.get("minutes"),
            "difficulty": params["difficulty"], "tempo": e["tempo"],
<<<<<<< HEAD
            "instruments": [e.get("instrument") or params["instrument"]],
=======
            "instruments": [params["instrument"]],
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        })
    return rows
