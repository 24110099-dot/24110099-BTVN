# 8-Puzzle Solver – BFS, DFS, UCS & DLS (24110099)

Chạy chương trình (nút góc trên bên phải để đổi giao diện sáng / tối):

```
python main.py
```

## Cấu trúc thư mục

```
BTVN/
├── main.py                     # điểm khởi chạy (DPI, tự thu nhỏ cho vừa màn hình)
├── Backend/                    # logic thuần Python, KHÔNG dùng tkinter
│   ├── problem.py              # Node (có path_cost), Problem (có step_cost), child_node, solution...
│   ├── frontier.py             # Queue (FIFO) – BFS, Stack (LIFO) – DFS, PriorityQueue – UCS
│   ├── puzzle.py               # 8-Puzzle: actions, result, COSTS/step_cost, solvable, ...
│   ├── tracer.py               # ghi vết từng lần lặp / từng dòng DLS (TRACE_LIMIT đầu + cuối)
│   ├── result.py               # đóng gói kết quả thành dict (+ SearchCancelled khi bấm Dừng)
│   ├── solver.py               # solve(S, G, "BFS"/"DFS"/"UCS"/"DLS", depth_limit=L) – Frontend chỉ gọi hàm này
│   └── algorithms/
│       ├── __init__.py         # ALGORITHMS + ALGO_INFO (đăng ký thuật toán)
│       ├── bfs.py
│       ├── dfs.py
│       ├── ucs.py
│       └── dls.py              # DLS đệ quy (BTTL Buổi 7): Success / Cutoff / Failure
└── Frontend/                   # giao diện tkinter
    ├── theme.py                # bộ màu tối giản sáng/tối, font, tốc độ, S/G mặc định
    ├── drawing.py              # vẽ bảng 3x3, bo góc
    ├── widgets.py              # Kit (nút, thẻ, ô nhập), Segmented, Metric, Slider, TabView
    ├── app.py                  # cửa sổ chính, ghép các khối, chạy Backend trong thread
    └── components/
        ├── input_panel.py      # cột trái: nhập S, G, chọn thuật toán
        ├── player_panel.py     # cột giữa: phát lại lời giải có hiệu ứng trượt ô
        ├── trace_tab.py        # tab Vết tìm kiếm: node đang xét + node con từng lần lặp
        ├── steps_tab.py        # tab Các bước
        ├── output_tab.py       # tab Output (kiểu console như BTTL)
        └── compare_tab.py      # tab So sánh / lịch sử
```

## Chi phí

Chi phí mỗi bước (giống BTTL Buổi 6): Up = Down = 1, Left = Right = 2 – sửa ở `COSTS`
trong `Backend/puzzle.py`. Cả 3 thuật toán đều tính tổng chi phí g để so sánh; UCS luôn cho
lời giải có chi phí thấp nhất.

## DLS – Tìm kiếm giới hạn độ sâu

Viết đệ quy giống BTTL Buổi 7: `dls(node, depth)`

- node là goal → **Success**
- `depth == L` → **Cutoff** (vẫn ghi hành động đầu tiên như bảng của BTTL, nhưng không đi tiếp)
- ngược lại thử lần lượt Up, Down, Left, Right và **Gọi đệ quy** với `depth + 1`;
  có nhánh Success → Success, có nhánh Cutoff → Cutoff, còn lại → Failure.

Giới hạn L chỉnh ở cột trái (ô `−  L  +`, mặc định 5, tối đa 30). Vết DLS hiện ở tab
*Vết tìm kiếm* (cột State / Depth / Action / Next state / Result) và tab *Output* in đúng bảng
khung `+---+` như BTTL. Ví dụ BTTL: S = `1 2 3 4 0 6 7 5 8`, G = `1 2 3 4 5 6 7 8 0`, L = 2
→ 14 dòng vết, kết quả Success (Down, Right).

DLS không chống lặp nên số node tăng khoảng 3 lần mỗi mức (L = 12 ≈ 2 s, L = 14 ≈ 15 s):
khi đang chạy, nút “Giải” đổi thành **Dừng** để huỷ.

## Thêm thuật toán mới (vd: A*)

1. Tạo `Backend/algorithms/<ten>.py`, viết hàm `TEN(problem, tracer)` theo mẫu `bfs.py`
   (gọi `tracer.start`, `tracer.record`, `tracer.finish` và trả về `make_result(...)`).
2. Thêm vào `ALGORITHMS` và `ALGO_INFO` trong `Backend/algorithms/__init__.py`.
3. (Tuỳ chọn) chọn màu trong `ALGO_COLOR` ở `Frontend/theme.py`.

Giao diện sẽ tự hiện nút chọn thuật toán mới, không cần sửa Frontend. Nếu thuật toán cần
giới hạn độ sâu thì thêm `"uses_limit": True` vào `ALGO_INFO` (như DLS) để nhận tham số `limit`.
