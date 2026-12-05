"""מסך המנהל למאגר היצירות: ייבוא מקובץ וניהול היצירות שהוכנסו."""
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import database
import importer
from catalog import CATALOG
<<<<<<< HEAD
from config import INSTRUMENTS, KEYS, PERIODS, SONG_ORIGINS, SONGS_PERIOD
=======
<<<<<<< HEAD
from config import INSTRUMENTS, PERIODS, SONG_ORIGINS, SONGS_PERIOD
=======
from config import INSTRUMENTS, KEYS, PERIODS, SONG_ORIGINS, SONGS_PERIOD
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
from ui.admin_screens import _note, make_tree
from ui.common import ScrollFrame, combo, entry, form_row, level_choices, level_from_choice, section, title

NOT_SET = "לא צוין"


class AdminPiecesScreen(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.entries = []
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "מאגר היצירות").pack(pady=(6, 8), fill="x")

        section(body, "ייבוא יצירות מקובץ").pack(fill="x", pady=(0, 4))
<<<<<<< HEAD
        _note(body, "כל שורה בקובץ (txt או csv) היא יצירה. שם היצירה הוא חובה; כל השאר רשות: מלחין, קצב, כלי, רמה, "
                    "אורך, סולם ותקופה, בעברית או באנגלית ובכל סדר, מופרדים ב-| או ; או במקף עם רווחים. למשל: "
                    "Für Elise - Beethoven - Moderato - piano - רמה 3 - 3 דקות - A minor - קלאסי. "
                    "אפשר גם csv עם שורת כותרות (יצירה, מלחין, קצב, כלי, רמה, אורך, סולם, תקופה). "
                    "מה שלא כתוב בקובץ נלקח מהשדות שלמטה, ואם גם הם ריקים הוא נשאר לא מוגדר. אין חובה למלא אף שדה.")
=======
        _note(body, "בחרו את פרטי החיפוש שהיצירות שבקובץ מתאימות להם (כלי, רמה, תקופה...), ואז קובץ txt או csv. "
                    "כל שורה בקובץ היא יצירה: שם היצירה, שם המלחין והקצב, מופרדים ב-| או ; או במקף עם רווחים, "
                    "למשל: Für Elise - Beethoven - Moderato. השם והקצב נקלטים אוטומטית למאגר. "
                    "אפשר גם csv עם כותרות (יצירה, מלחין, קצב).")
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72

        form = ttk.Frame(body)
        form.pack(fill="x")
        self.instrument, self.level = tk.StringVar(), tk.StringVar()
        self.period, self.origin = tk.StringVar(), tk.StringVar()
<<<<<<< HEAD
        self.minutes, self.key = tk.StringVar(), tk.StringVar()
        # האפשרות הריקה בראש כל רשימה מאפשרת לחזור ל"לא מוגדר"
        form_row(form, 0, "כלי נגינה (רשות; לשורות שלא צוין בהן כלי)", combo(form, [""] + INSTRUMENTS, self.instrument))
        form_row(form, 1, "רמה 1 עד 5 (רשות)", combo(form, [""] + level_choices(), self.level, 8))
        period_cb = combo(form, [""] + PERIODS, self.period)
        form_row(form, 2, "תקופה (רשות)", period_cb)
        self.origin_row = ttk.Frame(form)
        self.origin_row.grid(row=3, column=0, columnspan=2, sticky="ew")
        form_row(self.origin_row, 0, "שירים (רשות)", combo(self.origin_row, [""] + SONG_ORIGINS, self.origin))
        self.origin_row.grid_remove()
        period_cb.bind("<<ComboboxSelected>>", self.toggle_origin)
        form_row(form, 4, "סולם (רשות)", combo(form, [""] + KEYS, self.key))
        form_row(form, 5, "אורך בדקות (רשות)", entry(form, self.minutes, 8))
=======
<<<<<<< HEAD
        self.minutes = tk.StringVar()
        form_row(form, 0, "כלי נגינה (לשורות שלא צוין בהן כלי בקובץ)", combo(form, INSTRUMENTS, self.instrument))
=======
        self.key, self.minutes = tk.StringVar(value=NOT_SET), tk.StringVar()
        form_row(form, 0, "כלי נגינה", combo(form, INSTRUMENTS, self.instrument))
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
        form_row(form, 1, "רמה (1 עד 5)", combo(form, level_choices(), self.level, 8))
        period_cb = combo(form, PERIODS, self.period)
        form_row(form, 2, "תקופה", period_cb)
        self.origin_row = ttk.Frame(form)
        self.origin_row.grid(row=3, column=0, columnspan=2, sticky="ew")
        form_row(self.origin_row, 0, "שירים", combo(self.origin_row, SONG_ORIGINS, self.origin))
        self.origin_row.grid_remove()
        period_cb.bind("<<ComboboxSelected>>", self.toggle_origin)
<<<<<<< HEAD
=======
        form_row(form, 4, "סולם (אם ידוע)", combo(form, [NOT_SET] + KEYS, self.key))
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
        form_row(form, 5, "אורך בדקות (אם ידוע)", entry(form, self.minutes, 8))
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72

        ttk.Button(body, text="בחירת קובץ...", style="Big.TButton", command=self.choose_file).pack(pady=(14, 4))
        self.file_label = ttk.Label(body, text="", style="Hint.TLabel", anchor="center")
        self.file_label.pack(fill="x")
        self.preview = ttk.Frame(body)
        self.preview.pack(fill="x")

        section(body, "יצירות שהוכנסו למאגר").pack(fill="x", pady=(22, 4))
        _note(body, f"בנוסף יש מאגר התחלתי של {len(CATALOG)} יצירות שמובנה בתוכנה. "
                    "כאן מוצגות רק היצירות שהוכנסו דרך הניהול.")
        cols = ("tempo", "period", "level", "instruments", "composer", "title")
        self.tree_frame, self.tree = make_tree(
            body, cols,
            {"tempo": "קצב", "period": "תקופה", "level": "רמה", "instruments": "כלים",
             "composer": "מלחין", "title": "יצירה"},
            {"tempo": 90, "period": 120, "level": 45, "instruments": 140, "composer": 170, "title": 230},
            height=10, selectmode="extended")
        self.tree_frame.pack(fill="x", pady=4)
        self.ids = {}
        self.refresh_list()
        ttk.Button(body, text="מחיקת היצירות הנבחרות", command=self.delete_selected).pack(pady=6)
        ttk.Button(body, text="חזרה", command=app.go_home).pack(pady=(10, 20))

    # ---------- טופס ----------
    def toggle_origin(self, _event=None):
        if self.period.get() == SONGS_PERIOD:
            self.origin_row.grid()
        else:
            self.origin.set("")
            self.origin_row.grid_remove()

    def _collect(self):
<<<<<<< HEAD
        """ערכי ברירת המחדל מהטופס (כולם רשות; ריק = None), או ValueError עם הודעה בעברית."""
=======
        """פרמטרי הייבוא מהטופס, או ValueError עם הודעה בעברית."""
<<<<<<< HEAD
=======
        if not self.instrument.get():
            raise ValueError("יש לבחור כלי נגינה.")
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
        if not self.level.get():
            raise ValueError("יש לבחור רמה.")
        if not self.period.get():
            raise ValueError("יש לבחור תקופה.")
        if self.period.get() == SONGS_PERIOD and not self.origin.get():
            raise ValueError("יש לבחור שירים לועזיים או ישראליים.")
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        minutes = None
        if self.minutes.get().strip():
            try:
                minutes = int(self.minutes.get())
                if minutes < 1:
                    raise ValueError
            except ValueError:
                raise ValueError("אורך היצירה חייב להיות מספר שלם חיובי (או ריק).")
        return {
<<<<<<< HEAD
            "instrument": self.instrument.get() or None, "difficulty": level_from_choice(self.level.get()),
            "period": self.period.get() or None, "origin": self.origin.get() or None,
            "key": self.key.get() or None, "minutes": minutes,
=======
<<<<<<< HEAD
            "instrument": self.instrument.get() or None, "difficulty": level_from_choice(self.level.get()),
            "period": self.period.get(), "origin": self.origin.get() or None,
            "key": None, "minutes": minutes,
=======
            "instrument": self.instrument.get(), "difficulty": level_from_choice(self.level.get()),
            "period": self.period.get(), "origin": self.origin.get() or None,
            "key": None if self.key.get() == NOT_SET else self.key.get(), "minutes": minutes,
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        }

    # ---------- קובץ ותצוגה מקדימה ----------
    def choose_file(self):
        path = filedialog.askopenfilename(
            title="בחירת קובץ יצירות",
            filetypes=[("קובצי טקסט / CSV", "*.txt *.csv"), ("כל הקבצים", "*.*")])
        if not path:
            return
        try:
            self.entries, skipped = importer.parse_file(path)
        except (OSError, UnicodeError, ValueError) as e:
            messagebox.showerror("שגיאה", f"לא ניתן היה לקרוא את הקובץ: {e}")
            return
        self.file_label.config(text=os.path.basename(path))
        for child in self.preview.winfo_children():
            child.destroy()
        if not self.entries:
            _note(self.preview, "לא נמצאו יצירות בקובץ.")
            return
        section(self.preview, f"תצוגה מקדימה: {len(self.entries)} יצירות").pack(fill="x", pady=(12, 4))
<<<<<<< HEAD
        cols = ("note", "period", "key", "minutes", "level", "instrument", "tempo", "composer", "title", "line")
        frame, tree = make_tree(
            self.preview, cols,
            {"note": "הערה", "period": "תקופה", "key": "סולם", "minutes": "דקות", "level": "רמה", "instrument": "כלי",
             "tempo": "קצב", "composer": "מלחין", "title": "יצירה", "line": "שורה"},
            {"note": 150, "period": 90, "key": 90, "minutes": 45, "level": 40, "instrument": 80,
             "tempo": 80, "composer": 140, "title": 200, "line": 40},
            height=min(len(self.entries), 10))
        for e in self.entries:
            tree.insert("", "end", values=(
                "; ".join(e["notes"]), e["period"] or "-", e["key"] or "-", e["minutes"] or "-",
                e["difficulty"] or "-", e["instrument"] or "-", e["tempo"].split(" ")[0] if e["tempo"] else "-",
=======
<<<<<<< HEAD
        cols = ("note", "instrument", "tempo", "composer", "title", "line")
        frame, tree = make_tree(
            self.preview, cols,
            {"note": "הערה", "instrument": "כלי", "tempo": "קצב", "composer": "מלחין", "title": "יצירה", "line": "שורה"},
            {"note": 170, "instrument": 90, "tempo": 90, "composer": 170, "title": 230, "line": 45},
            height=min(len(self.entries), 10))
        for e in self.entries:
            tree.insert("", "end", values=(
                "; ".join(e["notes"]), e["instrument"] or "(מהטופס)", e["tempo"].split(" ")[0] if e["tempo"] else "-",
=======
        cols = ("note", "tempo", "composer", "title", "line")
        frame, tree = make_tree(
            self.preview, cols,
            {"note": "הערה", "tempo": "קצב", "composer": "מלחין", "title": "יצירה", "line": "שורה"},
            {"note": 190, "tempo": 110, "composer": 190, "title": 250, "line": 50},
            height=min(len(self.entries), 10))
        for e in self.entries:
            tree.insert("", "end", values=(
                "; ".join(e["notes"]), e["tempo"].split(" ")[0] if e["tempo"] else "-",
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
                e["composer"] or "-", e["title"], e["line"]))
        frame.pack(fill="x", pady=4)
        if skipped:
            _note(self.preview, "שורות שדולגו: " + "; ".join(f"שורה {n} ({why})" for n, why in skipped[:10]))
        ttk.Button(self.preview, text="הכנסה למאגר", style="Big.TButton",
                   command=self.do_import).pack(pady=(10, 0))

    def do_import(self):
        try:
            params = self._collect()
        except ValueError as e:
            messagebox.showwarning("חסר מידע", str(e))
            return
<<<<<<< HEAD
=======
<<<<<<< HEAD
        if not params["instrument"] and any(not e["instrument"] for e in self.entries):
            messagebox.showwarning("חסר מידע", "בחלק מהשורות לא צוין כלי. יש לבחור כלי נגינה בטופס.")
            return
=======
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        stats = database.add_pieces(importer.build_rows(self.entries, params))
        messagebox.showinfo(
            "בוצע",
            f"נוספו {stats['added']} יצירות חדשות.\n"
<<<<<<< HEAD
            f"יצירות קיימות שהושלמו בפרטים חדשים (כלי, רמה וכו'): {stats['merged']}.\n"
=======
            f"הכלי נוסף ליצירות קיימות: {stats['merged']}.\n"
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
            f"יצירות שכבר היו במאגר ודולגו: {stats['duplicates']}.")
        self.entries = []
        self.app.show(AdminPiecesScreen)

    # ---------- רשימת היצירות במאגר ----------
    def refresh_list(self):
        self.tree.delete(*self.tree.get_children())
        self.ids = {}
        for p in database.all_pieces():
<<<<<<< HEAD
            period = (p["period"] or "-") + (f" ({p['song_origin']})" if p.get("song_origin") else "")
            iid = self.tree.insert("", "end", values=(
                p["tempo"].split(" ")[0] if p["tempo"] else "-", period,
                "-" if p["difficulty"] is None else p["difficulty"],
                ", ".join(p["instruments"]) or "-", p["composer_he"] or p["composer_en"] or "-", p["title"]))
=======
            period = p["period"] + (f" ({p['song_origin']})" if p.get("song_origin") else "")
            iid = self.tree.insert("", "end", values=(
                p["tempo"].split(" ")[0] if p["tempo"] else "-", period, p["difficulty"],
                ", ".join(p["instruments"]), p["composer_he"] or p["composer_en"] or "-", p["title"]))
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
            self.ids[iid] = p["id"]

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("חסר מידע", "יש לבחור יצירות מהרשימה.")
            return
        if messagebox.askyesno("מחיקה", f"למחוק {len(sel)} יצירות מהמאגר?"):
            database.delete_pieces([self.ids[i] for i in sel])
            self.refresh_list()
