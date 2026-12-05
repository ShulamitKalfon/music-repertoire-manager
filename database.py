"""שכבת הנתונים (SQLite). הקובץ music_app.db נוצר אוטומטית ליד התוכנית."""
import hashlib
import hmac
import json
import os
import secrets
import shutil
import sqlite3
from contextlib import contextmanager

from config import ADMIN_HASH, ADMIN_SALT, ADMIN_USERNAME, CONTENT_DIR, DB_PATH


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (role IN ('teacher', 'student')),
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS students (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    full_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS teachers (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    professional_name TEXT NOT NULL,
    email TEXT, phone TEXT,
    instruments TEXT NOT NULL,
    level_min INTEGER NOT NULL, level_max INTEGER NOT NULL,
    age_min INTEGER NOT NULL, age_max INTEGER NOT NULL,
    lesson_private INTEGER NOT NULL, lesson_group INTEGER NOT NULL,
    travels_to_student INTEGER NOT NULL,
    address TEXT NOT NULL, region TEXT,
    hourly_rate REAL NOT NULL, currency TEXT NOT NULL,
    notes TEXT,
    open_to_students INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS admin_accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL
);
-- יצירות שהמנהל הכניס (בנוסף למאגר ההתחלתי שב-catalog.py)
CREATE TABLE IF NOT EXISTS pieces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    composer_he TEXT NOT NULL DEFAULT '',
    composer_en TEXT NOT NULL DEFAULT '',
<<<<<<< HEAD
    period TEXT,
    song_origin TEXT,
    musical_key TEXT,
    minutes INTEGER,
    difficulty INTEGER,
    tempo TEXT,
    instruments TEXT NOT NULL DEFAULT '[]'
=======
    period TEXT NOT NULL,
    song_origin TEXT,
    musical_key TEXT,
    minutes INTEGER,
    difficulty INTEGER NOT NULL,
    tempo TEXT,
    instruments TEXT NOT NULL
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
);
-- מורים שהמנהל הוסיף ואינם רשומים לאפליקציה; מופיעים בחיפוש מורה של תלמידים
CREATE TABLE IF NOT EXISTS listed_teachers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    professional_name TEXT NOT NULL,
    email TEXT, phone TEXT,
    instruments TEXT NOT NULL,
    level_min INTEGER NOT NULL, level_max INTEGER NOT NULL,
    age_min INTEGER NOT NULL, age_max INTEGER NOT NULL,
    lesson_private INTEGER NOT NULL, lesson_group INTEGER NOT NULL,
    travels_to_student INTEGER NOT NULL,
    address TEXT NOT NULL, region TEXT,
    hourly_rate REAL NOT NULL, currency TEXT NOT NULL,
    notes TEXT,
    open_to_students INTEGER NOT NULL DEFAULT 1
);
-- תכנים להורדה למורים
CREATE TABLE IF NOT EXISTS contents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    file_name TEXT NOT NULL,
    stored_name TEXT NOT NULL,
    added_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def init_db():
    with db() as conn:
        # מיגרציה: גרסה קודמת שמרה רחוב/עיר/מדינה בנפרד. עכשיו יש שדה כתובת אחד.
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(teachers)")}
        old_rows = []
        if "city" in cols:
            old_rows = [dict(r) for r in conn.execute("SELECT * FROM teachers")]
            conn.execute("DROP TABLE teachers")
        conn.executescript(SCHEMA)
        for r in old_rows:
            r["address"] = ", ".join(x for x in (r.get("street"), r.get("city"), r.get("country")) if x)
            for f in ("street", "city", "country"):
                r.pop(f, None)
            names = list(r)
            conn.execute(
                f"INSERT INTO teachers ({', '.join(names)}) VALUES ({', '.join('?' * len(names))})",
                [r[n] for n in names])
        # "שירה" שונה ל"פיתוח קול"
        for row in conn.execute("SELECT user_id, instruments FROM teachers WHERE instruments LIKE '%שירה%'").fetchall():
            fixed = [("פיתוח קול" if i == "שירה" else i) for i in json.loads(row["instruments"])]
            conn.execute("UPDATE teachers SET instruments = ? WHERE user_id = ?",
                         (json.dumps(fixed, ensure_ascii=False), row["user_id"]))

        # מיגרציה 1: הרמות עברו מסולם 1-10 לסולם 1-5
        if conn.execute("PRAGMA user_version").fetchone()[0] < 1:
            conn.execute("UPDATE teachers SET level_min = (level_min + 1) / 2, level_max = (level_max + 1) / 2")
            conn.execute("PRAGMA user_version = 1")

<<<<<<< HEAD
        # מיגרציה 2: בטבלת היצירות רמה, תקופה וכלי הפכו לשדות רשות (בלי NOT NULL)
        if conn.execute("PRAGMA user_version").fetchone()[0] < 2:
            info = {r["name"]: r for r in conn.execute("PRAGMA table_info(pieces)")}
            if info["difficulty"]["notnull"] or info["period"]["notnull"]:
                conn.executescript("""
                    ALTER TABLE pieces RENAME TO pieces_old;
                    CREATE TABLE pieces (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        composer_he TEXT NOT NULL DEFAULT '',
                        composer_en TEXT NOT NULL DEFAULT '',
                        period TEXT, song_origin TEXT, musical_key TEXT, minutes INTEGER,
                        difficulty INTEGER, tempo TEXT,
                        instruments TEXT NOT NULL DEFAULT '[]'
                    );
                    INSERT INTO pieces SELECT id, title, composer_he, composer_en, period, song_origin,
                        musical_key, minutes, difficulty, tempo, instruments FROM pieces_old;
                    DROP TABLE pieces_old;
                """)
            conn.execute("PRAGMA user_version = 2")

=======
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        # יצירת חשבון המנהל בפעם הראשונה (הסיסמה נשמרת כגיבוב בלבד)
        if not conn.execute("SELECT 1 FROM admin_accounts").fetchone():
            conn.execute("INSERT INTO admin_accounts (username, password_hash, salt) VALUES (?,?,?)",
                         (ADMIN_USERNAME, ADMIN_HASH, ADMIN_SALT))


# ---------- סיסמאות ----------
def _hash(password, salt_hex):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 200_000
    ).hex()


def _insert_user(conn, username, password, role):
    if conn.execute("SELECT 1 FROM admin_accounts WHERE lower(username) = lower(?)", (username,)).fetchone():
        raise ValueError("שם המשתמש כבר תפוס, בחר שם אחר.")
    salt = secrets.token_hex(16)
    try:
        cur = conn.execute(
            "INSERT INTO users (username, role, password_hash, salt) VALUES (?,?,?,?)",
            (username, role, _hash(password, salt), salt),
        )
    except sqlite3.IntegrityError:
        raise ValueError("שם המשתמש כבר תפוס, בחר שם אחר.")
    return cur.lastrowid


def authenticate(username, password):
    with db() as conn:
        admin = conn.execute("SELECT * FROM admin_accounts WHERE username = ?", (username,)).fetchone()
        row = None if admin else conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if admin:
        if hmac.compare_digest(admin["password_hash"], _hash(password, admin["salt"])):
            return {"id": None, "username": admin["username"], "role": "admin"}
        return None
    if row and hmac.compare_digest(row["password_hash"], _hash(password, row["salt"])):
        return {"id": row["id"], "username": row["username"], "role": row["role"]}
    return None


# ---------- תלמידים ----------
def create_student_account(username, password, full_name):
    with db() as conn:
        uid = _insert_user(conn, username, password, "student")
        conn.execute("INSERT INTO students (user_id, full_name) VALUES (?,?)", (uid, full_name))
    return {"id": uid, "username": username, "role": "student"}


def get_student_name(user_id):
    with db() as conn:
        row = conn.execute("SELECT full_name FROM students WHERE user_id = ?", (user_id,)).fetchone()
    return row["full_name"] if row else ""


# ---------- מורים ----------
_TEACHER_FIELDS = [
    "professional_name", "email", "phone", "level_min", "level_max", "age_min", "age_max",
    "lesson_private", "lesson_group", "travels_to_student", "address",
    "region", "hourly_rate", "currency", "notes", "open_to_students",
]


def _teacher_values(p):
    return [p[f] for f in _TEACHER_FIELDS]


def create_teacher_account(username, password, profile):
    with db() as conn:
        uid = _insert_user(conn, username, password, "teacher")
        cols = ["user_id", "instruments"] + _TEACHER_FIELDS
        conn.execute(
            f"INSERT INTO teachers ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
            [uid, json.dumps(profile["instruments"], ensure_ascii=False)] + _teacher_values(profile),
        )
    return {"id": uid, "username": username, "role": "teacher"}


def update_teacher(user_id, profile):
    sets = ", ".join(f"{f} = ?" for f in ["instruments"] + _TEACHER_FIELDS)
    with db() as conn:
        conn.execute(
            f"UPDATE teachers SET {sets} WHERE user_id = ?",
            [json.dumps(profile["instruments"], ensure_ascii=False)] + _teacher_values(profile) + [user_id],
        )


def set_open_to_students(user_id, is_open):
    with db() as conn:
        conn.execute("UPDATE teachers SET open_to_students = ? WHERE user_id = ?", (int(is_open), user_id))


def _teacher_row_to_dict(row):
    d = dict(row)
    d["instruments"] = json.loads(d["instruments"])
    for f in ("lesson_private", "lesson_group", "travels_to_student", "open_to_students"):
        d[f] = bool(d[f])
    return d


def get_teacher(user_id):
    with db() as conn:
        row = conn.execute("SELECT * FROM teachers WHERE user_id = ?", (user_id,)).fetchone()
    return _teacher_row_to_dict(row) if row else None


def all_teachers():
    with db() as conn:
        rows = conn.execute("SELECT * FROM teachers").fetchall()
    return [_teacher_row_to_dict(r) for r in rows]


# ---------- מנהל ----------
def change_admin_password(username, old_password, new_password):
    with db() as conn:
        row = conn.execute("SELECT * FROM admin_accounts WHERE username = ?", (username,)).fetchone()
        if not row or not hmac.compare_digest(row["password_hash"], _hash(old_password, row["salt"])):
            raise ValueError("הסיסמה הנוכחית שגויה.")
        salt = secrets.token_hex(16)
        conn.execute("UPDATE admin_accounts SET password_hash = ?, salt = ? WHERE id = ?",
                     (_hash(new_password, salt), salt, row["id"]))


# ---------- פרופילים רשומים (לצפיית המנהל) ----------
def all_students():
    with db() as conn:
        rows = conn.execute(
            "SELECT u.id, u.username, s.full_name FROM users u JOIN students s ON s.user_id = u.id "
            "ORDER BY s.full_name").fetchall()
    return [dict(r) for r in rows]


def all_teacher_accounts():
    """מורים רשומים כולל שם המשתמש שלהם (ללא סיסמאות)."""
    with db() as conn:
        rows = conn.execute(
            "SELECT t.*, u.username FROM teachers t JOIN users u ON u.id = t.user_id "
            "ORDER BY t.professional_name").fetchall()
    return [_teacher_row_to_dict(r) for r in rows]


# ---------- מורים שאינם רשומים (מנוהלים ע"י המנהל) ----------
def _listed_row_to_dict(row):
    d = _teacher_row_to_dict(row)
    d["listed"] = True
    return d


def all_listed_teachers():
    with db() as conn:
        rows = conn.execute("SELECT * FROM listed_teachers ORDER BY professional_name").fetchall()
    return [_listed_row_to_dict(r) for r in rows]


def get_listed_teacher(teacher_id):
    with db() as conn:
        row = conn.execute("SELECT * FROM listed_teachers WHERE id = ?", (teacher_id,)).fetchone()
    return _listed_row_to_dict(row) if row else None


def add_listed_teacher(profile):
    cols = ["instruments"] + _TEACHER_FIELDS
    with db() as conn:
        conn.execute(
            f"INSERT INTO listed_teachers ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
            [json.dumps(profile["instruments"], ensure_ascii=False)] + _teacher_values(profile))


def update_listed_teacher(teacher_id, profile):
    sets = ", ".join(f"{f} = ?" for f in ["instruments"] + _TEACHER_FIELDS)
    with db() as conn:
        conn.execute(
            f"UPDATE listed_teachers SET {sets} WHERE id = ?",
            [json.dumps(profile["instruments"], ensure_ascii=False)] + _teacher_values(profile) + [teacher_id])


def delete_listed_teacher(teacher_id):
    with db() as conn:
        conn.execute("DELETE FROM listed_teachers WHERE id = ?", (teacher_id,))


def all_teachers_for_search():
    """מורים רשומים + מורים שהמנהל הוסיף. זה מה שתלמיד רואה בחיפוש מורה."""
    registered = [dict(t, listed=False) for t in all_teachers()]
    return registered + all_listed_teachers()


# ---------- מאגר יצירות ----------
def _piece_row_to_dict(row):
    d = dict(row)
    d["key"] = d.pop("musical_key")
    d["instruments"] = json.loads(d["instruments"])
    return d


def all_pieces():
    with db() as conn:
        rows = conn.execute("SELECT * FROM pieces ORDER BY id DESC").fetchall()
    return [_piece_row_to_dict(r) for r in rows]


def _same_composer(a, b):
    names_a = {n.casefold() for n in (a["composer_he"], a["composer_en"]) if n}
    names_b = {n.casefold() for n in (b["composer_he"], b["composer_en"]) if n}
    # יצירה ללא מלחין נחשבת זהה ליצירה באותו שם עם מלחין
    return not names_a or not names_b or bool(names_a & names_b)


<<<<<<< HEAD
def _compatible(old, new):
    """שני ערכים שאפשר לאחד: זהים, או שאחד מהם לא צוין."""
    return old is None or new is None or old == new


def add_pieces(rows):
    """
    מוסיף יצירות למאגר. רמה, תקופה, כלי, סולם ואורך הם רשות (None / רשימת כלים ריקה).
    יצירה זהה (שם, מלחין, ורמה ותקופה זהות או שאחת מהן לא צוינה) לא נכפלת: כלים ופרטים
    שחסרו ביצירה הקיימת מושלמים מהשורה החדשה.
    מחזיר {"added", "merged", "duplicates"}.
=======
def add_pieces(rows):
    """
    מוסיף יצירות למאגר. יצירה זהה (שם, מלחין, רמה, תקופה) לא נכפלת: אם הכלי חסר מוסיפים אותו
    לרשימת הכלים של היצירה הקיימת. מחזיר {"added", "merged", "duplicates"}.
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
    """
    stats = {"added": 0, "merged": 0, "duplicates": 0}
    with db() as conn:
        for p in rows:
            candidates = conn.execute(
<<<<<<< HEAD
                "SELECT * FROM pieces WHERE lower(title) = lower(?)", (p["title"],)).fetchall()
            match = next((_piece_row_to_dict(c) for c in candidates
                          if _same_composer(c, p)
                          and _compatible(c["difficulty"], p.get("difficulty"))
                          and _compatible(c["period"], p.get("period"))
                          and _compatible(c["song_origin"] or None, p.get("song_origin") or None)), None)
            if match:
                new = [i for i in p["instruments"] if i not in match["instruments"]]
                fill = {
                    "difficulty": match["difficulty"] if match["difficulty"] is not None else p.get("difficulty"),
                    "period": match["period"] or p.get("period"),
                    "song_origin": match["song_origin"] or p.get("song_origin"),
                    "musical_key": match["key"] or p.get("key"),
                    "minutes": match["minutes"] if match["minutes"] is not None else p.get("minutes"),
                    "tempo": match["tempo"] or p.get("tempo"),
                    "composer_he": match["composer_he"] or p["composer_he"],
                    "composer_en": match["composer_en"] or p["composer_en"],
                }
                current = {"difficulty": match["difficulty"], "period": match["period"],
                           "song_origin": match["song_origin"], "musical_key": match["key"],
                           "minutes": match["minutes"], "tempo": match["tempo"],
                           "composer_he": match["composer_he"], "composer_en": match["composer_en"]}
                if new or fill != current:
                    conn.execute(
                        "UPDATE pieces SET instruments = ?, difficulty = ?, period = ?, song_origin = ?, "
                        "musical_key = ?, minutes = ?, tempo = ?, composer_he = ?, composer_en = ? WHERE id = ?",
                        (json.dumps(match["instruments"] + new, ensure_ascii=False), fill["difficulty"],
                         fill["period"], fill["song_origin"], fill["musical_key"], fill["minutes"],
                         fill["tempo"], fill["composer_he"], fill["composer_en"], match["id"]))
                    stats["merged"] += 1
                else:
                    stats["duplicates"] += 1
=======
                "SELECT * FROM pieces WHERE difficulty = ? AND period = ? AND IFNULL(song_origin, '') = ?",
                (p["difficulty"], p["period"], p.get("song_origin") or "")).fetchall()
            match = next((_piece_row_to_dict(c) for c in candidates
                          if c["title"].casefold() == p["title"].casefold()
                          and _same_composer(c, p)), None)
            if match:
                new = [i for i in p["instruments"] if i not in match["instruments"]]
                tempo = match["tempo"] or p.get("tempo")
                he = match["composer_he"] or p["composer_he"]
                en = match["composer_en"] or p["composer_en"]
                if new or (tempo, he, en) != (match["tempo"], match["composer_he"], match["composer_en"]):
                    conn.execute("UPDATE pieces SET instruments = ?, tempo = ?, composer_he = ?, composer_en = ? WHERE id = ?",
                                 (json.dumps(match["instruments"] + new, ensure_ascii=False), tempo, he, en, match["id"]))
                stats["merged" if new else "duplicates"] += 1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
                continue
            conn.execute(
                "INSERT INTO pieces (title, composer_he, composer_en, period, song_origin, musical_key, "
                "minutes, difficulty, tempo, instruments) VALUES (?,?,?,?,?,?,?,?,?,?)",
<<<<<<< HEAD
                (p["title"], p["composer_he"], p["composer_en"], p.get("period"), p.get("song_origin"),
                 p.get("key"), p.get("minutes"), p.get("difficulty"), p.get("tempo"),
                 json.dumps(p.get("instruments") or [], ensure_ascii=False)))
=======
                (p["title"], p["composer_he"], p["composer_en"], p["period"], p.get("song_origin"),
                 p.get("key"), p.get("minutes"), p["difficulty"], p.get("tempo"),
                 json.dumps(p["instruments"], ensure_ascii=False)))
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
            stats["added"] += 1
    return stats


def delete_pieces(ids):
    ids = [int(i) for i in ids]
    if not ids:
        return
    with db() as conn:
        conn.execute(f"DELETE FROM pieces WHERE id IN ({', '.join('?' * len(ids))})", ids)


# ---------- תכנים להורדה ----------
def all_contents():
    with db() as conn:
        rows = conn.execute("SELECT * FROM contents ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def add_content(title, description, source_path):
    os.makedirs(CONTENT_DIR, exist_ok=True)
    file_name = os.path.basename(source_path)
    stored = f"{secrets.token_hex(8)}_{file_name}"
    shutil.copy2(source_path, os.path.join(CONTENT_DIR, stored))
    with db() as conn:
        conn.execute("INSERT INTO contents (title, description, file_name, stored_name) VALUES (?,?,?,?)",
                     (title, description, file_name, stored))


def content_file_path(content):
    return os.path.join(CONTENT_DIR, content["stored_name"])


def delete_content(content_id):
    with db() as conn:
        row = conn.execute("SELECT stored_name FROM contents WHERE id = ?", (content_id,)).fetchone()
        conn.execute("DELETE FROM contents WHERE id = ?", (content_id,))
    if row:
        try:
            os.remove(os.path.join(CONTENT_DIR, row["stored_name"]))
        except OSError:
            pass
