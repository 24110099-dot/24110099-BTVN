# 8-Puzzle Solver – BFS, DFS, UCS, DLS, IDS, Greedy, A*, RBFS, Local Beam & AND-OR (24110099)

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
│       ├── astar.py
│       ├── rbfs.py
│       ├── local_beam.py
│       └── and_or.py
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

Nhập giới hạn L ở cột trái. Chọn 0 để chỉ kiểm tra trạng thái đầu.

## IDS – Tìm kiếm sâu dần

Nhập độ sâu tối đa. IDS tăng dần L từ 0 tới khi có kết quả khác Cutoff hoặc đạt mức bạn chọn.

## Greedy và A* – Tìm kiếm có thông tin

- `h(n)` = số ô (không tính ô trống) nằm sai vị trí so với G.
- **Greedy**: `f(n) = h(n)`.
- **A\***: `f(n) = g(n) + h(n)`.

## RBFS – Recursive Best-First Search

RBFS dùng cùng `h` với A*. Mỗi node con nhận `f = max(g + h, f của cha)`.
Thuật toán chọn con có `f` nhỏ nhất và giới hạn nhánh đó bằng giá trị nhỏ hơn
giữa `f_limit` hiện tại và `f` của lựa chọn tốt thứ hai. Nếu vượt giới hạn,
RBFS quay lui, cập nhật `f` của nhánh vừa xét rồi chọn lại.

RBFS bỏ qua trạng thái đã có trên đường đi hiện tại. Một trạng thái có thể được
xét lại ở nhánh khác, nên số nút đã duyệt tính theo số lần gọi đệ quy, kể cả đích.
Tab **Vết tìm kiếm** và **Output** hiển thị từng quyết định, với `inf` là vô cực.

## Local Beam Search

Chọn **Local Beam** và nhập độ rộng chùm `k` (mặc định 2). Từ S, mỗi vòng gom các
trạng thái con của cả chùm, loại trạng thái trùng hoặc từng được giữ, rồi chọn
tối đa `k` trạng thái có tổng khoảng cách Manhattan tới G nhỏ nhất. Ô 0 không tính
vào khoảng cách. Nếu bằng điểm, giữ thứ tự sinh.

Thuật toán dừng khi tới G, hết ứng viên hoặc đã xét 1.000 vòng. Chùm hẹp có thể
bỏ sót lời giải. Thử tăng `k` nếu hết ứng viên. Mỗi dòng trong **Vết tìm kiếm**
cho biết các con mới của một trạng thái và con nào được giữ cho vòng sau.

## AND-OR Search

Chọn **AND-OR** và nhập độ sâu tối đa là một số nguyên không âm.
Thuật toán thử lần lượt các giới hạn từ 0 tới mức đã nhập và tránh lặp trên
nhánh hiện tại. Với S và G mặc định của dự án, đặt độ sâu 20 ở chế độ tất định.

- **OR** chọn một hành động hợp lệ.
- **AND** chỉ chấp nhận hành động khi mọi kết quả của nó đều có kế hoạch tới G.
- Khi bật **Trượt**, một lệnh có thể đi 1 ô hoặc đi 2 ô nếu còn chỗ. Cả hai
  trường hợp đều tính là một lệnh. **Output** hiển thị cây kế hoạch. Phát lại,
  **Các bước** và **So sánh** dùng nhánh luôn đi 1 ô để tính số bước và chi phí.

Ví dụ, nhập `S = 1 2 0 4 5 3 7 8 6`, `G = 1 2 3 4 5 6 7 8 0` và bật **Trượt**.
Nếu lệnh Down đầu tiên đi 2 ô thì đã đến G. Nếu đi 1 ô, thực hiện thêm một lệnh Down.

DLS, IDS và AND-OR có ô độ sâu riêng, để trống khi mở ứng dụng.
**So sánh tất cả** hỏi các độ sâu còn thiếu và dùng độ rộng chùm đã chọn cho Local Beam.
Độ sâu lớn có thể làm tìm kiếm mất nhiều thời gian hoặc vượt giới hạn đệ quy của Python.
