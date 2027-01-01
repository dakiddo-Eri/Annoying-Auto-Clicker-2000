import threading
import time
import tkinter as tk
import customtkinter as ctk
import logging
from PIL import Image, ImageSequence
from pynput import keyboard
from pynput.mouse import Button, Controller as MouseController
import random
from pathlib import Path
from game_engine import GameState, SaveManager
import math

try:
    from plyer import notification
except ImportError:
    notification = None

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

        #clanker
        self.captcha_active = False
        self.captcha_timer_seconds = 0.0
        self.captcha_answer = 0
        self.captcha_time_left = 10.0

        #exit boss im sorry nick 😭
        self.exit_seal_active = False
        self.exit_seal_hp = 50.0
        self.exit_seal_max_hp = 50.0
        self.last_seal_hit = 0.0
        self.seal_warning_until = 0.0

        #notifs
        self.notification_timer_seconds = 0.0
        self.annoying_messages = [
            "Reminder: You stil haven't clicked enough today.",
            "Your hamsters are unionizing. Click faster!",
            "Why are you looking away? Grind more clicks!",
            "Breaking News: Local user still broke in the click economy.",
            "Fun fact: Manual clicking builds character.",
            "Warning: Clanker activity levels rising...",
            "Don't forget to hydrate... and click the blue button.",
            "Your mouse called. It wants a raise.",
            "Get better you brokie",
            "What are these configs!?!?",
        ]

        #cursor drift
        self.drift_vx = random.uniform(-1.5, 1.5)
        self.drift_vy = random.uniform(-1.5, 1.5)

        #fake system update
        self.update_active = False
        self.update_timer_seconds = 0.0
        self.update_elapsed = 0.0
        self.update_win = None
        self.update_messages = [
            "Opening packages...",
            "Downloading Fedora 44 Workstation...",
            "Deleting System32...",
            "Mining Bitcoin on your mouse sensor...",
            "Installing 47 toolkits...",
            "Calibrating clanker detection algorithms...",
            "Uploading your click history to the cloud...",
            "Downloading 600 types of catboys...",
        ]

        #popup ads >:3
        self.ad_timer_seconds = 0.0
        self.max_ad_slots = 16
        self.max_active_ad_windows = 6
        self.active_ad_windows: list[ctk.CTkToplevel] = []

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

    def _is_autoclicker_active(self):
        with self.state_lock:
            return self.autoclicker_active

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
                if active:
                    cps = self.game_state.real_autoclicker_cps
                    can_click = self.game_state.try_consume_real_click()
                    if not can_click:
                        self.autoclicker_active = False
            if not active:
                time.sleep(0.05)
                continue

            if can_click:
                self.mouse.click(Button.left, 1)

                self.drift_vx = max(-0.5, min(0.5, self.drift_vx + random.uniform(-0.15, 0.15)))
                self.drift_vy = max(-0.5, min(0.5, self.drift_vy + random.uniform(-0.15, 0.15)))

                if random.random() < 0.20:
                    dx = int(round(self.drift_vx + random.choice([-2, 2])))
                    dy = int(round(self.drift_vy + random.choice([-2, 2])))
                    self.mouse.move(dx, dy)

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
        if self._is_autoclicker_active() and not self.six_seven_active:
            self.active_click_seconds += dt
            if self.active_click_seconds >= 20.0:
                self.active_click_seconds = 0.0
                if random.randint(1, 10) == 1:
                    self._trigger_six_seven()
        #clanker captcha >:))
        if self._is_autoclicker_active() and not self.six_seven_active and not self.captcha_active:
            self.captcha_timer_seconds += dt
            if self.captcha_timer_seconds >= 20:
                self.captcha_timer_seconds = 0.0
                if random.randint(1, 6) == 1:
                    self._trigger_captcha()
        if self.captcha_active:
            self.captcha_time_left -= dt
            if self.captcha_time_left <= 0:
                self._fail_captcha("TIME'S UP! Too slow clanker!")
            elif hasattr(self, "lbl_captcha_timer") and self.lbl_captcha_timer.winfo_exists():
                self.lbl_captcha_timer.configure(text=f"Time left: {max(0.0, self.captcha_time_left):.1f}s")

        #exit boss
        if self.exit_seal_active and (now - self.last_seal_hit > 1.5):
            self.exit_seal_hp = min(self.exit_seal_max_hp, self.exit_seal_hp +  (5.0 * dt))
            if hasattr(self, "lbl_seal_hp") and self.lbl_seal_hp.winfo_exists():
                self.seal_bar.set(self.exit_seal_hp / self.exit_seal_max_hp)
                if now > self.seal_warning_until:
                    self.lbl_seal_hp.configure(
                        text=f"Seal Integrity: {int(self.exit_seal_hp)} / {int(self.exit_seal_max_hp)} HP (regnerating! what are you doin bruh...)",
                        text_color="#FACC15",
                    )

        #notifs
        self.notification_timer_seconds += dt
        if self.notification_timer_seconds >= 60.0:
            self.notification_timer_seconds = 0.0
            self._send_annoying_notifications()

        #update screen
        if not self.update_active and not self.six_seven_active and not self.captcha_active and not self.exit_seal_active:
            self.update_timer_seconds += dt
            if self.update_timer_seconds >= 60.0:
                self.update_timer_seconds = 0.0
                if random.randint(1, 12) == 1:
                    self._trigger_fake_update()

        if self.update_active:
            self.update_elapsed += dt
            if self.update_elapsed < 10.0:
                pct = int((self.update_elapsed / 10.0) * 99)
                msg_idx = int(self.update_elapsed // 1.5) % len(self.update_messages)
                current_step = self.update_messages[msg_idx]

                if hasattr(self, "lbl_update_pct") and self.lbl_update_pct.winfo_exists():
                    self.lbl_update_pct.configure(
                        text=f"Working on updates {pct}% complete\n{current_step}"
                    )
                    self.update_bar.set(pct / 100.0)
            elif self.update_elapsed < 15.0:
                if hasattr(self, "lbl_update_pct") and self.lbl_update_pct.winfo_exists():
                    self.lbl_update_pct.configure(text="working on updates 99% complete\n(Forcing Linux on your machine, Do not turn off your PC...)")
                    self.update_bar.set(0.99)
            else:
                self._finish_fake_update()

        #popup ads
        if not self.update_active:
            self.ad_timer_seconds += dt
            if self.ad_timer_seconds >= 7.0:
                self.ad_timer_seconds = 0.0
                self._spawn_popup_ad()

        #bottom
        with self.state_lock:
            self.game_state.tick_passive(dt)
            ammo = self.game_state.earned_clicks
            passive = self.game_state.passive_cps
            real_cps = self.game_state.real_autoclicker_cps
            power = self.game_state.manual_click_power
            lifetime = self.game_state.total_lifetime_clicks
            fired = self.game_state.real_clicks_fired
            active = self.autoclicker_active

        if ammo < 0:
            self.lbl_ammo.configure(text=f"{int(ammo):,} (IN DEBT)", text_color="#EF4444")
        else:
            self.lbl_ammo.configure(text=f"{int(ammo):,}", text_color="#22C55E")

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
            status_text = self.lbl_status.cget("text")
            if "OUT OF CLICK AMMO" not in status_text and not status_text.startswith("🤑"):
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
        with self.state_lock:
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

    def _trigger_captcha(self):
        with self.state_lock:
            self.autoclicker_active = False
        self.captcha_active = True
        self.captcha_time_left = 12.0

        a = random.randint(4, 19)
        b = random.randint(3, 17)
        self.captcha_answer = a + b

        #ze window
        self.captcha_win = ctk.CTkToplevel(self)
        self.captcha_win.title("Clanker Checker 3000")
        self.captcha_win.geometry("380x260+300+250")
        self.captcha_win.resizable(False, False)
        self.captcha_win.attributes("-topmost", True)
        self.captcha_win.protocol("WM_DELETE_WINDOW", lambda: self._fail_captcha("Nice try closing the CAPTCHA!"))

        ctk.CTkLabel(
            self.captcha_win,
            text="Prove you are not a clanker!",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color="#FACC15",
        ).pack(pady=(14, 4))

        self.lbl_captcha_timer = ctk.CTkLabel(
            self.captcha_win,
            text="Time left: 12.0s",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#EF4444",
        )
        self.lbl_captcha_timer.pack(pady=2)

        ctk.CTkLabel(
            self.captcha_win,
            text=f"What is {a} + {b}?",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#F8FAFC",
        ).pack(pady=(8, 6))

        self.entry_captcha = ctk.CTkEntry(
            self.captcha_win,
            width=140,
            height=36,
            justify="center",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.entry_captcha.pack(pady=4)
        self.entry_captcha.focus()

        self.btn_captcha_submit = ctk.CTkButton(
            self.captcha_win,
            text="I AM NOT A CLANKER",
            height=38,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2563EB",
            hover_color="#1D3ed8",
            command=self._check_captcha,
        )
        self.btn_captcha_submit.pack(pady=(12, 10))

        self._move_captcha_window()

    def _move_captcha_window(self):
        if not self.captcha_active or not self.running:
            return
        if not hasattr(self, "captcha_win") or not self.captcha_win.winfo_exists():
            return

        base_x = max(50, self.winfo_x() + random.randint(-120, 420))
        base_y = max(50, self.winfo_y() + random.randint(-80, 360))
        self.captcha_win.geometry(f"380x260+{base_x}+{base_y}")

        self.after(900, self._move_captcha_window)

    def _check_captcha(self):
        if not self.captcha_active:
            return
        raw = self.entry_captcha.get().strip()
        if raw.isdigit() and int(raw) == self.captcha_answer:
            #50 percent chance for it to go wrong even tho u got it right
            if random.random() < 0.30:
                self._fail_captcha("HA! You think ill let you win? You frikin clanker!")
                return

            
            self.captcha_active = False
            if hasattr(self, "captcha_win") and self.captcha_win.winfo_exists():
                self.captcha_win.destroy()
            self.lbl_status.configure(
                text="Capthca passed! Fine, you're human. Press F6 to re-arm.",
                text_color="#22C55E",
            )
        else:
            self._fail_captcha("WRONG ANSWER!!!!! >:(")


    def _fail_captcha(self, reason: str):
        if not self.captcha_active:
            return
        self.captcha_active = False
        if hasattr(self, "captcha_win") and self.captcha_win.winfo_exists():
            self.captcha_win.destroy()
        with self.state_lock:
            self.game_state.apply_clanker_debt(1_000_000)

        self.lbl_status.configure(
            text=f"GO AWAY CLANKER! ({reason} -1,000,000 CLICKS!)",
            text_color="#EF4444",
        )

        alert = ctk.CTkToplevel(self)
        alert.title("CLANKER DETECTED")
        alert.geometry("360x180+420+320")
        alert.attributes("-topmost", True)

        ctk.CTkLabel(
            alert,
            text="GO AWAY CLANKER",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#EF4444",
        ).pack(pady=(24, 8))

        ctk.CTkLabel(
            alert,
            text="-1,000,000 Clicks deducted.\n Enjoy your generational click debt!",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#F8FAFC",
        ).pack(pady=4)

        ctk.CTkButton(alert, text="Okay :(", width=100, command=alert.destroy).pack(pady=12)

    def _send_annoying_notifications(self):
        if not self.annoying_messages:
            return
        msg = random.choice(self.annoying_messages)

        if not self._is_autoclicker_active():
            self.lbl_status.configure(text=f"🤑 {msg}", text_color="#38BDF8")

        def _dispatch_os_toast():
            if notification is not None:
                try:
                    notification.notify(
                        title="Annoying Auto Clicker 2000",
                        message=msg,
                        app_name="Annoying Auto Clicker 2000",
                        timeout=6,
                    )
                except Exception:
                    pass

        threading.Thread(target=_dispatch_os_toast, daemon=True).start()

    def _trigger_fake_update(self):
        with self.state_lock:
            self.autoclicker_active = False
        self.update_active = True
        self.update_elapsed = 0.0

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        self.update_win = ctk.CTkToplevel(self)
        self.update_win.overrideredirect(True)
        self.update_win.geometry(f"{screen_w}x{screen_h}+0+0")
        self.update_win.attributes("-topmost", True)
        self.update_win.configure(fg_color="#005A9E")
        self.update_win.protocol("WM_DELETE_WINDOW", lambda: None)
        self.update_win.focus_force()
        self.update_win.grab_set()

        center_box = ctk.CTkFrame(self.update_win, fg_color="transparent")
        center_box.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            center_box,
            text=":(",
            font=ctk.CTkFont(size=84, weight="bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", pady=(0, 16))

        ctk.CTkLabel(
            center_box,
            text="CRITICAL CLICK ENGINE UPDATE (v2.0.34.2.1)",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#FFFFFF",
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            center_box,
            text="Please wait while Annoying Auto Clicker 2000 installs mandatory packages. \n Do not turn off yoour PC.",
            font=ctk.CTkFont(size=16),
            text_color="#E0F2FE",
            justify="left",
        ).pack(anchor="w", pady=(0, 28))

        self.lbl_update_pct = ctk.CTkLabel(
            center_box,
            text=f"Working on updates 0% complete\n{self.update_messages[0]}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#FFFFFF",
            justify="left",
        )
        self.lbl_update_pct.pack(anchor="w", pady=(0, 14))

        self.update_bar = ctk.CTkProgressBar(
            center_box,
            width=520,
            height=18,
            fg_color="#003B66",
            progress_color="#FFFFFF",
        )
        self.update_bar.set(0.0)
        self.update_bar.pack(anchor="w", pady=8)

    def _finish_fake_update(self):
        self.update_active = False
        if self.update_win is not None and self.update_win.winfo_exists():
            try:
                self.update_win.grab_release()
            except Exception:
                pass
            self.update_win.destroy()
            self.update_win = None

        with self.state_lock:
            self.game_state.earned_clicks -= 1_000_000_000

        self.lbl_status.configure(
            text="UPDATE FAILED! Reverting changes... (Nguyen the tech guy is taking his pay now...)",
            text_color="#EF4444",
        )

    def _spawn_popup_ad(self):
        self.active_ad_windows = [w for w in self.active_ad_windows if w.winfo_exists()]
        if len(self.active_ad_windows) >= self.max_active_ad_windows:
            return

        base_dir = Path(__file__).resolve().parent
        available_ads = []
        for i in range(1, self.max_ad_slots + 1):
            for ext in (".png", ".gif"):
                candidate = base_dir / f"ad{i}{ext}"
                if candidate.is_file():
                    available_ads.append(candidate)

        ad_w, ad_h = 320, 220
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        rand_x = random.randint(20, max(25, screen_w - ad_w - 20))
        rand_y = random.randint(20, max(25, screen_h - ad_h - 60))

        ad_win = ctk.CTkToplevel(self)
        ad_win.title("SPONSORED MESSAGE")
        ad_win.geometry(f"{ad_w}x{ad_h}+{rand_x}+{rand_y}")
        ad_win.resizable(False, False)
        ad_win.attributes("-topmost", True)
        self.active_ad_windows.append(ad_win)

        chosen_path = random.choice(available_ads) if available_ads else None
        if chosen_path is not None:
            try:
                self._show_popup_ad_image(ad_win, chosen_path)
            except (OSError, ValueError) as exc:
                logging.warning("Could not display popup ad %s: %s", chosen_path, exc)
                chosen_path = None

        if chosen_path is None:
            slot_num = random.randint(1, self.max_ad_slots)
            placeholder = ctk.CTkFrame(ad_win, fg_color="#1E293B", width=300, height=165, corner_radius=8)
            placeholder.pack(pady=(8, 4), padx=10)
            placeholder.pack_propagate(False)
            ctk.CTkLabel(
                placeholder,
                text=f"[ ad slot ] #{slot_num}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#FACC15",
            ).pack(expand=True)

        ctk.CTkButton(
            ad_win,
            text="Close Ad [X]",
            height=26,
            width=110,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=ad_win.destroy,
        ).pack(pady=(2, 6))

        dance = {
            "x": float(rand_x),
            "y": float(rand_y),
            "vx": random.choice([-7.0, -5.5, 5.5, 7.0]),
            "vy": random.choice([-6.0, -4.5, 4.5, 6.0]),
            "phase": random.uniform(0.0, 6.28),
        }

        def _dance_ad():
            if not self.running or not ad_win.winfo_exists():
                return

            dance["phase"] += 0.22
            #stretchy thingy
            cur_w = int(ad_w + math.sin(dance["phase"]) * 38)
            cur_h = int(ad_h + math.cos(dance["phase"] * 1.5) * 24)

            dance["x"] += dance["vx"]
            dance["y"] += dance["vy"]

            if dance["x"] <= 10 or dance["x"] + cur_w >= screen_w - 10:
                dance["vx"] *= -1
                dance["x"] = max(10.0, min(float(screen_w - cur_w - 10), dance["x"]))
            if dance["y"] <= 10 or dance["y"] + cur_h >= screen_h - 50:
                dance["vy"] *= -1
                dance["y"] = max(10.0, min(float(screen_h - cur_h - 50), dance["y"]))

            ad_win.geometry(f"{cur_w}x{cur_h}+{int(dance['x'])}+{int(dance['y'])}")
            ad_win.after(75, _dance_ad)

        _dance_ad()

    def _show_popup_ad_image(self, ad_win: ctk.CTkToplevel, image_path: Path):
        with Image.open(image_path) as source_image:
            if image_path.suffix.lower() == ".gif" and getattr(source_image, "is_animated", False):
                frames = []
                delays = []
                for frame in ImageSequence.Iterator(source_image):
                    rgba = frame.convert("RGBA").resize((300, 170), Image.Resampling.LANCZOS)
                    frames.append(ctk.CTkImage(light_image=rgba, dark_image=rgba, size=(300, 170)))
                    delay = frame.info.get("duration", 80)
                    delays.append(max(20, int(delay if delay is not None else 80)))

                if not frames:
                    raise ValueError("animated ad contains no frames")
                lbl_img = ctk.CTkLabel(ad_win, text="", image=frames[0])
                lbl_img.pack(pady=(8, 4))

                def _animate_gif(idx: int = 0):
                    if not self.running or not ad_win.winfo_exists():
                        return
                    next_idx = (idx + 1) % len(frames)
                    lbl_img.configure(image=frames[next_idx])
                    ad_win.after(delays[next_idx], lambda: _animate_gif(next_idx))

                ad_win.after(delays[0], lambda: _animate_gif(0))
            else:
                pil_img = source_image.convert("RGBA").resize((300, 170), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(300, 170))
                lbl_img = ctk.CTkLabel(ad_win, text="", image=ctk_img)
                lbl_img.pack(pady=(8, 4))

    def _on_close(self):
        if self.exit_seal_active:
            self.lbl_status.configure(
                text="NICE TRY! Break the Exit Seal with your Auto-Clicker to quit!",
                text_color="#FACC15",
            )
            return

        self.exit_seal_active = True
        self.exit_seal_hp = self.exit_seal_max_hp
        self.last_seal_hit = time.monotonic()

        self.seal_overlay = ctk.CTkFrame(
            self,
            fg_color="#1E1b4B",
            border_width=4,
            border_color="#38BDF8",
            corner_radius=16,
        )
        self.seal_overlay.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.84, relheight=0.58)

        ctk.CTkLabel(
            self.seal_overlay,
            text="Exit Denied: Get better boyo!",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#38BDF8",
        ).pack(pady=(22, 6))

        ctk.CTkLabel(
            self.seal_overlay,
            text="Hover over the target below and press [F6] to blast it open!\n This is easy so you better win!",
            font=ctk.CTkFont(size=13),
            text_color="#CBD5E1",
        ).pack(pady=4)

        self.lbl_seal_hp = ctk.CTkLabel(
            self.seal_overlay,
            text="Seal HP or some shi: 50 / 50 HP",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#FACC15",
        )
        self.lbl_seal_hp.pack(pady=(12, 4))

        self.seal_bar = ctk.CTkProgressBar(self.seal_overlay, width=420, height=18, progress_color="#EF4444")
        self.seal_bar.set(1.0)
        self.seal_bar.pack(pady=6)

        ctk.CTkButton(
            self.seal_overlay,
            text="Target: Shatter this button! (Press [F6] here!)",
            height=54,
            width=360,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#DC2626",
            hover_color="#B91c1c",
            command=self._hit_exit_seal,
        ).pack(pady=(14, 8))

        ctk.CTkButton(
            self.seal_overlay,
            text="Nevermind, I'll stay here and grind more clicks...",
            height=30,
            font=ctk.CTkFont(size=12),
            fg_color="#334155",
            hover_color="#475569",
            command=self._cancel_exit_seal,
        ).pack(pady=(2, 12))

    def _hit_exit_seal(self):
        if not self._is_autoclicker_active():
            self.seal_warning_until = time.monotonic() + 2.0
            self.lbl_seal_hp.configure(
                text="DONT TRY CHEATING! USE THE AUTOCLICKER YOU LITTLE BUM",
                text_color="#EF4444",
            )
            return

        self.last_seal_hit = time.monotonic()
        self.exit_seal_hp -= 1.0

        if self.exit_seal_hp <= 0:
            self._force_quit()
        else:
            self.lbl_seal_hp.configure(
                text=f"Seal HP: {int(self.exit_seal_hp)} / {int(self.exit_seal_max_hp)} HP",
                text_color="#FACC15",
            )
            self.seal_bar.set(max(0.0, self.exit_seal_hp / self.exit_seal_max_hp))

    def _cancel_exit_seal(self):
        self.exit_seal_active = False
        if hasattr(self, "seal_overlay") and self.seal_overlay.winfo_exists():
            self.seal_overlay.destroy()

    def _force_quit(self):
        self.running = False
        with self.state_lock:
            self.autoclicker_active = False
            SaveManager.save(self.game_state)
        self.destroy()

if __name__ == "__main__":
    app = AnnoyingAutoClickerApp()
    app.mainloop()