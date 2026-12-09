# Author: Sarang R Sakhare, Matthew Cruise
# Date: 12/9/2026
# Description: Tkinter control GUI paired with pygame face animation.

import os
import queue
import threading
import tkinter as tk
from tkinter import ttk
import pygame

from robot_voice_v3 import Listener, Speaker, threshold, delay, voice_tune

DEFAULT_THRESHOLD = min(0.020, float(threshold))
DEFAULT_DELAY = int(delay)
DEFAULT_VOICE_TUNE = int(voice_tune)

# Color palette (Dark Slate theme)
BG_MAIN = "#0f172a"
BG_CARD = "#1e293b"
BG_INPUT = "#0b1120"
FG_TEXT = "#f1f5f9"
FG_MUTED = "#94a3b8"
ACCENT = "#38bdf8"
ACCENT_HOVER = "#0284c7"
BORDER_COLOR = "#334155"


def _init_pygame_face(screen_w: int, screen_h: int):
    """Import Face and position the pygame window in the right half of the screen."""
    face_w, face_h = 800, 600
    right_half_x = screen_w // 2
    right_half_w = screen_w - right_half_x

    face_x = right_half_x + max(16, (right_half_w - face_w) // 2)
    face_y = max(24, (screen_h - face_h) // 2)

    os.environ.setdefault("SDL_VIDEO_WINDOW_POS", f"{face_x},{face_y}")

    from face_animation_v2 import (
        Face,
        canvas,
        frame_clock,
        fps,
        min_mouth_state,
        moving_mouth_state,
        direction,
        mouth_open_min,
        mouth_open_max,
        speed,
    )

    return Face(
        canvas,
        frame_clock,
        fps,
        min_mouth_state,
        moving_mouth_state,
        direction,
        mouth_open_min,
        mouth_open_max,
        speed,
    )


class RobotAppGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Robot Voice & Face Control Deck")

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        half_w = screen_w // 2

        # Take up the left half of the screen
        self.root.geometry(f"{half_w}x{screen_h}+0+0")
        self.root.configure(bg=BG_MAIN)

        # Thread-safe message queue from worker threads -> tkinter main thread
        self.events = queue.Queue()

        # Runtime state flags
        self.paused = False
        self.speaking = False
        self.shutting_down = False
        self.models_loaded = False
        self.worker_active = True

        # Core objects
        self.listener = Listener(DEFAULT_THRESHOLD, DEFAULT_DELAY)
        self.listener.start_mic()

        self.speaker = Speaker(DEFAULT_VOICE_TUNE)
        self.face = _init_pygame_face(screen_w, screen_h)

        self._setup_styles()
        self._build_ui()

        # Load Whisper & Piper models first before starting listen turns
        self._set_status("Loading models...")
        threading.Thread(target=self._load_models_worker, daemon=True).start()

        # Start main-thread UI + pygame pump loop
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(30, self._tick)

    def _setup_styles(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("App.TFrame", background=BG_MAIN)
        style.configure("Card.TFrame", background=BG_CARD, relief="flat")
        style.configure(
            "Title.TLabel",
            background=BG_MAIN,
            foreground=FG_TEXT,
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=BG_MAIN,
            foreground=FG_MUTED,
            font=("Segoe UI", 10),
        )
        style.configure(
            "CardTitle.TLabel",
            background=BG_CARD,
            foreground=FG_TEXT,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure(
            "Primary.TButton",
            background=ACCENT,
            foreground="#082f49",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 7),
            borderwidth=0,
        )
        style.map(
            "Primary.TButton",
            background=[("active", ACCENT_HOVER)],
        )
        style.configure(
            "Secondary.TButton",
            background="#334155",
            foreground=FG_TEXT,
            font=("Segoe UI", 10),
            padding=(10, 7),
            borderwidth=0,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#475569")],
        )
        style.configure(
            "Custom.Horizontal.TScale",
            background=BG_CARD,
            troughcolor=BG_INPUT,
            sliderthickness=18,
        )

    def _build_ui(self):
        outer = ttk.Frame(self.root, style="App.TFrame", padding=20)
        outer.pack(fill="both", expand=True)

        # Header
        header = ttk.Frame(outer, style="App.TFrame")
        header.pack(fill="x", pady=(0, 14))

        ttk.Label(header, text="Robot Voice & Face Control", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Microphone capture, Whisper STT, Piper TTS, and face animation",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        # Status & Controls Card
        status_card = tk.Frame(
            outer,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        status_card.pack(fill="x", pady=(0, 14))

        left_status = tk.Frame(status_card, bg=BG_CARD)
        left_status.pack(side="left", fill="x", expand=True)

        tk.Label(
            left_status,
            text="CURRENT STATE",
            bg=BG_CARD,
            fg=FG_MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w")

        status_line = tk.Frame(left_status, bg=BG_CARD)
        status_line.pack(anchor="w", pady=(4, 0))

        self.status_dot = tk.Canvas(
            status_line,
            width=14,
            height=14,
            bg=BG_CARD,
            highlightthickness=0,
        )
        self.status_dot.pack(side="left", padx=(0, 8))
        self.dot_id = self.status_dot.create_oval(2, 2, 12, 12, fill="#eab308", outline="")

        self.status_var = tk.StringVar(value="Starting...")
        tk.Label(
            status_line,
            textvariable=self.status_var,
            bg=BG_CARD,
            fg=FG_TEXT,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")

        # Interactive Elements 1, 2, 3: Buttons
        btn_group = tk.Frame(status_card, bg=BG_CARD)
        btn_group.pack(side="right")

        self.toggle_btn = ttk.Button(
            btn_group,
            text="Pause",
            style="Primary.TButton",
            command=self.toggle_pause,
        )
        self.toggle_btn.pack(side="left", padx=(0, 6))

        self.clear_btn = ttk.Button(
            btn_group,
            text="Clear",
            style="Secondary.TButton",
            command=self.clear_transcript,
        )
        self.clear_btn.pack(side="left", padx=(0, 6))

        self.reset_btn = ttk.Button(
            btn_group,
            text="Reset",
            style="Secondary.TButton",
            command=self.reset_defaults,
        )
        self.reset_btn.pack(side="left")

        # Tuning Card (Sliders)
        settings_card = tk.Frame(
            outer,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        settings_card.pack(fill="x", pady=(0, 14))

        ttk.Label(settings_card, text="Audio & Timing Parameters", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 10)
        )

        # Interactive Element 4: Mic Threshold slider (max 0.020)
        thresh_row = tk.Frame(settings_card, bg=BG_CARD)
        thresh_row.pack(fill="x", pady=(0, 10))

        tk.Label(
            thresh_row,
            text="Mic Threshold (max 0.020)",
            bg=BG_CARD,
            fg=FG_TEXT,
            font=("Segoe UI", 10),
            width=22,
            anchor="w",
        ).pack(side="left")

        self.threshold_var = tk.DoubleVar(value=DEFAULT_THRESHOLD)
        self.threshold_label_var = tk.StringVar(value=f"{DEFAULT_THRESHOLD:.3f}")

        thresh_scale = ttk.Scale(
            thresh_row,
            from_=0.002,
            to=0.020,
            variable=self.threshold_var,
            style="Custom.Horizontal.TScale",
            command=self._on_threshold_change,
        )
        thresh_scale.pack(side="left", fill="x", expand=True, padx=10)

        tk.Label(
            thresh_row,
            textvariable=self.threshold_label_var,
            bg=BG_CARD,
            fg=ACCENT,
            font=("Consolas", 11, "bold"),
            width=7,
            anchor="e",
        ).pack(side="right")

        # Interactive Element 5: Silence Delay slider (5 to 60)
        delay_row = tk.Frame(settings_card, bg=BG_CARD)
        delay_row.pack(fill="x")

        tk.Label(
            delay_row,
            text="Silence Delay (frames)",
            bg=BG_CARD,
            fg=FG_TEXT,
            font=("Segoe UI", 10),
            width=22,
            anchor="w",
        ).pack(side="left")

        self.delay_var = tk.IntVar(value=DEFAULT_DELAY)
        self.delay_label_var = tk.StringVar(value=str(DEFAULT_DELAY))

        delay_scale = ttk.Scale(
            delay_row,
            from_=5,
            to=60,
            variable=self.delay_var,
            style="Custom.Horizontal.TScale",
            command=self._on_delay_change,
        )
        delay_scale.pack(side="left", fill="x", expand=True, padx=10)

        tk.Label(
            delay_row,
            textvariable=self.delay_label_var,
            bg=BG_CARD,
            fg=ACCENT,
            font=("Consolas", 11, "bold"),
            width=7,
            anchor="e",
        ).pack(side="right")

        # Transcript Card
        transcript_card = tk.Frame(
            outer,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        transcript_card.pack(fill="both", expand=True)

        ttk.Label(transcript_card, text="Transcribed Speech Log", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        text_container = tk.Frame(transcript_card, bg=BG_INPUT, padx=2, pady=2)
        text_container.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(text_container)
        scrollbar.pack(side="right", fill="y")

        self.transcript_box = tk.Text(
            text_container,
            wrap="word",
            state="disabled",
            bg=BG_INPUT,
            fg=FG_TEXT,
            insertbackground=FG_TEXT,
            relief="flat",
            font=("Consolas", 10),
            padx=10,
            pady=8,
            yscrollcommand=scrollbar.set,
        )
        self.transcript_box.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.transcript_box.yview)

    def _update_status_dot(self, status_text: str):
        color_map = {
            "Listening": "#22c55e",
            "Transcribing": "#38bdf8",
            "Speaking": "#a855f7",
            "Paused": "#f59e0b",
            "Error": "#ef4444",
        }
        color = color_map.get(status_text, "#eab308")
        self.status_dot.itemconfig(self.dot_id, fill=color)

    def _on_threshold_change(self, value: str):
        val = round(float(value), 3)
        val = max(0.002, min(0.020, val))
        self.threshold_label_var.set(f"{val:.3f}")
        self.listener.threshold = val

    def _on_delay_change(self, value: str):
        val = int(round(float(value)))
        val = max(5, min(60, val))
        self.delay_label_var.set(str(val))
        self.listener.delay = val

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            self.toggle_btn.config(text="Resume")
            if not self.speaking:
                self._set_status("Paused")
        else:
            self.toggle_btn.config(text="Pause")
            if self.models_loaded and not self.speaking and not self.worker_active:
                self._set_status("Listening")

    def clear_transcript(self):
        self.transcript_box.config(state="normal")
        self.transcript_box.delete("1.0", "end")
        self.transcript_box.config(state="disabled")

    def reset_defaults(self):
        self.threshold_var.set(DEFAULT_THRESHOLD)
        self.threshold_label_var.set(f"{DEFAULT_THRESHOLD:.3f}")
        self.listener.threshold = DEFAULT_THRESHOLD

        self.delay_var.set(DEFAULT_DELAY)
        self.delay_label_var.set(str(DEFAULT_DELAY))
        self.listener.delay = DEFAULT_DELAY

    def _set_status(self, text: str):
        self.status_var.set(text)
        self._update_status_dot(text)

    def _append_transcript(self, text: str):
        self.transcript_box.config(state="normal")
        self.transcript_box.insert("end", f"• {text.strip()}\n")
        self.transcript_box.see("end")
        self.transcript_box.config(state="disabled")

    # --- Background workers (no tkinter or pygame calls here) ---

    def _load_models_worker(self):
        try:
            self.speaker.load_models()
            self.events.put(("models_ready", None))
        except Exception as exc:
            self.events.put(("error", f"Model load error: {exc}"))

    def _turn_worker(self):
        try:
            self.events.put(("status", "Listening"))
            sound = self.listener.listen()
            if self.shutting_down:
                return

            self.events.put(("status", "Transcribing"))
            text = self.speaker.get_text(sound)
            if self.shutting_down:
                return

            if text:
                self.events.put(("transcript", text))
                self.events.put(("speaking_start", None))
                self.speaker.speak(text)
                self.events.put(("speaking_end", None))

            if self.listener.mic is not None and not self.shutting_down:
                self.listener.skip_mic()

            self.events.put(("turn_done", None))
        except Exception as exc:
            self.events.put(("error", f"Turn error: {exc}"))
            self.events.put(("turn_done", None))

    # --- Main-thread processing & pygame face animation ---

    def _process_events(self):
        while not self.events.empty():
            kind, payload = self.events.get_nowait()

            if kind == "models_ready":
                self.models_loaded = True
                self.worker_active = False
                if not self.paused:
                    self._set_status("Listening")

            elif kind == "status":
                if not self.paused or self.speaking:
                    self._set_status(payload)

            elif kind == "transcript":
                print("text:" + payload)
                self._append_transcript(payload)

            elif kind == "speaking_start":
                self.speaking = True
                self._set_status("Speaking")

            elif kind == "speaking_end":
                self.speaking = False
                if self.paused:
                    self._set_status("Paused")
                else:
                    self._set_status("Listening")

            elif kind == "turn_done":
                self.worker_active = False

            elif kind == "error":
                self.worker_active = False
                self._set_status("Error")
                self._append_transcript(f"[Error] {payload}")

    def _tick(self):
        if self.shutting_down:
            return

        self._process_events()

        if self.models_loaded and not self.paused and not self.worker_active:
            self.worker_active = True
            threading.Thread(target=self._turn_worker, daemon=True).start()

        if self.speaking:
            face_status = self.face.moving_face_step()
        else:
            face_status = self.face.static_face_animation()

        if face_status == "quit":
            self.on_close()
            return

        self.root.after(30, self._tick)

    def on_close(self):
        if self.shutting_down:
            return
        self.shutting_down = True
        self.paused = True

        try:
            if self.listener.mic is not None:
                self.listener.mic.stop()
                self.listener.mic.close()
        except Exception:
            pass

        try:
            pygame.quit()
        except Exception:
            pass

        self.root.destroy()


def main():
    root = tk.Tk()
    RobotAppGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()