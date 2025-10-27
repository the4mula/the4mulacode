import tkinter as tk

try:
    from turtle_jumpscare import run_jumpscare as _run_jumpscare
    _JS_READY = True
except Exception:
    _JS_READY = False
    def _run_jumpscare(parent, on_done=None, flashes=12, interval_ms=80):
        w = tk.Toplevel(parent); w.title("Jump Scare Unavailable"); w.geometry("460x200"); w.transient(parent); w.grab_set()
        tk.Message(w, text="turtle_jumpscare.py not found or failed to load. Showing fallback instead.", width=420, font=("Segoe UI", 11)).pack(padx=16, pady=14)
        tk.Button(w, text="OK", command=lambda: (w.destroy(), on_done and on_done())).pack(pady=10)


def _ph_data():
    return {
        "Action": {
            "titles": ["Anino sa EDSA", "Habagat Protocol", "Nocturno sa Pasig"],
            "artists": ["Miguel Dela Cruz", "Aira Santos", "Jomar Reyes"],
            "lines": ["Tuloy lang, wala tayong atrasan", "Hawak kamay, sabay tayong lalaban", "Walang iwanan sa gabi ng Maynila"],
        },
        "Romance": {
            "titles": ["Sa Ilalim ng Buwan", "Hinog na Pangako", "Kapeng Malamig at Ikaw"],
            "artists": ["Luna Rivera", "Ely Valdez", "Clara Gomez"],
            "lines": ["Pipiliin pa rin kita araw-araw", "Hintayin mo ako sa tapat ng tindahan", "Ikaw ang tahanan ko"],
        },
        "Comedy": {
            "titles": ["Sino ang Umubos ng Kutsinta", "Tawa Break", "Uy, Sorry Po"],
            "artists": ["Rico Navarro", "Sunny Perez", "Bella Cruz"],
            "lines": ["Grabe ka, pero game pa rin", "Di ko sinasadya, pramis", "Eh di wow"],
        },
        "Horror": {
            "titles": ["Kuwarto Trese", "Hatinggabi sa Maynila", "Bisita sa Silong"],
            "artists": ["Ivy Santos", "Kenji Flores", "Nora Vega"],
            "lines": ["Huwag kang lilingon", "Narito na siya", "Hindi tayo nag-iisa"],
        },
    }


def _sanitize(s):
    return s.strip()


def _mask(answer, guessed):
    return " ".join(ch if (not ch.upper().isalnum()) or ch.upper() in guessed else "_" for ch in answer)


def _solved(answer, guessed):
    for c in answer:
        if c.upper().isalnum() and c.upper() not in guessed:
            return False
    return True


class _PRNG:
    def __init__(self, seed=123456789):
        self.state = seed & 0x7FFFFFFF
    def reseed(self, seed):
        self.state = seed & 0x7FFFFFFF
    def randrange(self, n):
        if n <= 0:
            return 0
        self.state = (1103515245 * self.state + 12345) & 0x7FFFFFFF
        return self.state % n


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Movie Hangman (Combined)")
        self.geometry("900x560"); self.minsize(820, 500)

        self.data = _ph_data(); self.genre = "Action"; self.difficulty = "Easy"; self.safe_mode = True
        self.prng = _PRNG(abs(hash(id(self))) ^ 987654321); self.after(200, self._seed)

        self.home = tk.Frame(self, bg="#111"); self.game = tk.Frame(self)
        self._home(); self._game(); self._show(self.home)

    def _seed(self):
        try:
            s = (self.winfo_pointerx() ^ (self.winfo_pointery() << 1)) ^ abs(hash(self.geometry()))
            self.prng.reseed(s or 123456789)
        except Exception:
            pass

    def _show(self, f):
        f.place(relx=0, rely=0, relwidth=1, relheight=1); f.tkraise()

    def _alert(self, title, text):
        w = tk.Toplevel(self); w.title(title); w.geometry("520x240"); w.transient(self); w.grab_set()
        tk.Message(w, text=text, width=480, font=("Segoe UI", 11)).pack(padx=16, pady=14)
        tk.Button(w, text="OK", command=w.destroy).pack(pady=10)

    def _chooser(self, title, opts, cur, setter):
        w = tk.Toplevel(self); w.title(title); w.geometry("380x260"); w.transient(self); w.grab_set()
        v = tk.StringVar(value=cur); tk.Label(w, text=title, font=("Segoe UI", 14, "bold")).pack(pady=12)
        box = tk.Frame(w); box.pack()
        for o in opts: tk.Radiobutton(box, text=o, variable=v, value=o, anchor="w").pack(fill="x", padx=24, pady=4)
        tk.Button(w, text="Save", command=lambda: (setter(v.get()), w.destroy(), self._alert("Saved", f"{title} set to: {v.get()}"))).pack(pady=14)

    def _home(self):
        f = self.home
        tk.Label(f, text="Movie Hangman", fg="#FFD54F", bg="#111", font=("Segoe UI", 28, "bold")).pack(pady=26)
        tk.Label(f, text="PH Titles • Artists • Lines  |  Easy • Medium • Hard", fg="#EEE", bg="#111", font=("Segoe UI", 12)).pack(pady=(0, 18))
        r1 = tk.Frame(f, bg="#111"); r1.pack(pady=8)
        tk.Button(r1, text="Start", width=18, command=self._start).grid(row=0, column=0, padx=8, pady=8)
        tk.Button(r1, text="Choose Genre", width=18, command=lambda: self._chooser("Genre", list(self.data.keys()), self.genre, self._set_genre)).grid(row=0, column=1, padx=8, pady=8)
        tk.Button(r1, text="Choose Difficulty", width=18, command=lambda: self._chooser("Difficulty", ["Easy", "Medium", "Hard"], self.difficulty, self._set_diff)).grid(row=0, column=2, padx=8, pady=8)
        r2 = tk.Frame(f, bg="#111"); r2.pack(pady=8)
        self.safe_btn = tk.Button(r2, text="", width=18, command=self._toggle_safe); self.safe_btn.grid(row=0, column=0, padx=8, pady=8)
        tk.Button(r2, text="How to Play", width=18, command=lambda: self._alert("How to Play",
            "• Choose Genre and Difficulty\n• Type letters/numbers to guess\n• Easy: Titles/Artists\n• Medium: Lines/Artists\n• Hard: Titles/Artists/Lines\n• Lose: Restart, Jump Scare (if Safe Mode OFF), or Truth/Dare")).grid(row=0, column=1, padx=8, pady=8)
        tk.Button(r2, text="Exit", width=18, command=self.destroy).grid(row=0, column=2, padx=8, pady=8)
        tk.Label(f, text=("Content warning: flashing visual. Turn Safe Mode ON to disable jump scare." if _JS_READY else "Jump scare helper missing; only Restart/Truth-Dare available."), fg="#AAA", bg="#111", font=("Segoe UI", 9)).pack(side="bottom", pady=8)
        self._refresh_safe()

    def _toggle_safe(self):
        self.safe_mode = not self.safe_mode; self._alert("Safe Mode", f"Safe Mode is now {'ON (jump scare disabled)' if self.safe_mode else 'OFF'}"); self._refresh_safe()
    def _refresh_safe(self):
        self.safe_btn.config(text=f"Safe Mode: {'ON' if self.safe_mode else 'OFF'}")
    def _set_genre(self, g): self.genre = g
    def _set_diff(self, d): self.difficulty = d
    def _start(self): self._show(self.game); self._new(); self.game.focus_set()

    def _game(self):
        f = self.game; top = tk.Frame(f); top.pack(fill="x", pady=8)
        self.info = tk.Label(top, text="", font=("Segoe UI", 12)); self.info.pack(side="left", padx=12)
        tk.Button(top, text="New", command=self._new).pack(side="right", padx=6)
        tk.Button(top, text="Back", command=lambda: self._show(self.home)).pack(side="right", padx=6)
        self.cv = tk.Canvas(f, width=380, height=300, bg="#F7F7F7", highlightthickness=1, highlightbackground="#CCC"); self.cv.pack(pady=6)
        self.cat = tk.Label(f, text="Category: -", font=("Segoe UI", 12, "bold")); self.cat.pack(pady=(4, 2))
        self.mask = tk.Label(f, text="_ _ _ _", font=("Consolas", 22, "bold")); self.mask.pack(pady=6)
        self.lives = tk.Label(f, text="Lives: -", font=("Segoe UI", 12)); self.lives.pack()
        f.bind_all("<Key>", self._onkey)

    def _set_lives(self):
        self.max_lives = 8 if self.difficulty == "Easy" else 7 if self.difficulty == "Medium" else 6

    def _pick(self):
        pool = self.data.get(self.genre, self.data["Action"])
        kinds = ["titles", "artists"] if self.difficulty == "Easy" else ["lines", "artists"] if self.difficulty == "Medium" else ["titles", "artists", "lines"]
        k = kinds[self.prng.randrange(len(kinds))]
        items = pool[k]; i = self.prng.randrange(len(items))
        return _sanitize(items[i]), {"titles": "Movie Title", "artists": "Artist Name", "lines": "Movie Line"}[k]

    def _new(self):
        self._set_lives(); self.guessed = set(); self.wrong = 0
        self.answer, self.category = self._pick()
        self.info.config(text=f"Genre: {self.genre}  |  Difficulty: {self.difficulty}")
        self.cat.config(text=f"Category: {self.category}")
        self.mask.config(text=_mask(self.answer, self.guessed))
        self.lives.config(text=f"Lives: {self.max_lives - self.wrong}")
        self._draw()

    def _draw(self):
        c = self.cv; c.delete("all")
        c.create_line(30, 280, 160, 280, width=4); c.create_line(60, 280, 60, 40, width=4)
        c.create_line(57, 40, 200, 40, width=4); c.create_line(200, 40, 200, 70, width=4)
        w = self.wrong
        if w >= 1: c.create_oval(180, 70, 220, 110, width=3)
        if w >= 2: c.create_line(200, 110, 200, 180, width=3)
        if w >= 3: c.create_line(200, 130, 170, 150, width=3)
        if w >= 4: c.create_line(200, 130, 230, 150, width=3)
        if w >= 5: c.create_line(200, 180, 180, 220, width=3)
        if w >= 6: c.create_line(200, 180, 220, 220, width=3)
        if w >= 7:
            c.create_line(190, 82, 195, 88, width=2); c.create_line(195, 82, 190, 88, width=2)
        if w >= 8:
            c.create_line(205, 82, 210, 88, width=2); c.create_line(210, 82, 205, 88, width=2)

    def _onkey(self, e):
        ch = (e.char or "").upper()
        if not ch or (not ch.isalnum()) or self.wrong >= self.max_lives: return
        if ch in self.guessed: return
        self.guessed.add(ch)
        if ch in [c.upper() for c in self.answer if c.isalnum()]:
            self.mask.config(text=_mask(self.answer, self.guessed))
            if _solved(self.answer, self.guessed):
                self._alert("Panalo", "Great! You solved it.\n\n" + self.answer); self._new()
        else:
            self.wrong += 1; self._draw(); self.lives.config(text=f"Lives: {self.max_lives - self.wrong}")
            if self.wrong >= self.max_lives: self._lose()

    def _lose(self):
        pick = self.prng.randrange(3)
        if pick == 0 and (not self.safe_mode) and _JS_READY:
            _run_jumpscare(self, on_done=lambda: (self._alert("Talo", f"Ang sagot ay:\n\n{self.answer}\n\nMag-uumpisa muli!"), self._new()))
        elif pick == 1:
            self._alert("Talo", f"Ang sagot ay:\n\n{self.answer}\n\nMag-uumpisa muli!"); self._new()
        else:
            self._truth_or_dare()

    def _truth_or_dare(self):
        T=["Ano ang pinaka-nahirapan ka sa coding ngayon?","May pagkakataon bang kunwari gumana ang code mo kahit hindi?","Aling task ang iniwasan mo at bakit?"]
        D=["I-explain ang code mo sa kaklase sa loob ng 30 segundo.","Palitan pansamantala ang pangalan ng variable (ibalik din agad).","Maglagay ng malinaw na comment ngayon."]
        w = tk.Toplevel(self); w.title("Truth or Dare"); w.geometry("420x260"); w.transient(self); w.grab_set()
        tk.Label(w, text="Truth or Dare?", font=("Segoe UI", 16, "bold")).pack(pady=10)
        tk.Label(w, text=f"(Ang sagot ay: {self.answer})", fg="#666").pack()
        out = tk.Text(w, height=6, wrap="word"); out.pack(padx=12, pady=10, fill="both", expand=True)
        def pick(pool):
            if not pool: return
            out.delete("1.0", "end"); out.insert("end", pool[self.prng.randrange(len(pool))])
        r = tk.Frame(w); r.pack(pady=6)
        tk.Button(r, text="Truth", command=lambda: pick(T)).pack(side="left", padx=8)
        tk.Button(r, text="Dare", command=lambda: pick(D)).pack(side="left", padx=8)
        tk.Button(r, text="OK (Restart)", command=lambda: [w.destroy(), self._new()]).pack(side="left", padx=8)

if __name__ == "__main__":
    App().mainloop()
