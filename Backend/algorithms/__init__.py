from .bfs import BFS
from .dfs import DFS
from .ucs import UCS
from .dls import DLS
from .ids import IDS
from .greedy import GREEDY_BEST_FIRST_SEARCH
from .astar import A_STAR_SEARCH
from .rbfs import RECURSIVE_BEST_FIRST_SEARCH
from .local_beam import LOCAL_BEAM_SEARCH
from .and_or import AND_OR_GRAPH_SEARCH

ALGORITHMS = {
    "BFS": BFS,
    "DFS": DFS,
    "UCS": UCS,
    "DLS": DLS,
    "IDS": IDS,
    "Greedy": GREEDY_BEST_FIRST_SEARCH,
    "A*": A_STAR_SEARCH,
    "RBFS": RECURSIVE_BEST_FIRST_SEARCH,
    "Local Beam": LOCAL_BEAM_SEARCH,
    "AND-OR": AND_OR_GRAPH_SEARCH,
}

ALGO_INFO = {
    "BFS": {
        "name": "Tìm kiếm theo chiều rộng",
        "frontier": "hàng đợi",
        "take": "ĐẦU hàng đợi (FIFO)",
        "desc": "BFS – Tìm kiếm theo chiều rộng: frontier là HÀNG ĐỢI (FIFO), lấy node ở "
                "ĐẦU danh sách → duyệt theo từng mức, cho lời giải ít bước nhất.",
    },
    "DFS": {
        "name": "Tìm kiếm theo chiều sâu",
        "frontier": "ngăn xếp",
        "take": "CUỐI ngăn xếp (LIFO)",
        "desc": "DFS – Tìm kiếm theo chiều sâu: frontier là NGĂN XẾP (LIFO), lấy node ở "
                "CUỐI danh sách → đi sâu theo một nhánh trước, lời giải thường RẤT dài.",
    },
    "UCS": {
        "name": "Tìm kiếm chi phí đồng nhất",
        "frontier": "hàng đợi ưu tiên",
        "take": "đầu hàng đợi ưu tiên (g nhỏ nhất)",
        "desc": "UCS – Tìm kiếm chi phí đồng nhất: frontier là HÀNG ĐỢI ƯU TIÊN theo chi phí "
                "đường đi g, luôn lấy node có g nhỏ nhất → cho lời giải có tổng chi phí thấp nhất.",
    },
    "DLS": {
        "name": "Tìm kiếm giới hạn độ sâu",
        "frontier": "ngăn xếp lời gọi đệ quy",
        "take": "lời gọi đệ quy (đi sâu từng nhánh)",
        "uses_limit": True,
        "cancellable": True,
        "desc": "DLS – Tìm kiếm giới hạn độ sâu: giống DFS nhưng viết ĐỆ QUY và chỉ đi sâu tối "
                "đa L mức. Kết quả Success (tìm thấy), Cutoff (bị cắt ở độ sâu L) hoặc Failure.",
    },
    "IDS": {
        "name": "Tìm kiếm sâu dần",
        "frontier": "ngăn xếp lời gọi đệ quy",
        "take": "lời gọi đệ quy (DLS với L tăng dần)",
        "cancellable": True,
        "desc": "IDS – Tìm kiếm sâu dần: chạy DLS đệ quy lần lượt với L = 0, 1, 2, ... cho tới "
                "khi không còn Cutoff hoặc đạt độ sâu tối đa đã chọn.",
    },
    "Greedy": {
        "name": "Tìm kiếm tham lam (Greedy Best-First)",
        "frontier": "hàng đợi ưu tiên",
        "take": "đầu hàng đợi ưu tiên (h nhỏ nhất)",
        "key": "h",
        "desc": "Greedy – Tìm kiếm tham lam: hàng đợi ưu tiên theo f(n) = h(n) (số ô sai vị trí), "
                "luôn lấy node trông gần goal nhất → rất nhanh nhưng không đảm bảo tối ưu.",
    },
    "A*": {
        "name": "Tìm kiếm A*",
        "frontier": "hàng đợi ưu tiên",
        "take": "đầu hàng đợi ưu tiên (f = g + h nhỏ nhất)",
        "key": "f",
        "desc": "A* – hàng đợi ưu tiên theo f(n) = g(n) + h(n): chi phí đã đi + ước lượng còn lại "
                "→ chi phí thấp nhất như UCS nhưng xét ít node hơn.",
    },
    "RBFS": {
        "name": "Tìm kiếm tốt nhất đệ quy (Recursive Best-First Search)",
        "frontier": "các nhánh đang chờ trên ngăn xếp đệ quy",
        "take": "node con có f nhỏ nhất trong giới hạn",
        "cancellable": True,
        "desc": "RBFS chọn con có f nhỏ nhất, quay lui khi vượt giới hạn và cập nhật f của nhánh.",
    },
    "Local Beam": {
        "name": "Local Beam Search",
        "cancellable": True,
        "desc": "Mỗi vòng giữ tối đa k trạng thái mới có tổng khoảng cách Manhattan nhỏ nhất.",
    },
    "AND-OR": {
        "name": "AND-OR Graph Search",
        "cancellable": True,
        "desc": "OR chọn hành động. AND yêu cầu mọi kết quả của hành động đều có kế hoạch tới G.",
    },
}
