"""Màu sắc, font, hằng số hiển thị. Đổi giao diện chỉ cần sửa file này.

Phong cách tối giản: nền trung tính, một màu nhấn (đen ở chế độ sáng, trắng ở chế độ tối),
ô số phẳng. Có 2 bộ màu "light" và "dark"; apply_theme() cập nhật lại các dict C,
ALGO_COLOR, STATUS_STYLE (các file khác import trực tiếp các dict này nên sẽ nhận màu mới
khi giao diện được vẽ lại).
"""

# ----------------------------------------------------------------- bộ màu
THEMES = {
    "light": {
        "bg": "#f4f4f5", "panel": "#ffffff", "panel2": "#f4f4f5", "line": "#e4e4e7",
        "text": "#18181b", "muted": "#71717a", "subtle": "#a1a1aa",
        "accent": "#18181b", "accent_fg": "#ffffff",
        "board": "#f4f4f5", "hole": "#e9e9ec", "shadow": "#d4d4d8",
        "tile": "#ffffff", "tile_text": "#18181b",
        "tile_ok": "#dcfce7", "tile_ok_text": "#15803d",
        "tile_hl": "#fef3c7", "tile_hl_text": "#b45309",
        "btn": "#f4f4f5", "btn_fg": "#3f3f46", "hover": "#e4e4e7", "seg_on": "#ffffff",
        "entry": "#ffffff", "trough": "#e4e4e7", "stripe": "#fafafa",
        "select": "#e4e4e7", "select_fg": "#18181b",
        "cur": "#d97706", "path": "#16a34a", "go": "#16a34a", "danger": "#dc2626",
    },
    "dark": {
        "bg": "#09090b", "panel": "#18181b", "panel2": "#27272a", "line": "#27272a",
        "text": "#fafafa", "muted": "#a1a1aa", "subtle": "#52525b",
        "accent": "#fafafa", "accent_fg": "#18181b",
        "board": "#09090b", "hole": "#1f1f23", "shadow": "#000000",
        "tile": "#3f3f46", "tile_text": "#fafafa",
        "tile_ok": "#14532d", "tile_ok_text": "#86efac",
        "tile_hl": "#713f12", "tile_hl_text": "#fde68a",
        "btn": "#27272a", "btn_fg": "#e4e4e7", "hover": "#3f3f46", "seg_on": "#3f3f46",
        "entry": "#09090b", "trough": "#27272a", "stripe": "#1c1c1f",
        "select": "#3f3f46", "select_fg": "#fafafa",
        "cur": "#f59e0b", "path": "#22c55e", "go": "#22c55e", "danger": "#ef4444",
    },
}

# Màu riêng của từng thuật toán (chỉ dùng cho chấm màu / chữ nhỏ)
ALGO_COLORS = {
    "light": {"BFS": "#2563eb", "DFS": "#db2777", "UCS": "#7c3aed", "DLS": "#0d9488",
              "IDS": "#65a30d", "Greedy": "#ea580c", "A*": "#e11d48", "RBFS": "#08799b",
              "Local Beam": "#047857", "AND-OR": "#a21caf"},
    "dark": {"BFS": "#60a5fa", "DFS": "#f472b6", "UCS": "#a78bfa", "DLS": "#2dd4bf",
             "IDS": "#a3e635", "Greedy": "#fb923c", "A*": "#fb7185", "RBFS": "#67e8f9",
             "Local Beam": "#34d399", "AND-OR": "#e879f9"},
}

# Màu của các kết quả khi sinh node con (BFS/DFS/UCS/Greedy/A*) và của từng dòng vết DLS/IDS
STATUS_COLORS = {
    "light": {"add": "#2563eb", "goal": "#16a34a", "replace": "#d97706", "explored": "#a1a1aa",
              "keep": "#047857", "drop": "#71717a", "outcome": "#a21caf",
              "frontier": "#a1a1aa",
              "other": "#64748b", "call": "#2563eb", "cutoff": "#d97706", "success": "#16a34a"},
    "dark": {"add": "#60a5fa", "goal": "#22c55e", "replace": "#f59e0b", "explored": "#71717a",
             "keep": "#34d399", "drop": "#a1a1aa", "outcome": "#e879f9",
             "frontier": "#71717a",
             "other": "#94a3b8", "call": "#60a5fa", "cutoff": "#f59e0b", "success": "#22c55e"},
}
STATUS_TEXT = {
    "keep": "Giữ lại",
    "drop": "Loại",
    "outcome": "Kết quả",
    "add": "thêm vào frontier",
    "goal": "GOAL",
    "replace": "thay node cũ (tốt hơn)",
    "explored": "đã explored",
    "frontier": "đã trong frontier",
    # DLS / IDS – giống cột Result trong bảng của BTTL Buổi 7
    "other": "Nhánh khác",
    "call": "Gọi đệ quy",
    "cutoff": "Cutoff",
    "success": "Success",
}

# Ô Output luôn là nền tối giống cửa sổ console
CONSOLE = {"bg": "#18181b", "fg": "#e4e4e7", "ok": "#4ade80", "err": "#f87171",
           "muted": "#71717a", "warn": "#fbbf24"}

# Các dict đang dùng – được apply_theme() cập nhật
C = {}
ALGO_COLOR = {}
STATUS_STYLE = {}
_current = {"name": "light"}


def apply_theme(name):
    """Chọn bộ màu "light" hoặc "dark"."""
    _current["name"] = name
    C.clear()
    C.update(THEMES[name])
    ALGO_COLOR.clear()
    ALGO_COLOR.update(ALGO_COLORS[name])
    STATUS_STYLE.clear()
    STATUS_STYLE.update({k: (STATUS_TEXT[k], STATUS_COLORS[name][k]) for k in STATUS_TEXT})


def current_theme():
    return _current["name"]


def algo_color(algo, on_dark=False):
    """Màu của thuật toán; on_dark=True để lấy màu dễ đọc trên nền tối (ô Output)."""
    table = ALGO_COLORS["dark"] if on_dark else ALGO_COLOR
    return table.get(algo, "#a78bfa")


apply_theme("light")

# ------------------------------------------------------------------ chữ
ACTION_VI = {
    "Up": "ô trống đi lên", "Down": "ô trống đi xuống",
    "Left": "ô trống sang trái", "Right": "ô trống sang phải",
}

AND_OR_EVENTS = {
    "try": "OR thử",
    "accept": "AND đạt",
    "reject": "AND loại",
    "goal": "Đích",
    "cycle": "Lặp",
    "cutoff": "Cắt",
}

FONT = "Segoe UI"
FONT_BOLD = "Segoe UI Semibold"
MONO = "Consolas"

# ------------------------------------------------------------ hằng số khác
# Độ trễ (ms) giữa các bước ứng với tốc độ 1..10
SPEED_DELAY = [1200, 900, 700, 500, 350, 250, 160, 100, 50, 15]
DEFAULT_SPEED = 6

DEFAULT_S = "1 2 3 4 0 6 7 5 8"
DEFAULT_G = "0 1 2 3 4 5 6 7 8"


def fmt(n):
    """1234567 -> '1.234.567'."""
    return f"{n:,}".replace(",", ".")


def algo_label(run):
    """Tên thuật toán và tham số phân biệt các lần chạy."""
    if run["kind"] == "beam":
        return f"Beam (k={run['k']})"
    if run["kind"] == "ids":
        return f"IDS (L≤{run['max_depth']})"
    if run["kind"] == "and_or":
        mode = " trượt" if run["slippery"] else ""
        return f"AND-OR{mode} ({run['max_depth']})"
    return f"{run['algo']} (L={run['limit']})" if run.get("limit") is not None else run["algo"]


def not_found_text(run):
    """Lý do không có lời giải: DLS/IDS phân biệt Cutoff (bị cắt ở độ sâu L) và Failure."""
    if run["kind"] == "beam":
        return (f"Hết {run['max_steps']} vòng" if run["status"] == "Cutoff"
                else "Hết ứng viên, thử tăng k")
    if run["kind"] == "and_or":
        return f"Chưa có kế hoạch trong {run['max_depth']} bước"
    if run.get("status") == "Cutoff" and run.get("kind") == "ids":
        return f"Cutoff – đã tăng tới L = {run['final_limit']} vẫn chưa thấy goal"
    if run.get("status") == "Cutoff":
        return f"Cutoff – không tìm thấy trong giới hạn L = {run['limit']}"
    return "Không tìm thấy goal"


def fmt_ms(ms):
    """Thời gian chạy: dưới 10 ms thì giữ 1 chữ số thập phân (vd 0.4 ms)."""
    return f"{ms:.1f} ms" if ms < 10 else f"{fmt(round(ms))} ms"
