"""Bộ công cụ tạo widget dùng chung (phong cách tối giản), có co giãn theo DPI:
nút, nhãn, thẻ, ô nhập, nút chọn dạng segmented, số liệu, thanh trượt và thanh tab."""
import tkinter as tk
from tkinter import ttk

from .drawing import shade, round_rect
from .theme import C, FONT, FONT_BOLD, MONO


class Kit:
    def __init__(self, root):
        self.root = root
        self.k = root.winfo_fpixels("1i") / 96.0

    def px(self, v):
        """Đổi kích thước thiết kế (ở 96 DPI) sang pixel thật."""
        return int(round(v * self.k))

    # ------------------------------------------------------------------ nút
    def button(self, parent, text, cmd, kind="secondary", size=10, **kw):
        """kind = "primary"   : nền màu nhấn (nút chính)
                  "secondary" : nền xám nhạt
                  "ghost"     : không nền, chỉ hiện nền khi rê chuột"""
        if kind == "primary":
            bg, fg = C["accent"], C["accent_fg"]
            dark = sum(int(bg[i:i + 2], 16) for i in (1, 3, 5)) < 384
            hover = shade(bg, 1.6) if dark else shade(bg, 0.88)   # nền tối thì sáng lên và ngược lại
        elif kind == "ghost":
            bg, fg, hover = C["panel"], C["muted"], C["btn"]
        else:
            bg, fg, hover = C["btn"], C["btn_fg"], C["hover"]
        kw.setdefault("padx", self.px(12))
        kw.setdefault("pady", self.px(6))
        b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, activebackground=hover,
                      activeforeground=fg, disabledforeground=C["subtle"], relief="flat",
                      bd=0, cursor="hand2", highlightthickness=0,
                      font=(FONT_BOLD if kind == "primary" else FONT, size), **kw)
        b._base, b._hover = bg, hover
        b.bind("<Enter>", lambda e: b["state"] != "disabled" and b.config(bg=b._hover))
        b.bind("<Leave>", lambda e: b.config(bg=b._base))
        return b

    @staticmethod
    def enable(b, ok):
        b.config(state="normal" if ok else "disabled", bg=b._base)

    # ------------------------------------------------------------ chữ, khung
    def label(self, parent, text, size=10, color=None, bold=False, bg=None, **kw):
        return tk.Label(parent, text=text, bg=bg or C["panel"], fg=color or C["text"],
                        font=(FONT_BOLD if bold else FONT, size), **kw)

    def caption(self, parent, text):
        """Nhãn nhỏ màu xám dùng làm tiêu đề mục."""
        return self.label(parent, text, 9, C["muted"])

    def card(self, parent, padx=18, pady=16):
        """Thẻ phẳng màu trắng (không viền) nổi trên nền xám."""
        return tk.Frame(parent, bg=C["panel"], padx=self.px(padx), pady=self.px(pady))

    def separator(self, parent, pady=12):
        tk.Frame(parent, bg=C["line"], height=1).pack(fill="x", pady=self.px(pady))

    def entry(self, parent, var, width=17):
        return tk.Entry(parent, textvariable=var, width=width, bg=C["entry"], fg=C["text"],
                        insertbackground=C["text"], relief="flat", font=(MONO, 10),
                        justify="center", highlightthickness=1,
                        highlightbackground=C["line"], highlightcolor=C["accent"])

    def dot(self, parent, color, size=8, bg=None):
        """Chấm tròn nhỏ."""
        s = self.px(size)
        cv = tk.Canvas(parent, width=s, height=s, bg=bg or C["panel"], highlightthickness=0)
        cv.create_oval(0, 0, s - 1, s - 1, fill=color, outline="")
        return cv


class Segmented(tk.Frame):
    """Nhóm nút chọn 1 trong nhiều (kiểu iOS): nền xám, lựa chọn đang bật nổi lên màu trắng.
    per_row: số nút tối đa trên một hàng (nhiều thuật toán thì tự xuống hàng)."""

    def __init__(self, parent, kit, options, command=None, per_row=None):
        P = kit.px
        super().__init__(parent, bg=C["btn"], padx=P(3), pady=P(3))
        self.command = command
        self.value = options[0]
        self.enabled = True
        self.items = {}
        per_row = per_row or len(options)
        for r in range(0, len(options), per_row):
            line = tk.Frame(self, bg=C["btn"])
            line.pack(fill="x", pady=(0 if r == 0 else P(3), 0))
            for i, opt in enumerate(options[r:r + per_row]):
                lb = tk.Label(line, text=opt, bg=C["btn"], fg=C["muted"], font=(FONT_BOLD, 10),
                              pady=P(6), cursor="hand2")
                lb.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else P(3), 0))
                line.columnconfigure(i, weight=1, uniform="seg")
                lb.bind("<Button-1>", lambda e, o=opt: self._click(o))
                self.items[opt] = lb
        self.set(self.value)

    def _click(self, opt):
        if self.enabled and opt != self.value:
            self.set(opt)
            if self.command:
                self.command(opt)

    def set(self, opt):
        self.value = opt
        for o, lb in self.items.items():
            on = o == opt
            lb.config(bg=C["seg_on"] if on else C["btn"], fg=C["text"] if on else C["muted"])

    def get(self):
        return self.value


class Metric(tk.Frame):
    """Một số liệu: giá trị đậm ở trên, chú thích nhỏ ở dưới (không khung)."""

    def __init__(self, parent, kit, caption):
        super().__init__(parent, bg=C["panel"])
        self.value = tk.Label(self, text="—", bg=C["panel"], fg=C["text"],
                              font=(FONT_BOLD, 14), anchor="w")
        self.value.pack(fill="x")
        tk.Label(self, text=caption, bg=C["panel"], fg=C["muted"], font=(FONT, 8),
                 anchor="w").pack(fill="x")

    def set(self, text, color=None, size=14):
        """size: cỡ chữ của giá trị (chữ dài như "Greedy" dùng cỡ nhỏ hơn cho vừa cột)."""
        self.value.config(text=text, fg=color or C["text"], font=(FONT_BOLD, size))


class Slider(tk.Canvas):
    """Thanh trượt tự vẽ (thay cho tk.Scale): bấm hoặc kéo để chọn giá trị nguyên."""

    def __init__(self, parent, kit, from_=0, to=0, value=0, command=None, width=200, height=20):
        super().__init__(parent, width=kit.px(width), height=kit.px(height), bg=C["panel"],
                         highlightthickness=0, cursor="hand2")
        self.kit = kit
        self.from_, self.to, self.value = from_, to, value
        self.command = command
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Button-1>", self._on_mouse)
        self.bind("<B1-Motion>", self._on_mouse)

    def _geom(self):
        r = self.kit.px(6)
        return r + 1, max(r + 2, self.winfo_width() - r - 1), self.winfo_height() / 2, r

    def _draw(self):
        self.delete("all")
        x0, x1, cy, r = self._geom()
        th = self.kit.px(2)
        round_rect(self, x0, cy - th, x1, cy + th, th, fill=C["trough"], outline="")
        span = self.to - self.from_
        t = (self.value - self.from_) / span if span > 0 else 0
        x = x0 + (x1 - x0) * t
        on = C["accent"] if span > 0 else C["subtle"]
        if x - x0 > 2 * th:
            round_rect(self, x0, cy - th, x, cy + th, th, fill=on, outline="")
        self.create_oval(x - r, cy - r, x + r, cy + r, fill=on, outline=C["panel"],
                         width=self.kit.px(2))

    def _on_mouse(self, e):
        if self.to <= self.from_:
            return
        x0, x1, _, _ = self._geom()
        t = min(1.0, max(0.0, (e.x - x0) / (x1 - x0)))
        v = round(self.from_ + t * (self.to - self.from_))
        if v != self.value:
            self.value = v
            self._draw()
            if self.command:
                self.command(v)

    def set(self, v):
        self.value = max(self.from_, min(self.to, int(v)))
        self._draw()

    def get(self):
        return self.value

    def set_range(self, to):
        self.to = to
        self.set(min(self.value, to))


class TabView(tk.Frame):
    """Thanh tab dạng chữ: tab đang chọn chữ đậm màu chính và có gạch chân.
    Các trang nằm chồng lên nhau trong `self.body` nên khung không đổi kích thước khi chuyển tab."""

    def __init__(self, parent, kit):
        super().__init__(parent, bg=C["panel"])
        self.kit = kit
        self.bar = tk.Frame(self, bg=C["panel"])
        self.bar.pack(fill="x")
        tk.Frame(self, bg=C["line"], height=1).pack(fill="x")
        self.body = tk.Frame(self, bg=C["panel"])
        self.body.pack(fill="both", expand=True)
        self.body.rowconfigure(0, weight=1)
        self.body.columnconfigure(0, weight=1)
        self.tabs = []
        self.current = 0

    def add(self, page, text):
        P = self.kit.px
        f = tk.Frame(self.bar, bg=C["panel"], cursor="hand2")
        f.pack(side="left", padx=(0, P(18)))
        lb = tk.Label(f, text=text, bg=C["panel"], fg=C["muted"], font=(FONT_BOLD, 10),
                      pady=P(6), cursor="hand2")
        lb.pack()
        ul = tk.Frame(f, bg=C["panel"], height=P(2))
        ul.pack(fill="x")
        idx = len(self.tabs)
        for w in (f, lb):
            w.bind("<Button-1>", lambda e, i=idx: self.select(i))
        lb.bind("<Enter>", lambda e, i=idx: i != self.current and lb.config(fg=C["text"]))
        lb.bind("<Leave>", lambda e, i=idx: i != self.current and lb.config(fg=C["muted"]))
        page.grid(in_=self.body, row=0, column=0, sticky="nsew", pady=(P(12), 0))
        self.tabs.append((page, lb, ul))
        self.select(self.current if idx else 0)

    def select(self, i):
        self.current = i
        for k, (page, lb, ul) in enumerate(self.tabs):
            on = k == i
            lb.config(fg=C["text"] if on else C["muted"])
            ul.config(bg=C["accent"] if on else C["panel"])
            if on:
                page.tkraise()


def setup_style(root, kit):
    """Style cho các widget ttk (bảng Treeview, thanh cuộn) theo bộ màu hiện tại."""
    st = ttk.Style(root)
    st.theme_use("clam")
    st.configure("Treeview", background=C["panel"], fieldbackground=C["panel"],
                 foreground=C["text"], rowheight=kit.px(26), borderwidth=0,
                 font=(MONO, 9))
    st.configure("Treeview.Heading", background=C["panel"], foreground=C["muted"],
                 relief="flat", borderwidth=0, font=(FONT, 9), padding=(0, kit.px(4)))
    st.map("Treeview", background=[("selected", C["select"])],
           foreground=[("selected", C["select_fg"])])
    st.map("Treeview.Heading", background=[("active", C["panel"])])
    st.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    st.configure("Vertical.TScrollbar", background=C["line"], troughcolor=C["panel"],
                 bordercolor=C["panel"], lightcolor=C["line"], darkcolor=C["line"],
                 arrowcolor=C["subtle"], relief="flat", gripcount=0, arrowsize=kit.px(10))
    st.map("Vertical.TScrollbar", background=[("active", C["subtle"])])
