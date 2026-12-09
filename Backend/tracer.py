TRACE_LIMIT = 300


class SearchTracer:
    def __init__(self, limit=TRACE_LIMIT):
        self.limit = limit
        self.entries = []
        self.total = 0
        self._pending = None

    def start(self, state, **extra):
        """extra: thông tin thêm của trạng thái đầu (vd A*: h=..., f=...)."""
        self.entries.append({"i": 0, "node": None, "children": [], "frontier_size": 1,
                             "explored_size": 0, "goal": False, "next_up": [state],
                             "cost": 0, **extra})

    def record(self, node, children, frontier_size, explored_size, peek, goal=False, cost=0,
               **extra):
        self.total += 1
        entry = {"i": self.total, "node": node, "children": children,
                 "frontier_size": frontier_size, "explored_size": explored_size,
                 "goal": goal, "cost": cost, **extra}
        if self.total <= self.limit or goal:
            entry["next_up"] = peek()
            self.entries.append(entry)
            self._pending = None
        else:
            self._pending = entry

    def log(self, entry, keep=False):
        """Ghi một dòng vết tự do (dùng cho DLS đệ quy). Giữ `limit` dòng đầu + dòng cuối;
        keep=True để luôn giữ dòng đó (vd dòng Success)."""
        self.total += 1
        entry["i"] = self.total
        if self.total <= self.limit or keep:
            self.entries.append(entry)
            self._pending = None
        else:
            self._pending = entry

    def finish(self):
        if self._pending is not None:
            self._pending["next_up"] = []
            self.entries.append(self._pending)
            self._pending = None

    @property
    def truncated(self):
        return self.total > self.limit
