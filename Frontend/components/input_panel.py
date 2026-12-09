"""Cột trái: nhập trạng thái S, G, chọn thuật toán (BFS / DFS / UCS / DLS / IDS / Greedy / A*)
và giới hạn độ sâu L (chỉ DLS)."""
import random
import tkinter as tk

from Backend import ALGO_INFO, DEFAULT_LIMIT, MAX_LIMIT, parse_state, random_state, state_to_text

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
        self.seg = Segmented(card, K, list(ALGO_INFO), command=lambda a: self._update_limit_hint(),
                             per_row=4)
        self.seg.pack(fill="x", pady=(P(6), P(12)))

        # --- giới hạn độ sâu L (DLS): nút − [ô nhập] +
        lim = tk.Frame(card, bg=C["panel"])
        lim.pack(fill="x")
        self.lim_cap = K.caption(lim, "Giới hạn độ sâu L (" + "/".join(LIMITED) + ")")
        self.lim_cap.pack(side="left")
        self.var_limit = tk.StringVar(value=str(DEFAULT_LIMIT))
        self.btn_inc = K.button(lim, "+", lambda: self._bump_limit(1), size=10, padx=P(8),
                                pady=P(1))
        self.btn_inc.pack(side="right")
        self.ent_limit = K.entry(lim, self.var_limit, width=3)
        self.ent_limit.config(disabledbackground=C["entry"], disabledforeground=C["subtle"])
        self.ent_limit.pack(side="right", padx=P(4), ipady=P(2))
        self.btn_dec = K.button(lim, "−", lambda: self._bump_limit(-1), size=10, padx=P(8),
                                pady=P(1))
        self.btn_dec.pack(side="right")
        self.var_limit.trace_add("write", lambda *a: self._update_limit_hint())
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
    def limit(self):
        """Giá trị L đang nhập (số nguyên 0..MAX_LIMIT) hoặc None nếu nhập sai."""
        txt = self.var_limit.get().strip()
        if txt.isdigit() and 0 <= int(txt) <= MAX_LIMIT:
            return int(txt)
        return None

    def set_limit(self, v):
        self.var_limit.set(str(v))

    def _bump_limit(self, d):
        cur = self.limit()
        self.set_limit(max(0, min(MAX_LIMIT, (DEFAULT_LIMIT if cur is None else cur) + d)))

    def _update_limit_hint(self):
        """Chú thích dưới ô L: báo lỗi nhập, cảnh báo L lớn chạy lâu, hoặc giải thích thuật
        toán đang chọn (IDS tự tăng L, Greedy/A* dùng heuristic h)."""
        if not hasattr(self, "lim_hint"):
            return
        L = self.limit()
        algo = self.seg.get()
        on = algo in LIMITED
        key = ALGO_INFO[algo].get("key")
        self.lim_cap.config(fg=C["text"] if on else C["muted"])
        self.ent_limit.config(highlightbackground=C["danger"] if L is None else C["line"])
        if L is None:
            txt, color = f"L phải là số nguyên từ 0 đến {MAX_LIMIT}.", C["danger"]
        elif algo == "IDS":
            txt, color = ("IDS không dùng ô L: tự chạy DLS với L = 0, 1, 2, … tới khi tìm thấy. "
                          "Không chống lặp nên lời giải dài (> ~14 bước) chạy rất lâu – bấm "
                          "Dừng để huỷ."), C["cur"]
        elif key:
            txt, color = ("h(n) = số ô sai vị trí so với G (không tính ô trống), "
                          + ("f(n) = g(n) + h(n)." if key == "f" else "f(n) = h(n)."),
                          C["subtle"])
        elif L >= 13:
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
        self._update_limit_hint()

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
