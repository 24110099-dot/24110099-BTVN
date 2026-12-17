"""Cửa sổ chính: ghép các khối giao diện và điều phối việc gọi Backend."""
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from Backend import ALGO_INFO, SearchCancelled, solve, solvable, parse_state

from .components import InputPanel, PlayerPanel, StepsTab, TraceTab, OutputTab, CompareTab
from .theme import (C, FONT, FONT_BOLD, DEFAULT_S, fmt, fmt_ms, apply_theme, current_theme,
                    algo_label, not_found_text)
from .widgets import Kit, TabView, setup_style


class PuzzleApp:
    def __init__(self, root, state=None):
        """state: trạng thái cũ (lịch sử, ô nhập, ...) để khôi phục khi đổi giao diện sáng/tối."""
        self.root = root
        root.app = self                 # tham chiếu tới app hiện tại (app được dựng lại khi đổi sáng/tối)
        self.kit = Kit(root)
        root.title("24110099 - 8-Puzzle: " + ", ".join(ALGO_INFO))
        root.configure(bg=C["bg"])
        setup_style(root, self.kit)

        self.history = []
        self.run = None
        self._job = None
        self._busy = False
        self._t0 = 0.0
        self._stop = threading.Event()  # bấm “Dừng” để huỷ lần giải đang chạy
        self._status = ("Sẵn sàng. Nhập S, G, chọn thuật toán rồi bấm “Giải bài toán”.", "muted")

        self._build()
        self.show_empty()
        if state:
            self._restore(state)
        self.set_status(*self._status)

        root.bind("<space>", lambda e: self._key(self.player.toggle_play))
        root.bind("<Right>", lambda e: self._key(self.player.step_forward))
        root.bind("<Left>", lambda e: self._key(self.player.step_back))
        root.bind("<Return>", lambda e: self.solve([self.inputs.selected_algo()]))

    # ------------------------------------------------------------------ UI
    def _build(self):
        K, P = self.kit, self.kit.px

        # --- đầu trang: tên bài (một dòng) + nút đổi sáng/tối
        header = tk.Frame(self.root, bg=C["bg"], padx=P(20), pady=P(12))
        header.pack(fill="x")
        tk.Label(header, text="8-Puzzle", bg=C["bg"], fg=C["text"],
                 font=(FONT_BOLD, 16)).pack(side="left")
        tk.Label(header, text=" · ".join(ALGO_INFO) + "  ·  24110099", bg=C["bg"], fg=C["subtle"],
                 font=(FONT, 10)).pack(side="left", padx=(P(12), 0), pady=(P(4), 0))
        dark = current_theme() == "dark"
        self.btn_theme = K.button(header, "Sáng" if dark else "Tối", self.toggle_theme,
                                  kind="ghost", size=9, pady=P(3))
        self.btn_theme.config(bg=C["bg"], text=("☀  " if dark else "☾  ") + self.btn_theme["text"])
        self.btn_theme._base = C["bg"]
        self.btn_theme.pack(side="right")

        # --- thân: 3 cột
        body = tk.Frame(self.root, bg=C["bg"], padx=P(20))
        body.pack(fill="both", expand=True)
        body.columnconfigure(2, weight=1)
        body.rowconfigure(0, weight=1)

        self.inputs = InputPanel(body, K, on_solve=self.solve, on_solve_all=self.solve,
                                 on_change=self._on_inputs_change, on_stop=self.stop)
        self.inputs.frame.grid(row=0, column=0, sticky="nsew", padx=(0, P(14)))

        self.player = PlayerPanel(body, K, on_step=lambda cur: self.steps.select(cur))
        self.player.frame.grid(row=0, column=1, sticky="nsew", padx=(0, P(14)))

        right = K.card(body, pady=10)
        right.grid(row=0, column=2, sticky="nsew")
        self.tabs = TabView(right, K)
        self.tabs.pack(fill="both", expand=True)
        self.trace = TraceTab(self.tabs.body, K, get_delay=self.player.delay)
        self.steps = StepsTab(self.tabs.body, K, on_select=self.player.goto)
        self.output = OutputTab(self.tabs.body, K)
        self.compare = CompareTab(self.tabs.body, K, self.history,
                                  on_select=self._on_history_select,
                                  on_clear=self.clear_history)
        self.tabs.add(self.trace.frame, "Vết tìm kiếm")
        self.tabs.add(self.steps.frame, "Các bước")
        self.tabs.add(self.output.frame, "Output")
        self.tabs.add(self.compare.frame, "So sánh")

        # --- chân trang: chấm màu trạng thái + thông báo + phím tắt
        foot = tk.Frame(self.root, bg=C["bg"], padx=P(20), pady=P(8))
        foot.pack(fill="x")
        self.dot = tk.Canvas(foot, width=P(8), height=P(8), bg=C["bg"], highlightthickness=0)
        self.dot.pack(side="left")
        self.status = tk.Label(foot, text="", bg=C["bg"], fg=C["muted"], anchor="w",
                               font=(FONT, 9))
        self.status.pack(side="left", padx=(P(6), 0))
        tk.Label(foot, text="Enter giải  ·  Space phát/dừng  ·  ← → lùi/tiến",
                 bg=C["bg"], fg=C["subtle"], font=(FONT, 9)).pack(side="right")

    def _key(self, fn):
        """Phím tắt không hoạt động khi đang gõ trong ô nhập."""
        if isinstance(self.root.focus_get(), (tk.Entry, ttk.Entry)):
            return
        fn()

    def set_status(self, text, kind="muted"):
        """kind: "muted" | "go" | "danger" | "accent" – màu của chấm và chữ."""
        self._status = (text, kind)
        color = C[kind]
        self.status.config(text=text, fg=C["muted"] if kind == "muted" else color)
        self.dot.delete("all")
        s = self.kit.px(8)
        self.dot.create_oval(1, 1, s - 1, s - 1, fill=color, outline="")

    # ------------------------------------------------------ đổi sáng / tối
    def toggle_theme(self):
        """Đổi bộ màu rồi dựng lại toàn bộ giao diện, giữ nguyên dữ liệu đang có."""
        if self._busy:
            return
        state = self._snapshot()
        self.player.pause()
        self.trace.pause()
        apply_theme("dark" if current_theme() == "light" else "light")
        for w in self.root.winfo_children():
            w.destroy()
        PuzzleApp(self.root, state)

    def _snapshot(self):
        idx = next((i for i, r in enumerate(self.history) if r is self.run), None)
        return {"history": list(self.history), "s": self.inputs.var_s.get(),
                "g": self.inputs.var_g.get(), "algo": self.inputs.selected_algo(),
                "ids_depth": self.inputs.var_ids.get(), "limit": self.inputs.var_limit.get(),
                "width": self.inputs.var_width.get(), "depth": self.inputs.var_depth.get(),
                "slippery": self.inputs.var_slippery.get(),
                "run": idx, "cur": self.player.cur, "speed": self.player.speed.get(),
                "tab": self.tabs.current, "status": self._status}

    def _restore(self, st):
        self.inputs.var_s.set(st["s"])
        self.inputs.var_g.set(st["g"])
        self.inputs.set_limit(st["limit"])
        self.inputs.var_ids.set(st["ids_depth"])
        self.inputs.var_width.set(st["width"])
        self.inputs.var_depth.set(st["depth"])
        self.inputs.var_slippery.set(st["slippery"])
        self.inputs.set_algo(st["algo"])
        self.player.speed.set(st["speed"])
        self.player.speed_val.config(text=str(st["speed"]))
        for i, run in enumerate(st["history"]):
            self.history.append(run)
            self.compare.add(run, str(i))
            self.output.append(run)
        if st["run"] is not None:
            self.load_run(self.history[st["run"]])
            self.player.goto(st["cur"])
            self.compare.select(str(st["run"]))
        self.tabs.select(st["tab"])
        self._status = st["status"]

    # ------------------------------------------------------------ hiển thị
    def show_empty(self):
        self.run = None
        s, g = self.inputs.states()
        self.player.show_empty(s or parse_state(DEFAULT_S), g)
        self.steps.clear()
        self.trace.clear()

    def load_run(self, run):
        """Hiển thị một lần chạy trên tất cả các khối."""
        self.trace.pause()
        self.run = run
        self.steps.load(run)
        self.trace.load(run)
        self.player.load(run)

    def _on_inputs_change(self):
        if self.run is None and hasattr(self, "trace"):
            self.show_empty()

    def _on_history_select(self, run):
        if run is not self.run:
            self.load_run(run)

    def clear_history(self):
        self.history.clear()
        self.compare.clear()
        self.output.clear()
        self.show_empty()
        self.set_status("Đã xoá lịch sử.")

    # ---------------------------------------------------------------- giải
    def solve(self, algos):
        """Kiểm tra dữ liệu rồi chạy Backend trong thread riêng để giao diện không bị treo."""
        if self._busy:
            return
        S, G = self.inputs.states()
        if S is None or G is None:
            messagebox.showwarning("Dữ liệu không hợp lệ",
                                   "Phải nhập đủ 9 số khác nhau từ 0 đến 8 cho cả S và G.")
            return
        width = self.inputs.parameter_value("Local Beam")
        if "Local Beam" in algos and width is None:
            messagebox.showwarning("Local Beam", "Độ rộng chùm k phải là số nguyên dương.")
            return
        if not solvable(S, G):
            self.set_status("Không tìm thấy lời giải (S và G khác tính chẵn lẻ của số "
                            "nghịch thế).", "danger")
            messagebox.showinfo("Kết quả", "Không tìm thấy lời giải.\n\n"
                                "Số nghịch thế của S và G khác tính chẵn lẻ nên không thể "
                                "biến đổi S thành G.")
            return
        depths = {}
        for algo, var in self.inputs.depth_vars.items():
            if algo not in algos:
                continue
            depth = self.inputs.parameter_value(algo)
            if depth is None:
                depth = simpledialog.askinteger(algo, f"Nhập độ sâu cho {algo} (số nguyên ≥ 0)",
                                                minvalue=0, parent=self.root)
                if depth is None:
                    return
                var.set(str(depth))
            depths[algo] = depth
        self.player.pause()
        self.trace.pause()
        self._set_busy(True)
        self._job = None
        self._stop.clear()
        # Giữ kết quả các thuật toán chạy nhanh nếu người dùng phải dừng RBFS / IDS.
        algos = sorted(algos, key=lambda a: (bool(ALGO_INFO[a].get("cancellable")),
                                             a == "IDS", a == "RBFS"))
        self._algos = [f"{a} (L={depths[a]})" if a in depths else a for a in algos]
        self._current = self._algos[0]
        self._t0 = time.perf_counter()
        options = dict(beam_width=width,
                       slippery=self.inputs.var_slippery.get())
        threading.Thread(target=self._worker, args=(S, G, algos, depths, options), daemon=True).start()
        self.root.after(50, self._poll)

    def stop(self):
        """Các thuật toán hỗ trợ dừng kiểm tra cờ này trong lúc chạy. Kết quả của các
        thuật toán đã chạy xong (khi So sánh tất cả) vẫn được giữ lại."""
        if self._busy:
            self._stop.set()
            self.set_status("Đang dừng...", "danger")

    def _worker(self, S, G, algos, depths, options):
        runs = []
        try:
            for a, label in zip(algos, self._algos):
                self._current = label
                if self._stop.is_set():
                    raise SearchCancelled()
                runs.append(solve(S, G, a, stop=self._stop, depth_limit=depths.get("DLS"),
                                  max_depth=depths.get(a), **options))
            self._job = ("ok", runs)
        except SearchCancelled:
            self._job = ("stop", runs)   # giữ kết quả của các thuật toán đã chạy xong
        except RecursionError:
            self._job = ("err", f"{self._current} vượt giới hạn đệ quy Python. Hãy giảm độ sâu.")
        except Exception as ex:          # hiện lỗi thay vì treo giao diện
            self._job = ("err", ex)

    def _set_busy(self, busy):
        self._busy = busy
        self.inputs.set_busy(busy)
        self.kit.enable(self.btn_theme, not busy)
        self.root.config(cursor="watch" if busy else "")

    def _poll(self):
        """Kiểm tra thread đã giải xong chưa (mỗi 50 ms)."""
        if self._job is None:
            if not self._stop.is_set():
                sec = time.perf_counter() - self._t0
                more = f" ({self._algos.index(self._current) + 1}/{len(self._algos)})"                     if len(self._algos) > 1 else ""
                self.set_status(f"Đang giải bằng {self._current}{more}...  {sec:.1f} s"
                                "  ·  bấm Dừng để huỷ", "accent")
            self.root.after(50, self._poll)
            return
        (kind, data), self._job = self._job, None
        self._set_busy(False)
        if kind == "stop" and not data:
            self.set_status(f"Đã dừng {self._current} – không lưu kết quả lần giải này.", "danger")
            return
        if kind == "err":
            self.set_status(f"Lỗi: {data}", "danger")
            messagebox.showerror("Lỗi", str(data))
            return

        show, msgs = None, []
        for run in data:
            self.history.append(run)
            iid = str(len(self.history) - 1)
            self.compare.add(run, iid)
            self.output.append(run)
            if run["found"]:
                msgs.append(f"{algo_label(run)}: {fmt(len(run['acts']))} bước, "
                            f"chi phí {fmt(run['cost'])}, {fmt_ms(run['ms'])}")
            else:
                msgs.append(f"{algo_label(run)}: {not_found_text(run).split(' – ')[0]}")
            if show is None or run["algo"] == self.inputs.selected_algo():
                show = iid
        ok = all(r["found"] for r in data)
        if len(data) > 2:
            # nhiều thuật toán: dòng trạng thái ngắn gọn (chi tiết ở tab So sánh), tránh kéo
            # rộng cửa sổ
            miss = [algo_label(r) for r in data if not r["found"]]
            msgs = [f"{len(data) - len(miss)}/{len(data)} thuật toán tìm thấy lời giải"
                    + (f" (không thấy: {', '.join(miss)})" if miss else "")
                    + "  ·  xem tab So sánh"]
        if kind == "stop":
            self.set_status(f"Đã dừng {self._current}  ·  giữ kết quả: "
                            + "   |   ".join(msgs), "danger")
        else:
            self.set_status("Đã giải xong  ·  " + "   |   ".join(msgs), "go" if ok else "danger")
        self.load_run(self.history[int(show)])
        self.compare.select(show)
        if len(data) > 1:
            self.tabs.select(3)
