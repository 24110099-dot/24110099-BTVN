"""Cột trái: nhập S, G, chọn thuật toán và tham số riêng."""
import random
import tkinter as tk

from Backend import ALGO_INFO, DEFAULT_WIDTH, parse_state, random_state, state_to_text

from ..drawing import board_size, draw_board
from ..theme import C, FONT_BOLD, DEFAULT_S, DEFAULT_G
from ..widgets import Segmented

# Thuật toán cần giới hạn độ sâu (DLS)
LIMITED = [a for a, info in ALGO_INFO.items() if info.get("uses_limit")]


class InputPanel:
    def __init__(self, parent, kit, on_solve, on_solve_all, on_change=None, on_stop=None):
        self.kit = kit
        self.on_solve = on_solve
        self.on_solve_all = on_solve_all
        self.on_change = on_change
        self.on_stop = on_stop
        self.frame = self._build(parent)
        self.refresh()

    # ------------------------------------------------------------------ UI
    def _build(self, parent):
        K, P = self.kit, self.kit.px
        card = K.card(parent)

        # --- S và G: bảng xem trước + ô nhập
        boards = tk.Frame(card, bg=C["panel"])
        boards.pack(fill="x")
        self.var_s = tk.StringVar(value=DEFAULT_S)
        self.var_g = tk.StringVar(value=DEFAULT_G)
        self.mini, self.entries = {}, {}
        self.m_cell, self.m_pad, self.m_gap = P(34), P(5), P(3)
        size = board_size(self.m_cell, self.m_pad)
        for col, (key, title, var) in enumerate((("S", "Trạng thái đầu", self.var_s),
                                                  ("G", "Trạng thái đích", self.var_g))):
            f = tk.Frame(boards, bg=C["panel"])
            f.grid(row=0, column=col, padx=(0 if col == 0 else P(12), 0))
            K.caption(f, title).pack(anchor="w")
            cv = tk.Canvas(f, width=size, height=size, bg=C["panel"], highlightthickness=0)
            cv.pack(pady=(P(6), P(8)))
            e = K.entry(f, var)
            e.pack(fill="x", ipady=P(5))
            self.mini[key], self.entries[key] = cv, e
            var.trace_add("write", lambda *a: self._changed())

        row = tk.Frame(card, bg=C["panel"])
        row.pack(fill="x", pady=(P(8), 0))
        self.btn_rand = K.button(row, "Ngẫu nhiên", self.random_s, kind="ghost", size=9, padx=P(4))
        self.btn_swap = K.button(row, "Đổi S ⇄ G", self.swap_sg, kind="ghost", size=9, padx=P(4))
        self.btn_reset = K.button(row, "Mặc định", self.reset_default, kind="ghost", size=9,
                                  padx=P(4))
        for b in (self.btn_rand, self.btn_swap, self.btn_reset):
            b.pack(side="left", expand=True, fill="x")

        K.separator(card, 14)

        # --- thuật toán + nút giải
        K.caption(card, "Thuật toán").pack(anchor="w")
        self.seg = Segmented(card, K, list(ALGO_INFO), command=self._show_parameter,
                             per_row=4)
        self.seg.pack(fill="x", pady=(P(6), P(12)))

        # Dùng chung hàng nhập số, lưu riêng từng giá trị khi chuyển thuật toán.
        lim = tk.Frame(card, bg=C["panel"])
        lim.pack(fill="x")
        self.lim_cap = K.caption(lim, "Giới hạn độ sâu L (" + "/".join(LIMITED) + ")")
        self.lim_cap.pack(side="left")
        self.var_limit = tk.StringVar()
        self.var_width = tk.StringVar(value=str(DEFAULT_WIDTH))
        self.var_depth = tk.StringVar()
        self.var_ids = tk.StringVar()
        self.depth_vars = {"DLS": self.var_limit, "IDS": self.var_ids, "AND-OR": self.var_depth}
        self.var_slippery = tk.BooleanVar(value=False)
        self.slip = tk.Checkbutton(lim, text="Trượt", variable=self.var_slippery,
                                   bg=C["panel"], fg=C["text"], selectcolor=C["entry"],
                                   activebackground=C["panel"], activeforeground=C["text"],
                                   command=self._update_limit_hint, highlightthickness=0)
        self.btn_inc = K.button(lim, "+", lambda: self._bump_limit(1), size=10, padx=P(8),
                                pady=P(1))
        self.btn_inc.pack(side="right")
        self.ent_limit = K.entry(lim, self.var_limit, width=3)
        self.ent_limit.config(disabledbackground=C["entry"], disabledforeground=C["subtle"])
        self.ent_limit.pack(side="right", padx=P(4), ipady=P(2))
        self.btn_dec = K.button(lim, "−", lambda: self._bump_limit(-1), size=10, padx=P(8),
                                pady=P(1))
        self.btn_dec.pack(side="right")
        for var in (*self.depth_vars.values(), self.var_width):
            var.trace_add("write", lambda *a: self._update_limit_hint())
        self.lim_hint = K.label(card, "", 8, C["subtle"], anchor="w", justify="left",
                                wraplength=P(236))
        self.lim_hint.pack(fill="x", pady=(P(4), P(14)))

        self.btn_solve = K.button(card, "Giải", self._solve_or_stop,
                                  kind="primary", size=11, pady=P(9))
        self.btn_solve.pack(fill="x")
        label = f"tất cả ({len(ALGO_INFO)} thuật toán)" if len(ALGO_INFO) > 3 \
            else " và ".join(ALGO_INFO)
        self.btn_all = K.button(card, "So sánh " + label,
                                lambda: self.on_solve_all(list(ALGO_INFO)), pady=P(8))
        self.btn_all.pack(fill="x", pady=(P(8), 0))
        self._busy = False
        self._update_limit_hint()
        return card

    # ------------------------------------------------------- giới hạn độ sâu
    def _parameter(self, algo):
        if algo == "Local Beam":
            return self.var_width, "Độ rộng chùm k"
        if algo in ("IDS", "AND-OR"):
            return self.depth_vars[algo], "Độ sâu tối đa"
        return self.var_limit, "Giới hạn độ sâu L (DLS)"

    def _show_parameter(self, algo):
        var, title = self._parameter(algo)
        self.ent_limit.config(textvariable=var)
        self.lim_cap.config(text=title)
        if algo == "AND-OR":
            self.slip.pack(side="left")
        else:
            self.slip.pack_forget()
        self._update_limit_hint()

    def parameter_value(self, algo):
        var, _ = self._parameter(algo)
        txt = var.get().strip()
        if not txt and algo == "Local Beam":
            return DEFAULT_WIDTH
        if not txt.isdecimal():
            return None
        try:
            value = int(txt)
        except ValueError:
            return None
        return value if algo != "Local Beam" or value > 0 else None

    def limit(self):
        return self.parameter_value("DLS")

    def set_limit(self, v):
        self.var_limit.set(str(v))

    def _bump_limit(self, d):
        algo = self.seg.get()
        var, _ = self._parameter(algo)
        cur = self.parameter_value(algo)
        low = 1 if algo == "Local Beam" else 0
        var.set(str(max(low, (cur or 0) + d)))

    def _update_limit_hint(self):
        """Chú thích dưới ô L: báo lỗi nhập, cảnh báo L lớn chạy lâu, hoặc giải thích thuật
        toán đang chọn (IDS tự tăng L, Greedy/A* dùng heuristic h)."""
        if not hasattr(self, "lim_hint"):
            return
        algo = self.seg.get()
        L = self.parameter_value(algo)
        on = algo in self.depth_vars or algo == "Local Beam"
        key = ALGO_INFO[algo].get("key")
        self.lim_cap.config(fg=C["text"] if on else C["muted"])
        var, _ = self._parameter(algo)
        invalid = L is None and bool(var.get().strip())
        self.ent_limit.config(highlightbackground=C["danger"] if invalid else C["line"])
        if algo == "Local Beam":
            txt, color = (ALGO_INFO[algo]["desc"], C["muted"]) if L is not None else (
                "k phải là số nguyên dương.", C["danger"])
        elif invalid:
            txt, color = "Độ sâu phải là số nguyên không âm.", C["danger"]
        elif L is None and on:
            txt, color = f"Nhập độ sâu cho {algo} trước khi giải. Có thể chọn 0 để chỉ xét S.", C["muted"]
        elif algo == "AND-OR":
            txt, color = ("Mỗi lệnh có thể đi 1 hoặc 2 ô. Cả hai kết quả đều phải tới được G."
                          if self.var_slippery.get() else
                          "Mỗi lệnh đi 1 ô. Bật Trượt để xét thêm khả năng đi 2 ô.", C["muted"])
        elif algo == "IDS":
            txt, color = ("IDS tăng dần từ 0 đến độ sâu bạn chọn. "
                          "Không chống lặp nên lời giải dài (> ~14 bước) chạy rất lâu – bấm "
                          "Dừng để huỷ."), C["cur"]
        elif algo == "RBFS":
            txt, color = ("RBFS dùng h là số ô sai vị trí. Mỗi nhánh có giới hạn f riêng, "
                          "vượt giới hạn thì quay lui. Bấm Dừng để huỷ.", C["subtle"])
        elif key:
            txt, color = ("h(n) = số ô sai vị trí so với G (không tính ô trống), "
                          + ("f(n) = g(n) + h(n)." if key == "f" else "f(n) = h(n)."),
                          C["subtle"])
        elif L is not None and L >= 13:
            txt, color = ("DLS đệ quy không chống lặp, số node tăng ~3 lần mỗi mức: L ≥ 13 "
                          "có thể chạy rất lâu (bấm Dừng để huỷ)."), C["cur"]
        elif on:
            txt, color = "Đi sâu tối đa L bước: Success / Cutoff / Failure.", C["subtle"]
        else:
            txt, color = "Chỉ dùng cho DLS (và khi bấm So sánh tất cả).", C["subtle"]
        self.lim_hint.config(text=txt, fg=color)

    # ------------------------------------------------------------- trạng thái
    def states(self):
        return parse_state(self.var_s.get()), parse_state(self.var_g.get())

    def selected_algo(self):
        return self.seg.get()

    def set_algo(self, a):
        self.seg.set(a)
        self._show_parameter(a)

    def refresh(self):
        """Vẽ lại 2 bảng nhỏ theo nội dung ô nhập (viền đỏ nếu nhập sai)."""
        s, g = self.states()
        for key, st in (("S", s), ("G", g)):
            cv = self.mini[key]
            cv.delete("all")
            draw_board(cv, st, 0, 0, self.m_cell, self.m_pad, self.m_gap, (FONT_BOLD, 11),
                       goal=g if key == "S" else None, invalid=st is None)

    def _changed(self):
        self.refresh()
        if self.on_change:
            self.on_change()

    def set_busy(self, busy):
        """Khi đang giải: khoá các nút, nút “Giải” đổi thành “Dừng”."""
        self._busy = busy
        self.seg.enabled = not busy
        for b in (self.btn_all, self.btn_rand, self.btn_swap, self.btn_reset, self.btn_inc,
                  self.btn_dec):
            self.kit.enable(b, not busy)
        self.ent_limit.config(state="disabled" if busy else "normal")
        self.slip.config(state="disabled" if busy else "normal")
        self.kit.enable(self.btn_solve, True)
        self.btn_solve.config(text="■  Dừng" if busy else "Giải")

    def _solve_or_stop(self):
        if self._busy:
            if self.on_stop:
                self.on_stop()
        else:
            self.on_solve([self.seg.get()])

    # ---------------------------------------------------------------- nút bấm
    def random_s(self):
        """S ngẫu nhiên nhưng luôn giải được (đi ngẫu nhiên từ G)."""
        g = parse_state(self.var_g.get())
        if g is None:
            g = parse_state(DEFAULT_G)
            self.var_g.set(DEFAULT_G)
        self.var_s.set(state_to_text(random_state(g, random.randint(15, 40))))

    def swap_sg(self):
        s, g = self.var_s.get(), self.var_g.get()
        self.var_s.set(g)
        self.var_g.set(s)

    def reset_default(self):
        self.var_s.set(DEFAULT_S)
        self.var_g.set(DEFAULT_G)
