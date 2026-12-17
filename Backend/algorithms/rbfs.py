from math import inf

from ..problem import Node, child_node
from ..result import SearchCancelled, make_result
from ..tracer import SearchTracer


def RECURSIVE_BEST_FIRST_SEARCH(problem, tracer=None, stop=None):
    tracer = tracer or SearchTracer()
    root = Node(problem.initial_state)
    root.f = problem.h(root.state)
    path = {root.state}
    visited = 0
    max_frontier = 1

    def record(node, limit, successors, event, alternative=inf):
        final = event == "goal" or (node is root and event == "backtrack")
        if tracer.total >= tracer.limit and not final:
            tracer.total += 1
            return
        children = [(s.action, s.state, "call" if i == 0 and event == "call" else "other",
                     s.path_cost, problem.h(s.state), s.f) for i, s in enumerate(successors)]
        tracer.log({"node": node.state, "cost": node.path_cost, "h": problem.h(node.state),
                    "f": node.f, "f_limit": limit, "alternative": alternative,
                    "children": children, "event": event, "goal": event == "goal"},
                   keep=final)

    def rbfs(node, limit, pending):
        nonlocal visited, max_frontier
        if stop is not None and stop.is_set():
            raise SearchCancelled()
        visited += 1
        if problem.is_goal(node.state):
            record(node, limit, [], "goal")
            return node, node.f

        successors = []
        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            if child.state in path:
                continue
            child.f = max(child.path_cost + problem.h(child.state), node.f)
            successors.append(child)

        frontier = pending + len(successors)
        max_frontier = max(max_frontier, frontier)
        while True:
            ordered = sorted(successors, key=lambda s: s.f)
            if not ordered or ordered[0].f == inf or ordered[0].f > limit:
                record(node, limit, ordered, "backtrack")
                return None, ordered[0].f if ordered else inf
            best = ordered[0]
            alternative = ordered[1].f if len(ordered) > 1 else inf
            record(node, limit, ordered, "call", alternative)
            path.add(best.state)
            result, best.f = rbfs(best, min(limit, alternative), frontier - 1)
            path.remove(best.state)
            if result is not None:
                return result, best.f

    goal, _ = rbfs(root, inf, 0)
    tracer.finish()
    return make_result("RBFS", problem, goal, visited, max_frontier, tracer, kind="rbfs")
