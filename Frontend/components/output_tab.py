"""Tab "Output": in lại kết quả theo kiểu console như chương trình BTTL."""
import tkinter as tk
from tkinter import ttk

from Backend import short, state_to_text

from ..theme import C, CONSOLE, MONO, AND_OR_EVENTS, algo_color, fmt, fmt_ms, not_found_text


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
    | State | Depth | Action | Next state | Result |, ô trạng thái in thành 3 dòng.
    IDS: thêm cột Limit ở đầu (giống bảng của notebook IDS)."""
    ids = run.get("kind") == "ids"
    headers = ("Limit",) * ids + ("State", "Depth", "Action", "Next state", "Result")
    rows, prev = [], 0
    for t in run["trace"]:
        if t["i"] - prev > 1:
            rows.append(t["i"] - prev - 1)          # số dòng bị bỏ qua (không lưu vết)
        prev = t["i"]
        text, tag = DLS_RESULT[t["result"]]
        cols = [_grid(t["node"]), [str(t["depth"])], [t["action"] or ""],
                _grid(t["next"]) if t["next"] else [""], [text]]
        if ids:
            cols.insert(0, [str(t["limit"])])
        rows.append((cols, tag))

    cells = [r[0] for r in rows if not isinstance(r, int)]
    w = [max(len(s) for r in [[[h] for h in headers], *cells] for s in r[i])
         for i in range(len(headers))]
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
    if run.get("kind") in ("dls", "ids"):
        return lines + dls_console_lines(run)
    if run["kind"] in ("beam", "and_or"):
        return lines + planning_console_lines(run)
    if run.get("kind") == "rbfs":
        return lines + rbfs_console_lines(run)
    if run.get("kind") == "informed":
        return lines + informed_console_lines(run)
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


def _plan_lines(plan, prefix=""):
    if not plan:
        yield (prefix + "Đạt đích", "ok")
        return
    action, branches = plan
    if len(branches) == 1:
        state, branch = next(iter(branches.items()))
        yield (f"{prefix}{action} → {short(state)}", "ok")
        yield from _plan_lines(branch, prefix)
        return
    yield (prefix + "Thực hiện " + action, "ok")
    for distance, (state, branch) in enumerate(branches.items(), 1):
        yield (f"{prefix}  Nếu đi {distance} ô → {short(state)}", None)
        yield from _plan_lines(branch, prefix + "    ")


def planning_console_lines(run):
    beam = run["kind"] == "beam"
    if beam:
        title = f"Local Beam Search | k={run['k']} | h = Manhattan"
    else:
        mode = "Trượt 1–2 ô" if run["slippery"] else "Tất định"
        title = f"AND-OR Search | {mode} | L tối đa = {run['max_depth']}"
    lines = [(title, run["algo"])]
    prev = 0
    for t in run["trace"]:
        if t["i"] > prev + 1:
            lines.append((f"... bỏ qua {fmt(t['i'] - prev - 1)} dòng ...", "in"))
        prev = t["i"]
        if beam:
            row = f"Vòng {t['step']} | {short(t['node'])} h={t['h']} g={t['cost']}"
            kept = [f"{c[0]} → {short(c[1])} (h={c[4]})" for c in t["children"] if c[2] == "keep"]
            lines.append((row + (" | GOAL" if t["goal"] else ""), "ok" if t["goal"] else None))
            if kept:
                lines.append(("  Giữ: " + ", ".join(kept), "in"))
        else:
            row = (f"L={t['limit']} d={t['depth']} | {short(t['node'])} | "
                   f"{AND_OR_EVENTS[t['event']]} {t['action'] or ''}")
            lines.append((row, "ok" if t["event"] in ("accept", "goal") else None))
            if t["event"] == "try":
                lines.append(("  AND: " + ", ".join(short(c[1]) for c in t["children"]), "in"))
    if not beam and run["found"]:
        lines.append((f"Kế hoạch ở độ sâu {run['final_limit']}", "AND-OR"))
        lines.extend(_plan_lines(run["plan"]))
        if run["slippery"]:
            lines.append(("Phát lại và tính chi phí cho nhánh luôn đi 1 ô.", "in"))
    return lines + informed_summary(run)


def rbfs_console_lines(run):
    lines = [("===== RBFS · Recursive Best-First Search =====", "RBFS")]
    prev = 0
    for t in run["trace"]:
        if t["i"] > prev + 1:
            lines.append((f"... bỏ qua {fmt(t['i'] - prev - 1)} dòng vết ...", "in"))
        prev = t["i"]
        head = (f"{prev} {short(t['node'])} g={t['cost']} h={t['h']} f={t['f']}"
                f" | f_limit: {t['f_limit']}")
        if t["goal"]:
            lines.append((head + " | GOAL", "ok"))
            continue
        children = t["children"]
        states = ", ".join(f"{short(c[1])}({c[-1]})" for c in children)
        lines.append((head + " | Con: " + (states or "∅"), None))
        if t["event"] == "backtrack":
            value = children[0][-1] if children else "∞"
            lines.append((f"   Quay lui, trả về f={value}", "warn"))
        else:
            alt = t["alternative"]
            lines.append((f"   Best: {short(children[0][1])} | Alt: {alt}"
                          f" | f_limit mới: {min(t['f_limit'], alt)}", "in"))
    return lines + informed_summary(run)


def informed_console_lines(run):
    """Output của Greedy / A* giống notebook: mỗi dòng là số thứ tự, node lấy ra kèm giá trị
    đánh giá (A*: f, Greedy: h) | F: các node sắp lấy | E: số node đã explored;
    cuối cùng 'Số nút đã duyệt | Tổng chi phí'."""
    a = run["algo"]
    key = "h" if a == "Greedy" else "f"
    lines = [(f"===== {a} =====  ({'f(n) = h(n)' if key == 'h' else 'f(n) = g(n) + h(n)'}, "
              "h = số ô sai vị trí)", a)]
    prev_i = 0
    for t in run["trace"][1:]:
        if t["i"] - prev_i > 1:
            lines.append((f"... (bỏ qua {fmt(t['i'] - prev_i - 1)} lần lặp không lưu vết) ...",
                          "in"))
        prev_i = t["i"]
        nxt = ", ".join(short(s) for s in t["next_up"])
        val = f"g={t['cost']} h={t['h']}" + (f" f={t['f']}" if key == "f" else "")
        lines.append((f"{t['i'] - 1} ({short(t['node'])}) {val} | F: {fmt(t['frontier_size'])} node"
                      + (f" [sắp lấy: {nxt}]" if nxt else "")
                      + f" | E: {fmt(t['explored_size'])} node", "ok" if t["goal"] else None))
    return lines + informed_summary(run)


def informed_summary(run):
    lines = []
    if run["found"]:
        if len(run["path"]) == 1:
            lines.append(("(Trạng thái đầu đã là goal)", "in"))
        lines.append((f"Số nút đã duyệt: {fmt(run['explored'])} | Tổng chi phí: {fmt(run['cost'])}",
                      "ok"))
        lines.append(("Hành động: " + (_ellipsis(run["acts"], 30, 5, ", ") or "—"), "ok"))
        lines.append(("Đường đi: " + _ellipsis([short(s) for s in run["path"]], 8, 2), "ok"))
        lines.append((f"Số bước: {fmt(len(run['acts']))}", "ok"))
    else:
        lines.append((not_found_text(run), "err"))
    metric = {"beam": "Chùm lớn nhất", "and_or": "Số nút trên nhánh dài nhất"}.get(
        run["kind"], "Frontier max")
    lines.append((f"{metric}: {fmt(run['max_frontier'])} · Thời gian: {fmt_ms(run['ms'])}",
                  "in"))
    return lines


def dls_console_lines(run):
    """Output của DLS / IDS: tiêu đề + bảng vết + 'Kết quả: ...' như BTTL Buổi 7, rồi lời giải."""
    ids = run.get("kind") == "ids"
    title = f"IDS | L từ 0 đến {run['max_depth']}" if ids else f"DLS | limit = {run['limit']}"
    lines = [(f"=== 8-puzzle | {title} ===", run["algo"])]
    lines += dls_table(run)
    tag = {"Success": "ok", "Cutoff": "warn"}.get(run["status"], "err")
    lines.append((f"Kết quả: {run['status']}"
                  + (f" (dừng ở L = {run['final_limit']})" if ids else ""), tag))
    if run["found"]:
        if len(run["path"]) == 1:
            lines.append(("(Trạng thái đầu đã là goal)", "in"))
        lines.append(("Hành động: " + (_ellipsis(run["acts"], 30, 5, ", ") or "—"), "ok"))
        lines.append(("Đường đi: " + _ellipsis([short(s) for s in run["path"]], 8, 2), "ok"))
        lines.append((f"Số bước: {fmt(len(run['acts']))} | Tổng chi phí: {fmt(run['cost'])}", "ok"))
    elif run["status"] == "Cutoff" and ids:
        lines.append((f"Đã tăng tới L = {run['final_limit']} mà vẫn Cutoff.", "warn"))
    elif run["status"] == "Cutoff":
        lines.append((f"Không tìm thấy goal trong giới hạn L = {run['limit']} → tăng L để tìm "
                      "sâu hơn.", "warn"))
    else:
        lines.append(("Không tìm thấy goal (đã thử hết mọi nhánh).", "err"))
    lines.append((f"Node đã xét: {fmt(run['explored'])}"
                  + (f" (qua {run['final_limit'] + 1} lần lặp)" if ids else "")
                  + f" · Độ sâu lớn nhất: "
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
        horizontal = ttk.Scrollbar(box, orient="horizontal", command=self.text.xview)
        horizontal.pack(side="bottom", fill="x")
        self.text.configure(yscrollcommand=sb.set, xscrollcommand=horizontal.set)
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
