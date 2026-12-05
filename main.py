import database
from ui.app import App

if __name__ == "__main__":
    database.init_db()
    App().mainloop()
