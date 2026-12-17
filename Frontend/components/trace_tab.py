"""Tab "Vết tìm kiếm": xem từng lần lặp – node đang xét, các node con và frontier.
Greedy / A*: thêm h(n) và f(n) của node đang xét và từng node con.
Với DLS / IDS: xem từng dòng của bảng vết đệ quy ([Limit,] State, Depth, Action, Next state, Result)."""
import tkinter as tk
from tkinter import ttk

from Backend import ALGO_INFO, short, moved_tile

from ..drawing import board_size, draw_board, round_rect
from ..theme import C, FONT, FONT_BOLD, STATUS_STYLE, AND_OR_EVENTS, fmt

# Cột của bảng vết: (id, tiêu đề, độ rộng)
COLUMNS = {
    "beam": (("i", "#", 40), ("step", "Vòng", 44), ("width", "Chùm", 50),
             ("node", "Trạng thái", 106), ("g", "g", 38), ("h", "h", 38),
             ("count", "Con mới", 62), ("kept", "Giữ lại", 56)),
    "and_or": (("i", "#", 62), ("lim", "L", 30), ("depth", "Sâu", 36),
               ("node", "Trạng thái", 106), ("action", "Lệnh", 54),
               ("count", "Kết quả", 60), ("event", "Thao tác", 80)),
    "rbfs": (("i", "#", 54), ("node", "Node đang xét", 102), ("g", "g", 32),
             ("h", "h", 32), ("f", "f", 32), ("lim", "f_limit", 55),
             ("best", "Best f", 48), ("event", "Thao tác", 82)),
    "graph": (("i", "#", 46), ("node", "Node đang xét", 112), ("g", "g", 40),
              ("front", "Frontier", 72), ("expl", "Explored", 72), ("new", "Thêm mới", 62)),
    # DLS: giống bảng in ra ở BTTL Buổi 7
    "dls": (("i", "#", 40), ("node", "State", 96), ("depth", "Depth", 44),
            ("act", "Action", 52), ("next", "Next state", 96), ("res", "Result", 76)),
    # Greedy / A*: thêm h và f = hàm đánh giá dùng để chọn node
    "informed": (("i", "#", 40), ("node", "Node đang xét", 104), ("g", "g", 34), ("h", "h", 34),
                 ("f", "f", 34), ("front", "Frontier", 64), ("expl", "Explored", 64),
                 ("new", "Thêm mới", 56)),
    # IDS: giống bảng in ra ở notebook IDS (có thêm cột Limit)
    "ids": (("i", "#", 38), ("lim", "Limit", 40), ("node", "State", 92), ("depth", "Depth", 42),
            ("act", "Action", 50), ("next", "Next state", 92), ("res", "Result", 70)),
}


def _f_text(run, h, f):
    """Giá trị dùng để chọn node: Greedy 'h=..', A* 'f=..'."""
    return f"h={h}" if run["algo"] == "Greedy" else f"f={f}"


class TraceTab:
    def __init__(self, parent, kit, get_delay):
        self.kit, self.root = kit, kit.root
        self.get_delay = get_delay      # lấy tốc độ phát từ thanh "Tốc độ" của PlayerPanel
        self.run = None
        self.ti = 0                     # chỉ số trong run["trace"] đang xem
        self.playing = False
        self._play_id = None
        self.frame = self._build(parent)

    # ------------------------------------------------------------------ UI
    def _build(self, parent):
        K, P = self.kit, self.kit.px
        f = tk.Frame(parent, bg=C["panel"])

        # --- thanh điều khiển
        tc = tk.Frame(f, bg=C["panel"])
        tc.pack(fill="x")
        self.lbl = K.label(tc, "", 11, bold=True)
        self.lbl.pack(side="left")
        self.btn_play = K.button(tc, "▶  Phát vết", self.toggle_play, pady=P(4))
        self.btn_play.pack(side="right", padx=(P(8), 0))
        self.btn_last = K.button(tc, "»", lambda: self.set_ti(len(self.run["trace"]) - 1)
                                 if self.run else None, kind="ghost", size=13, pady=P(0))
        self.btn_next = K.button(tc, "›", lambda: self.set_ti(self.ti + 1), kind="ghost",
                                 size=13, pady=P(0))
        self.btn_prev = K.button(tc, "‹", lambda: self.set_ti(self.ti - 1), kind="ghost",
                                 size=13, pady=P(0))
        self.btn_first = K.button(tc, "«", lambda: self.set_ti(0), kind="ghost", size=13, pady=P(0))
        for b in (self.btn_last, self.btn_next, self.btn_prev, self.btn_first):
            b.pack(side="right")

        self.note = K.label(f, "", 8, C["subtle"], anchor="w")
        self.note.pack(fill="x")

        # --- vùng vẽ: node đang xét + tối đa 4 node con
        self.c_cell, self.c_pad = P(34), P(5)
        self.k_cell, self.k_pad = P(20), P(3)
        self.CW, self.CH = P(450), P(166)
        self.canvas = tk.Canvas(f, width=self.CW, height=self.CH, bg=C["panel"],
                                highlightthickness=0)
        self.canvas.pack(pady=(P(10), P(4)))

        # lời giải thích: chữ thường, chiều cao tự co theo nội dung (không để khoảng trống)
        self.explain = K.label(f, "", 9, C["muted"], anchor="w", justify="left",
                               wraplength=P(440))
        self.explain.pack(fill="x", pady=(0, P(10)))

        # --- bảng các lần lặp
        tf = tk.Frame(f, bg=C["panel"])
        tf.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(tf, show="headings", height=5, selectmode="browse")
        self.mode = None
        self._set_columns("graph")
        self.tree.tag_configure("odd", background=C["stripe"])
        self.tree.tag_configure("goal", foreground=C["path"])
        self.tree.tag_configure("fail", foreground=C["danger"])
        self.tree.tag_configure("init", foreground=C["subtle"])
        self.tree.tag_configure("cut", foreground=STATUS_STYLE["cutoff"][1])
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        self.clear()
        return f

    def _set_columns(self, mode):
        """Đổi bộ cột của bảng: "graph" (BFS/DFS/UCS), "informed" (Greedy/A*), "dls" hoặc "ids"."""
        if mode == self.mode:
            return
        self.mode = mode
        cols = COLUMNS[mode]
        self.tree.configure(columns=[c for c, _, _ in cols], displaycolumns="#all")
        for c, h, w in cols:
            self.tree.heading(c, text=h)
            self.tree.column(c, width=self.kit.px(w), anchor="center", stretch=True)
        # Treeview chỉ tính lại chiều rộng yêu cầu khi được configure: thiếu dòng này thì các cột
        # mới giữ độ rộng mặc định 200 px và đẩy cửa sổ rộng ra mỗi lần đổi bộ cột
        self.tree.configure(displaycolumns="#all")
        self.tree.after_idle(self._fit_columns)

    def _fit_columns(self):
        """Chia phần bề rộng còn trống của bảng đều cho các cột (giống lúc mới mở chương trình)."""
        cols = self.tree["columns"]
        width = self.tree.winfo_width()
        used = sum(self.tree.column(c, "width") for c in cols)
        if width <= 1 or used >= width or not cols:
            return
        extra, n = width - used, len(cols)
        for k, c in enumerate(cols):
            self.tree.column(c, width=self.tree.column(c, "width") + extra // n + (k < extra % n))

    # ------------------------------------------------------------- nạp dữ liệu
    def clear(self):
        self.pause()
        self.run, self.ti = None, 0
        self.tree.delete(*self.tree.get_children())
        self.canvas.delete("all")
        self.canvas.create_text(self.CW / 2, self.CH / 2, text="Chưa có vết tìm kiếm",
                                fill=C["subtle"], font=(FONT, 11))
        self.lbl.config(text="")
        self.note.config(text="")
        self.explain.config(text="BFS/DFS/UCS/Greedy/A*: mỗi lần lặp lấy 1 node khỏi frontier rồi "
                                 "sinh các node con.\nDLS/IDS: mỗi dòng là một bước của hàm đệ quy "
                                 "dls(node, depth). RBFS hiển thị giới hạn f và các lần quay lui.\n"
                                 "Local Beam hiển thị từng chùm. AND-OR xét các kết quả của mỗi lệnh.")
        self._update_controls()

    def load(self, run):
        """Nạp vết của một lần chạy và mở ngay lần lặp (dòng) cuối cùng."""
        self.pause()
        self.run = run
        self.tree.delete(*self.tree.get_children())
        trace = run["trace"]
        kind = run.get("kind")
        dls = kind in ("dls", "ids")
        self._set_columns(kind if kind in COLUMNS else "graph")
        unit = "lần lặp" if kind in ("graph", "informed") else "dòng vết"
        if run["trace_truncated"]:
            self.note.config(text=f"Chỉ lưu vết {fmt(run['trace_limit'])} {unit} đầu + {unit} "
                                  f"cuối (tổng {fmt(run['iterations'])} {unit}).")
        else:
            self.note.config(text=f"Tổng {fmt(run['iterations'])} {unit}.")
        self.ti = len(trace) - 1
        if dls:
            for k, t in enumerate(trace):
                tag = {"success": "goal", "cutoff": "cut"}.get(t["result"], "")
                values = (t["i"], short(t["node"]), t["depth"], t["action"] or "—",
                          short(t["next"]) if t["next"] else "—", STATUS_STYLE[t["result"]][0])
                if kind == "ids":
                    values = values[:1] + (t["limit"],) + values[1:]
                self.tree.insert("", "end", iid=str(k), tags=(tag, "odd" if k % 2 else ""),
                                 values=values)
            self._update()
            return
        for k, t in enumerate(trace):
            if kind in ("beam", "and_or"):
                tag = "goal" if t["goal"] else ""
                if kind == "beam":
                    kept = sum(c[2] == "keep" for c in t["children"])
                    values = (t["i"], t["step"], t["width"], short(t["node"]), t["cost"],
                              t["h"], len(t["children"]), kept)
                else:
                    if t["event"] == "accept":
                        tag = "goal"
                    elif t["event"] in ("cutoff", "reject", "cycle"):
                        tag = "cut"
                    values = (t["i"], t["limit"], t["depth"], short(t["node"]),
                              t["action"] or "—", len(t["children"]), AND_OR_EVENTS[t["event"]])
                self.tree.insert("", "end", iid=str(k), tags=(tag, "odd" if k % 2 else ""),
                                 values=values)
                continue
            if kind == "rbfs":
                tag = {"goal": "goal", "backtrack": "cut"}.get(t["event"], "")
                best = t["children"][0][-1] if t["children"] else "—"
                event = {"goal": "Đích", "backtrack": "Quay lui", "call": "Đệ quy"}[t["event"]]
                self.tree.insert("", "end", iid=str(k), tags=(tag, "odd" if k % 2 else ""),
                                 values=(t["i"], short(t["node"]), t["cost"], t["h"],
                                         t["f"], t["f_limit"], best, event))
                continue
            last = k == len(trace) - 1
            tag = "init" if k == 0 else ("goal" if t["goal"] else
                                         ("fail" if last and not run["found"] else ""))
            new = sum(1 for c in t["children"] if c[2] in ("add", "goal"))
            hf = (t["h"], t["f"]) if kind == "informed" else ()
            self.tree.insert("", "end", iid=str(k), tags=(tag, "odd" if k % 2 else ""),
                             values=(t["i"], short(t["node"]) if t["node"] else "—",
                                     fmt(t["cost"]), *hf,
                                     fmt(t["frontier_size"]), fmt(t["explored_size"]),
                                     new if k else "—"))
        self._update()

    # ------------------------------------------------------------------ vẽ
    def _draw(self, t):
        P = self.kit.px
        cv = self.canvas
        cv.delete("all")
        goal = self.run["goal"]
        informed = self.run.get("kind") in ("informed", "rbfs")
        x0, y0 = P(6), P(26)
        size = board_size(self.c_cell, self.c_pad)

        # lần lặp 0: chỉ có trạng thái đầu trong frontier
        if t["node"] is None:
            cv.create_text(x0, P(10), anchor="w", text="Khởi tạo", fill=C["muted"],
                           font=(FONT, 9))
            draw_board(cv, self.run["start"], x0, y0, self.c_cell, self.c_pad, P(2),
                       (FONT_BOLD, 13), goal=goal, tag="cur")
            cv.create_text(x0 + size + P(18), y0 + size / 2, anchor="w", fill=C["text"],
                           font=(FONT, 10), text=f"frontier = [S]\nexplored = [ ]\n\n"
                                                 f"S = {short(self.run['start'])}\n"
                                                 f"G = {short(goal)}"
                                                 + (f"\nh(S) = {t['h']}" if informed else ""))
            return

        # node đang xét (viền cam)
        head = "Đang xét" if informed else f"Đang xét  ·  g = {fmt(t['cost'])}"
        cv.create_text(x0, P(10), anchor="w", text=head, fill=C["muted"], font=(FONT, 9))
        round_rect(cv, x0 - P(3), y0 - P(3), x0 + size + P(3), y0 + size + P(3), P(10),
                   fill="", outline=C["cur"], width=P(2))
        draw_board(cv, t["node"], x0, y0, self.c_cell, self.c_pad, P(2), (FONT_BOLD, 13),
                   goal=goal, tag="cur")
        if self.run["kind"] == "beam":
            cv.create_text(x0 + size / 2, y0 + size + P(14), fill=C["cur"], font=(FONT_BOLD, 9),
                           text=f"h = {t['h']}")
        if informed:
            # Greedy / A*: g, h, f của node đang xét ghi ngay dưới bảng (không chồng "Node con")
            cv.create_text(x0 + size / 2, y0 + size + P(14), fill=C["cur"], font=(FONT_BOLD, 9),
                           text=f"g={fmt(t['cost'])} · h={t['h']} · f={t['f']}")

        # UCS kiểm tra goal khi lấy node ra: node đang xét chính là đích → không sinh con
        if t["goal"] and not t["children"]:
            gx = x0 + size + P(28)
            cv.create_text(gx, y0 + size / 2 - P(12), anchor="w", text="★ GOAL",
                           fill=STATUS_STYLE["goal"][1], font=(FONT_BOLD, 16))
            cv.create_text(gx, y0 + size / 2 + P(14), anchor="w", fill=C["muted"],
                           font=(FONT, 9), text="Đã đến đích trên nhánh này")
            return
        if not t["children"] and self.run["kind"] in ("beam", "and_or"):
            label = "Không có con mới" if self.run["kind"] == "beam" else AND_OR_EVENTS[t["event"]]
            cv.create_text(x0 + size + P(28), y0 + size / 2, anchor="w", fill=C["muted"],
                           font=(FONT_BOLD, 12), text=label)
            return

        # các node con, viền màu theo kết quả (nét liền: được thêm/thay, nét đứt: bỏ qua)
        ksize = board_size(self.k_cell, self.k_pad)
        cx0 = x0 + size + P(26)
        step = ksize + P(8)
        yk = y0 + P(14)
        mid = yk + ksize / 2
        cv.create_line(x0 + size + P(8), mid, cx0 - P(8), mid, fill=C["subtle"], width=P(2),
                       arrow="last", arrowshape=(P(8), P(10), P(4)))
        title = f"Kết quả của {t['action']}" if self.run["kind"] == "and_or" else "Node con"
        cv.create_text(cx0, P(10), anchor="w", text=title, fill=C["muted"],
                       font=(FONT, 9))
        for k, (act, st, status, cost, *hf) in enumerate(t["children"]):
            x = cx0 + k * step
            txt, color = STATUS_STYLE[status]
            if self.run["kind"] == "beam":
                val = f"h={hf[0]}"
            else:
                val = _f_text(self.run, *hf) if hf else f"g={cost}"
            cv.create_text(x + ksize / 2, y0 + P(4), text=f"{act} · {val}", fill=color,
                           font=(FONT_BOLD, 8))
            bold = status in ("add", "goal", "replace", "call", "keep", "outcome")
            round_rect(cv, x - P(3), yk - P(3), x + ksize + P(3), yk + ksize + P(3), P(8),
                       fill="", outline=color, width=P(2) if bold else 1,
                       dash=() if bold else (3, 2))
            draw_board(cv, st, x, yk, self.k_cell, self.k_pad, P(1), (FONT_BOLD, 8),
                       goal=goal, highlight=moved_tile(t["node"], st), tag=f"k{k}")
            cv.create_text(x + ksize / 2, yk + ksize + P(9), anchor="n", text=txt, fill=color,
                           font=(FONT, 8), width=ksize + P(10), justify="center")

    def _draw_dls(self, t):
        """DLS: node đang gọi (độ sâu d) → hành động → node kế, kèm kết quả và thanh độ sâu."""
        P = self.kit.px
        cv = self.canvas
        cv.delete("all")
        run = self.run
        goal, L, d = run["goal"], t.get("limit", run["limit"]), t["depth"]
        res = t["result"]
        txt, color = STATUS_STYLE[res]
        x0, y0 = P(6), P(26)
        size = board_size(self.c_cell, self.c_pad)

        # node đang xét trong lời gọi dls(node, depth)  (IDS: thêm L của lần lặp hiện tại)
        head = f"dls(node, depth = {d})  ·  g = {fmt(t['cost'])}"
        if run.get("kind") == "ids":
            head = f"IDS · L = {L}  ·  " + head
        cv.create_text(x0, P(10), anchor="w", text=head, fill=C["muted"], font=(FONT, 9))
        round_rect(cv, x0 - P(3), y0 - P(3), x0 + size + P(3), y0 + size + P(3), P(10),
                   fill="", outline=C["cur"] if res == "call" else color, width=P(2))
        draw_board(cv, t["node"], x0, y0, self.c_cell, self.c_pad, P(2), (FONT_BOLD, 13),
                   goal=goal, tag="cur")

        if res == "success":
            gx = x0 + size + P(28)
            cv.create_text(gx, y0 + size / 2 - P(12), anchor="w", text="★ Success",
                           fill=color, font=(FONT_BOLD, 16))
            cv.create_text(gx, y0 + size / 2 + P(14), anchor="w", fill=C["muted"],
                           font=(FONT, 9), text=f"Node là GOAL ở độ sâu {d} → dừng")
        elif t["next"] is None:
            # IDS: Cutoff không ghi hành động (giống notebook) – chỉ báo nhánh bị cắt
            gx = x0 + size + P(28)
            cv.create_text(gx, y0 + size / 2 - P(12), anchor="w", text="✂ Cutoff",
                           fill=color, font=(FONT_BOLD, 16))
            cv.create_text(gx, y0 + size / 2 + P(14), anchor="w", fill=C["muted"],
                           font=(FONT, 9), text=f"depth = L = {L} → không mở rộng nữa")
        else:
            # mũi tên + hành động, rồi node kế (nét đứt nếu bị Cutoff – không đi tiếp)
            nx = x0 + size + P(72)
            mid = y0 + size / 2
            cut = res == "cutoff"
            cv.create_line(x0 + size + P(10), mid, nx - P(10), mid, fill=color, width=P(2),
                           arrow="last", arrowshape=(P(8), P(10), P(4)), dash=(4, 3) if cut else ())
            cv.create_text((x0 + size + nx) / 2, mid - P(12), text=t["action"], fill=color,
                           font=(FONT_BOLD, 9))
            if cut:
                cv.create_text((x0 + size + nx) / 2, mid + P(12), text="✂", fill=color,
                               font=(FONT_BOLD, 12))
            cv.create_text(nx, P(10), anchor="w", text=f"Next state · depth {d + 1}",
                           fill=C["muted"], font=(FONT, 9))
            round_rect(cv, nx - P(3), y0 - P(3), nx + size + P(3), y0 + size + P(3), P(10),
                       fill="", outline=color, width=1 if cut else P(2),
                       dash=(3, 2) if cut else ())
            draw_board(cv, t["next"], nx, y0, self.c_cell, self.c_pad, P(2), (FONT_BOLD, 13),
                       goal=goal, highlight=moved_tile(t["node"], t["next"]), tag="nxt")
            rx = nx + size + P(14)
            cv.create_text(rx, mid - P(10), anchor="w", text=txt, fill=color,
                           font=(FONT_BOLD, 12))
            cv.create_text(rx, mid + P(12), anchor="w", fill=C["muted"], font=(FONT, 8),
                           text="depth = L, dừng" if cut else f"dls(…, {d + 1})")

        # thanh độ sâu: các chấm 0..L, tô đậm tới độ sâu hiện tại
        gy = y0 + size + P(16)
        cv.create_text(x0, gy, anchor="w", text="Độ sâu", fill=C["muted"], font=(FONT, 8))
        sx, step, r = x0 + P(46), P(11), P(4)
        if L > 20:                      # L lớn: thu hẹp khoảng cách cho vừa khung
            step = P(8)
        points = min(L, 31)
        for i in range(points + 1):
            k = round(i * L / points) if points else 0
            cx = sx + i * step
            on = k <= d
            fill = (color if k == d else C["cur"]) if on else ""
            cv.create_oval(cx - r, gy - r, cx + r, gy + r, fill=fill,
                           outline=fill or C["subtle"], width=1)
        cv.create_text(sx + (points + 1) * step, gy, anchor="w", fill=C["muted"], font=(FONT, 8),
                       text=f"{d} / L = {L}")

    def _update_dls(self):
        """Lời giải thích cho một dòng vết DLS."""
        run, t = self.run, self.run["trace"][self.ti]
        n = len(run["trace"]) - 1
        ids = run.get("kind") == "ids"
        self.lbl.config(text=f"Dòng {fmt(t['i'])} / {fmt(run['iterations'])}")
        self._draw_dls(t)
        d, L, node = t["depth"], t.get("limit", run["limit"]), short(t["node"])
        if t["result"] == "success":
            txt = (f"dls({node}, depth={d}): node là GOAL → trả về Success.\n"
                   f"Lời giải {fmt(len(run['acts']))} bước, chi phí {fmt(run['cost'])} "
                   "(lần ngược theo node cha).")
        elif t["result"] == "cutoff":
            txt = (f"dls({node}, depth={d}): depth = L = {L} → KHÔNG mở rộng nữa, trả về Cutoff.\n"
                   f"(Giống BTTL: ghi hành động đầu tiên {t['action']} → {short(t['next'])} "
                   "để minh hoạ nhánh bị cắt.)" if t["action"] else
                   f"dls({node}, depth={d}): depth = L = {L} → trả về Cutoff.")
        else:
            txt = (f"dls({node}, depth={d}): chưa phải goal, depth < L = {L} → thử hành động "
                   f"{t['action']}.\nGọi đệ quy dls({short(t['next'])}, depth={d + 1}).")
        if ids:
            prev = run["trace"][self.ti - 1] if self.ti else None
            if d == 0 and (prev is None or prev["limit"] != L):
                txt = f"Lần lặp mới của IDS: chạy lại DLS từ gốc với L = {L}.\n" + txt
            if t["result"] == "success":
                txt += f"\nIDS dừng ở L = {L}: lời giải ít bước nhất."
        if self.ti == n and not run["found"]:
            if ids:
                txt += (f"\nKết thúc: đã tăng tới L = {run['final_limit']} vẫn Cutoff."
                        if run["status"] == "Cutoff" else
                        "\nKết thúc: Failure – đã thử hết mọi nhánh, không có goal.")
            else:
                txt += ("\nKết thúc: Cutoff – có nhánh bị cắt ở độ sâu L, tăng L để tìm tiếp."
                        if run["status"] == "Cutoff" else
                        "\nKết thúc: Failure – đã thử hết mọi nhánh, không có goal.")
        self.explain.config(text=txt)
        self._select_row()

    def _update(self):
        """Vẽ lại canvas, lời giải thích và chọn dòng tương ứng trong bảng."""
        run = self.run
        if run.get("kind") in ("dls", "ids"):
            self._update_dls()
            return
        informed = run.get("kind") == "informed"
        trace = run["trace"]
        n = len(trace) - 1
        t = trace[self.ti]
        self.lbl.config(text=f"Lần lặp {fmt(t['i'])} / {fmt(run['iterations'])}")
        self._draw(t)

        if run["kind"] in ("beam", "and_or"):
            self.lbl.config(text=f"Dòng {fmt(t['i'])} / {fmt(run['iterations'])}")
            if run["kind"] == "beam":
                txt = (f"Vòng {t['step']} · k = {run['k']} · h là khoảng cách Manhattan.\n"
                       f"Toàn chùm có {t['candidates']} ứng viên mới, giữ {t['kept']} ứng viên tốt nhất.")
                if t["goal"]:
                    txt = f"Tìm thấy G trong chùm ở vòng {t['step']}. Tổng chi phí {t['cost']}."
                elif self.ti == n:
                    txt += " " + ("Hết số vòng." if run["status"] == "Cutoff" else "Hết ứng viên.")
            else:
                msg = {
                    "try": f"OR thử {t['action']}. AND cần kế hoạch cho từng kết quả có thể xảy ra.",
                    "accept": f"Chọn {t['action']} vì mọi kết quả đều có kế hoạch đến G.",
                    "reject": f"Loại {t['action']} vì có kết quả chưa tìm được kế hoạch.",
                    "cycle": "Trạng thái lặp trên đường đi hiện tại. Quay lui.",
                    "cutoff": "Đã tới giới hạn độ sâu của vòng này.",
                    "goal": "Nhánh này đã đến G và không cần thêm hành động.",
                }
                txt = f"L = {t['limit']} · Độ sâu {t['depth']}. " + msg[t["event"]]
                if self.ti == n:
                    txt += (" Xem kế hoạch ở Output." if run["found"]
                            else " Thử tăng độ sâu tối đa.")
            self.explain.config(text=txt)
            self._select_row()
            return

        if run["kind"] == "rbfs":
            limit = t["f_limit"]
            if t["goal"]:
                txt = f"Đã tới G. Tổng chi phí g = {t['cost']}."
            elif not t["children"] or t["children"][0][-1] == float("inf"):
                txt = "Không còn nhánh khả thi. Trả về f = ∞."
            else:
                action, _, _, _, _, best = t["children"][0]
                if t["event"] == "backtrack":
                    txt = f"Best f = {best} > f_limit = {limit}. Quay lui và trả về f = {best}."
                else:
                    alt = t["alternative"]
                    txt = (f"Chọn {action} (f = {best}). Nhánh thay thế có f = {alt}.\n"
                           f"Giới hạn mới = min({limit}, {alt}) = {min(limit, alt)}.")
            self.explain.config(text=txt)
            self._select_row()
            return

        info = ALGO_INFO.get(run["algo"], {})
        nxt = ", ".join(short(s) for s in t["next_up"]) or "∅"
        if t["node"] is None:
            txt = (f"Khởi tạo: frontier = [{short(run['start'])}], explored = [ ].\n"
                   f"Mục tiêu G = {short(run['goal'])}.")
            if informed:
                txt += (f"  h(S) = {t['h']} ô sai vị trí"
                        + ("." if run["algo"] == "Greedy" else f", f(S) = 0 + {t['h']} = {t['f']}."))
            if run["found"] and len(run["path"]) == 1:
                txt += "  S đã trùng G → không cần tìm."
        else:
            val = f"g = {fmt(t['cost'])}"
            if informed:
                val += f", h = {t['h']}, f = {t['f']}"
            take = f"Lấy {short(t['node'])} ({val}) ở {info.get('take', '?')}"
            done = (f"lời giải {fmt(len(run['acts']))} bước, chi phí {fmt(run['cost'])}."
                    if run["found"] else "")
            if t["goal"] and not t["children"]:
                # UCS: node vừa lấy ra chính là đích
                self.explain.config(text=f"{take}.\nNode này là GOAL → dừng, {done}")
                self._select_row()
                return
            txt = f"{take} → explored ({fmt(t['explored_size'])} node).\n"
            parts = [f"{a} (g={c}" + (f", h={hf[0]}, f={hf[1]}" if hf else "") + f"): "
                     f"{STATUS_STYLE[st][0]}" for a, _, st, c, *hf in t["children"]]
            txt += ("  ·  ".join(parts) if parts else "Không sinh được node con") + "\n"
            if t["goal"]:
                txt += f"Tìm thấy GOAL → dừng, {done}"
            elif self.ti == n and not run["found"]:
                txt += "Frontier rỗng → không tìm thấy goal."
            else:
                txt += f"Frontier: {fmt(t['frontier_size'])} node · tiếp theo: {nxt}"
        self.explain.config(text=txt)
        self._select_row()

    def _select_row(self):
        """Chọn dòng của lần lặp đang xem trong bảng."""
        iid = str(self.ti)
        if self.tree.selection() != (iid,):
            self.tree.selection_set(iid)
        self.tree.see(iid)
        self._update_controls()

    def _update_controls(self):
        n = len(self.run["trace"]) - 1 if self.run else 0
        for b, ok in ((self.btn_first, self.ti > 0), (self.btn_prev, self.ti > 0),
                      (self.btn_next, self.ti < n), (self.btn_last, self.ti < n),
                      (self.btn_play, n > 0)):
            self.kit.enable(b, bool(self.run) and ok)
        self.btn_play.config(text="⏸  Dừng" if self.playing else "▶  Phát vết")

    # ------------------------------------------------------------ điều khiển
    def set_ti(self, i, from_play=False):
        if not self.run:
            return
        n = len(self.run["trace"]) - 1
        if not from_play:
            self.pause()
        self.ti = max(0, min(i, n))
        self._update()

    def _on_tree_select(self, _e=None):
        sel = self.tree.selection()
        if sel and int(sel[0]) != self.ti:
            self.set_ti(int(sel[0]))

    def toggle_play(self):
        """Tự động chạy qua từng lần lặp."""
        if not self.run:
            return
        if self.playing:
            self.pause()
            return
        if self.ti >= len(self.run["trace"]) - 1:
            self.set_ti(0)
        self.playing = True
        self._update_controls()
        self._play_id = self.root.after(self._delay(), self._tick)

    def _delay(self):
        return max(120, self.get_delay())

    def _tick(self):
        self._play_id = None
        if not self.playing or not self.run:
            return
        self.set_ti(self.ti + 1, from_play=True)
        if self.ti >= len(self.run["trace"]) - 1:
            self.pause()
            return
        self._play_id = self.root.after(self._delay(), self._tick)

    def pause(self):
        self.playing = False
        if self._play_id is not None:
            self.root.after_cancel(self._play_id)
            self._play_id = None
        if hasattr(self, "btn_play"):
            self._update_controls()
