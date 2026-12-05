"""מסכי התלמיד: תפריט, חיפוש יצירה וחיפוש מורה."""
import threading
import time
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

import database
<<<<<<< HEAD
from config import (ANY, INSTRUMENTS, LEARNING_PLACES, PERIODS, REGIONS, SONG_ORIGINS,
=======
<<<<<<< HEAD
from config import (ANY, INSTRUMENTS, LEARNING_PLACES, PERIODS, REGIONS, SONG_ORIGINS,
=======
from config import (ANY, INSTRUMENTS, KEYS, LEARNING_PLACES, PERIODS, REGIONS, SONG_ORIGINS,
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
                    SONGS_PERIOD, TEACHING_SUBJECTS, TEMPOS)
from search import all_pieces, search_pieces, search_teachers
from sources import SITES, imslp_search, site_search_url
from ui.common import (ScrollFrame, combo, entry, form_row, format_teacher, level_choices,
                       level_from_choice, section, spin, title)

TEMPO_CHOICES = [ANY] + [f"{name} - {desc}" for name, desc in TEMPOS]


class StudentHome(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=40)
        name = database.get_student_name(app.user["id"])
        title(self, "האזור האישי").pack(pady=(30, 4), fill="x")
        ttk.Label(self, text=f"שלום, {name}", anchor="center").pack(fill="x", pady=(0, 24))
        ttk.Button(self, text="חיפוש יצירה מוזיקלית", style="Big.TButton", width=28,
                   command=lambda: app.show(PieceSearchScreen)).pack(pady=8)
        ttk.Button(self, text="חיפוש מורה", style="Big.TButton", width=28,
                   command=lambda: app.show(TeacherSearchScreen)).pack(pady=8)
        ttk.Button(self, text="התנתקות", command=app.logout).pack(pady=(24, 0))


class PieceSearchScreen(ttk.Frame):
    """חיפוש יצירה. פתוח לכל משתמש רשום (תלמיד או מורה)."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._alive = True
        self._imslp = None
        self.bind("<Destroy>", self._on_destroy)
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "חיפוש יצירה מוזיקלית").pack(pady=(6, 14), fill="x")

        form = ttk.Frame(body)
        form.pack(fill="x")
        self.instrument = tk.StringVar()
        self.years = tk.StringVar(value="1")
<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
        self.key = tk.StringVar(value=ANY)
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        self.duration = tk.StringVar(value="3")
        self.difficulty = tk.StringVar()
        self.composer = tk.StringVar()
        self.period = tk.StringVar(value=ANY)
        self.origin = tk.StringVar(value=ANY)
        self.tempo = tk.StringVar(value=ANY)

        form_row(form, 0, "כלי נגינה", combo(form, INSTRUMENTS, self.instrument))
        form_row(form, 1, "מספר שנות נגינה", spin(form, self.years, 0, 80))
<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
        form_row(form, 2, "סולם רצוי", combo(form, [ANY] + KEYS, self.key))
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
        form_row(form, 3, "אורך היצירה (בדקות נגינה)", spin(form, self.duration, 1, 60))

        form_row(form, 4, "רמת קושי (1 עד 5)", combo(form, level_choices(), self.difficulty, 8))
        form_row(form, 5, "מלחין (אפשר בעברית או באנגלית)", entry(form, self.composer))

        period_cb = combo(form, [ANY] + PERIODS, self.period)
        form_row(form, 6, "תקופה", period_cb)
        # מקור השירים מוצג רק כשנבחרה התקופה "שירים"
        self.origin_row = ttk.Frame(form)
        self.origin_row.grid(row=7, column=0, columnspan=2, sticky="ew")
        form_row(self.origin_row, 0, "שירים", combo(self.origin_row, [ANY] + SONG_ORIGINS, self.origin))
        self.origin_row.grid_remove()
        period_cb.bind("<<ComboboxSelected>>", self.toggle_origin)

        form_row(form, 8, "סגנון (קצב)", combo(form, TEMPO_CHOICES, self.tempo, 40))

        self.search_btn = ttk.Button(body, text="חיפוש", style="Big.TButton", command=self.start_search)
        self.search_btn.pack(pady=(16, 4))
        ttk.Button(body, text="חזרה", command=app.go_home).pack()

        self.status_frame = ttk.Frame(body)
        self.status_frame.pack(fill="x", pady=(14, 0))
        self.status = ttk.Label(self.status_frame, text="", anchor="center", style="Section.TLabel")
        self.progress = ttk.Progressbar(self.status_frame, mode="indeterminate", length=260)
        self.results_area = ttk.Frame(body)
        self.results_area.pack(fill="x")

    def _on_destroy(self, event):
        if event.widget is self:
            self._alive = False

    def toggle_origin(self, _event=None):
        if self.period.get() == SONGS_PERIOD:
            self.origin_row.grid()
        else:
            self.origin.set(ANY)
            self.origin_row.grid_remove()

    # ---------- חיפוש ----------
    def start_search(self):
        if not self.instrument.get():
            messagebox.showwarning("חסר מידע", "יש לבחור כלי נגינה.")
            return
        if not self.difficulty.get():
            messagebox.showwarning("חסר מידע", "יש לבחור רמת קושי.")
            return
        try:
            years, duration = int(self.years.get()), int(self.duration.get())
        except ValueError:
            messagebox.showwarning("חסר מידע", "שנות הנגינה ואורך היצירה חייבים להיות מספרים שלמים.")
            return
        criteria = {
            "instrument": self.instrument.get(), "difficulty": level_from_choice(self.difficulty.get()),
<<<<<<< HEAD
            "duration": duration, "key": None,
=======
<<<<<<< HEAD
            "duration": duration, "key": None,
=======
            "duration": duration, "key": None if self.key.get() == ANY else self.key.get(),
>>>>>>> 98cee46a9cc080488ce81dfa14369094526c56e1
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
            "composer": self.composer.get(), "period": None if self.period.get() == ANY else self.period.get(),
            "origin": None if self.origin.get() == ANY else self.origin.get(),
            "tempo": None if self.tempo.get() == ANY else self.tempo.get().split(" - ")[0],
            "years": years,
        }
        for child in self.results_area.winfo_children():
            child.destroy()
        self.search_btn.config(state="disabled")
        self.status.config(text="מחפש יצירה...")
        self.status.pack(pady=(0, 6))
        self.progress.pack()
        self.progress.start(12)

        # החיפוש ב-IMSLP רץ ברקע כדי שהחלון לא ייתקע
        self._imslp = None
        threading.Thread(target=self._imslp_worker, args=(criteria,), daemon=True).start()
        self._started = time.time()
        self.after(200, lambda: self._poll(criteria))

    def _imslp_worker(self, criteria):
        try:
            self._imslp = ("ok", imslp_search(criteria))
        except Exception as e:  # אין אינטרנט, זמן קצוב, האתר חסם וכו'
            self._imslp = ("error", str(e))

    def _poll(self, criteria):
        if not self._alive:
            return
        if self._imslp is None or time.time() - self._started < 1.2:
            self.after(200, lambda: self._poll(criteria))
            return
        self.finish_search(criteria)

    # ---------- תוצאות ----------
    def finish_search(self, criteria):
        self.progress.stop()
        self.progress.pack_forget()
        self.search_btn.config(state="normal")
        area = self.results_area

        local = search_pieces(criteria, all_pieces())
        self.status.config(text=f"נמצאו {len(local)} יצירות במאגר המקומי" if local
                           else "לא נמצאו יצירות במאגר המקומי")
        if local:
            self._local_tree(area, local)
            if criteria["difficulty"] >= 4 and criteria["years"] < 3:
                self._note(area, "שימו לב: רמת הקושי שבחרתם גבוהה ביחס למספר שנות הנגינה.")
        else:
            self._note(area, "נסו להרחיב את החיפוש: בחרו 'לא משנה' בסולם, בתקופה או בקצב, או רוקנו את שדה המלחין.")

        section(area, "תוצאות מ-IMSLP (לא מסוננות לפי רמת קושי ואורך)").pack(fill="x", pady=(16, 4))
        kind, payload = self._imslp
        if kind == "error":
            self._note(area, "לא ניתן היה להתחבר ל-IMSLP כרגע (בדקו חיבור לאינטרנט). אפשר לחפש דרך הכפתורים למטה.")
        elif not payload:
            self._note(area, "IMSLP לא החזיר תוצאות לחיפוש הזה.")
        else:
            self._imslp_tree(area, payload)

        section(area, "חיפוש באתרים נוספים (נפתח בדפדפן)").pack(fill="x", pady=(16, 4))
        buttons = ttk.Frame(area)
        buttons.pack(fill="x")
        for label, domain in SITES:
            ttk.Button(buttons, text=label,
                       command=lambda d=domain: webbrowser.open(site_search_url(d, criteria))
                       ).pack(side="right", padx=4, pady=2)
        self._note(area, "Henle Verlag, Sheet Music Plus, Musicnotes ו-Piano Syllabus אינם מציעים חיפוש פתוח לתוכנות, "
                         "ולכן הכפתורים פותחים חיפוש באתר עצמו עם הקריטריונים שהזנתם.")

    def _note(self, parent, text):
        ttk.Label(parent, text=text, style="Hint.TLabel", wraplength=640, justify="right",
                  anchor="e").pack(fill="x", pady=4)

    def _local_tree(self, parent, pieces):
        cols = ("tempo", "difficulty", "minutes", "key", "period", "composer", "title")
        heads = {"tempo": "קצב", "difficulty": "קושי", "minutes": "דקות", "key": "סולם",
                 "period": "תקופה", "composer": "מלחין", "title": "יצירה"}
        widths = {"tempo": 90, "difficulty": 50, "minutes": 50, "key": 110,
                  "period": 130, "composer": 200, "title": 280}
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=min(len(pieces), 9))
        for c in cols:
            tree.heading(c, text=heads[c], anchor="e")
            tree.column(c, width=widths[c], anchor="e")
        for p in pieces:
<<<<<<< HEAD
            period = (p["period"] or "-") + (f" ({p['song_origin']})" if p.get("song_origin") else "")
            tree.insert("", "end", values=(
                p["tempo"].split(" ")[0] if p.get("tempo") else "-",
                "-" if p.get("difficulty") is None else p["difficulty"],
=======
            period = p["period"] + (f" ({p['song_origin']})" if p.get("song_origin") else "")
            tree.insert("", "end", values=(
                p["tempo"].split(" ")[0] if p.get("tempo") else "-", p["difficulty"],
>>>>>>> ae9aface0e887f0f692b12985d1cf7c6b266ab72
                "-" if p.get("minutes") is None else p["minutes"], p["key"] or "ללא סולם קבוע",
                period, p["composer_he"] or p["composer_en"] or "-", p["title"]))
        tree.pack(fill="x", pady=6)

    def _imslp_tree(self, parent, hits):
        tree = ttk.Treeview(parent, columns=("title",), show="headings", height=min(len(hits), 8))
        tree.heading("title", text="יצירה (לחיצה כפולה פותחת את העמוד ב-IMSLP)", anchor="e")
        tree.column("title", anchor="e", width=700)
        urls = {}
        for h in hits:
            urls[tree.insert("", "end", values=(h["title"],))] = h["url"]
        tree.bind("<Double-1>", lambda e: (
            webbrowser.open(urls[tree.focus()]) if tree.focus() in urls else None))
        tree.pack(fill="x", pady=6)


class TeacherSearchScreen(ttk.Frame):
    MODES = {"התלמיד מגיע למורה": "to_teacher", "המורה מגיע לתלמיד": "to_student", ANY: None}

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "חיפוש מורה").pack(pady=(6, 14), fill="x")

        form = ttk.Frame(body)
        form.pack(fill="x")
        self.instrument, self.mode = tk.StringVar(), tk.StringVar(value=ANY)
        self.region, self.level = tk.StringVar(value=ANY), tk.StringVar()
        self.age = tk.StringVar(value="10")
        self.knows_notes, self.knows_instr = tk.BooleanVar(value=False), tk.BooleanVar(value=False)
        self.prev_place, self.prev_name = tk.StringVar(), tk.StringVar()
        self.keywords = tk.StringVar()

        form_row(form, 0, "כלי / תחום לימוד", combo(form, TEACHING_SUBJECTS, self.instrument))
        form_row(form, 1, "מקום השיעור", combo(form, list(self.MODES), self.mode))
        form_row(form, 2, "אזור בארץ", combo(form, [ANY] + REGIONS, self.region))
        form_row(form, 3, "רמת התלמיד (1 עד 5)", combo(form, level_choices(), self.level, 8))
        form_row(form, 4, "גיל התלמיד", spin(form, self.age, 3, 99))
        form_row(form, 5, "האם יש ידע קודם בתווים", self._yes_no(form, self.knows_notes))
        form_row(form, 6, "האם יש ידע קודם בכלי", self._yes_no(form, self.knows_instr, self.toggle_prev))

        self.place_cb = combo(form, LEARNING_PLACES, self.prev_place)
        self.name_en = entry(form, self.prev_name)
        form_row(form, 7, "מקום לימוד קודם", self.place_cb)
        form_row(form, 8, "שם הקונסרבטוריון / האקדמיה / המורה", self.name_en)
        form_row(form, 9, "מילים נוספות לחיפוש", entry(form, self.keywords))
        self.toggle_prev()

        ttk.Button(body, text="חיפוש", style="Big.TButton", command=self.search).pack(pady=(16, 4))
        ttk.Button(body, text="חזרה", command=lambda: app.show(StudentHome)).pack()

        self.summary = ttk.Label(body, text="", style="Section.TLabel", anchor="center")
        self.summary.pack(fill="x", pady=(14, 4))
        self.results = tk.Text(body, height=18, wrap="word", state="disabled", padx=10, pady=8)
        self.results.tag_configure("rtl", justify="right", spacing3=2)
        self.results.tag_configure("name", justify="right", font=("Arial", 13, "bold"), spacing1=12)

    def _yes_no(self, parent, var, command=None):
        f = ttk.Frame(parent)
        ttk.Radiobutton(f, text="כן", variable=var, value=True, command=command).pack(side="right", padx=8)
        ttk.Radiobutton(f, text="לא", variable=var, value=False, command=command).pack(side="right", padx=8)
        return f

    def toggle_prev(self):
        state = "readonly" if self.knows_instr.get() else "disabled"
        self.place_cb.config(state=state)
        self.name_en.config(state="normal" if self.knows_instr.get() else "disabled")

    def search(self):
        if not self.instrument.get() or not self.level.get():
            messagebox.showwarning("חסר מידע", "יש לבחור כלי או תחום לימוד ורמת תלמיד.")
            return
        try:
            age = int(self.age.get())
        except ValueError:
            messagebox.showwarning("חסר מידע", "הגיל חייב להיות מספר שלם.")
            return
        c = {
            "instrument": self.instrument.get(), "level": level_from_choice(self.level.get()), "age": age,
            "mode": self.MODES[self.mode.get()], "region": None if self.region.get() == ANY else self.region.get(),
            "keywords": self.keywords.get(),
            "prev_place": self.prev_place.get() if self.knows_instr.get() else None,
            "prev_name": self.prev_name.get() if self.knows_instr.get() else "",
        }
        found = search_teachers(c, database.all_teachers_for_search())
        self.summary.config(text=f"נמצאו {len(found)} מורים" if found else "לא נמצאו מורים העונים על החיפוש")
        self.results.config(state="normal")
        self.results.delete("1.0", "end")
        for t in found:
            name, lines = format_teacher(t)
            self.results.insert("end", name + "\n", "name")
            self.results.insert("end", "\n".join(lines) + "\n", "rtl")
        self.results.config(state="disabled")
        if found:
            self.results.pack(fill="both", expand=True, pady=(0, 20))
        else:
            self.results.pack_forget()
