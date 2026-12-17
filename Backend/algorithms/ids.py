from ..problem import Node, child_node
from ..result import make_result, SearchCancelled
from ..tracer import SearchTracer

CUTOFF = "cutoff"


def IDS(problem, tracer=None, stop=None, max_depth=None):
    if type(max_depth) is not int or max_depth < 0:
        raise ValueError("IDS cần độ sâu tối đa là số nguyên không âm.")
    tracer = tracer or SearchTracer()
    visited = 0
    max_depth_seen = 0
    first_row = False

    def row(limit, node, depth, action, nxt, res):
        nonlocal first_row
        tracer.log({"limit": limit, "node": node.state, "depth": depth, "cost": node.path_cost,
                    "action": action, "next": nxt, "result": res},
                   keep=first_row or res == "success")
        first_row = False

    def recursive_dls(node, depth, limit):
        nonlocal visited, max_depth_seen
        visited += 1
        max_depth_seen = max(max_depth_seen, depth)
        if stop is not None and visited % 20000 == 0 and stop.is_set():
            raise SearchCancelled()

        if problem.is_goal(node.state):
            row(limit, node, depth, None, None, "success")
            return node
        if depth == limit:
            row(limit, node, depth, None, None, "cutoff")
            return CUTOFF

        cutoff_occurred = False
        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            row(limit, node, depth, action, child.state, "call")
            res = recursive_dls(child, depth + 1, limit)
            if res is CUTOFF:
                cutoff_occurred = True
            elif res is not None:
                return res
        return CUTOFF if cutoff_occurred else None

    res, limit = CUTOFF, 0
    for limit in range(max_depth + 1):
        first_row = True
        res = recursive_dls(Node(problem.initial_state, path_cost=0), 0, limit)
        if res is not CUTOFF:
            break

    tracer.finish()
    goal = res if isinstance(res, Node) else None
    status = "Success" if goal else ("Cutoff" if res is CUTOFF else "Failure")
    return make_result("IDS", problem, goal, visited, max_depth_seen, tracer,
                       kind="ids", max_depth=max_depth, status=status, final_limit=limit)
