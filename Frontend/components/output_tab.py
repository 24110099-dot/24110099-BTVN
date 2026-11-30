"""Tab "Output": in lại kết quả theo kiểu console như chương trình BTTL."""
import tkinter as tk
from tkinter import ttk

from Backend import short, state_to_text

from ..theme import C, CONSOLE, MONO, algo_color, fmt, fmt_ms


def _ellipsis(items, head=20, tail=5, sep=" → "):
    """Rút gọn danh sách dài: giữ `head` phần tử đầu và `tail` phần tử cuối."""
    if len(items) <= head + tail:
        return sep.join(items)
    return sep.join(items[:head]) + f"{sep}… ({fmt(len(items) - head - tail)} mục) …{sep}" \
        + sep.join(items[-tail:])


def _grid(state):
    """Bảng 3x3 thành 3 dòng, ô trống là '_' (giống puzzle_fmt trong BTTL Buổi 7)."""
    return [" ".join(str(x) if x else "_" for x in state[i:i + 3]) for i in (0, 3, 6)]


DLS_RESULT = {"call": ("Gọi đệ quy", None), "cutoff": ("Cutoff", "warn"),
              "success": ("Success", "ok")}


def dls_table(run):
    """Bảng vết DLS giống hệt hàm run() của BTTL Buổi 7:
    | State | Depth | Action | Next state | Result |, ô trạng thái in thành 3 dòng."""
    headers = ("State", "Depth", "Action", "Next state", "Result")
    rows, prev = [], 0
    for t in run["trace"]:
        if t["i"] - prev > 1:
            rows.append(t["i"] - prev - 1)          # số dòng bị bỏ qua (không lưu vết)
        prev = t["i"]
        text, tag = DLS_RESULT[t["result"]]
        rows.append(([_grid(t["node"]), [str(t["depth"])], [t["action"] or ""],
                      _grid(t["next"]) if t["next"] else [""], [text]], tag))

    cells = [r[0] for r in rows if not isinstance(r, int)]
    w = [max(len(s) for r in [[[h] for h in headers], *cells] for s in r[i]) for i in range(5)]
    line = "+" + "+".join("-" * (n + 2) for n in w) + "+"
    total = len(line) - 4

    def out(r, tag):
        h = max(len(c) for c in r)
        r = [[""] * ((h - len(c)) // 2) + c + [""] * (h - len(c) - (h - len(c)) // 2) for c in r]
        return [("| " + " | ".join(c[k].center(n) for c, n in zip(r, w)) + " |", tag)
                for k in range(h)]

    lines = [(line, "in"), *out([[h] for h in headers], None), (line, "in")]
    for r in rows:
        if isinstance(r, int):
            lines.append(("| " + f"... bỏ qua {fmt(r)} dòng không lưu vết ...".center(total) + " |",
                          "in"))
        else:
            lines += out(*r)
        lines.append((line, "in"))
    return lines


def console_lines(run):
    """Sinh các dòng output (text, tag màu) cho một lần chạy."""
    a = run["algo"]
    lines = [(f"Nhập S: {state_to_text(run['start'])}", "in"),
             (f"Nhập G: {state_to_text(run['goal'])}", "in"),
             (f"Thuật toán: {a}", "in")]
    if run.get("kind") == "dls":
        return lines + dls_console_lines(run)
    lines.append((f"===== {a} =====", a))
    prev_i = 0
    for t in run["trace"][1:]:
        if t["i"] - prev_i > 1:
            lines.append((f"... (bỏ qua {fmt(t['i'] - prev_i - 1)} lần lặp không lưu vết) ...",
                          "in"))
        prev_i = t["i"]
        nxt = ", ".join(short(s) for s in t["next_up"])
        lines.append((f"Node: {short(t['node'])} (g={t['cost']}) | Frontier: {fmt(t['frontier_size'])} node"
                      + (f" [sắp lấy: {nxt}]" if nxt else "")
                      + f" | Explored: {fmt(t['explored_size'])} node", None))
    if run["found"]:
        if len(run["path"]) == 1:
            lines.append(("(Trạng thái đầu đã là goal)", "in"))
        lines.append(("Hành động: " + (_ellipsis(run["acts"], 30, 5, ", ") or "—"), "ok"))
        lines.append(("Đường đi: " + _ellipsis([short(s) for s in run["path"]], 8, 2), "ok"))
        lines.append((f"Số bước: {fmt(len(run['acts']))} | Tổng chi phí: {fmt(run['cost'])}", "ok"))
    else:
        lines.append(("Không tìm thấy goal", "err"))
    lines.append((f"Node đã xét: {fmt(run['explored'])} · Frontier max: "
                  f"{fmt(run['max_frontier'])} · Thời gian: {fmt_ms(run['ms'])}", "in"))
    return lines


def dls_console_lines(run):
    """Output của DLS: tiêu đề + bảng vết + 'Kết quả: ...' như BTTL Buổi 7, rồi lời giải."""
    lines = [(f"=== 8-puzzle | DLS | limit = {run['limit']} ===", run["algo"])]
    lines += dls_table(run)
    tag = {"Success": "ok", "Cutoff": "warn"}.get(run["status"], "err")
    lines.append((f"Kết quả: {run['status']}", tag))
    if run["found"]:
        if len(run["path"]) == 1:
            lines.append(("(Trạng thái đầu đã là goal)", "in"))
        lines.append(("Hành động: " + (_ellipsis(run["acts"], 30, 5, ", ") or "—"), "ok"))
        lines.append(("Đường đi: " + _ellipsis([short(s) for s in run["path"]], 8, 2), "ok"))
        lines.append((f"Số bước: {fmt(len(run['acts']))} | Tổng chi phí: {fmt(run['cost'])}", "ok"))
    elif run["status"] == "Cutoff":
        lines.append((f"Không tìm thấy goal trong giới hạn L = {run['limit']} → tăng L để tìm "
                      "sâu hơn.", "warn"))
    else:
        lines.append(("Không tìm thấy goal (đã thử hết mọi nhánh).", "err"))
    lines.append((f"Node đã xét: {fmt(run['explored'])} · Độ sâu lớn nhất: "
                  f"{fmt(run['max_frontier'])} · Số dòng vết: {fmt(run['iterations'])} · "
                  f"Thời gian: {fmt_ms(run['ms'])}", "in"))
    return lines


class OutputTab:
    def __init__(self, parent, kit):
        self.kit = kit
        self.frame = self._build(parent)

    def _build(self, parent):
        P = self.kit.px
        f = tk.Frame(parent, bg=C["panel"])
        box = tk.Frame(f, bg=CONSOLE["bg"])
        box.pack(fill="both", expand=True)
        self.text = tk.Text(box, bg=CONSOLE["bg"], fg=CONSOLE["fg"], relief="flat", bd=0,
                            font=(MONO, 9), height=10, width=60, wrap="none",
                            padx=P(10), pady=P(8), highlightthickness=0,
                            insertbackground=CONSOLE["fg"], selectbackground="#334155")
        sb = ttk.Scrollbar(box, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=sb.set)
        self.text.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        for tag in ("ok", "err", "muted", "warn"):
            self.text.tag_configure(tag, foreground=CONSOLE[tag])
        self.text.tag_configure("in", foreground=CONSOLE["muted"])
        self.text.config(state="disabled")
        return f

    def append(self, run):
        """Thêm output của một lần chạy vào cuối ô."""
        t = self.text
        t.tag_configure(run["algo"], foreground=algo_color(run["algo"], on_dark=True))
        t.config(state="normal")
        if t.index("end-1c") != "1.0":
            t.insert("end", "\n" + "─" * 70 + "\n", "in")
        for line, tag in console_lines(run):
            t.insert("end", line + "\n", tag or ())
        t.see("end")
        t.config(state="disabled")

    def clear(self):
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.config(state="disabled")
