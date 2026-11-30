from .problem import solution, solution_path, solution_costs


class SearchCancelled(Exception):
    """Người dùng bấm Dừng khi thuật toán đang chạy (DLS với L lớn có thể chạy rất lâu)."""


def make_result(algo, problem, goal_node, explored, max_frontier, tracer, **extra):
    """extra: thông tin riêng của thuật toán, vd DLS: kind="dls", limit=L, status="Cutoff"."""
    found = goal_node is not None
    res = {
        "algo": algo,
        "start": problem.initial_state,
        "goal": problem.goal_condition,
        "found": found,
        "acts": solution(goal_node) if found else [],
        "path": solution_path(goal_node) if found else [],
        "costs": solution_costs(goal_node) if found else [],
        "cost": goal_node.path_cost if found else None,
        "explored": explored,
        "max_frontier": max_frontier,
        "iterations": tracer.total,
        "trace": tracer.entries,
        "trace_limit": tracer.limit,
        "trace_truncated": tracer.truncated,
        "ms": 0.0,
        "kind": "graph",                            # "graph" (BFS/DFS/UCS) | "dls"
        "limit": None,                              # giới hạn độ sâu (chỉ DLS)
        "status": "Success" if found else "Failure",
    }
    res.update(extra)
    return res
