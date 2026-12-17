import time

from .algorithms import ALGORITHMS, ALGO_INFO
from .algorithms.local_beam import DEFAULT_WIDTH
from .problem import Problem
from .puzzle import actions, result, step_cost, misplaced
from .tracer import SearchTracer, TRACE_LIMIT


def solve(start, goal, algo, trace_limit=TRACE_LIMIT, depth_limit=None, stop=None,
          *, beam_width=DEFAULT_WIDTH, max_depth=None, slippery=False):
    """depth_limit cho DLS, max_depth cho IDS và AND-OR, beam_width cho Local Beam."""
    problem = Problem(start, goal, actions, result, step_cost, h=lambda s: misplaced(s, goal))
    info = ALGO_INFO[algo]
    opts = {}
    if info.get("uses_limit"):
        opts["limit"] = depth_limit
    elif algo == "Local Beam":
        opts["k"] = beam_width
    elif algo in ("IDS", "AND-OR"):
        opts["max_depth"] = max_depth
        if algo == "AND-OR":
            opts["slippery"] = slippery
    if info.get("cancellable"):
        opts["stop"] = stop
    t0 = time.perf_counter()
    res = ALGORITHMS[algo](problem, SearchTracer(trace_limit), **opts)
    res["ms"] = (time.perf_counter() - t0) * 1000
    return res
