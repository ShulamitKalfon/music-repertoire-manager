"""טופס פרופיל מורה, משמש גם להרשמה וגם לעריכה."""
import re
import tkinter as tk
from tkinter import ttk

from config import CURRENCIES, LEVEL_MAX, LEVEL_MIN, REGIONS, TEACHING_SUBJECTS
from ui.common import CheckGrid, OpenStatus, combo, entry, form_row, level_choices, level_from_choice, spin


class TeacherProfileForm(ttk.Frame):
    def __init__(self, parent, profile=None):
        super().__init__(parent)
        p = profile or {}
        r = 0

        self.name = tk.StringVar(value=p.get("professional_name", ""))
        form_row(self, r, "שם מקצועי", entry(self, self.name)); r += 1

        self.email = tk.StringVar(value=p.get("email") or "")
        form_row(self, r, "מייל (אפשר מייל ו/או טלפון)", entry(self, self.email)); r += 1

        self.phone = tk.StringVar(value=p.get("phone") or "")
        form_row(self, r, "טלפון", entry(self, self.phone)); r += 1

        self.instruments = CheckGrid(self, TEACHING_SUBJECTS, columns=3)
        self.instruments.set(p.get("instruments", []))
        form_row(self, r, "כלים ותחומים שאני מלמד", self.instruments); r += 1

        choices = level_choices()
        self.level_min = tk.StringVar(value=choices[min(max(p.get("level_min", LEVEL_MIN), LEVEL_MIN), LEVEL_MAX) - 1])
        self.level_max = tk.StringVar(value=choices[min(max(p.get("level_max", LEVEL_MAX), LEVEL_MIN), LEVEL_MAX) - 1])
        lv = ttk.Frame(self)
        combo(lv, choices, self.level_min, 8).grid(row=0, column=0, pady=2)
        ttk.Label(lv, text="מרמה:").grid(row=0, column=1, padx=4)
        combo(lv, choices, self.level_max, 8).grid(row=1, column=0, pady=2)
        ttk.Label(lv, text="עד רמה:").grid(row=1, column=1, padx=4)
        form_row(self, r, "רמות שאני מסכים ללמד (1 עד 5)", lv); r += 1

        self.age_min = tk.StringVar(value=str(p.get("age_min", 5)))
        self.age_max = tk.StringVar(value=str(p.get("age_max", 99)))
        ag = ttk.Frame(self)
        ttk.Label(ag, text="מגיל:").pack(side="right", padx=4)
        spin(ag, self.age_min, 3, 99).pack(side="right")
        ttk.Label(ag, text="עד גיל:").pack(side="right", padx=(16, 4))
        spin(ag, self.age_max, 3, 99).pack(side="right")
        form_row(self, r, "גילאים שאני מסכים ללמד", ag); r += 1

        self.private = tk.BooleanVar(value=p.get("lesson_private", True))
        self.group = tk.BooleanVar(value=p.get("lesson_group", False))
        ls = ttk.Frame(self)
        ttk.Checkbutton(ls, text="פרטי", variable=self.private).pack(side="right", padx=8)
        ttk.Checkbutton(ls, text="קבוצתי", variable=self.group).pack(side="right", padx=8)
        form_row(self, r, "סוג שיעורים", ls); r += 1

        self.travels = tk.BooleanVar(value=p.get("travels_to_student", False))
        tr = ttk.Frame(self)
        ttk.Radiobutton(tr, text="כן", variable=self.travels, value=True).pack(side="right", padx=8)
        ttk.Radiobutton(tr, text="לא", variable=self.travels, value=False).pack(side="right", padx=8)
        form_row(self, r, "מגיע לבית התלמיד", tr); r += 1

        self.address = tk.StringVar(value=p.get("address", ""))
        form_row(self, r, "כתובת קבלת תלמידים", entry(self, self.address, 44)); r += 1
        self.region = tk.StringVar(value=p.get("region") or "")
        form_row(self, r, "אזור בארץ", combo(self, REGIONS, self.region)); r += 1

        self.rate = tk.StringVar(value=f"{p['hourly_rate']:g}" if "hourly_rate" in p else "")
        self.currency = tk.StringVar(value=p.get("currency", CURRENCIES[0]))
        rt = ttk.Frame(self)
        combo(rt, CURRENCIES, self.currency, 4).pack(side="left", padx=4)
        entry(rt, self.rate, 12).pack(side="right")
        form_row(self, r, "שכר שעתי לשיעור", rt); r += 1

        self.notes = tk.Text(self, width=40, height=5, wrap="word")
        self.notes.tag_configure("rtl", justify="right")
        self.notes.insert("1.0", p.get("notes") or "", "rtl")
        form_row(self, r, "הערות מיוחדות (יוצגו לכל מי שיצפה בפרופיל)", self.notes); r += 1

        self.open = tk.BooleanVar(value=p.get("open_to_students", True))
        form_row(self, r, "סטטוס", OpenStatus(self, self.open))

    def collect(self):
        """מחזיר מילון פרופיל מאומת, או זורק ValueError עם הודעה בעברית."""
        name = self.name.get().strip()
        if not name:
            raise ValueError("יש להזין שם מקצועי.")
        email, phone = self.email.get().strip(), self.phone.get().strip()
        if not email and not phone:
            raise ValueError("יש להזין מייל ו/או טלפון.")
        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("כתובת המייל אינה תקינה.")
        if phone and not re.fullmatch(r"[0-9+\-\s()]{7,20}", phone):
            raise ValueError("מספר הטלפון אינו תקין.")
        instruments = self.instruments.get()
        if not instruments:
            raise ValueError("יש לבחור לפחות כלי אחד.")
        lmin, lmax = level_from_choice(self.level_min.get()), level_from_choice(self.level_max.get())
        if lmin > lmax:
            raise ValueError("טווח הרמות אינו תקין: 'מרמה' גדול מ'עד רמה'.")
        try:
            amin, amax = int(self.age_min.get()), int(self.age_max.get())
        except ValueError:
            raise ValueError("הגילאים חייבים להיות מספרים.")
        if amin > amax:
            raise ValueError("טווח הגילאים אינו תקין.")
        if not (self.private.get() or self.group.get()):
            raise ValueError("יש לבחור סוג שיעור: פרטי ו/או קבוצתי.")
        address = self.address.get().strip()
        if not address:
            raise ValueError("יש להזין כתובת.")
        if not self.region.get():
            raise ValueError("יש לבחור אזור בארץ.")
        try:
            rate = float(self.rate.get().replace(",", "."))
            if rate < 0:
                raise ValueError
        except ValueError:
            raise ValueError("השכר השעתי חייב להיות מספר חיובי.")
        return {
            "professional_name": name, "email": email, "phone": phone,
            "instruments": instruments, "level_min": lmin, "level_max": lmax,
            "age_min": amin, "age_max": amax,
            "lesson_private": self.private.get(), "lesson_group": self.group.get(),
            "travels_to_student": bool(self.travels.get()),
            "address": address, "region": self.region.get(),
            "hourly_rate": rate, "currency": self.currency.get(),
            "notes": self.notes.get("1.0", "end").strip(),
            "open_to_students": bool(self.open.get()),
        }
