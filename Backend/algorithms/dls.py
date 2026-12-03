from ..problem import Node, child_node
from ..result import make_result, SearchCancelled
from ..tracer import SearchTracer

DEFAULT_LIMIT = 5
MAX_LIMIT = 30


def DLS(problem, tracer=None, limit=DEFAULT_LIMIT, stop=None):
    """stop: threading.Event (tuỳ chọn) – được set khi người dùng bấm Dừng."""
    tracer = tracer or SearchTracer()
    limit = max(0, min(int(limit), MAX_LIMIT))
    visited = 0
    max_depth = 0
    goal_node = None

    def row(node, depth, action, nxt, res):
        """Ghi một dòng vết: res = "call" (Gọi đệ quy) | "cutoff" | "success"."""
        tracer.log({"node": node.state, "depth": depth, "cost": node.path_cost,
                    "action": action, "next": nxt, "result": res},
                   keep=res == "success")

    def dls(node, depth):
        nonlocal visited, max_depth, goal_node
        visited += 1
        max_depth = max(max_depth, depth)
        if stop is not None and visited % 20000 == 0 and stop.is_set():
            raise SearchCancelled()

        if problem.is_goal(node.state):
            row(node, depth, None, None, "success")
            goal_node = node
            return "Success"

        acts = problem.actions(node.state)
        if depth == limit:
            a = acts[0] if acts else None
            row(node, depth, a, problem.result(node.state, a) if a else None, "cutoff")
            return "Cutoff"

        cutoff = False
        for action in acts:
            child = child_node(problem, node, action)
            row(node, depth, action, child.state, "call")
            res = dls(child, depth + 1)
            if res == "Success":
                return res
            if res == "Cutoff":
                cutoff = True
        return "Cutoff" if cutoff else "Failure"

    status = dls(Node(problem.initial_state, path_cost=0), 0)
    tracer.finish()
    return make_result("DLS", problem, goal_node, visited, max_depth, tracer,
                       kind="dls", limit=limit, status=status)
