"""
ייבוא יצירות מקובץ (למנהל). ללא ממשק, כדי שיהיה קל לבדוק.

פורמט הקובץ (txt או csv), שורה לכל יצירה: שם היצירה, מלחין, קצב. הסדר חופשי חוץ מכך ששם היצירה
בא ראשון, והקצב מזוהה לפי שמו (Largo, Adagio, Andante, Moderato, Allegro, Vivace, Presto או התעתיק
בעברית). שדות מופרדים ב-Tab, ב-|, ב-; או במקף עם רווחים (למשל: Für Elise - Beethoven - Moderato).
אפשר גם "שם היצירה by מלחין" או "שם היצירה מאת מלחין". בקובץ csv אפשר שורת כותרות
(יצירה, מלחין, קצב / title, composer, tempo).

הכלי, הרמה, התקופה, הסולם והאורך נקבעים פעם אחת לכל הקובץ, במסך הייבוא.
"""
import csv
import io
import os
import re
from collections import Counter

from config import SONGS_PERIOD, TEMPOS
from search import all_pieces
<<<<<<< HEAD
from sources import INSTRUMENT_EN
=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1

_QUOTES = re.compile(r"[\"'׳’`״]")
_SPLIT = re.compile(r"\t|\s*\|\s*|\s*;\s*|\s+[-–—]\s+|\s*[–—]\s*")
_BY = re.compile(r"\s+(?:by|מאת)\s+", re.IGNORECASE)

_TITLE_HEADERS = {"title", "name", "piece", "שם", "שם היצירה", "יצירה"}
_COMPOSER_HEADERS = {"composer", "מלחין", "שם המלחין"}
_TEMPO_HEADERS = {"tempo", "קצב", "שם הקצב"}
<<<<<<< HEAD
_INSTRUMENT_HEADERS = {"instrument", "כלי", "כלי נגינה"}
=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1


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

=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1

def parse_tempo(text):
    """שם קצב (לטיני או עברי) -> השם התקני מ-config.TEMPOS, או None אם לא מזוהה."""
    text = re.sub(r"^\s*(?:קצב|tempo)\s*[:：]\s*", "", text or "", flags=re.IGNORECASE)
    return (_TEMPO_INDEX.get(_norm(text))
            or _TEMPO_INDEX.get(_norm(re.sub(r"\(.*?\)", "", text))))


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
    """אם זו שורת כותרות מחזיר {title: i, composer: i, tempo: i}, אחרת None."""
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
=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
    return m if "title" in m else None


def parse_file(path):
    """
<<<<<<< HEAD
    מחזיר (entries, skipped). כל entry: line, title, composer, tempo (שם תקני או None),
    instrument (שם תקני או None אם לא צוין בשורה), notes (רשימת הערות).
=======
    מחזיר (entries, skipped). כל entry: line, title, composer, tempo (שם תקני או None), notes (רשימת הערות).
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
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
                else:
                    rest.append(cell)
            rest = [c for c in rest if c]
            title = rest[0] if rest else ""
            composer = rest[1] if len(rest) > 1 else ""
            if len(rest) > 2:
                if not tempo_raw:
                    tempo_raw = rest[2]          # שדה שלישי שאינו קצב מוכר: מדווחים עליו כקצב לא מזוהה
                    rest = rest[:2] + rest[3:]
                if len(rest) > 2:
                    notes.append("עמודות עודפות לא נקלטו")
        if not title:
            skipped.append((line, "אין שם יצירה"))
            continue
        if not composer:
            parts = _BY.split(title, maxsplit=1)
            if len(parts) == 2 and parts[0].strip() and parts[1].strip():
                title, composer = parts[0].strip(), parts[1].strip()
        if not composer:
            notes.append("לא צוין מלחין")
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
    params: instrument (כלי ברירת מחדל לשורות שלא צוין בהן כלי), difficulty (1-5), period,
    origin (לשירים), key (או None), minutes (או None). מחזיר רשימת יצירות במבנה של המאגר.
=======
    params: instrument, difficulty (1-5), period, origin (לשירים), key (או None), minutes (או None).
    מחזיר רשימת יצירות במבנה של המאגר.
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
    """
    known = _known_composers()
    rows = []
    for e in entries:
        he, en = resolve_composer(e["composer"], known)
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
        })
    return rows
