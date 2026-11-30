from .bfs import BFS
from .dfs import DFS
from .ucs import UCS
from .dls import DLS

ALGORITHMS = {
    "BFS": BFS,
    "DFS": DFS,
    "UCS": UCS,
    "DLS": DLS,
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
        "desc": "DLS – Tìm kiếm giới hạn độ sâu: giống DFS nhưng viết ĐỆ QUY và chỉ đi sâu tối "
                "đa L mức. Kết quả Success (tìm thấy), Cutoff (bị cắt ở độ sâu L) hoặc Failure.",
    },
}
