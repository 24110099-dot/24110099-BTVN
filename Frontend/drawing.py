"""Các hàm vẽ trên Canvas: tô màu, bo góc, bảng 3x3 với ô số phẳng."""
from .theme import C


def shade(hex_color, factor):
    """Làm sáng (factor > 1) hoặc tối (factor < 1) một màu."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    r, g, b = (max(0, min(255, int(v * factor))) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def round_rect(canvas, x1, y1, x2, y2, r, **kw):
    """Hình chữ nhật bo góc bán kính r."""
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


def board_size(cell, pad):
    return pad * 2 + cell * 3


def tile_colors(v, k, goal, highlight):
    """(màu nền, màu chữ) của ô số v ở vị trí k."""
    if v == highlight:
        return C["tile_hl"], C["tile_hl_text"]
    if goal is not None and goal[k] == v:
        return C["tile_ok"], C["tile_ok_text"]
    return C["tile"], C["tile_text"]


def draw_board(canvas, state, x0, y0, cell, pad, gap, font, goal=None, highlight=None,
               invalid=False, tag="b"):
    """Vẽ bảng 3x3 tại (x0, y0). Ô đúng vị trí đích màu xanh, ô vừa di chuyển màu vàng.
    Mỗi ô số có tag f"{tag}t{số}" để có thể di chuyển (animation)."""
    size = board_size(cell, pad)
    round_rect(canvas, x0 + 1, y0 + 1, x0 + size - 1, y0 + size - 1, max(6, pad * 1.6),
               fill=C["board"], outline=C["danger"] if invalid else C["line"],
               width=2 if invalid else 1, tags=tag)
    radius = max(3, cell * 0.14)
    depth = max(1, int(cell / 30))
    for k in range(9):
        r, c = divmod(k, 3)
        x1, y1 = x0 + pad + c * cell + gap, y0 + pad + r * cell + gap
        round_rect(canvas, x1, y1, x1 + cell - 2 * gap, y1 + cell - 2 * gap, radius,
                   fill=C["hole"], outline="", tags=tag)
    if state is None:
        canvas.create_text(x0 + size / 2, y0 + size / 2, text="?", fill=C["danger"],
                           font=font, tags=tag)
        return
    for k, v in enumerate(state):
        if v == 0:
            continue
        r, c = divmod(k, 3)
        x1, y1 = x0 + pad + c * cell + gap, y0 + pad + r * cell + gap
        x2, y2 = x1 + cell - 2 * gap, y1 + cell - 2 * gap
        bg, fg = tile_colors(v, k, goal, highlight)
        tt = (tag, f"{tag}t{v}")
        # bóng mỏng phía dưới + mặt ô phẳng
        round_rect(canvas, x1, y1 + depth, x2, y2 + depth, radius, fill=C["shadow"],
                   outline="", tags=tt)
        round_rect(canvas, x1, y1, x2, y2, radius, fill=bg, outline="", tags=tt)
        canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(v), fill=fg,
                           font=font, tags=tt)
