import math
import random
import tkinter as tk
from tkinter import ttk


# Retro arcade palette
BG_DARK = "#16192c"
BG_PANEL = "#1e223d"
FRAME_BLUE = "#5c6bc0"
FRAME_DARK = "#2d3561"
SLOT_EMPTY = "#283044"
TEXT_WHITE = "#f8fafc"
TEXT_MUTED = "#cbd5e1"
GOLD = "#f5b041"
GOLD_LIGHT = "#fde68a"

RED_MAIN = "#dc2626"
RED_DARK = "#991b1b"
RED_LIGHT = "#fca5a5"

BLUE_MAIN = "#2563eb"
BLUE_DARK = "#1e3a8a"
BLUE_LIGHT = "#93c5fd"

PIXEL_HEART = [
    "01100110",
    "11111111",
    "11111111",
    "11111111",
    "01111110",
    "00111100",
    "00011000",
]

SPARK_COLORS = ["#facc15", "#ef4444", "#38bdf8", "#fb923c", "#4ade80", "#f472b6", "#ffffff"]


class WinnerOverlayWindow:
    """Small floating retro winner popup with animated firecrackers."""

    def __init__(self, parent: tk.Tk, title_text: str, detail_text: str, accent_color: str, on_resume, on_new_game):
        self.parent = parent
        self.on_resume = on_resume
        self.on_new_game = on_new_game
        self.after_id = None
        self.particles = []
        self.burst_timer = 0

        self.win = tk.Toplevel(parent)
        self.win.title("Match Result")
        self.win.configure(bg=GOLD, padx=4, pady=4)
        self.win.resizable(False, False)
        self.win.transient(parent)
        self.win.attributes("-topmost", True)
        self.win.protocol("WM_DELETE_WINDOW", self.resume)

        outer = tk.Frame(self.win, bg=BG_DARK, padx=14, pady=12)
        outer.pack(fill="both", expand=True)

        # Firecracker animation canvas
        self.canvas = tk.Canvas(outer, width=390, height=130, bg="#0b0d1a", highlightthickness=2, highlightbackground=FRAME_BLUE)
        self.canvas.pack()

        tk.Label(
            outer,
            text=title_text,
            bg=BG_DARK,
            fg=accent_color,
            font=("Courier New", 20, "bold"),
            pady=4,
        ).pack()

        tk.Label(
            outer,
            text=detail_text,
            bg=BG_DARK,
            fg=TEXT_WHITE,
            font=("Courier New", 11, "bold"),
        ).pack(pady=(0, 10))

        btn_row = tk.Frame(outer, bg=BG_DARK)
        btn_row.pack()

        tk.Button(
            btn_row,
            text="RESUME",
            command=self.resume,
            bg="#e2e8f0",
            fg="#0f172a",
            activebackground="#cbd5e1",
            font=("Courier New", 11, "bold"),
            relief="raised",
            bd=3,
            padx=18,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=8)

        tk.Button(
            btn_row,
            text="NEW GAME",
            command=self.new_game,
            bg=GOLD,
            fg="#0f172a",
            activebackground=GOLD_LIGHT,
            font=("Courier New", 11, "bold"),
            relief="raised",
            bd=3,
            padx=18,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=8)

        self._center_over_parent()
        self._spawn_burst(100, 58)
        self._spawn_burst(290, 58)
        self._animate()

    def _center_over_parent(self):
        self.parent.update_idletasks()
        self.win.update_idletasks()
        px = self.parent.winfo_rootx()
        py = self.parent.winfo_rooty()
        pw = self.parent.winfo_width()
        ph = self.parent.winfo_height()
        ww = self.win.winfo_width()
        wh = self.win.winfo_height()
        x = px + max(0, (pw - ww) // 2)
        y = py + max(0, (ph - wh) // 2)
        self.win.geometry(f"+{x}+{y}")

    def _spawn_burst(self, cx: float, cy: float):
        count = 22
        for i in range(count):
            angle = (2 * math.pi * i / count) + random.uniform(-0.15, 0.15)
            speed = random.uniform(1.6, 4.8)
            self.particles.append({
                "x": cx,
                "y": cy,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "life": random.randint(18, 32),
                "size": random.choice([3, 4, 5]),
                "color": random.choice(SPARK_COLORS),
            })

    def _animate(self):
        if not self.win.winfo_exists():
            return

        self.canvas.delete("all")
        self.burst_timer += 1
        if self.burst_timer % 24 == 0:
            self._spawn_burst(random.uniform(55, 335), random.uniform(26, 78))

        alive = []
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.12  # slight gravity
            p["vx"] *= 0.97
            p["life"] -= 1
            if p["life"] > 0:
                s = p["size"]
                self.canvas.create_rectangle(
                    p["x"] - s / 2,
                    p["y"] - s / 2,
                    p["x"] + s / 2,
                    p["y"] + s / 2,
                    fill=p["color"],
                    outline="",
                )
                alive.append(p)
        self.particles = alive

        self.after_id = self.win.after(35, self._animate)

    def close(self):
        if self.after_id is not None:
            try:
                self.win.after_cancel(self.after_id)
            except tk.TclError:
                pass
            self.after_id = None
        if self.win.winfo_exists():
            self.win.destroy()

    def resume(self):
        self.close()
        if self.on_resume:
            self.on_resume()

    def new_game(self):
        self.close()
        if self.on_new_game:
            self.on_new_game()


class SharedMachineSlotsRetroGUI:
    NUM_SLOTS = 6
    JOBS_PER_PLAYER = 3

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Competing for Shared Machine Slots — Retro Arcade Edition")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)

        # Controls state
        self.turns_var = tk.IntVar(value=2)
        self.first_player_var = tk.StringVar(value="A")
        self.mode_var = tk.StringVar(value="Asymmetric")
        self._syncing_controls = False

        self.seed_counter = 0
        self.current_seed = None
        self.initial_jobs = None
        self.initial_turns = 2
        self.initial_first_player = "A"
        self.initial_mode = "Asymmetric"

        # Game state
        self.slots = [None] * self.NUM_SLOTS
        self.jobs = {"A": [], "B": []}
        self.selected_job_id = None
        self.current_player = "A"
        self.turns_left = {"A": 2, "B": 2}
        self.history = []
        self.game_over = False
        self.winner_popup = None

        self.mono_font = ("Courier New", 10, "bold")
        self.mono_sm = ("Courier New", 9, "bold")
        self.mono_lg = ("Courier New", 13, "bold")

        self._build_ui()
        self.new_game()

    def _build_ui(self):
        # 1. TOP HUD: Hearts + Payoff Banner + Scores
        hud = tk.Frame(self.root, bg=BG_DARK, padx=18, pady=12)
        hud.pack(fill="x")

        # Left (Player A)
        left_hud = tk.Frame(hud, bg=BG_DARK)
        left_hud.pack(side="left", anchor="n")
        self.hearts_canvas_a = tk.Canvas(left_hud, width=156, height=40, bg=BG_DARK, highlightthickness=0)
        self.hearts_canvas_a.pack(anchor="w")

        tag_a = tk.Frame(left_hud, bg=RED_MAIN, bd=2, relief="raised", padx=10, pady=3)
        tag_a.pack(anchor="w", pady=(4, 2))
        tk.Label(tag_a, text="PLAYER A (RED)", bg=RED_MAIN, fg=TEXT_WHITE, font=self.mono_font).pack()
        self.score_a_label = tk.Label(left_hud, text="SCORE: 0", bg=BG_DARK, fg=GOLD, font=self.mono_lg)
        self.score_a_label.pack(anchor="w", pady=(2, 0))

        # Center (Gold Payoff Banner)
        center_hud = tk.Frame(hud, bg=BG_DARK)
        center_hud.pack(side="left", expand=True)
        payoff_outer = tk.Frame(center_hud, bg=GOLD, padx=3, pady=3)
        payoff_outer.pack(pady=10)
        payoff_inner = tk.Frame(payoff_outer, bg=BG_PANEL, padx=22, pady=8)
        payoff_inner.pack()
        self.payoff_label = tk.Label(payoff_inner, text="PAYOFF A: +0 | B: +0", bg=BG_PANEL, fg=TEXT_WHITE, font=self.mono_lg)
        self.payoff_label.pack()

        # Right (Player B)
        right_hud = tk.Frame(hud, bg=BG_DARK)
        right_hud.pack(side="right", anchor="n")
        self.hearts_canvas_b = tk.Canvas(right_hud, width=156, height=40, bg=BG_DARK, highlightthickness=0)
        self.hearts_canvas_b.pack(anchor="e")

        tag_b = tk.Frame(right_hud, bg=BLUE_MAIN, bd=2, relief="raised", padx=10, pady=3)
        tag_b.pack(anchor="e", pady=(4, 2))
        tk.Label(tag_b, text="PLAYER B (BLUE)", bg=BLUE_MAIN, fg=TEXT_WHITE, font=self.mono_font).pack()
        self.score_b_label = tk.Label(right_hud, text="SCORE: 0", bg=BG_DARK, fg="#38bdf8", font=self.mono_lg)
        self.score_b_label.pack(anchor="e", pady=(2, 0))

        # 2. MACHINE SLOTS FRAME
        board_outer = tk.Frame(self.root, bg=FRAME_BLUE, bd=3, relief="ridge", padx=4, pady=4)
        board_outer.pack(fill="x", padx=20, pady=(0, 12))

        board_inner = tk.Frame(board_outer, bg=FRAME_DARK, padx=10, pady=8)
        board_inner.pack(fill="x")

        self.turn_banner_top = tk.Label(
            board_inner,
            text="6 SINGLE-MACHINE SLOTS - PLAYER A's TURN!",
            bg=FRAME_DARK,
            fg=TEXT_WHITE,
            font=self.mono_font,
        )
        self.turn_banner_top.pack(pady=(0, 8))

        slots_row = tk.Frame(board_inner, bg=FRAME_DARK)
        slots_row.pack()

        self.slot_buttons = []
        for i in range(self.NUM_SLOTS):
            cell = tk.Frame(slots_row, bg=FRAME_BLUE, padx=2, pady=2)
            cell.pack(side="left", padx=5)
            btn = tk.Button(
                cell,
                width=14,
                height=5,
                bg=SLOT_EMPTY,
                fg=TEXT_WHITE,
                activebackground="#3b4764",
                activeforeground=TEXT_WHITE,
                font=self.mono_sm,
                relief="flat",
                cursor="hand2",
                command=lambda idx=i: self.on_slot_click(idx),
            )
            btn.pack()
            self.slot_buttons.append(btn)

        self.turn_banner_bottom = tk.Label(
            board_inner,
            text="6 SINGLE-MACHINE SLOTS - PLAYER A's TURN!",
            bg=FRAME_DARK,
            fg=TEXT_MUTED,
            font=self.mono_sm,
        )
        self.turn_banner_bottom.pack(pady=(8, 0))

        # 3. CHIPS ROW (Player A Red Chips | Player B Blue Chips)
        chips_row = tk.Frame(self.root, bg=BG_DARK, padx=20, pady=6)
        chips_row.pack(fill="x")

        a_col = tk.Frame(chips_row, bg=BG_DARK)
        a_col.pack(side="left")
        self.chip_canvases = {"A": [], "B": []}
        chips_a_frame = tk.Frame(a_col, bg=BG_DARK)
        chips_a_frame.pack()
        for i in range(self.JOBS_PER_PLAYER):
            c = tk.Canvas(chips_a_frame, width=102, height=102, bg=BG_DARK, highlightthickness=0, cursor="hand2")
            c.pack(side="left", padx=8)
            c.bind("<Button-1>", lambda e, idx=i: self.on_chip_click("A", idx))
            self.chip_canvases["A"].append(c)

        self.pass_btn_a = tk.Button(
            a_col,
            text="PASS TURN (A)",
            command=lambda: self.pass_turn("A"),
            bg="#e2e8f0",
            fg="#0f172a",
            font=self.mono_font,
            relief="raised",
            bd=3,
            pady=4,
            cursor="hand2",
        )
        self.pass_btn_a.pack(fill="x", padx=8, pady=(8, 0))

        b_col = tk.Frame(chips_row, bg=BG_DARK)
        b_col.pack(side="right")
        chips_b_frame = tk.Frame(b_col, bg=BG_DARK)
        chips_b_frame.pack()
        for i in range(self.JOBS_PER_PLAYER):
            c = tk.Canvas(chips_b_frame, width=102, height=102, bg=BG_DARK, highlightthickness=0, cursor="hand2")
            c.pack(side="left", padx=8)
            c.bind("<Button-1>", lambda e, idx=i: self.on_chip_click("B", idx))
            self.chip_canvases["B"].append(c)

        self.pass_btn_b = tk.Button(
            b_col,
            text="PASS TURN (B)",
            command=lambda: self.pass_turn("B"),
            bg="#e2e8f0",
            fg="#0f172a",
            font=self.mono_font,
            relief="raised",
            bd=3,
            pady=4,
            cursor="hand2",
        )
        self.pass_btn_b.pack(fill="x", padx=8, pady=(8, 0))

        # 4. SETTINGS + MOVE HISTORY
        mid_row = tk.Frame(self.root, bg=BG_DARK, padx=20, pady=8)
        mid_row.pack(fill="x")

        cfg_outer = tk.Frame(mid_row, bg="#94a3b8", bd=2, relief="ridge", padx=2, pady=2)
        cfg_outer.pack(side="left", fill="y", padx=(0, 8))
        cfg = tk.Frame(cfg_outer, bg=BG_PANEL, padx=10, pady=12)
        cfg.pack(fill="both", expand=True)

        tk.Label(cfg, text="TURNS/PLAYER (T):", bg=BG_PANEL, fg=TEXT_WHITE, font=self.mono_sm).pack(side="left", padx=(0, 4))
        ttk.Spinbox(cfg, from_=1, to=3, width=3, textvariable=self.turns_var, command=self._on_control_change).pack(side="left", padx=(0, 10))

        tk.Label(cfg, text="FIRST:", bg=BG_PANEL, fg=TEXT_WHITE, font=self.mono_sm).pack(side="left", padx=(0, 4))
        first_cb = ttk.Combobox(cfg, values=["A", "B"], width=3, state="readonly", textvariable=self.first_player_var)
        first_cb.pack(side="left", padx=(0, 10))
        self.first_player_var.trace_add("write", lambda *_: self._on_control_change())

        tk.Label(cfg, text="PRESET:", bg=BG_PANEL, fg=TEXT_WHITE, font=self.mono_sm).pack(side="left", padx=(0, 4))
        preset_cb = ttk.Combobox(
            cfg,
            values=["Asymmetric", "Tight Deadlines", "Symmetric"],
            width=15,
            state="readonly",
            textvariable=self.mode_var,
        )
        preset_cb.pack(side="left")
        self.mode_var.trace_add("write", lambda *_: self._on_control_change())

        log_outer = tk.Frame(mid_row, bg="#94a3b8", bd=2, relief="ridge", padx=2, pady=2)
        log_outer.pack(side="left", fill="both", expand=True)
        log_box = tk.Frame(log_outer, bg=BG_PANEL, padx=8, pady=4)
        log_box.pack(fill="both", expand=True)

        tk.Label(log_box, text="MOVE HISTORY", bg=BG_PANEL, fg=TEXT_WHITE, font=self.mono_sm).pack(anchor="w")
        self.log_text = tk.Text(
            log_box,
            height=3,
            state="disabled",
            bg=BG_DARK,
            fg=TEXT_MUTED,
            relief="flat",
            font=("Courier New", 8),
        )
        self.log_text.pack(fill="x", pady=(2, 0))

        # 5. BOTTOM ACTION BUTTONS
        actions = tk.Frame(self.root, bg=BG_DARK, pady=10)
        actions.pack()

        tk.Button(
            actions,
            text="NEW GAME (FRESH VALUES)",
            command=self.new_game,
            bg="#0f172a",
            fg=TEXT_WHITE,
            activebackground="#1e293b",
            activeforeground=TEXT_WHITE,
            font=self.mono_font,
            relief="raised",
            bd=3,
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=8)

        tk.Button(
            actions,
            text="RESET GAME",
            command=self.reset_game,
            bg="#fef08a",
            fg="#78350f",
            activebackground="#fde047",
            font=self.mono_font,
            relief="raised",
            bd=3,
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=8)

        tk.Button(
            actions,
            text="UNDO",
            command=self.undo_move,
            bg="#e2e8f0",
            fg="#0f172a",
            activebackground="#cbd5e1",
            font=self.mono_font,
            relief="raised",
            bd=3,
            padx=16,
            pady=6,
            cursor="hand2",
        ).pack(side="left", padx=8)

    def _on_control_change(self):
        if not self._syncing_controls:
            self.new_game()

    def _close_winner_popup(self):
        if self.winner_popup is not None:
            self.winner_popup.close()
            self.winner_popup = None

    # --- DRAWING HELPERS ---
    def _draw_hearts(self, canvas: tk.Canvas, filled_count: int, total: int, fill_color: str):
        canvas.delete("all")
        pixel = 4
        spacing = 48
        for idx in range(max(total, 3)):
            x0 = idx * spacing + 8
            y0 = 6
            is_full = idx < filled_count
            color = fill_color if is_full else "#334155"
            outline = "#f8fafc" if is_full else "#475569"
            for r, row in enumerate(PIXEL_HEART):
                for c, ch in enumerate(row):
                    if ch == "1":
                        px = x0 + c * pixel
                        py = y0 + r * pixel
                        canvas.create_rectangle(px, py, px + pixel, py + pixel, fill=color, outline=outline if is_full and r == 0 else "")

    def _draw_chip(self, canvas: tk.Canvas, job: dict, is_selected: bool):
        canvas.delete("all")
        owner = job["owner"]
        base = RED_MAIN if owner == "A" else BLUE_MAIN
        dark = RED_DARK if owner == "A" else BLUE_DARK
        light = RED_LIGHT if owner == "A" else BLUE_LIGHT

        if job["used"]:
            base = "#334155"
            dark = "#1e293b"
            stripe = "#475569"
            text_col = "#94a3b8"
        else:
            stripe = "#f8fafc"
            text_col = "#ffffff"

        cx, cy = 51, 51
        if is_selected and not job["used"] and not self.game_over:
            canvas.create_oval(3, 3, 99, 99, outline=GOLD_LIGHT, width=4)

        canvas.create_oval(8, 8, 94, 94, fill=base, outline=dark, width=3)

        for angle in range(0, 360, 45):
            canvas.create_arc(8, 8, 94, 94, start=angle - 10, extent=20, style="arc", outline=stripe, width=7)

        canvas.create_oval(20, 20, 82, 82, fill=dark if not job["used"] else "#1e293b", outline=light if not job["used"] else "#475569", width=2)

        canvas.create_text(cx, cy - 10, text=f"{job['id']}: {job['value']}", fill=text_col, font=self.mono_sm)
        if job["used"]:
            status = "OK" if job["slot"] <= job["deadline"] else "LATE"
            canvas.create_text(cx, cy + 10, text=f"S{job['slot']} {status}", fill=text_col, font=("Courier New", 8, "bold"))
        else:
            canvas.create_text(cx, cy + 10, text=f"(DL: {job['deadline']})", fill=text_col, font=("Courier New", 8, "bold"))

    # --- GAME LOGIC ---
    def _generate_jobs(self, rng: random.Random, mode: str):
        vals_a = sorted([rng.randint(5, 16) for _ in range(self.JOBS_PER_PLAYER)], reverse=True)
        dls_a = [2, 3, 4] if mode == "Tight Deadlines" else sorted([rng.randint(2, self.NUM_SLOTS) for _ in range(self.JOBS_PER_PLAYER)])

        jobs_a = [
            {"id": f"A{i+1}", "owner": "A", "value": vals_a[i], "deadline": dls_a[i], "used": False, "slot": None}
            for i in range(self.JOBS_PER_PLAYER)
        ]

        if mode == "Symmetric":
            jobs_b = [
                {"id": f"B{i+1}", "owner": "B", "value": jobs_a[i]["value"], "deadline": jobs_a[i]["deadline"], "used": False, "slot": None}
                for i in range(self.JOBS_PER_PLAYER)
            ]
        else:
            vals_b = sorted([rng.randint(5, 16) for _ in range(self.JOBS_PER_PLAYER)], reverse=True)
            dls_b = [2, 3, 4] if mode == "Tight Deadlines" else sorted([rng.randint(2, self.NUM_SLOTS) for _ in range(self.JOBS_PER_PLAYER)])
            jobs_b = [
                {"id": f"B{i+1}", "owner": "B", "value": vals_b[i], "deadline": dls_b[i], "used": False, "slot": None}
                for i in range(self.JOBS_PER_PLAYER)
            ]

        return {"A": jobs_a, "B": jobs_b}

    def _clone_jobs(self, jobs_dict):
        return {p: [dict(j) for j in jobs_dict[p]] for p in ("A", "B")}

    def new_game(self):
        self._close_winner_popup()
        self.seed_counter += 1
        seed = random.SystemRandom().randint(100000, 999999)
        rng = random.Random(seed)

        t_turns = max(1, min(3, int(self.turns_var.get())))
        self._syncing_controls = True
        self.turns_var.set(t_turns)
        self._syncing_controls = False

        self.current_seed = seed
        self.initial_turns = t_turns
        self.initial_first_player = self.first_player_var.get()
        self.initial_mode = self.mode_var.get()
        self.initial_jobs = self._generate_jobs(rng, self.initial_mode)

        self._apply_initial_state(
            f"--- NEW GAME (SEED {seed}, {self.initial_mode.upper()}, T={t_turns}, FIRST={self.initial_first_player}) ---"
        )

    def reset_game(self):
        """Restart from the exact initial values/jobs without regenerating numbers."""
        self._close_winner_popup()
        if self.initial_jobs is None:
            self.new_game()
            return

        self._syncing_controls = True
        self.turns_var.set(self.initial_turns)
        self.first_player_var.set(self.initial_first_player)
        self.mode_var.set(self.initial_mode)
        self._syncing_controls = False

        self._apply_initial_state(
            f"--- RESET GAME (SAME VALUES, SEED {self.current_seed}, T={self.initial_turns}, FIRST={self.initial_first_player}) ---"
        )

    def _apply_initial_state(self, header_line: str):
        self.slots = [None] * self.NUM_SLOTS
        self.jobs = self._clone_jobs(self.initial_jobs)
        self.current_player = self.initial_first_player
        self.turns_left = {"A": self.initial_turns, "B": self.initial_turns}
        self.history = []
        self.game_over = False
        self.selected_job_id = self.jobs[self.current_player][0]["id"]
        self._append_log(header_line, clear=True)
        self.refresh_ui()

    def on_chip_click(self, owner: str, idx: int):
        if self.game_over or owner != self.current_player:
            return
        job = self.jobs[owner][idx]
        if not job["used"]:
            self.selected_job_id = job["id"]
            self.refresh_ui()

    def _find_job(self, job_id: str):
        for owner in ("A", "B"):
            for j in self.jobs[owner]:
                if j["id"] == job_id:
                    return j
        return None

    def on_slot_click(self, slot_idx: int):
        if self.game_over or self.slots[slot_idx] is not None or self.turns_left[self.current_player] <= 0:
            return

        job = self._find_job(self.selected_job_id) if self.selected_job_id else None
        if not job or job["owner"] != self.current_player or job["used"]:
            unused = [j for j in self.jobs[self.current_player] if not j["used"]]
            if not unused:
                return
            job = unused[0]

        snapshot = self._snapshot()
        job["used"] = True
        job["slot"] = slot_idx + 1
        self.slots[slot_idx] = {
            "owner": self.current_player,
            "job_id": job["id"],
            "value": job["value"],
            "deadline": job["deadline"],
        }
        self.turns_left[self.current_player] -= 1
        earned = job["value"] if (slot_idx + 1) <= job["deadline"] else 0
        line = f"{self.current_player}: {job['id']} -> SLOT {slot_idx+1} (DL {job['deadline']}, +{earned})"
        self.history.append((snapshot, line))
        self._append_log(line)
        self._advance_turn()

    def pass_turn(self, player: str):
        if self.game_over or player != self.current_player or self.turns_left[self.current_player] <= 0:
            return
        snapshot = self._snapshot()
        self.turns_left[self.current_player] -= 1
        line = f"{self.current_player}: PASS TURN"
        self.history.append((snapshot, line))
        self._append_log(line)
        self._advance_turn()

    def _advance_turn(self):
        if self.turns_left["A"] <= 0 and self.turns_left["B"] <= 0:
            self.game_over = True
            va, vb = self._compute_values()
            diff = va - vb
            if diff > 0:
                outcome = "PLAYER A WINS!"
                accent = RED_LIGHT
            elif diff < 0:
                outcome = "PLAYER B WINS!"
                accent = BLUE_LIGHT
            else:
                outcome = "IT'S A DRAW!"
                accent = GOLD_LIGHT

            self._append_log(f"GAME OVER: A={va}, B={vb}, PAYOFF A={diff:+d} ({outcome})")
            self.refresh_ui()
            self._show_winner_popup(outcome, f"SCORE A: {va}  |  SCORE B: {vb}  |  PAYOFF A: {diff:+d}", accent)
        else:
            other = "B" if self.current_player == "A" else "A"
            if self.turns_left[other] > 0:
                self.current_player = other
            unused = [j for j in self.jobs[self.current_player] if not j["used"]]
            self.selected_job_id = unused[0]["id"] if unused else None
            self.refresh_ui()

    def _show_winner_popup(self, title_text: str, detail_text: str, accent_color: str):
        self._close_winner_popup()
        self.winner_popup = WinnerOverlayWindow(
            parent=self.root,
            title_text=title_text,
            detail_text=detail_text,
            accent_color=accent_color,
            on_resume=self.refresh_ui,
            on_new_game=self.new_game,
        )

    def undo_move(self):
        self._close_winner_popup()
        if not self.history:
            return
        snapshot, _ = self.history.pop()
        self._restore(snapshot)
        self._append_log("UNDO LAST MOVE")
        self.refresh_ui()

    def _snapshot(self):
        return {
            "slots": [dict(s) if s else None for s in self.slots],
            "jobs": self._clone_jobs(self.jobs),
            "current_player": self.current_player,
            "turns_left": dict(self.turns_left),
            "selected_job_id": self.selected_job_id,
            "game_over": self.game_over,
        }

    def _restore(self, snap):
        self.slots = [dict(s) if s else None for s in snap["slots"]]
        self.jobs = self._clone_jobs(snap["jobs"])
        self.current_player = snap["current_player"]
        self.turns_left = dict(snap["turns_left"])
        self.selected_job_id = snap["selected_job_id"]
        self.game_over = snap["game_over"]

    def _compute_values(self):
        va = vb = 0
        for idx, s in enumerate(self.slots):
            if s is None:
                continue
            if (idx + 1) <= s["deadline"]:
                if s["owner"] == "A":
                    va += s["value"]
                else:
                    vb += s["value"]
        return va, vb

    def _append_log(self, line: str, clear: bool = False):
        self.log_text.config(state="normal")
        if clear:
            self.log_text.delete("1.0", "end")
        self.log_text.insert("end", line + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def refresh_ui(self):
        va, vb = self._compute_values()
        diff = va - vb

        self.payoff_label.config(text=f"PAYOFF A: {diff:+d} | B: {-diff:+d}")
        self.score_a_label.config(text=f"SCORE: {va}")
        self.score_b_label.config(text=f"SCORE: {vb}")

        self._draw_hearts(self.hearts_canvas_a, self.turns_left["A"], self.initial_turns, RED_MAIN)
        self._draw_hearts(self.hearts_canvas_b, self.turns_left["B"], self.initial_turns, BLUE_MAIN)

        if self.game_over:
            verdict = "PLAYER A WINS!" if diff > 0 else ("PLAYER B WINS!" if diff < 0 else "DRAW!")
            banner = f"GAME OVER — {verdict}"
        else:
            banner = f"6 SINGLE-MACHINE SLOTS - PLAYER {self.current_player}'s TURN!"
        self.turn_banner_top.config(text=banner)
        self.turn_banner_bottom.config(text=banner)

        for idx, btn in enumerate(self.slot_buttons):
            s = self.slots[idx]
            slot_num = idx + 1
            if s is None:
                btn.config(text=f"SLOT {slot_num}\n(FREE)", bg=SLOT_EMPTY, fg=TEXT_WHITE)
            else:
                on_time = slot_num <= s["deadline"]
                earned = s["value"] if on_time else 0
                status_txt = f"+{earned}" if on_time else "LATE (0)"
                bg = RED_MAIN if s["owner"] == "A" else BLUE_MAIN
                btn.config(text=f"SLOT {slot_num}\n{s['job_id']} (DL:{s['deadline']})\n{status_txt}", bg=bg, fg=TEXT_WHITE)

        for owner in ("A", "B"):
            for i, job in enumerate(self.jobs[owner]):
                is_selected = (owner == self.current_player) and (job["id"] == self.selected_job_id)
                self._draw_chip(self.chip_canvases[owner][i], job, is_selected)

        self.pass_btn_a.config(
            state="normal" if (not self.game_over and self.current_player == "A" and self.turns_left["A"] > 0) else "disabled"
        )
        self.pass_btn_b.config(
            state="normal" if (not self.game_over and self.current_player == "B" and self.turns_left["B"] > 0) else "disabled"
        )


if __name__ == "__main__":
    root = tk.Tk()
    SharedMachineSlotsRetroGUI(root)
    root.mainloop()