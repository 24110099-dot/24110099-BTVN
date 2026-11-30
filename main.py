"""Chạy chương trình:  python main.py"""
import os
import sys
import tkinter as tk

# Cho phép import Backend / Frontend dù chạy main.py từ thư mục nào
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from Frontend import PuzzleApp  # noqa: E402


def main():
    # Bật chế độ nhận biết DPI trên Windows để chữ và hình không bị mờ
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    base = float(root.tk.call("tk", "scaling"))
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    PuzzleApp(root)
    root.update_idletasks()
    w, h = root.winfo_reqwidth(), root.winfo_reqheight()
    # Nếu màn hình nhỏ hơn cửa sổ thì thu nhỏ toàn bộ giao diện cho vừa
    ratio = min(1.0, sw * 0.98 / w, (sh - 80) / h)
    if ratio < 1.0:
        for wdg in root.winfo_children():
            wdg.destroy()
        root.tk.call("tk", "scaling", base * ratio)
        PuzzleApp(root)
        root.update_idletasks()
        w, h = root.winfo_reqwidth(), root.winfo_reqheight()
    # Đặt cửa sổ ở giữa màn hình
    root.geometry(f"+{max(0, (sw - w) // 2)}+{max(0, (sh - h) // 2 - 30)}")
    root.minsize(min(w, sw), min(h, sh))
    root.mainloop()


if __name__ == "__main__":
    main()
