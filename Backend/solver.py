import time

from .algorithms import ALGORITHMS, ALGO_INFO
from .algorithms.dls import DEFAULT_LIMIT
from .problem import Problem
from .puzzle import actions, result, step_cost, misplaced
from .tracer import SearchTracer, TRACE_LIMIT


def solve(start, goal, algo, trace_limit=TRACE_LIMIT, depth_limit=DEFAULT_LIMIT, stop=None):
    """depth_limit chỉ dùng cho thuật toán có giới hạn độ sâu (DLS).
    stop: threading.Event để dừng giữa chừng (DLS, IDS – ném SearchCancelled).
    h(n) = số ô sai vị trí so với goal (A*, Greedy)."""
    problem = Problem(start, goal, actions, result, step_cost, h=lambda s: misplaced(s, goal))
    info = ALGO_INFO[algo]
    opts = {}
    if info.get("uses_limit"):
        opts["limit"] = depth_limit
    if info.get("cancellable"):
        opts["stop"] = stop
    t0 = time.perf_counter()
    res = ALGORITHMS[algo](problem, SearchTracer(trace_limit), **opts)
    res["ms"] = (time.perf_counter() - t0) * 1000
    return res
