"""Tab "So sánh": lịch sử các lần giải, so sánh các thuật toán trên cùng S → G."""
import tkinter as tk
from tkinter import ttk

from ..theme import C, ALGO_COLOR, fmt, fmt_ms, algo_label, not_found_text


def _code(state):
    """(1,2,3,...) -> '123...'."""
    return "".join(str(x) for x in state)


class CompareTab:
    def __init__(self, parent, kit, history, on_select, on_clear):
        self.kit = kit
        self.history = history          # list dùng chung với App
        self.on_select = on_select
        self.on_clear = on_clear
        self.frame = self._build(parent)

    def _build(self, parent):
        K, P = self.kit, self.kit.px
        f = tk.Frame(parent, bg=C["panel"])
        head = tk.Frame(f, bg=C["panel"])
        head.pack(fill="x", pady=(0, P(6)))
        K.caption(head, "Bấm vào một dòng để xem lại lần chạy đó.").pack(side="left")
        K.button(head, "Xoá lịch sử", self.on_clear, kind="ghost", size=9, pady=P(2)).pack(side="right")

        tf = tk.Frame(f, bg=C["panel"])
        tf.pack(fill="both", expand=True)
        cols = ("algo", "sg", "steps", "cost", "expl", "time")
        heads = ("Thuật toán", "S → G", "Số bước", "Chi phí", "Đã xét", "Thời gian")
        widths = (116, 146, 54, 56, 58, 58)
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", height=10,
                                 selectmode="browse")
        for c, h, w in zip(cols, heads, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=P(w), anchor="center", stretch=c == "sg")
        self.tree.tag_configure("odd", background=C["stripe"])
        for a, color in ALGO_COLOR.items():
            self.tree.tag_configure(a, foreground=color)
        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # tóm tắt so sánh: chữ thường, chiều cao tự co theo nội dung
        self.summary = K.label(f, "", 9, C["muted"], anchor="w", justify="left",
                               wraplength=P(440))
        self.summary.pack(fill="x", pady=(P(10), 0))
        return f

    def add(self, run, iid):
        """Thêm một dòng cho lần chạy `run` với id `iid` (= vị trí trong history)."""
        steps = fmt(len(run["acts"])) if run["found"] else \
            ("Cutoff" if run.get("status") == "Cutoff" else "—")
        cost = fmt(run["cost"]) if run["found"] else "—"
        odd = "odd" if int(iid) % 2 else ""
        self.tree.insert("", "end", iid=iid, tags=(run["algo"], odd),
                         values=(algo_label(run), f"{_code(run['start'])} → {_code(run['goal'])}",
                                 steps, cost, fmt(run["explored"]),
                                 fmt_ms(run["ms"])))

    def select(self, iid):
        self.tree.selection_set(iid)
        self.tree.see(iid)
        self._summarize(self.history[int(iid)])

    def clear(self):
        self.tree.delete(*self.tree.get_children())
        self.summary.config(text="")

    def _on_select(self, _e=None):
        sel = self.tree.selection()
        if sel:
            run = self.history[int(sel[0])]
            self._summarize(run)
            self.on_select(run)

    def _summarize(self, run):
        """So sánh lần chạy mới nhất của mỗi thuật toán có cùng S → G
        (DLS với mỗi giới hạn L khác nhau được tính là một dòng riêng)."""
        latest = {}
        for r in self.history:
            if r["start"] == run["start"] and r["goal"] == run["goal"]:
                latest[algo_label(r)] = r
        lines = [f"Cùng S → G ({_code(run['start'])} → {_code(run['goal'])}):"]
        if any(r.get("slippery") for r in latest.values()):
            lines.append("AND-OR trượt hiển thị số bước và chi phí của nhánh đi 1 ô.")
        for a, r in latest.items():
            if r["found"]:
                lines.append(f"• {a}: {fmt(len(r['acts']))} bước · chi phí {fmt(r['cost'])} · "
                             f"xét {fmt(r['explored'])} node · {fmt_ms(r['ms'])}")
            else:
                lines.append(f"• {a}: {not_found_text(r)}"
                             f" · xét {fmt(r['explored'])} node · {fmt_ms(r['ms'])}")
        found = [r for r in latest.values() if r["found"]]
        if len(found) >= 2:
            # liệt kê tất cả thuật toán cùng đạt giá trị tốt nhất (nếu bằng nhau)
            steps = min(len(r["acts"]) for r in found)
            cost = min(r["cost"] for r in found)
            by_steps = ", ".join(algo_label(r) for r in found if len(r["acts"]) == steps)
            by_cost = ", ".join(algo_label(r) for r in found if r["cost"] == cost)
            lines.append(f"→ Ít bước nhất: {by_steps} ({fmt(steps)} bước)  ·  "
                         f"Chi phí thấp nhất: {by_cost} ({fmt(cost)})")
        elif len(latest) == 1:
            lines.append("Chạy thêm thuật toán khác để so sánh.")
        self.summary.config(text="\n".join(lines))
