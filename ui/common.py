"""רכיבי ממשק משותפים. הממשק מיושר לימין (RTL)."""
import tkinter as tk
from tkinter import ttk

from config import LEVEL_MAX, LEVEL_MIN

FONT = ("Arial", 11)
FONT_BOLD = ("Arial", 11, "bold")
TITLE_FONT = ("Arial", 20, "bold")


def setup_style(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    root.option_add("*Font", FONT)
    root.option_add("*TCombobox*Listbox.font", FONT)
    style.configure(".", font=FONT)
    style.configure("TButton", padding=8)
    style.configure("Big.TButton", padding=14, font=("Arial", 13))
    style.configure("Title.TLabel", font=TITLE_FONT)
    style.configure("Section.TLabel", font=("Arial", 13, "bold"))
    style.configure("Hint.TLabel", foreground="#555555")


class ScrollFrame(ttk.Frame):
    """מסגרת עם גלילה אנכית. מוסיפים תוכן אל self.inner."""

    def __init__(self, parent):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.vbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas, padding=(24, 12))
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.vbar.set)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self._win, width=e.width))
        self.vbar.pack(side="left", fill="y")
        self.canvas.pack(side="right", fill="both", expand=True)
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.bind_all(seq, self._on_wheel)
        self.bind("<Destroy>", self._on_destroy)

    def _on_wheel(self, event):
        step = -1 if (event.num == 4 or getattr(event, "delta", 0) > 0) else 1
        try:
            self.canvas.yview_scroll(step, "units")
        except tk.TclError:
            pass

    def _on_destroy(self, event):
        if event.widget is self:
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                self.canvas.unbind_all(seq)


def title(parent, text):
    return ttk.Label(parent, text=text, style="Title.TLabel", anchor="center", justify="center")


def section(parent, text):
    return ttk.Label(parent, text=text, style="Section.TLabel", anchor="e", justify="right")


def entry(parent, var=None, width=34, show=None):
    return ttk.Entry(parent, textvariable=var, width=width, justify="right", show=show)


def combo(parent, values, var=None, width=34):
    return ttk.Combobox(parent, values=values, textvariable=var, width=width,
                        state="readonly", justify="right")


def spin(parent, var, low, high, width=8):
    return ttk.Spinbox(parent, from_=low, to=high, textvariable=var, width=width, justify="right")


def form_row(parent, row, label, widget):
    """שורת טופס RTL: התווית מימין, השדה משמאלה."""
    parent.columnconfigure(0, weight=1)
    parent.columnconfigure(1, minsize=190)
    ttk.Label(parent, text=label, anchor="e", justify="right", wraplength=180).grid(
        row=row, column=1, sticky="ne", padx=(10, 0), pady=6)
    widget.grid(row=row, column=0, sticky="e", pady=6)


class CheckGrid(ttk.Frame):
    """רשימת תיבות סימון בכמה עמודות (מימין לשמאל)."""

    def __init__(self, parent, items, columns=4):
        super().__init__(parent)
        self.vars = {item: tk.BooleanVar() for item in items}
        for i, item in enumerate(items):
            r, c = divmod(i, columns)
            ttk.Checkbutton(self, text=item, variable=self.vars[item]).grid(
                row=r, column=columns - 1 - c, sticky="e", padx=6, pady=1)

    def get(self):
        return [i for i, v in self.vars.items() if v.get()]

    def set(self, selected):
        for item, var in self.vars.items():
            var.set(item in selected)


def level_choices():
    return [str(n) for n in range(LEVEL_MIN, LEVEL_MAX + 1)]


def level_from_choice(text):
    return int(text) if text else None


def yes_no(b):
    return "כן" if b else "לא"


def format_teacher(t):
    """מחזיר (כותרת, שורות טקסט) להצגת מורה."""
    lessons = [name for flag, name in ((t["lesson_private"], "פרטי"), (t["lesson_group"], "קבוצתי")) if flag]
    address = t.get("address") or ""
    if t.get("region"):
        address += f" (אזור: {t['region']})"
    contact = []
    if t.get("phone"):
        contact.append(f"טלפון: {t['phone']}")
    if t.get("email"):
        contact.append(f"מייל: {t['email']}")
    lines = [
        f"כלים ותחומי לימוד: {', '.join(t['instruments'])}",
        f"רמות: {t['level_min']} עד {t['level_max']}   |   גילאים: {t['age_min']} עד {t['age_max']}",
        f"סוג שיעור: {', '.join(lessons)}",
        f"מגיע לבית התלמיד: {yes_no(t['travels_to_student'])}",
        f"כתובת קבלת תלמידים: {address}",
        f"שכר שעתי: {t['hourly_rate']:g} {t['currency']}",
        "פרטי התקשרות: " + " | ".join(contact),
    ]
    if t.get("notes"):
        lines.append(f"הערות: {t['notes']}")
    lines.append("סטטוס: " + ("פתוח לקבלת תלמידים" if t["open_to_students"] else "לא מקבל תלמידים כרגע"))
    return t["professional_name"], lines


class OpenStatus(ttk.Frame):
    """בחירת סטטוס: ✔ פתוח לקבלת תלמידים, ✖ לא פתוח."""

    def __init__(self, parent, var, command=None):
        super().__init__(parent)
        ttk.Radiobutton(self, text="✔  פתוח לקבלת תלמידים", variable=var, value=True,
                        command=command).pack(side="right", padx=8)
        ttk.Radiobutton(self, text="✖  לא פתוח לקבלת תלמידים", variable=var, value=False,
                        command=command).pack(side="right", padx=8)
