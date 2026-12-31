import threading
import time
import tkinter as tk
import customtkinter as ctk
from pynput import keyboard
from pynput.mouse import Button, Controller as MouseController
import random
from game_engine import GameState, SaveManager

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class VectorIcon(tk.Canvas):
    #draws stuff
    def __init__(self, master, icon_type: str, size: int = 28, color: str = "#38BDF8", bg: str = "#1E293B"):
        super().__init__(master, width=size, height=size, bg=bg, highlightthickness=0)
        self.icon_type = icon_type
        self.size = size
        self.color = color
        self._draw()

    def _draw(self):
        s = self.size
        if self.icon_type == "cursor":
            pts = [
                s * 0.22, s * 0.14,
                s * 0.22, s * 0.82,
                s * 0.42, s * 0.64,
                s * 0.56, s * 0.88,
                s * 0.68, s * 0.82,
                s * 0.54, s * 0.58,
                s * 0.80, s * 0.58,
            ]
            self.create_polygon(pts, fill=self.color, outline="#FFFFFF", width=1.5)

        elif self.icon_type == "bolt":
            #lightnig bolt
            pts = [
                s * 0.56, s * 0.10,
                s * 0.24, s * 0.54,
                s * 0.48, s * 0.54,
                s * 0.40, s * 0.90,
                s * 0.76, s * 0.44,
                s * 0.52, s * 0.44,
            ]
            self.create_polygon(pts, fill=self.color, outline="")

        elif self.icon_type == "ammo":
            #battery & icon
            self.create_rectangle(s * 0.22, s * 0.26, s * 0.78, s * 0.86, outline=self.color, width=2)
            pts = [s * 0.30, s * 0.58, s * 0.50, s * 0.34, s * 0.70, s * 0.58]
            self.create_line(pts, fill=self.color, width=2.5, capstyle=tk.ROUND, joinstyle=tk.ROUND)

        elif self.icon_type == "shop":
            self.create_rectangle(s * 0.18, s * 0.32, s * 0.82, s * 0.78, outline=self.color, width=2)
            self.create_rectangle(s * 0.18, s * 0.20, s * 0.82, s * 0.32, outline=self.color, width=2)
            self.create_line(s * 0.32, s * 0.32, s * 0.32, s * 0.78, fill=self.color, width=1)
            self.create_line(s * 0.68, s * 0.32, s * 0.68, s * 0.78, fill=self.color, width=1)

class AnnoyingAutoClickerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Annoying Auto Clicker 2000™")
        self.geometry("760x620")
        self.resizable(False, False)

        self.game_state: GameState = SaveManager.load()
        self.state_lock = threading.Lock()
        self.mouse = MouseController()

        self.autoclicker_active = False
        self.running = True
        self.last_tick = time.monotonic()
        self.last_autosave = time.monotonic()

        self.upgrade_buttons: dict [str, ctk.CTkButton] = {}
        self.upgrade_level_labels: dict [str, ctk.CTkLabel] = {}

        # 67 >>>:333
        self.active_click_seconds = 0.0
        self.six_seven_active = False
        self.six_seven_toggle = False
        self.base_window_pos: tuple[int, int] | None = None

        #must be botom me!
        self._build_ui()
        self._start_background_threads()
        self.protocol("WM_DELETE_WINDOW", self._on_close)


    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="#0F172A", corner_radius=0, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        icon_box = VectorIcon(header, "cursor", size=36, color="#38BDF8", bg="#0F172A")
        icon_box.pack(side="left", padx=(20, 10), pady=15)

        title_stack = ctk.CTkFrame(header, fg_color="transparent")
        title_stack.pack(side="left", pady=10)

        ctk.CTkLabel(
            title_stack,
            text="Annoying Auto Clicker 2000",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#F8FAFC",
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_stack,
            text="You want auto clicking? Earn em first. Hotkey: [F6] Toggle",
            font=ctk.CTkFont(size=12),
            text_color="#94A3B8",
        ).pack(anchor="w")

        #stats cards
        stats_row = ctk.CTkFrame(self, fg_color="transparent")
        stats_row.pack(fill="x", padx=20, pady=(15, 10))
        stats_row.grid_columnconfigure((0, 1, 2), weight=1)

        #earned clicks card i think?
        card1 = ctk.CTkFrame(stats_row, fg_color="#1E293B", corner_radius=12)
        card1.grid(row=0, column=0, padx=(0, 8), sticky="nsew")
        c1_top = ctk.CTkFrame(card1, fg_color="transparent")
        c1_top.pack(fill="x", padx=12, pady=(10, 0))
        VectorIcon(c1_top, "ammo", size=22, color="#22C55E", bg="#1E293B").pack(side="left")
        ctk.CTkLabel(c1_top, text="Earned Click Ammo", font=ctk.CTkFont(size=11, weight="bold"), text_color="#94A3B8").pack(side="left")
        self.lbl_ammo = ctk.CTkLabel(card1, text="0", font=ctk.CTkFont(size=26, weight="bold"), text_color="#22C55E")
        self.lbl_ammo.pack(anchor="w", padx=14, pady=(2, 10))

        #passive income cps
        card2 = ctk.CTkFrame(stats_row, fg_color="#1E293B", corner_radius=12)
        card2.grid(row=0, column=1, padx=4, sticky="nsew")
        c2_top = ctk.CTkFrame(card2, fg_color="transparent")
        c2_top.pack(fill="x", padx=12, pady=(10, 0))
        VectorIcon(c2_top, "bolt", size=22, color="#FACC15", bg="#1E293B").pack(side="left")
        ctk.CTkLabel(c2_top, text="Passive Income", font=ctk.CTkFont(size=11, weight="bold"), text_color="#94A3B8").pack(side="left")
        self.lbl_passive = ctk.CTkLabel(card2, text="0.0 / sec", font=ctk.CTkFont(size=26, weight="bold"), text_color="#FACC15")
        self.lbl_passive.pack(anchor="w", padx=14, pady=(2, 10))

        # auto clicker thingy
        card3 = ctk.CTkFrame(stats_row, fg_color="#1E293B", corner_radius=12)
        card3.grid(row=0, column=2, padx=(8, 0), sticky="nsew")
        c3_top = ctk.CTkFrame(card3, fg_color="transparent")
        c3_top.pack(fill="x", padx=12, pady=(10, 0))
        VectorIcon(c3_top, "cursor", size=22, color="#38BDF8", bg="#1E293B").pack(side="left")
        ctk.CTkLabel(c3_top, text="Real mouse speed or smthing", font=ctk.CTkFont(size=11, weight="bold"), text_color="#94A3B8").pack(side="left")
        self.lbl_real_speed = ctk.CTkLabel(card3, text="1 CPS", font=ctk.CTkFont(size=26, weight="bold"), text_color="#38BDF8")
        self.lbl_real_speed.pack(anchor="w", padx=14, pady=(2, 10))

        # main menu or some shi
        action_frame = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=12)
        action_frame.pack(fill="x", padx=20, pady=6)
        action_frame.grid_columnconfigure((0, 1), weight=1)

        # clicker but the manual one
        left_box = ctk.CTkFrame(action_frame, fg_color="transparent")
        left_box.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        self.btn_grind = ctk.CTkButton(
            left_box,
            text="Grind Clicks for me :3 (+1)",
            height=64,
            font=ctk.CTkFont(size=17, weight="bold"),
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self._on_manual_grind,
        )
        self.btn_grind.pack(fill="x")

        self.lbl_lifetime = ctk.CTkLabel(
            left_box,
            text="Lifetime Earned: 0 | Clicks Fired: 0",
            font=ctk.CTkFont(size=11),
            text_color="#94A3B8",
        )
        self.lbl_lifetime.pack(pady=(6, 0))

        # fire clicks 
        right_box = ctk.CTkFrame(action_frame, fg_color="transparent")
        right_box.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")

        self.btn_toggle_real = ctk.CTkButton(
            right_box,
            text="Arm Auto Clicker 2000 [F6]",
            height=64,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._toggle_autoclicker,
        )
        self.btn_toggle_real.pack(fill="x")

        self.lbl_status = ctk.CTkLabel(
            right_box,
            text="Status: Disarmed (move mouse to target and press [F6])",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#94A3B8",
        )
        self.lbl_status.pack(pady=(6, 0))

        #upgrade shop place
        shop_header = ctk.CTkFrame(self, fg_color="transparent")
        shop_header.pack(fill="x", padx=20, pady=(10, 4))
        VectorIcon(shop_header, "shop", size=22, color="#A855F7", bg="#242424").pack(side="left")
        ctk.CTkLabel(
            shop_header,
            text="Click Economy Upgrade Shop",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#E2E8F0",
        ).pack(side="left")

        shop_scroll = ctk.CTkScrollableFrame(self, fg_color="#0F172A", corner_radius=12, height=235)
        shop_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        for key, upg in self.game_state.upgrades.items():
            row = ctk.CTkFrame(shop_scroll, fg_color="#1E283B", corner_radius=8)
            row.pack(fill="x", padx=6, pady=5)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", padx=12, pady=8)

            top_line = ctk.CTkFrame(info, fg_color="transparent")
            top_line.pack(anchor="w")

            ctk.CTkLabel(
                top_line,
                text=upg.name,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#F8FAFC",
            ).pack(side="left")

            lvl_lbl = ctk.CTkLabel(
                top_line,
                text=f" [Lvl {upg.level}]",
                text_color="#A855F7",
            )
            lvl_lbl.pack(side="left")
            self.upgrade_level_labels[key] = lvl_lbl

            ctk.CTkLabel(
                info,
                text=upg.description,
                font=ctk.CTkFont(size=12),
                text_color="#94A3B8",
            ).pack(anchor="w")

            buy_btn = ctk.CTkButton(
                row,
                text=f"Buy ({upg.current_cost:,})",
                width=130,
                height=38,
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda k=key: self._on_buy_upgrade(k),
            )
            buy_btn.pack(side="right", padx=12, pady=8)
            self.upgrade_buttons[key] = buy_btn

    def _on_manual_grind(self):
        with self.state_lock:
            self.game_state.manual_click()

    def _on_buy_upgrade(self, key: str):
        with self.state_lock:
            self.game_state.try_buy_upgrade(key)

    def _toggle_autoclicker(self):
        with self.state_lock:
            self.autoclicker_active = not self.autoclicker_active

    def _start_background_threads(self):
        threading.Thread(target=self._real_clicker_worker, daemon=True).start()

        listener = keyboard.GlobalHotKeys({"<f6>": self._toggle_autoclicker})
        listener.daemon = True
        listener.start()

        self._ui_loop()

    def _real_clicker_worker(self):
        while self.running:
            with self.state_lock:
                active = self.autoclicker_active
            if not active:
                time.sleep(0.05)
                continue

            with self.state_lock:
                cps = self.game_state.real_autoclicker_cps
                can_click = self.game_state.try_consume_real_click()
                if not can_click:
                    self.autoclicker_active = False

            if can_click:
                self.mouse.click(Button.left, 1)
                time.sleep(1.0 / max(1, cps))
            else:
                self.after(0, self._flash_empty_warning)
                time.sleep(0.1)

    def _flash_empty_warning(self):
        self.lbl_status.configure(
            text="OUT OF CLICK AMMO! Grind more clicks! >:3",
            text_color="#EF4444",
        )

    def _ui_loop(self):

        now = time.monotonic()
        dt = now - self.last_tick
        self.last_tick = now
    
        if not self.running:
            return
        if self.autoclicker_active and not self.six_seven_active:
            self.active_click_seconds += dt
            if self.active_click_seconds >= 20.0:
                self.active_click_seconds = 0.0
                if random.randint(1, 10) == 1:
                    self._trigger_six_seven()

        with self.state_lock:
            self.game_state.tick_passive(dt)
            ammo = self.game_state.earned_clicks
            passive = self.game_state.passive_cps
            real_cps = self.game_state.real_autoclicker_cps
            power = self.game_state.manual_click_power
            lifetime = self.game_state.total_lifetime_clicks
            fired = self.game_state.real_clicks_fired
            active = self.autoclicker_active

        self.lbl_ammo.configure(text=f"{int(ammo):,}")
        self.lbl_passive.configure(text=f"{passive:,.1f} / sec")
        self.lbl_real_speed.configure(text=f"{real_cps} CPS")
        self.btn_grind.configure(text=f"Grind Clicks (+{power})")
        self.lbl_lifetime.configure(
            text=f"Lifetime Earned: {int(lifetime):,} | Clicks Fired: {fired:,}"
        )

        for key, upg in self.game_state.upgrades.items():
            cost = upg.current_cost
            btn = self.upgrade_buttons[key]
            btn.configure(text=f"Buy ({cost:,})")
            self.upgrade_level_labels[key].configure(text=f" [Lvl {upg.level}]")
            if ammo >= cost:
                btn.configure(state="normal", fg_color="#7C3AED", hover_color="#6D28D9")
            else:
                btn.configure(state="disabled", fg_color="#334155")

        if active:
            self.btn_toggle_real.configure(
                text="Stop Auto Clicker [F6]",
                fg_color="#DC2626",
                hover_color="#B91C1C",
            )
            self.lbl_status.configure(
                text="Firing clicks! (draining 1 earned click per click)",
                text_color="#22C55E",
            )
        else:
            self.btn_toggle_real.configure(
                text="Arm Auto Clicker [F6]",
                fg_color="#16A34A",
                hover_color="#15803D",
            )
            if "OUT OF CLICK AMMO" not in self.lbl_status.cget("text"):
                self.lbl_status.configure(
                    text="Status: Disarmed (hover target window and press F6)",
                    text_color="#94A3B8",
                )

        # 15 sec autosave
        if now - self.last_autosave > 15:
            with self.state_lock:
                SaveManager.save(self.game_state)
            self.last_autosave = now

        self.after(50, self._ui_loop)

    def _trigger_six_seven(self):
        self.autoclicker_active = False
        self.six_seven_active = True

        with self.state_lock:
            lost_clicks = self.game_state.trigger_six_seven_tax()

        self.update_idletasks()
        self.base_window_pos = (self.winfo_x(), self.winfo_y())

        self.six_seven_overlay = ctk.CTkFrame(
            self,
            fg_color="#7F1D1D",
            border_width=4,
            border_color="#FACC15",
            corner_radius=16,
        )
        self.six_seven_overlay.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.86, relheight=0.65)

        ctk.CTkLabel(
            self.six_seven_overlay,
            text="SIX SEVENNNNNNNNN >:3",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#FACC15",
        ).pack(pady=(25, 5))

        self.lbl_six_seven_hands = ctk.CTkLabel(
            self.six_seven_overlay,
            text="SIX SEVENNNN UP MAH BUTT AND ARROUD THE CORRNERRRE",
            font=ctk.CTkFont(size=44, weight="bold"),
            text_color="#FFFFFF",
        )
        self.lbl_six_seven_hands.pack(pady=10)

        ctk.CTkLabel(
            self.six_seven_overlay,
            text=f"The 67 curse struck!!!\nYou just lost a LOT of clicks ({lost_clicks:,}clicks)!",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#FECACA",
        ).pack(pady=10)

        ctk.CTkButton(
            self.six_seven_overlay,
            text="Make it STOP (i surrender)",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#FACC15",
            text_color="#0F172A",
            hover_color="#EAB308",
            command=self._end_six_seven_event,
        ).pack(pady=(15, 20))

        self._animate_size_seven()

    def _animate_size_seven(self):
        if not self.six_seven_active or not self.running:
            return

        self.six_seven_toggle = not self.six_seven_toggle

        #alt
        if self.six_seven_toggle:
            self.lbl_six_seven_hands.configure(text=" 67 67 67 67 67 ", text_color="#FACC15")
            offset_x, offset_y = -28, -22
        else:
            self.lbl_six_seven_hands.configure(text="😝😝😝😝😝😝😝", text_color="#38BDF8")
            offset_x, offset_y = 28, 22

        if self.base_window_pos:
            bx, by = self.base_window_pos
            self.geometry(f"760x620+{max(0, bx + offset_x)}+{max(0, by + offset_y)}")

        self.after(160, self._animate_size_seven)

    def _end_six_seven_event(self):
        self.six_seven_active = False
        if hasattr(self, "six_seven_overlay") and self.six_seven_overlay.winfo_exists():
            self.six_seven_overlay.destroy()
        if self.base_window_pos:
            bx, by = self.base_window_pos
            self.geometry(f"760x620+{bx}+{by}")
        self.lbl_status.configure(
            text="Survived the 67 curse  -80% clicks :(  Press F6 to re-arm.",
            text_color="#FACC15",
        )

    def _on_close(self):
        self.running = False
        self.autoclicker_active = False
        with self.state_lock:
            SaveManager.save(self.game_state)
        self.destroy()

if __name__ == "__main__":
    app = AnnoyingAutoClickerApp()
    app.mainloop()