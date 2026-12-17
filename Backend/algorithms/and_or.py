from ..problem import Node, child_node
from ..result import SearchCancelled, make_result
from ..tracer import SearchTracer


def AND_OR_GRAPH_SEARCH(problem, tracer=None, max_depth=None, slippery=False,
                        stop=None):
    if type(max_depth) is not int or max_depth < 0:
        raise ValueError("Độ sâu tối đa phải là số nguyên không âm.")
    tracer = tracer or SearchTracer()
    path = set()
    visited = 0
    peak = 0

    def record(node, event, action=None, outcomes=()):
        if path and tracer.total >= tracer.limit:
            tracer.total += 1
            return
        children = [(f"{i} ô", s.state, "outcome", s.path_cost)
                    for i, s in enumerate(outcomes, 1)]
        tracer.log(dict(node=node.state, cost=node.path_cost, depth=len(path), limit=limit,
                        action=action, children=children, event=event, goal=event == "goal"))

    def and_search(outcomes):
        branches = {}
        for child in outcomes:
            subplan = or_search(child)
            if subplan is None:
                return None
            branches[child.state] = subplan
        return branches

    def or_search(node):
        nonlocal visited, peak
        if stop is not None and stop.is_set():
            raise SearchCancelled()
        visited += 1
        peak = max(peak, len(path) + 1)
        if problem.is_goal(node.state):
            record(node, "goal")
            return []
        if node.state in path or len(path) == limit:
            record(node, "cycle" if node.state in path else "cutoff")
            return None

        for action in problem.actions(node.state):
            first = child_node(problem, node, action)
            outcomes = [first]
            if slippery and action in problem.actions(first.state):
                second = problem.result(first.state, action)
                outcomes.append(Node(second, node, action, first.path_cost))
            record(node, "try", action, outcomes)
            path.add(node.state)
            branches = and_search(outcomes)
            path.remove(node.state)
            if branches is not None:
                record(node, "accept", action, outcomes)
                return [action, branches]
            record(node, "reject", action, outcomes)
        return None

    root = Node(problem.initial_state)
    goal = None
    for limit in range(max_depth + 1):
        plan = or_search(root)
        if plan is not None:
            goal, branch = root, plan
            while branch:
                action, branches = branch
                goal = child_node(problem, goal, action)
                branch = branches[goal.state]
            break
    tracer.finish()
    return make_result("AND-OR", problem, goal, visited, peak, tracer, kind="and_or",
                       plan=plan, max_depth=max_depth, final_limit=limit, slippery=slippery,
                       status="Success" if goal else "Cutoff")
