"""מסכי ניהול המערכת: תפריט, פרופילי נרשמים, מורים שאינם רשומים, תכנים ושינוי סיסמה."""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import database
from ui.common import ScrollFrame, entry, form_row, format_teacher, section, title
from ui.teacher_form import TeacherProfileForm


def make_tree(parent, columns, heads, widths, height=8, selectmode="browse"):
    """טבלה עם פס גלילה. columns מסודרות משמאל לימין; מחזיר (מסגרת, עץ)."""
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height, selectmode=selectmode)
    for c in columns:
        tree.heading(c, text=heads[c], anchor="e")
        tree.column(c, width=widths[c], anchor="e")
    bar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=bar.set)
    bar.pack(side="left", fill="y")
    tree.pack(side="right", fill="both", expand=True)
    return frame, tree


def _note(parent, text):
    ttk.Label(parent, text=text, style="Hint.TLabel", wraplength=700, justify="right",
              anchor="e").pack(fill="x", pady=4)


class AdminHome(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=40)
        from ui.admin_pieces import AdminPiecesScreen
        title(self, "ניהול המערכת").pack(pady=(30, 4), fill="x")
        ttk.Label(self, text=f"מחובר כמנהל: {app.user['username']}", anchor="center",
                  style="Hint.TLabel").pack(fill="x", pady=(0, 24))
        for text, screen in (
            ("מאגר יצירות וייבוא מקובץ", AdminPiecesScreen),
            ("הכנסת תכנים להורדה (למורים)", AdminContentScreen),
            ("מורים שאינם רשומים", AdminListedTeachersScreen),
            ("פרופילי הנרשמים", AdminAccountsScreen),
            ("שינוי סיסמת מנהל", AdminPasswordScreen),
        ):
            ttk.Button(self, text=text, style="Big.TButton", width=32,
                       command=lambda s=screen: app.show(s)).pack(pady=7)
        ttk.Button(self, text="התנתקות", command=app.logout).pack(pady=(24, 0))


class AdminAccountsScreen(ttk.Frame):
    """צפייה בכל פרופילי הנרשמים (תלמידים ומורים). סיסמאות אינן מוצגות."""

    def __init__(self, parent, app):
        super().__init__(parent)
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "פרופילי הנרשמים").pack(pady=(6, 14), fill="x")

        students = database.all_students()
        section(body, f"תלמידים ({len(students)})").pack(fill="x", pady=(0, 4))
        frame, tree = make_tree(body, ("username", "name"), {"username": "שם משתמש", "name": "שם מלא"},
                                {"username": 220, "name": 320}, height=min(max(len(students), 1), 8))
        for s in students:
            tree.insert("", "end", values=(s["username"], s["full_name"]))
        frame.pack(fill="x", pady=4)

        self.teachers = database.all_teacher_accounts()
        section(body, f"מורים ({len(self.teachers)}) - בחירת שורה מציגה את הפרופיל המלא").pack(fill="x", pady=(16, 4))
        cols = ("status", "phone", "region", "name", "username")
        frame, self.tree = make_tree(
            body, cols,
            {"status": "סטטוס", "phone": "טלפון / מייל", "region": "אזור", "name": "שם מקצועי", "username": "שם משתמש"},
            {"status": 110, "phone": 170, "region": 130, "name": 180, "username": 140},
            height=min(max(len(self.teachers), 1), 8))
        self.rows = {}
        for t in self.teachers:
            iid = self.tree.insert("", "end", values=(
                "פתוח" if t["open_to_students"] else "סגור", t["phone"] or t["email"] or "",
                t["region"] or "", t["professional_name"], t["username"]))
            self.rows[iid] = t
        frame.pack(fill="x", pady=4)
        self.tree.bind("<<TreeviewSelect>>", self.show_teacher)
        self.detail = ttk.Label(body, text="", justify="right", anchor="e", wraplength=700)
        self.detail.pack(fill="x", pady=8)

        ttk.Button(body, text="חזרה", command=app.go_home).pack(pady=(10, 20))

    def show_teacher(self, _event=None):
        sel = self.tree.selection()
        if sel:
            t = self.rows[sel[0]]
            _, lines = format_teacher(t)
            self.detail.config(text=f"{t['professional_name']} (שם משתמש: {t['username']})\n" + "\n".join(lines))


class AdminListedTeachersScreen(ttk.Frame):
    """מורים שאינם רשומים: מופיעים בחיפוש מורה של תלמידים רשומים."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "מורים שאינם רשומים").pack(pady=(6, 8), fill="x")
        _note(body, "מורים שתוסיפו כאן יופיעו בחיפוש מורה של תלמידים רשומים, כמו מורים רשומים.")

        cols = ("contact", "region", "subjects", "name")
        frame, self.tree = make_tree(
            body, cols, {"contact": "טלפון / מייל", "region": "אזור", "subjects": "כלים ותחומים", "name": "שם"},
            {"contact": 180, "region": 130, "subjects": 280, "name": 180}, height=10)
        self.ids = {}
        for t in database.all_listed_teachers():
            iid = self.tree.insert("", "end", values=(
                t["phone"] or t["email"] or "", t["region"] or "", ", ".join(t["instruments"]),
                t["professional_name"]))
            self.ids[iid] = t["id"]
        frame.pack(fill="x", pady=6)

        btns = ttk.Frame(body)
        btns.pack(pady=6)
        ttk.Button(btns, text="הוספת מורה", command=lambda: app.show(AdminTeacherFormScreen)).pack(side="right", padx=4)
        ttk.Button(btns, text="עריכה", command=self.edit).pack(side="right", padx=4)
        ttk.Button(btns, text="מחיקה", command=self.delete).pack(side="right", padx=4)
        ttk.Button(body, text="חזרה", command=app.go_home).pack(pady=(10, 20))

    def _selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("חסר מידע", "יש לבחור מורה מהרשימה.")
            return None
        return self.ids[sel[0]]

    def edit(self):
        tid = self._selected()
        if tid is not None:
            self.app.show(AdminTeacherFormScreen, teacher_id=tid)

    def delete(self):
        tid = self._selected()
        if tid is not None and messagebox.askyesno("מחיקה", "למחוק את המורה מהרשימה?"):
            database.delete_listed_teacher(tid)
            self.app.show(AdminListedTeachersScreen)


class AdminTeacherFormScreen(ttk.Frame):
    def __init__(self, parent, app, teacher_id=None):
        super().__init__(parent)
        self.app, self.teacher_id = app, teacher_id
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "עריכת מורה" if teacher_id else "הוספת מורה").pack(pady=(10, 16), fill="x")
        self.form = TeacherProfileForm(body, database.get_listed_teacher(teacher_id) if teacher_id else None)
        self.form.pack(fill="x")
        ttk.Button(body, text="שמירה", style="Big.TButton", command=self.save).pack(pady=(20, 6))
        ttk.Button(body, text="ביטול", command=lambda: app.show(AdminListedTeachersScreen)).pack(pady=(0, 20))

    def save(self):
        try:
            profile = self.form.collect()
        except ValueError as e:
            messagebox.showerror("שגיאה", str(e))
            return
        if self.teacher_id:
            database.update_listed_teacher(self.teacher_id, profile)
        else:
            database.add_listed_teacher(profile)
        self.app.show(AdminListedTeachersScreen)


class AdminContentScreen(ttk.Frame):
    """הכנסת תכנים (קבצים) שמורים יוכלו להוריד באזור "שיעורים ותכנים להורדה"."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.source = None
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "הכנסת תכנים להורדה").pack(pady=(6, 8), fill="x")
        _note(body, "התכנים שתכניסו כאן יופיעו למורים באזור האישי, בכפתור \"שיעורים ותכנים להורדה\".")

        form = ttk.Frame(body)
        form.pack(fill="x")
        self.name, self.desc = tk.StringVar(), tk.StringVar()
        self.file_label = tk.StringVar(value="לא נבחר קובץ")
        form_row(form, 0, "כותרת", entry(form, self.name, 44))
        form_row(form, 1, "תיאור (לא חובה)", entry(form, self.desc, 44))
        pick = ttk.Frame(form)
        ttk.Button(pick, text="בחירת קובץ...", command=self.pick).pack(side="right")
        ttk.Label(pick, textvariable=self.file_label, style="Hint.TLabel").pack(side="right", padx=8)
        form_row(form, 2, "קובץ", pick)
        ttk.Button(body, text="הוספה", style="Big.TButton", command=self.add).pack(pady=(12, 8))

        section(body, "תכנים קיימים").pack(fill="x", pady=(10, 4))
        cols = ("added", "file", "desc", "name")
        frame, self.tree = make_tree(
            body, cols, {"added": "נוסף", "file": "קובץ", "desc": "תיאור", "name": "כותרת"},
            {"added": 130, "file": 180, "desc": 220, "name": 180}, height=8)
        self.ids = {}
        for c in database.all_contents():
            iid = self.tree.insert("", "end", values=(c["added_at"][:16], c["file_name"], c["description"] or "", c["title"]))
            self.ids[iid] = c["id"]
        frame.pack(fill="x", pady=4)
        ttk.Button(body, text="מחיקת התוכן הנבחר", command=self.delete).pack(pady=6)
        ttk.Button(body, text="חזרה", command=app.go_home).pack(pady=(10, 20))

    def pick(self):
        path = filedialog.askopenfilename(title="בחירת קובץ תוכן")
        if path:
            self.source = path
            self.file_label.set(path.replace("\\", "/").split("/")[-1])

    def add(self):
        if not self.name.get().strip():
            messagebox.showwarning("חסר מידע", "יש להזין כותרת.")
            return
        if not self.source:
            messagebox.showwarning("חסר מידע", "יש לבחור קובץ.")
            return
        try:
            database.add_content(self.name.get().strip(), self.desc.get().strip(), self.source)
        except OSError as e:
            messagebox.showerror("שגיאה", f"לא ניתן היה להעתיק את הקובץ: {e}")
            return
        self.app.show(AdminContentScreen)

    def delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("חסר מידע", "יש לבחור תוכן מהרשימה.")
            return
        if messagebox.askyesno("מחיקה", "למחוק את התוכן? הוא יוסר גם מהמורים."):
            database.delete_content(self.ids[sel[0]])
            self.app.show(AdminContentScreen)


class AdminPasswordScreen(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=40)
        self.app = app
        title(self, "שינוי סיסמת מנהל").pack(pady=(30, 20), fill="x")
        box = ttk.Frame(self)
        box.pack()
        self.old, self.new, self.confirm = tk.StringVar(), tk.StringVar(), tk.StringVar()
        form_row(box, 0, "סיסמה נוכחית", entry(box, self.old, show="*"))
        form_row(box, 1, "סיסמה חדשה", entry(box, self.new, show="*"))
        form_row(box, 2, "אימות סיסמה חדשה", entry(box, self.confirm, show="*"))
        ttk.Button(self, text="שמירה", style="Big.TButton", command=self.submit).pack(pady=(20, 6))
        ttk.Button(self, text="חזרה", command=app.go_home).pack()

    def submit(self):
        if len(self.new.get()) < 8:
            messagebox.showerror("שגיאה", "הסיסמה החדשה חייבת להכיל לפחות 8 תווים.")
            return
        if self.new.get() != self.confirm.get():
            messagebox.showerror("שגיאה", "הסיסמאות אינן זהות.")
            return
        try:
            database.change_admin_password(self.app.user["username"], self.old.get(), self.new.get())
        except ValueError as e:
            messagebox.showerror("שגיאה", str(e))
            return
        messagebox.showinfo("בוצע", "הסיסמה שונתה.")
        self.app.go_home()
