from ..problem import Node, child_node
from ..result import make_result, SearchCancelled
from ..tracer import SearchTracer


def DLS(problem, tracer=None, limit=None, stop=None):
    tracer = tracer or SearchTracer()
    if type(limit) is not int or limit < 0:
        raise ValueError("DLS cần giới hạn độ sâu là số nguyên không âm.")
    visited = 0
    max_depth = 0
    goal_node = None

    def row(node, depth, action, nxt, res):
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
