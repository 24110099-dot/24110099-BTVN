# 8-Puzzle Solver – BFS, DFS, UCS, DLS, IDS, Greedy & A* (24110099)

Chạy chương trình:

```
python main.py
```

## Cấu trúc thư mục

```
BTVN/
├── main.py
├── Backend/
│   ├── problem.py              # Node, Problem, child_node, solution
│   ├── frontier.py             # Queue, Stack, PriorityQueue
│   ├── puzzle.py               # actions, result, step_cost, misplaced, solvable
│   ├── tracer.py               # ghi vết tìm kiếm
│   ├── result.py               # đóng gói kết quả
│   ├── solver.py               # solve(S, G, thuật toán)
│   └── algorithms/
│       ├── __init__.py
│       ├── bfs.py
│       ├── dfs.py
│       ├── ucs.py
│       ├── dls.py
│       ├── ids.py
│       ├── best_first.py
│       ├── greedy.py
│       └── astar.py
└── Frontend/
    ├── theme.py
    ├── drawing.py
    ├── widgets.py
    ├── app.py
    └── components/
        ├── input_panel.py      # nhập S, G, chọn thuật toán
        ├── player_panel.py     # phát lại lời giải
        ├── trace_tab.py        # tab Vết tìm kiếm
        ├── steps_tab.py        # tab Các bước
        ├── output_tab.py       # tab Output
        └── compare_tab.py      # tab So sánh
```

## Chi phí

Up = Down = 1, Left = Right = 2 (sửa ở `COSTS` trong `Backend/puzzle.py`).

## DLS – Tìm kiếm giới hạn độ sâu

Đệ quy `dls(node, depth)` giống BTTL Buổi 7:

- node là goal → **Success**
- `depth == L` → **Cutoff**
- ngược lại thử lần lượt Up, Down, Left, Right và gọi đệ quy với `depth + 1`.

Giới hạn L nhập ở cột trái (mặc định 5, tối đa 30).

## IDS – Tìm kiếm sâu dần

Gọi DLS đệ quy lần lượt với L = 0, 1, 2, … cho tới khi kết quả không còn là Cutoff.

## Greedy và A* – Tìm kiếm có thông tin

- `h(n)` = số ô (không tính ô trống) nằm sai vị trí so với G.
- **Greedy**: `f(n) = h(n)`.
- **A\***: `f(n) = g(n) + h(n)`.
