import tkinter as tk
from tkinter import ttk

from config import APP_TITLE
from ui.common import setup_style


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("960x720")
        self.minsize(780, 600)
        setup_style(self)
        self.user = None
        self.current = None
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.show_home()

    def show(self, screen_cls, **kwargs):
        if self.current is not None:
            self.current.destroy()
        self.current = screen_cls(self.container, self, **kwargs)
        self.current.pack(fill="both", expand=True)

    def show_home(self):
        from ui.auth import HomeScreen
        self.show(HomeScreen)

    def _home_screen(self):
        from ui.admin_screens import AdminHome
        from ui.student_screens import StudentHome
        from ui.teacher_screens import TeacherHome
        return {"admin": AdminHome, "teacher": TeacherHome}.get(self.user["role"], StudentHome)

    def login(self, user):
        self.user = user
        self.show(self._home_screen())

    def open_piece_search(self):
        from ui.student_screens import PieceSearchScreen
        self.show(PieceSearchScreen)

    def go_home(self):
        """חזרה לאזור האישי לפי סוג המשתמש, ולמסך הפתיחה אם לא מחוברים."""
        if self.user is None:
            self.show_home()
            return
        self.show(self._home_screen())

    def logout(self):
        self.user = None
        self.show_home()
