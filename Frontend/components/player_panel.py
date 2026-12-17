"""Cột giữa: bảng 8-Puzzle lớn, phát lại lời giải từng bước có hiệu ứng trượt ô."""
import tkinter as tk

from Backend import moved_tile

from ..drawing import board_size, draw_board
from Backend import COSTS

from ..theme import (C, FONT_BOLD, ACTION_VI, SPEED_DELAY, DEFAULT_SPEED, algo_color, fmt, fmt_ms,
                     not_found_text)
from ..widgets import Metric, Slider


class PlayerPanel:
    def __init__(self, parent, kit, on_step=None):
        self.kit, self.root = kit, kit.root
        self.on_step = on_step          # gọi lại mỗi khi đổi bước (để đồng bộ tab "Các bước")
        self.run = None
        self.path, self.acts, self.cur = [], [], 0
        self.playing = False
        self.animating = False
        self._anim_id = None
        self._play_id = None
        self.frame = self._build(parent)

    # ------------------------------------------------------------------ UI
    def _build(self, parent):
        K, P = self.kit, self.kit.px
        card = K.card(parent)

        # --- 5 số liệu: thuật toán | số bước | chi phí | node đã xét | thời gian
        stats = tk.Frame(card, bg=C["panel"])
        stats.pack(fill="x")
        self.m_algo = Metric(stats, K, "Thuật toán")
        self.m_steps = Metric(stats, K, "Số bước")
        self.m_cost = Metric(stats, K, "Chi phí")
        self.m_expl = Metric(stats, K, "Node đã xét")
        self.m_time = Metric(stats, K, "Thời gian")
        self.metrics = (self.m_algo, self.m_steps, self.m_cost, self.m_expl, self.m_time)
        for i, m in enumerate(self.metrics):
            m.grid(row=0, column=i, sticky="ew")
            stats.columnconfigure(i, weight=1, uniform="m")

        # --- bảng lớn
        self.cell, self.pad, self.gap = P(80), P(8), P(4)
        size = board_size(self.cell, self.pad)
        self.canvas = tk.Canvas(card, width=size, height=size + P(3), bg=C["panel"],
                                highlightthickness=0)
        self.canvas.pack(pady=(P(18), P(12)))

        self.step_info = K.label(card, "", 12, bold=True)
        self.step_info.pack()
        self.step_sub = K.label(card, "", 9, C["muted"])
        self.step_sub.pack(pady=(P(2), P(12)))

        # --- thanh tiến trình + nút điều khiển
        self.timeline = Slider(card, K, command=self._on_scrub, width=340)
        self.timeline.pack(fill="x")

        ctr = tk.Frame(card, bg=C["panel"])
        ctr.pack(pady=(P(8), 0))
        self.btn_first = K.button(ctr, "«", lambda: self.goto(0), kind="ghost", size=14, pady=P(2))
        self.btn_prev = K.button(ctr, "‹", self.step_back, kind="ghost", size=14, pady=P(2))
        self.btn_play = K.button(ctr, "▶  Phát", self.toggle_play, kind="primary", width=8)
        self.btn_next = K.button(ctr, "›", self.step_forward, kind="ghost", size=14, pady=P(2))
        self.btn_last = K.button(ctr, "»", lambda: self.goto(len(self.path) - 1),
                                 kind="ghost", size=14, pady=P(2))
        for b in (self.btn_first, self.btn_prev, self.btn_play, self.btn_next, self.btn_last):
            b.pack(side="left", padx=P(3))

        sp = tk.Frame(card, bg=C["panel"])
        sp.pack(fill="x", pady=(P(12), 0))
        K.caption(sp, "Tốc độ").pack(side="left")
        self.speed_val = K.label(sp, str(DEFAULT_SPEED), 9, C["muted"], width=3)
        self.speed_val.pack(side="right")
        self.speed = Slider(sp, K, 1, 10, DEFAULT_SPEED, width=200,
                            command=lambda v: self.speed_val.config(text=str(v)))
        self.speed.pack(side="left", fill="x", expand=True, padx=(P(10), P(4)))

        # --- chú thích màu ô
        lg = tk.Frame(card, bg=C["panel"])
        lg.pack(pady=(P(12), 0))
        for i, (color, txt) in enumerate(((C["tile_ok_text"], "Đúng vị trí đích"),
                                          (C["tile_hl_text"], "Ô vừa di chuyển"))):
            K.dot(lg, color).pack(side="left", padx=(0 if i == 0 else P(16), P(6)))
            K.caption(lg, txt).pack(side="left")
        return card

    # ------------------------------------------------------------- nạp dữ liệu
    def show_empty(self, state, goal):
        """Chưa có lời giải: chỉ vẽ trạng thái S đang nhập."""
        self.pause()
        self._cancel_anim()
        self.run = None
        self.path, self.acts, self.cur = [], [], 0
        for m in self.metrics:
            m.set("—", C["subtle"])
        self.timeline.set_range(0)
        self._draw(state, goal=goal)
        self.step_info.config(text="Chưa có lời giải", fg=C["subtle"])
        self.step_sub.config(text="Nhập S, G rồi bấm “Giải”")
        self._update_controls()

    def load(self, run):
        """Nạp một lần chạy (dict kết quả từ Backend) để phát lại."""
        self.pause()
        self._cancel_anim()
        self.run = run
        a = run["algo"]
        self.path = run["path"] if run["found"] else [run["start"]]
        self.acts = run["acts"]
        self.cur = 0
        self.m_algo.set("Beam" if a == "Local Beam" else a, algo_color(a),
                        size=14 if len(a) <= 4 else 11)
        if run["found"]:
            self.m_steps.set(fmt(len(self.acts)))
            self.m_cost.set(fmt(run["cost"]))
        else:
            self.m_steps.set("✗", C["danger"])
            self.m_cost.set("—", C["subtle"])
        self.m_expl.set(fmt(run["explored"]))
        self.m_time.set(fmt_ms(run["ms"]))
        self.timeline.set_range(max(0, len(self.path) - 1))
        self._render()

    # ------------------------------------------------------------------- vẽ
    def _draw(self, state, goal=None, highlight=None):
        self.canvas.delete("all")
        draw_board(self.canvas, state, 0, 0, self.cell, self.pad, self.gap,
                   (FONT_BOLD, 26), goal=goal, highlight=highlight, tag="m")

    def _render(self):
        """Vẽ lại bảng và cập nhật thông tin theo bước hiện tại self.cur."""
        if not self.path:
            return
        state = self.path[self.cur]
        hl = moved_tile(self.path[self.cur - 1], state) if self.cur > 0 else None
        self._draw(state, goal=self.run["goal"], highlight=hl)

        n = len(self.path) - 1
        if not self.run["found"]:
            self.step_info.config(text=not_found_text(self.run), fg=C["danger"])
            if self.run["kind"] == "beam":
                self.step_sub.config(text="Local Beam có thể bỏ sót đường tới đích.")
            elif self.run.get("status") == "Cutoff" and self.run.get("kind") == "ids":
                self.step_sub.config(text="IDS đã tăng L tới mức tối đa mà vẫn bị cắt")
            elif self.run.get("status") == "Cutoff":
                self.step_sub.config(text="Có nhánh bị cắt ở độ sâu L → tăng L rồi giải lại")
            elif self.run.get("kind") in ("dls", "ids"):
                self.step_sub.config(text="Failure: đã thử hết mọi nhánh trong giới hạn")
            else:
                self.step_sub.config(text="")
        elif n == 0:
            self.step_info.config(text="S đã là trạng thái đích", fg=C["path"])
            self.step_sub.config(text="")
        elif self.cur == 0:
            self.step_info.config(text=f"Bước 0 / {fmt(n)}  ·  g = 0", fg=C["text"])
            self.step_sub.config(text="Phát nhánh đi 1 ô · xem cây kế hoạch ở Output"
                                 if self.run.get("slippery") else "Trạng thái đầu · nhấn Phát hoặc phím →")
        else:
            act = self.acts[self.cur - 1]
            done = self.cur == n
            g = self.run["costs"][self.cur]
            self.step_info.config(text=f"Bước {fmt(self.cur)} / {fmt(n)}  ·  {act} (+{COSTS[act]})"
                                       f"  ·  g = {fmt(g)}" + ("  ✓" if done else ""),
                                  fg=C["path"] if done else C["text"])
            self.step_sub.config(text=("Đã đến đích · " if done else "")
                                 + f"{ACTION_VI[act].capitalize()}, ô {hl} trượt vào chỗ trống")
        self.timeline.set(self.cur)
        self._update_controls()
        if self.on_step:
            self.on_step(self.cur)

    def _update_controls(self):
        has = len(self.path) > 1
        last = len(self.path) - 1
        for b, ok in ((self.btn_first, has and self.cur > 0), (self.btn_prev, has and self.cur > 0),
                      (self.btn_next, has and self.cur < last),
                      (self.btn_last, has and self.cur < last), (self.btn_play, has)):
            self.kit.enable(b, ok)
        self.btn_play.config(text="⏸  Dừng" if self.playing else "▶  Phát")

    # ------------------------------------------------------------ điều khiển
    def delay(self):
        """Độ trễ (ms) giữa 2 bước theo thanh tốc độ."""
        return SPEED_DELAY[int(self.speed.get()) - 1]

    def _cancel_anim(self):
        if self._anim_id is not None:
            self.root.after_cancel(self._anim_id)
            self._anim_id = None
        self.animating = False

    def _animate(self, s_from, s_to, on_done):
        """Trượt ô số từ vị trí của nó vào ô trống."""
        duration = min(220, self.delay() * 0.6)
        if duration < 40:
            on_done()
            return
        i, j = s_from.index(0), s_to.index(0)
        v = s_from[j]
        (r0, c0), (r1, c1) = divmod(j, 3), divmod(i, 3)
        frames = max(2, int(duration / 15))
        dx, dy = (c1 - c0) * self.cell / frames, (r1 - r0) * self.cell / frames
        tag = f"mt{v}"
        self.canvas.tag_raise(tag)
        self.animating = True

        def frame(k):
            if k >= frames:
                self._anim_id = None
                self.animating = False
                on_done()
                return
            self.canvas.move(tag, dx, dy)
            self._anim_id = self.root.after(15, frame, k + 1)

        frame(0)

    def step_forward(self, on_done=None):
        if self.animating or self.cur >= len(self.path) - 1:
            return
        if on_done is None:
            self.pause()

        def done():
            self.cur += 1
            self._render()
            if on_done:
                on_done()

        self._animate(self.path[self.cur], self.path[self.cur + 1], done)

    def step_back(self):
        if self.animating or self.cur <= 0:
            return
        self.pause()

        def done():
            self.cur -= 1
            self._render()

        self._animate(self.path[self.cur], self.path[self.cur - 1], done)

    def goto(self, idx):
        """Nhảy thẳng tới bước idx (không có hiệu ứng)."""
        if not self.path:
            return
        self.pause()
        self._cancel_anim()
        self.cur = max(0, min(idx, len(self.path) - 1))
        self._render()

    def toggle_play(self):
        if len(self.path) <= 1:
            return
        if self.playing:
            self.pause()
            return
        if self.cur >= len(self.path) - 1:
            self.goto(0)
        self.playing = True
        self._update_controls()
        self._play_tick()

    def _play_tick(self):
        self._play_id = None
        if not self.playing:
            return
        if self.cur >= len(self.path) - 1:
            self.pause()
            return
        self.step_forward(on_done=self._schedule_next)

    def _schedule_next(self):
        if self.playing:
            self._play_id = self.root.after(self.delay(), self._play_tick)

    def pause(self):
        self.playing = False
        if self._play_id is not None:
            self.root.after_cancel(self._play_id)
            self._play_id = None
        if hasattr(self, "btn_play"):
            self._update_controls()

    def _on_scrub(self, idx):
        """Kéo thanh tiến trình."""
        if self.path and idx != self.cur:
            self.goto(idx)
