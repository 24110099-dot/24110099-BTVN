import time

from .algorithms import ALGORITHMS, ALGO_INFO
from .algorithms.dls import DEFAULT_LIMIT
from .problem import Problem
from .puzzle import actions, result, step_cost
from .tracer import SearchTracer, TRACE_LIMIT


def solve(start, goal, algo, trace_limit=TRACE_LIMIT, depth_limit=DEFAULT_LIMIT, stop=None):
    """depth_limit, stop chỉ dùng cho thuật toán có giới hạn độ sâu (DLS).
    stop: threading.Event để dừng giữa chừng (ném SearchCancelled)."""
    problem = Problem(start, goal, actions, result, step_cost)
    opts = {"limit": depth_limit, "stop": stop} if ALGO_INFO[algo].get("uses_limit") else {}
    t0 = time.perf_counter()
    res = ALGORITHMS[algo](problem, SearchTracer(trace_limit), **opts)
    res["ms"] = (time.perf_counter() - t0) * 1000
    return res
