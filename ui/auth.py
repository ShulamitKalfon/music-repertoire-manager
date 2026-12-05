"""מסך פתיחה, כניסה והרשמה."""
import tkinter as tk
from tkinter import messagebox, ttk

import database
from ui.common import ScrollFrame, entry, form_row, section, title
from ui.teacher_form import TeacherProfileForm


def _check_account(username, password, confirm):
    if len(username) < 3:
        raise ValueError("שם המשתמש חייב להכיל לפחות 3 תווים.")
    if len(password) < 6:
        raise ValueError("הסיסמה חייבת להכיל לפחות 6 תווים.")
    if password != confirm:
        raise ValueError("הסיסמאות אינן זהות.")


class HomeScreen(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=40)
        title(self, "ברוכים הבאים").pack(pady=(40, 6), fill="x")
        ttk.Label(self, text="מצאו יצירה שמתאימה לכם, או מורה שמתאים לכם", style="Hint.TLabel",
                  anchor="center").pack(pady=(0, 30), fill="x")
        for text, cmd in (
            ("כניסה", lambda: app.show(LoginScreen)),
            ("הרשמה כמורה", lambda: app.show(RegisterTeacherScreen)),
            ("הרשמה כתלמיד/ה", lambda: app.show(RegisterStudentScreen)),
            ("חיפוש יצירה", lambda: app.open_piece_search()),
        ):
            ttk.Button(self, text=text, style="Big.TButton", command=cmd, width=34).pack(pady=8)


class LoginScreen(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=40)
        self.app = app
        title(self, "כניסה").pack(pady=(30, 20), fill="x")
        box = ttk.Frame(self)
        box.pack()
        self.username, self.password = tk.StringVar(), tk.StringVar()
        u = entry(box, self.username)
        form_row(box, 0, "שם משתמש", u)
        form_row(box, 1, "סיסמה", entry(box, self.password, show="*"))
        u.focus_set()
        ttk.Button(self, text="כניסה", style="Big.TButton", command=self.submit).pack(pady=(20, 6))
        ttk.Button(self, text="חזרה", command=app.show_home).pack()
        self.bind_all("<Return>", lambda e: self.submit())
        self.bind("<Destroy>", lambda e: self.unbind_all("<Return>") if e.widget is self else None)

    def submit(self):
        user = database.authenticate(self.username.get().strip(), self.password.get())
        if not user:
            messagebox.showerror("שגיאה", "שם משתמש או סיסמה שגויים.")
            return
        self.app.login(user)


class RegisterStudentScreen(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=40)
        self.app = app
        title(self, "הרשמה כתלמיד/ה").pack(pady=(30, 20), fill="x")
        box = ttk.Frame(self)
        box.pack()
        self.full_name, self.username = tk.StringVar(), tk.StringVar()
        self.password, self.confirm = tk.StringVar(), tk.StringVar()
        form_row(box, 0, "שם מלא", entry(box, self.full_name))
        form_row(box, 1, "שם משתמש", entry(box, self.username))
        form_row(box, 2, "סיסמה", entry(box, self.password, show="*"))
        form_row(box, 3, "אימות סיסמה", entry(box, self.confirm, show="*"))
        ttk.Button(self, text="הרשמה", style="Big.TButton", command=self.submit).pack(pady=(20, 6))
        ttk.Button(self, text="חזרה", command=app.show_home).pack()

    def submit(self):
        try:
            name = self.full_name.get().strip()
            if not name:
                raise ValueError("יש להזין שם מלא.")
            _check_account(self.username.get().strip(), self.password.get(), self.confirm.get())
            user = database.create_student_account(self.username.get().strip(), self.password.get(), name)
        except ValueError as e:
            messagebox.showerror("שגיאה", str(e))
            return
        self.app.login(user)


class RegisterTeacherScreen(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        sf = ScrollFrame(self)
        sf.pack(fill="both", expand=True)
        body = sf.inner
        title(body, "הרשמה כמורה").pack(pady=(10, 16), fill="x")

        section(body, "פרטי חשבון").pack(fill="x", pady=(0, 4))
        acc = ttk.Frame(body)
        acc.pack(fill="x")
        self.username, self.password, self.confirm = tk.StringVar(), tk.StringVar(), tk.StringVar()
        form_row(acc, 0, "שם משתמש", entry(acc, self.username))
        form_row(acc, 1, "סיסמה", entry(acc, self.password, show="*"))
        form_row(acc, 2, "אימות סיסמה", entry(acc, self.confirm, show="*"))

        section(body, "פרופיל המורה").pack(fill="x", pady=(18, 4))
        self.form = TeacherProfileForm(body)
        self.form.pack(fill="x")

        ttk.Button(body, text="יצירת פרופיל", style="Big.TButton", command=self.submit).pack(pady=(20, 6))
        ttk.Button(body, text="חזרה", command=app.show_home).pack(pady=(0, 20))

    def submit(self):
        try:
            username = self.username.get().strip()
            _check_account(username, self.password.get(), self.confirm.get())
            profile = self.form.collect()
            user = database.create_teacher_account(username, self.password.get(), profile)
        except ValueError as e:
            messagebox.showerror("שגיאה", str(e))
            return
        messagebox.showinfo("בוצע", "הפרופיל נוצר בהצלחה.")
        self.app.login(user)
