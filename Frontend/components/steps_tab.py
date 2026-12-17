"""Tab "Các bước": danh sách hành động của lời giải, bấm vào dòng để nhảy tới bước đó."""
import tkinter as tk
from tkinter import ttk

from Backend import COSTS, short

from ..theme import C, MONO, fmt, algo_label, not_found_text


class StepsTab:
    def __init__(self, parent, kit, on_select):
        self.kit = kit
        self.on_select = on_select      # gọi lại với chỉ số bước khi người dùng bấm chọn
        self.cur = 0
        self.frame = self._build(parent)

    def _build(self, parent):
        K, P = self.kit, self.kit.px
        f = tk.Frame(parent, bg=C["panel"])
        self.title = K.label(f, "", 9, C["muted"], anchor="w")
        self.title.pack(fill="x", pady=(0, P(6)))
        lf = tk.Frame(f, bg=C["panel"])
        lf.pack(fill="both", expand=True)
        sb = ttk.Scrollbar(lf, orient="vertical")
        self.listbox = tk.Listbox(lf, bg=C["panel"], fg=C["text"], relief="flat", bd=0,
                                  highlightthickness=0, activestyle="none",
                                  selectbackground=C["select"], selectforeground=C["select_fg"],
                                  font=(MONO, 10), yscrollcommand=sb.set, height=12)
        sb.config(command=self.listbox.yview)
        self.listbox.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.listbox.bind("<<ListboxSelect>>", self._on_select)
        self.clear()
        return f

    def clear(self):
        self.listbox.delete(0, "end")
        self.title.config(text="Chưa có lời giải.")

    def load(self, run):
        """Liệt kê: số thứ tự, hành động (+chi phí bước), g sau bước đó, trạng thái."""
        self.listbox.delete(0, "end")
        if not run["found"]:
            self.title.config(text=f"{algo_label(run)}: {not_found_text(run)}.")
            return
        path, acts, costs = run["path"], run["acts"], run["costs"]
        hint = "nhánh đi 1 ô" if run.get("slippery") else "bấm vào một dòng để nhảy tới bước đó"
        self.title.config(text=f"{algo_label(run)}: {fmt(len(acts))} bước  ·  chi phí "
                               f"{fmt(run['cost'])}  ·  {hint}")
        w, wg = len(str(len(acts))), len(str(run["cost"]))
        items = [f"{0:>{w}}.  {'Bắt đầu':<9}  g={0:<{wg}}  {short(path[0])}"]
        for i, (act, st) in enumerate(zip(acts, path[1:]), start=1):
            step = f"{act} +{COSTS[act]}"
            items.append(f"{i:>{w}}.  {step:<9}  g={costs[i]:<{wg}}  {short(st)}")
        self.listbox.insert("end", *items)

    def select(self, cur):
        """Tô sáng dòng của bước hiện tại (được PlayerPanel gọi)."""
        self.cur = cur
        if self.listbox.size() == 0:
            return
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(cur)
        self.listbox.see(cur)

    def _on_select(self, _e=None):
        sel = self.listbox.curselection()
        if sel and sel[0] != self.cur:
            self.on_select(sel[0])
