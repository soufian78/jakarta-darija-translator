import threading
import tkinter as tk

import requests

DEFAULT_URL = "http://localhost:8080/api/translate"

# Dark theme, gold accent
BG = "#0f1117"
SURFACE = "#171a23"
BORDER = "#2a3042"
TEXT = "#e8e6e1"
MUTED = "#8b90a3"
GOLD = "#d4af37"
GOLD_HOVER = "#e6c35a"
GOLD_DISABLED = "#7a6a2a"
ON_GOLD = "#14110a"
ERROR = "#ff6b6b"
FONT = "Segoe UI"


def make_button(parent, text, command, ghost=False):
    if ghost:
        b = tk.Button(
            parent, text=text, command=command, bg=BG, fg=GOLD,
            activebackground=SURFACE, activeforeground=GOLD_HOVER, relief="flat", bd=0,
            highlightthickness=1, highlightbackground=GOLD, padx=12, pady=5,
            font=(FONT, 9, "bold"), cursor="hand2")
        b.bind("<Enter>", lambda e: b.config(bg=SURFACE))
        b.bind("<Leave>", lambda e: b.config(bg=BG))
        return b
    b = tk.Button(
        parent, text=text, command=command, bg=GOLD, fg=ON_GOLD,
        activebackground=GOLD_HOVER, activeforeground=ON_GOLD, disabledforeground=GOLD_DISABLED,
        relief="flat", bd=0, padx=20, pady=8, font=(FONT, 10, "bold"), cursor="hand2")
    b.bind("<Enter>", lambda e: b["state"] == "normal" and b.config(bg=GOLD_HOVER))
    b.bind("<Leave>", lambda e: b.config(bg=GOLD))
    return b


def make_entry(parent, show=None):
    return tk.Entry(
        parent, show=show, relief="flat", bg=SURFACE, fg=TEXT, insertbackground=GOLD,
        font=(FONT, 11), highlightthickness=1, highlightbackground=BORDER, highlightcolor=GOLD)


def make_label(parent, text):
    return tk.Label(parent, text=text, bg=BG, fg=MUTED, font=(FONT, 8, "bold"))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Darija Translator")
        self.geometry("540x580")
        self.minsize(440, 500)
        self.configure(bg=BG)
        self.url = DEFAULT_URL
        self.auth = None  # (user, password), kept in memory only

        header = tk.Frame(self, bg=BG, padx=26)
        header.pack(fill="x", pady=(22, 0))
        tk.Label(header, text="Darija", bg=BG, fg=GOLD,
                 font=(FONT, 24, "bold")).pack(side="left")
        tk.Label(header, text=" Translator", bg=BG, fg=TEXT,
                 font=(FONT, 24)).pack(side="left")
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=26, pady=(14, 0))

        self.container = tk.Frame(self, bg=BG, padx=26, pady=16)
        self.container.pack(fill="both", expand=True)

        self.show_login()

    def clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    # ---------- login screen ----------
    def show_login(self, message=""):
        self.clear()
        f = self.container
        tk.Label(f, text="Sign in", bg=BG, fg=TEXT,
                 font=(FONT, 15, "bold")).pack(anchor="w", pady=(0, 12))

        make_label(f, "SERVER URL").pack(anchor="w")
        url = make_entry(f)
        url.insert(0, self.url)
        url.pack(fill="x", ipady=6, pady=(3, 12))

        make_label(f, "USERNAME").pack(anchor="w")
        user = make_entry(f)
        user.pack(fill="x", ipady=6, pady=(3, 12))

        make_label(f, "PASSWORD").pack(anchor="w")
        pwd = make_entry(f, show="*")
        pwd.pack(fill="x", ipady=6, pady=(3, 12))

        status = tk.Label(f, text=message, bg=BG, fg=ERROR, font=(FONT, 9),
                          wraplength=460, justify="left")
        status.pack(anchor="w")
        btn = make_button(f, "Login", None)
        btn.pack(anchor="e", pady=12)

        def finish(kind, msg, address, u, p):
            if not btn.winfo_exists():
                return
            if kind == "ok":
                self.url, self.auth = address, (u, p)
                self.show_translator()
            else:
                btn.config(state="normal")
                status.config(text=msg, fg=ERROR)

        def do_login(event=None):
            u, p, address = user.get().strip(), pwd.get(), url.get().strip()
            if not u or not p:
                status.config(text="Enter username and password.", fg=ERROR)
                return
            btn.config(state="disabled")
            status.config(text="Checking…", fg=MUTED)

            def work():
                try:
                    r = requests.get(address, auth=(u, p), timeout=15)
                    if r.status_code == 200:
                        res = ("ok", "")
                    elif r.status_code == 401:
                        res = ("err", "Wrong username or password.")
                    else:
                        res = ("err", f"Server returned HTTP {r.status_code}.")
                except requests.RequestException:
                    res = ("err", "Cannot reach the server. Is Main running?")
                self.after(0, lambda: finish(*res, address, u, p))

            threading.Thread(target=work, daemon=True).start()

        btn.config(command=do_login)
        user.bind("<Return>", do_login)
        pwd.bind("<Return>", do_login)
        user.focus_set()

    # ---------- translate screen ----------
    def show_translator(self):
        self.clear()
        f = self.container

        top = tk.Frame(f, bg=BG)
        top.pack(fill="x")
        tk.Label(top, text="English → Darija", bg=BG, fg=TEXT,
                 font=(FONT, 15, "bold")).pack(side="left")
        make_button(top, "Logout", self.logout, ghost=True).pack(side="right")

        make_label(f, "TEXT  ·  CTRL+ENTER TO TRANSLATE").pack(anchor="w", pady=(14, 3))
        inp = tk.Text(f, height=6, wrap="word", font=(FONT, 11), relief="flat", bg=SURFACE,
                      fg=TEXT, insertbackground=GOLD, highlightthickness=1,
                      highlightbackground=BORDER, highlightcolor=GOLD, padx=10, pady=8)
        inp.pack(fill="x")

        row = tk.Frame(f, bg=BG)
        row.pack(fill="x", pady=12)
        go = make_button(row, "Translate", None)
        go.pack(side="left")
        copy = make_button(row, "Copy", None, ghost=True)
        copy.pack(side="left", padx=8)

        status = tk.Label(f, text="", bg=BG, fg=ERROR, font=(FONT, 9),
                          wraplength=460, justify="left")
        status.pack(anchor="w")

        make_label(f, "RESULT").pack(anchor="w", pady=(6, 3))
        result_row = tk.Frame(f, bg=BG)
        result_row.pack(fill="both", expand=True)
        tk.Frame(result_row, bg=GOLD, width=3).pack(side="left", fill="y")
        out = tk.Text(result_row, height=5, wrap="word", font=("Segoe UI", 18), relief="flat",
                      bg=SURFACE, fg=TEXT, highlightthickness=0, padx=14, pady=10,
                      state="disabled")
        out.tag_configure("rtl", justify="right")
        out.pack(side="left", fill="both", expand=True)

        def set_output(text):
            out.config(state="normal")
            out.delete("1.0", "end")
            out.insert("1.0", text, "rtl")
            out.config(state="disabled")

        def finish(kind, value):
            if not go.winfo_exists():
                return
            go.config(state="normal")
            if kind == "ok":
                status.config(text="")
                set_output(value)
            else:
                status.config(text=value, fg=ERROR)

        def do_translate(event=None):
            text = inp.get("1.0", "end").strip()
            if not text:
                return "break"
            go.config(state="disabled")
            status.config(text="Translating…", fg=MUTED)
            set_output("")

            def work():
                try:
                    r = requests.post(self.url, json={"text": text}, auth=self.auth, timeout=90)
                    try:
                        data = r.json()
                    except ValueError:
                        data = {}
                    if r.status_code == 200:
                        res = ("ok", data.get("translation", ""))
                    elif r.status_code == 401:
                        res = ("err", "Session rejected (401). Logout and sign in again.")
                    else:
                        res = ("err", data.get("error", f"HTTP {r.status_code}"))
                except requests.RequestException:
                    res = ("err", "Cannot reach the server. Is Main running?")
                self.after(0, lambda: finish(*res))

            threading.Thread(target=work, daemon=True).start()
            return "break"

        def do_copy():
            self.clipboard_clear()
            self.clipboard_append(out.get("1.0", "end").strip())

        go.config(command=do_translate)
        copy.config(command=do_copy)
        inp.bind("<Control-Return>", do_translate)
        inp.focus_set()

    def logout(self):
        self.auth = None
        self.show_login()


if __name__ == "__main__":
    App().mainloop()