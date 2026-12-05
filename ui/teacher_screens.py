"""האזור האישי של המורה."""
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import database
from ui.student_screens import PieceSearchScreen
from ui.common import OpenStatus, ScrollFrame, format_teacher, section, title
from ui.teacher_form import TeacherProfileForm


class TeacherHome(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        t = database.get_teacher(app.user["id"])
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "האזור האישי").pack(pady=(10, 4), fill="x")
        ttk.Label(body, text=f"שלום, {t['professional_name']}", anchor="center").pack(fill="x", pady=(0, 14))

        self.open = tk.BooleanVar(value=t["open_to_students"])
        OpenStatus(body, self.open, self.toggle_open).pack(anchor="e", pady=(0, 14))

        section(body, "הפרופיל שלי (כפי שיוצג לתלמידים)").pack(fill="x", pady=(0, 6))
        _, lines = format_teacher(t)
        ttk.Label(body, text="\n".join(lines), justify="right", anchor="e", wraplength=640).pack(fill="x")

        ttk.Button(body, text="עריכת פרופיל", style="Big.TButton",
                   command=lambda: app.show(TeacherEditScreen)).pack(pady=(20, 6))
        ttk.Button(body, text="חיפוש יצירה מוזיקלית", style="Big.TButton",
                   command=lambda: app.show(PieceSearchScreen)).pack(pady=6)
        ttk.Button(body, text="שיעורים ותכנים להורדה", style="Big.TButton",
                   command=lambda: app.show(TeacherContentsScreen)).pack(pady=6)
        ttk.Button(body, text="התנתקות", command=app.logout).pack(pady=(14, 20))

    def toggle_open(self):
        database.set_open_to_students(self.app.user["id"], self.open.get())
        self.app.show(TeacherHome)


class TeacherEditScreen(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "עריכת פרופיל").pack(pady=(10, 16), fill="x")
        self.form = TeacherProfileForm(body, database.get_teacher(app.user["id"]))
        self.form.pack(fill="x")
        ttk.Button(body, text="שמירה", style="Big.TButton", command=self.save).pack(pady=(20, 6))
        ttk.Button(body, text="ביטול", command=lambda: app.show(TeacherHome)).pack(pady=(0, 20))

    def save(self):
        try:
            profile = self.form.collect()
        except ValueError as e:
            messagebox.showerror("שגיאה", str(e))
            return
        database.update_teacher(self.app.user["id"], profile)
        messagebox.showinfo("בוצע", "הפרופיל עודכן.")
        self.app.show(TeacherHome)


class TeacherContentsScreen(ttk.Frame):
    """תכנים שהמנהל הכניס, להורדה."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "שיעורים ותכנים להורדה").pack(pady=(10, 14), fill="x")
        contents = database.all_contents()
        if not contents:
            ttk.Label(body, text="אין עדיין תכנים להורדה.", style="Hint.TLabel", anchor="center").pack(fill="x", pady=20)
        for c in contents:
            box = ttk.Frame(body)
            box.pack(fill="x", pady=8)
            section(box, c["title"]).pack(fill="x")
            if c["description"]:
                ttk.Label(box, text=c["description"], justify="right", anchor="e", wraplength=640).pack(fill="x")
            ttk.Button(box, text=f"הורדה ({c['file_name']})",
                       command=lambda c=c: self.download(c)).pack(anchor="e", pady=4)
        ttk.Button(body, text="חזרה", command=lambda: app.show(TeacherHome)).pack(pady=(14, 20))

    def download(self, content):
        target = filedialog.asksaveasfilename(initialfile=content["file_name"], title="שמירת הקובץ")
        if not target:
            return
        try:
            shutil.copy2(database.content_file_path(content), target)
        except OSError as e:
            messagebox.showerror("שגיאה", f"לא ניתן היה לשמור את הקובץ: {e}")
            return
        messagebox.showinfo("בוצע", "הקובץ נשמר.")
